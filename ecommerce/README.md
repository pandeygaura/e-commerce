# 🛍️ ShopEasy — Flask E-Commerce Web App

A **beginner-friendly**, fully functional e-commerce web application built with:
- **Backend:** Python + Flask
- **Frontend:** HTML + CSS + Bootstrap 5
- **Database:** SQLite (zero setup required)

---

## 📁 Project Structure

```
ecommerce/
├── app.py                  ← Main Flask application (all routes & logic)
├── database.db             ← SQLite database (auto-created on first run)
├── requirements.txt        ← Python dependencies
│
├── templates/              ← Jinja2 HTML templates
│   ├── base.html           ← Shared navbar, footer, flash messages
│   ├── index.html          ← Homepage with product grid + search
│   ├── product_detail.html ← Single product page
│   ├── login.html          ← Login form
│   ├── register.html       ← Registration form
│   ├── cart.html           ← Shopping cart
│   ├── checkout.html       ← Checkout + delivery form
│   ├── orders.html         ← Order history
│   ├── admin.html          ← Admin dashboard
│   └── admin_product_form.html ← Add / Edit product (admin)
│
└── static/
    ├── css/
    │   └── style.css       ← All custom styles
    └── js/
        └── main.js         ← Client-side interactivity
```

---

## ⚡ Quick Start (Step-by-Step)

### Step 1 — Make sure Python is installed
```bash
python --version
# Should print Python 3.8 or higher
```

### Step 2 — (Optional) Create a virtual environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Mac / Linux
python3 -m venv venv
source venv/bin/activate
```

### Step 3 — Install dependencies
```bash
pip install -r requirements.txt
```

### Step 4 — Run the application
```bash
python app.py
```

### Step 5 — Open in your browser
```
http://127.0.0.1:5000
```

That's it! The database is created and sample products are loaded automatically. 🎉

---

## 🔑 Features

| Feature | Details |
|---|---|
| User Registration | Name, email, password (hashed with Werkzeug) |
| User Login / Logout | Session-based authentication |
| Product Listing | Grid layout with category filters + search |
| Product Detail | Full description, related products, quantity picker |
| Shopping Cart | Add, update quantity, remove, total price |
| Checkout | Delivery address form with validation |
| Order History | View all past orders with items |
| Admin Panel | Add, edit, delete products; view users & orders |
| Search | Real-time keyword search across name + description |
| Password Strength | Live strength meter on registration page |

---

## 🔐 Admin Access

To access the Admin Panel:

1. Register an account with the email: **`admin@shopeasy.com`**
2. Log in — you will see an **Admin Panel** link in the nav dropdown
3. Visit: `http://127.0.0.1:5000/admin`

> To change the admin email, edit line `ADMIN_EMAIL = "admin@shopeasy.com"` in `app.py`.

---

## 🗃️ Database Schema

```sql
users        (id, name, email, password)
products     (id, name, price, image, description, category)
cart         (id, user_id, product_id, quantity)
orders       (id, user_id, total_price, date, address, status)
order_items  (id, order_id, product_id, quantity, price)
```

---

## 📦 Sample Products (auto-seeded)

| Product | Price | Category |
|---|---|---|
| Wireless Headphones | ₹2,999 | Electronics |
| Running Shoes | ₹3,499 | Footwear |
| Leather Backpack | ₹1,899 | Bags |
| Smart Watch | ₹5,499 | Electronics |
| Sunglasses | ₹999 | Accessories |
| Mechanical Keyboard | ₹4,299 | Electronics |
| Yoga Mat | ₹799 | Sports |
| Coffee Maker | ₹2,199 | Kitchen |

---

## 🛠️ Troubleshooting

**Port already in use?**
```bash
# Run on a different port
python app.py --port 5001
# OR edit the last line of app.py:
app.run(debug=True, port=5001)
```

**Module not found?**
```bash
pip install flask werkzeug
```

**Database issues? Reset it:**
```bash
# Just delete the database file and re-run
rm database.db
python app.py
```

---

## 📚 Learning Notes

- `app.py` — All Flask routes are here. Each `@app.route(...)` maps a URL to a Python function.
- `templates/` — Jinja2 HTML files. `{{ variable }}` prints a variable. `{% if %}` / `{% for %}` are control structures.
- `session` — Flask's built-in way to remember who is logged in across requests.
- `g` — Flask's per-request global; used here to reuse the database connection within a single request.
- Passwords are **never stored as plain text** — `generate_password_hash` / `check_password_hash` from Werkzeug handles this securely.

---

## 🚀 Tech Stack

| Layer | Technology |
|---|---|
| Web Framework | Flask 3.x |
| Templating | Jinja2 (built into Flask) |
| Styling | Bootstrap 5.3 + Custom CSS |
| Icons | Bootstrap Icons 1.11 |
| Fonts | Google Fonts (Playfair Display + DM Sans) |
| Database | SQLite via Python's built-in `sqlite3` module |
| Password Hashing | Werkzeug Security |

---

*Built for learning. Happy coding! 🎓*
