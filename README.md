# ⚜ Geetha Gold — Jewelry Showroom Dashboard

A production-ready, multi-page luxury bullion trading web application built with Flask + Tailwind CSS.

## 🚀 Quick Start

```bash
# 1. Navigate to project folder
cd geetha_gold

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the app
python app.py

# 4. Open in browser
http://localhost:5000
```

## 🔐 Login Credentials

| Role  | Username | Password  |
|-------|----------|-----------|
| Admin | admin    | admin123  |
| User  | user     | user123   |

## 📄 Pages

| URL        | Description                        |
|------------|------------------------------------|
| /          | Home — Hero, live rates, products  |
| /live      | Live Rates — Auto-refresh board    |
| /products  | Product catalog with filter        |
| /tools     | Gold calc, purity converter, P&L   |
| /pledge    | Gold loan calculator               |
| /about     | About us + bank details            |
| /contact   | Contact + Google Map               |
| /login     | Secure login                       |
| /admin     | Admin dashboard (admin only)       |

## 🔌 API Endpoints

| Route            | Method | Description                    |
|------------------|--------|--------------------------------|
| /api/rates       | GET    | Live gold/silver prices        |
| /api/currency    | GET    | USD → INR exchange rate        |
| /api/update      | POST   | Admin: update fallback rates   |

## 📁 Project Structure

```
geetha_gold/
├── app.py                 # Flask application
├── requirements.txt       
├── data/
│   ├── rates.json         # Live/fallback rate data
│   ├── products.json      # Product catalog
│   └── users.json         # User credentials
├── templates/
│   ├── base.html          # Navbar + footer layout
│   ├── index.html         # Home page
│   ├── live.html          # Live rates board
│   ├── products.html      # Product catalog
│   ├── tools.html         # Financial tools
│   ├── pledge.html        # Gold loan calculator
│   ├── about.html         # About + bank details
│   ├── contact.html       # Contact + map
│   ├── login.html         # Login page
│   └── admin.html         # Admin dashboard
└── static/
    └── images/            # Upload product images here
```

## ✨ Features

- **Real-time rates** — Auto-refresh every 10 seconds (GoldAPI + fallback JSON)
- **Live/Fallback** — Graceful degradation if API unavailable
- **Admin panel** — Add/delete products, update fallback rates
- **Financial tools** — Gold calculator, purity converter, P&L calculator
- **Pledge system** — Gold loan calculator with EMI breakdown
- **Luxury UI** — Glassmorphism, gold glow effects, Playfair Display typography
- **Role-based auth** — Admin and User roles via Flask sessions
- **Fully responsive** — Mobile + desktop
