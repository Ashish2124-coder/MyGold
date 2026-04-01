from flask import Flask, render_template, session, redirect, url_for, request, jsonify
import json, os, requests
from datetime import datetime
from functools import wraps
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = 'geetha_gold_secret_2026'

UPLOAD_FOLDER = "static/images/uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

DATA_DIR = os.path.join(os.path.dirname(__file__), 'data')

# ── helpers ─────────────────────────────────────────

def load_json(filename):
    path = os.path.join(DATA_DIR, filename)
    with open(path) as f:
        return json.load(f)

def save_json(filename, data):
    path = os.path.join(DATA_DIR, filename)
    with open(path, 'w') as f:
        json.dump(data, f, indent=2)

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated

def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if session.get('role') != 'admin':
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated

# ── pages ─────────────────────────────────────────

@app.route('/')
def index():
    products = load_json('products.json')
    import random
    featured = random.sample(products, min(3, len(products))) if products else []
    return render_template('index.html', featured=featured)

@app.route('/live')
def live():
    return render_template('live.html')

@app.route('/products')
def products():
    products = load_json('products.json')
    return render_template('products.html', products=products)

@app.route('/tools')
def tools():
    return render_template('tools.html')

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/contact')
def contact():
    return render_template('contact.html')

@app.route('/pledge')
def pledge():
    return render_template('pledge.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    error = None
    if request.method == 'POST':
        users = load_json('users.json')
        username = request.form.get('username')
        password = request.form.get('password')
        for u in users:
            if u['username'] == username and u['password'] == password:
                session['user'] = username
                session['role'] = u['role']
                if u['role'] == 'admin':
                    return redirect(url_for('admin'))
                return redirect(url_for('index'))
        error = 'Invalid credentials. Please try again.'
    return render_template('login.html', error=error)

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

@app.route('/admin')
@admin_required
def admin():
    products = load_json('products.json')
    rates = load_json('rates.json')
    return render_template('admin.html', products=products, rates=rates)

# ───────────────────────────────────────────────────
# 🔥 FIXED API SECTION (NO KEY, 100% WORKING)
# ───────────────────────────────────────────────────

import logging
logging.basicConfig(level=logging.INFO)
log = logging.getLogger('geetha_gold')

# ✅ USD → INR (NO KEY)
def _fetch_usd_inr(fallback_val):
    try:
        headers = {'User-Agent': 'Mozilla/5.0'}
        url = "https://query1.finance.yahoo.com/v8/finance/chart/INR=X"
        r = requests.get(url, headers=headers, timeout=10)

        log.info(f'[USD/INR] status={r.status_code}')

        if r.status_code == 200:
            inr = r.json()['chart']['result'][0]['meta']['regularMarketPrice']
            if inr:
                log.info(f'[USD/INR] live = {inr}')
                return float(inr)

    except Exception as e:
        log.error(f'[USD/INR] exception: {e}')

    log.warning(f'[USD/INR] fallback = {fallback_val}')
    return float(fallback_val)


# ✅ GOLD + SILVER (NO KEY)
def _fetch_metals(fallback_gold, fallback_silver):
    try:
        headers = {'User-Agent': 'Mozilla/5.0'}
        
        # Fetch Gold (GC=F)
        r_gold = requests.get("https://query1.finance.yahoo.com/v8/finance/chart/GC=F", headers=headers, timeout=2)
        gold_usd = float(r_gold.json()['chart']['result'][0]['meta']['regularMarketPrice'])

        # Fetch Silver (SI=F)
        r_silver = requests.get("https://query1.finance.yahoo.com/v8/finance/chart/SI=F", headers=headers, timeout=2)
        silver_usd = float(r_silver.json()['chart']['result'][0]['meta']['regularMarketPrice'])

        log.info(f'[METALS] gold={gold_usd} USD/oz silver={silver_usd} USD/oz')
        return gold_usd, silver_usd, True

    except Exception as e:
        log.error(f'[METALS] exception: {e}')
        return None, None, False


# ── MAIN API ───────────────────────────────────────

@app.route('/api/rates')
def api_rates():
    fallback = load_json('rates.json')

    usd_inr = _fetch_usd_inr(fallback.get('usd_inr', 85.0))
    gold_usd, silver_usd, ok = _fetch_metals(
        fallback.get('gold_999_per_gram', 7500),
        fallback.get('silver_per_gram', 95)
    )

    if ok:
        # 1. Calculate pure mathematical value from COMEX Spot
        base_gold_999 = gold_usd * usd_inr / 31.1035
        base_silver = silver_usd * usd_inr / 31.1035
        
        # 2. Add India Physical Gold Premium (Import Duty + Local GST + Retail Markup)
        # ~6.17% aggregate premium brings ~14000 bare price up to realistic ~14900 retail price
        INDIA_PREMIUM = 1.0617 
        
        gold_999 = round(base_gold_999 * INDIA_PREMIUM, 2)
        gold_916 = round(gold_999 * 0.916, 2)
        silver = round(base_silver * INDIA_PREMIUM, 2)

        live_data = {
            'gold_999_per_gram': gold_999,
            'gold_916_per_gram': gold_916,
            'silver_per_gram': silver,
            'usd_inr': usd_inr,
            'timestamp': datetime.now().isoformat()
        }
        
        # Save to fallback file
        fallback.update(live_data)
        save_json('rates.json', fallback)

        live_data['source'] = 'live'
        return jsonify(live_data)

    fallback['source'] = 'fallback'
    # Use the timestamp from when it was last saved, or current time if none
    fallback['timestamp'] = fallback.get('timestamp', datetime.now().isoformat())
    fallback['usd_inr'] = usd_inr
    return jsonify(fallback)


@app.route('/api/futures')
def api_futures():
    # Frontend falls back mathematically if fields are absent
    return jsonify({})


@app.route('/api/currency')
def api_currency():
    fallback = load_json('rates.json')
    usd_inr = _fetch_usd_inr(fallback.get('usd_inr', 85.0))
    
    # Save the updated currency to fallback file
    if fallback.get('usd_inr') != usd_inr:
        fallback['usd_inr'] = usd_inr
        save_json('rates.json', fallback)
        
    return jsonify({'usd_inr': usd_inr})


# ── ADMIN UPDATE ───────────────────────────────────

@app.route('/api/update', methods=['POST'])
@admin_required
def api_update():
    data = request.json
    rates = load_json('rates.json')
    rates.update(data)
    save_json('rates.json', rates)
    return jsonify({'status': 'ok'})


# ── PRODUCT CRUD (UNCHANGED) ───────────────────────

@app.route('/admin/product/add', methods=['POST'])
@admin_required
def add_product():
    name = request.form['name']
    weight = request.form['weight']
    purity = request.form['purity']
    category = request.form['category']

    image_url = request.form.get('image')
    image_file = request.files.get('image_file')

    if image_file and image_file.filename != '':
        filename = secure_filename(image_file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        image_file.save(filepath)
        image_path = '/' + filepath.replace("\\", "/")
    else:
        image_path = image_url if image_url else ""

    products = load_json('products.json')
    new_id = max([p['id'] for p in products], default=0) + 1

    products.append({
        "id": new_id,
        "name": name,
        "weight": weight,
        "purity": purity,
        "category": category,
        "image": image_path
    })

    save_json('products.json', products)
    return redirect('/admin')


@app.route('/admin/product/delete/<int:id>')
@admin_required
def delete_product(id):
    products = load_json('products.json')
    products = [p for p in products if p['id'] != id]
    save_json('products.json', products)
    return redirect('/admin')


# ── RUN ────────────────────────────────────────────

if __name__ == '__main__':
    app.run(debug=True, port=8080)