# ============================================================
# app.py — Main Flask Application for ShopEasy E-Commerce
# ============================================================
# Run this file to start the web server.
# Visit http://127.0.0.1:5000 in your browser.
# ============================================================

from flask import (
    Flask, render_template, request, redirect,
    url_for, session, flash, g
)
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
import os
from datetime import datetime

# ── App Setup ──────────────────────────────────────────────
app = Flask(__name__)
app.secret_key = "shopeasy_secret_key_change_in_production"

DATABASE = os.path.join(os.path.dirname(__file__), "database.db")


# ── Database Helpers ────────────────────────────────────────

def get_db():
    """Open a database connection (reused within a request)."""
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row   # rows behave like dicts
    return g.db


@app.teardown_appcontext
def close_db(error):
    """Close DB connection after every request."""
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    """Create tables and seed sample products if DB is fresh."""
    db = sqlite3.connect(DATABASE)
    db.row_factory = sqlite3.Row
    cur = db.cursor()

    # ── Create Tables ──────────────────────────────────────
    cur.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id       INTEGER PRIMARY KEY AUTOINCREMENT,
            name     TEXT    NOT NULL,
            email    TEXT    NOT NULL UNIQUE,
            password TEXT    NOT NULL
        );

        CREATE TABLE IF NOT EXISTS products (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            name        TEXT    NOT NULL,
            price       REAL    NOT NULL,
            image       TEXT    NOT NULL,
            description TEXT    NOT NULL,
            category    TEXT    DEFAULT 'General'
        );

        CREATE TABLE IF NOT EXISTS cart (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id    INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            quantity   INTEGER NOT NULL DEFAULT 1,
            FOREIGN KEY (user_id)    REFERENCES users(id),
            FOREIGN KEY (product_id) REFERENCES products(id)
        );

        CREATE TABLE IF NOT EXISTS orders (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id     INTEGER NOT NULL,
            total_price REAL    NOT NULL,
            date        TEXT    NOT NULL,
            address     TEXT    NOT NULL,
            status      TEXT    DEFAULT 'Processing',
            FOREIGN KEY (user_id) REFERENCES users(id)
        );

        CREATE TABLE IF NOT EXISTS order_items (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id   INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            quantity   INTEGER NOT NULL,
            price      REAL    NOT NULL,
            FOREIGN KEY (order_id)   REFERENCES orders(id),
            FOREIGN KEY (product_id) REFERENCES products(id)
        );
    """)

    # ── Seed Sample Products (only if table is empty) ───────
    count = cur.execute("SELECT COUNT(*) FROM products").fetchone()[0]
    if count == 0:
        products = [
            ("Wireless Headphones", 2999.00,
             "https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=400",
             "Premium sound quality with active noise cancellation and 30-hour battery life.",
             "Electronics"),
            ("Running Shoes", 3499.00,
             "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=400",
             "Lightweight and comfortable running shoes with superior grip and cushioning.",
             "Footwear"),
            ("Leather Backpack", 1899.00,
             "https://images.unsplash.com/photo-1553062407-98eeb64c6a62?w=400",
             "Genuine leather backpack with multiple compartments, perfect for college and travel.",
             "Bags"),
            ("Smart Watch", 5499.00,
             "https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=400",
             "Track fitness, notifications, and more with this stylish smartwatch.",
             "Electronics"),
            ("Sunglasses", 999.00,
             "https://images.unsplash.com/photo-1572635196237-14b3f281503f?w=400",
             "UV400 polarized sunglasses with a classic frame, suitable for all face shapes.",
             "Accessories"),
            ("Mechanical Keyboard", 4299.00,
             "https://images.unsplash.com/photo-1587829741301-dc798b83add3?w=400",
             "RGB mechanical keyboard with tactile switches, perfect for coding and gaming.",
             "Electronics"),
            ("Yoga Mat", 799.00,
             "https://images.unsplash.com/photo-1601925228076-cec1f8a66e42?w=400",
             "Non-slip, eco-friendly yoga mat with alignment lines. 6mm thick for extra comfort.",
             "Sports"),
            ("Coffee Maker", 2199.00,
             "https://images.unsplash.com/photo-1495474472287-4d71bcdd2085?w=400",
             "Brew rich, aromatic coffee in minutes. Programmable with 12-cup capacity.",
             "Kitchen"),
        ]
        cur.executemany(
            "INSERT INTO products (name, price, image, description, category) VALUES (?,?,?,?,?)",
            products
        )

    db.commit()
    db.close()
    print(" Database ready.")


# ── Auth Helpers ────────────────────────────────────────────

def login_required(f):
    """Decorator: redirect to login if user is not in session."""
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in to continue.", "warning")
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated


def current_user():
    """Return the logged-in user row, or None."""
    if "user_id" not in session:
        return None
    db = get_db()
    return db.execute("SELECT * FROM users WHERE id=?", (session["user_id"],)).fetchone()


def cart_count():
    """Return total item count in the current user's cart."""
    if "user_id" not in session:
        return 0
    db = get_db()
    row = db.execute(
        "SELECT SUM(quantity) FROM cart WHERE user_id=?", (session["user_id"],)
    ).fetchone()
    return row[0] or 0


# Make helpers available in all templates automatically
@app.context_processor
def inject_globals():
    return dict(current_user=current_user(), cart_count=cart_count(), now=datetime.now())


# ══════════════════════════════════════════════════════════════
#  ROUTES
# ══════════════════════════════════════════════════════════════

# ── Home / Product Listing ───────────────────────────────────

@app.route("/")
def index():
    db = get_db()
    search = request.args.get("q", "").strip()
    category = request.args.get("category", "").strip()

    query = "SELECT * FROM products WHERE 1=1"
    params = []

    if search:
        query += " AND (name LIKE ? OR description LIKE ?)"
        params += [f"%{search}%", f"%{search}%"]

    if category:
        query += " AND category=?"
        params.append(category)

    products = db.execute(query, params).fetchall()
    categories = db.execute("SELECT DISTINCT category FROM products").fetchall()

    return render_template(
        "index.html",
        products=products,
        categories=categories,
        search=search,
        active_category=category
    )


# ── Product Detail ───────────────────────────────────────────

@app.route("/product/<int:product_id>")
def product_detail(product_id):
    db = get_db()
    product = db.execute("SELECT * FROM products WHERE id=?", (product_id,)).fetchone()
    if not product:
        flash("Product not found.", "danger")
        return redirect(url_for("index"))

    related = db.execute(
        "SELECT * FROM products WHERE category=? AND id!=? LIMIT 4",
        (product["category"], product_id)
    ).fetchall()

    return render_template("product_detail.html", product=product, related=related)


# ── Auth: Register ───────────────────────────────────────────

@app.route("/register", methods=["GET", "POST"])
def register():
    if "user_id" in session:
        return redirect(url_for("index"))

    if request.method == "POST":
        name     = request.form.get("name", "").strip()
        email    = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm  = request.form.get("confirm_password", "")

        # ── Validation ──────────────────────────────────────
        errors = []
        if not name:            errors.append("Name is required.")
        if not email:           errors.append("Email is required.")
        if len(password) < 6:  errors.append("Password must be at least 6 characters.")
        if password != confirm: errors.append("Passwords do not match.")

        if errors:
            for e in errors:
                flash(e, "danger")
            return render_template("register.html", name=name, email=email)

        db = get_db()
        existing = db.execute("SELECT id FROM users WHERE email=?", (email,)).fetchone()
        if existing:
            flash("An account with that email already exists.", "danger")
            return render_template("register.html", name=name, email=email)

        hashed = generate_password_hash(password)
        db.execute(
            "INSERT INTO users (name, email, password) VALUES (?,?,?)",
            (name, email, hashed)
        )
        db.commit()
        flash("Account created! Please log in.", "success")
        return redirect(url_for("login"))

    return render_template("register.html")


# ── Auth: Login ──────────────────────────────────────────────

@app.route("/login", methods=["GET", "POST"])
def login():
    if "user_id" in session:
        return redirect(url_for("index"))

    if request.method == "POST":
        email    = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not email or not password:
            flash("Please fill in all fields.", "danger")
            return render_template("login.html", email=email)

        db = get_db()
        user = db.execute("SELECT * FROM users WHERE email=?", (email,)).fetchone()

        if user and check_password_hash(user["password"], password):
            session["user_id"] = user["id"]
            flash(f"Welcome back, {user['name']}! 👋", "success")
            return redirect(url_for("index"))

        flash("Invalid email or password.", "danger")
        return render_template("login.html", email=email)

    return render_template("login.html")


# ── Auth: Logout ─────────────────────────────────────────────

@app.route("/logout")
def logout():
    session.pop("user_id", None)
    flash("You have been logged out.", "info")
    return redirect(url_for("index"))


# ── Cart: View ───────────────────────────────────────────────

@app.route("/cart")
@login_required
def cart():
    db = get_db()
    items = db.execute("""
        SELECT cart.id, cart.quantity,
               products.id AS product_id, products.name,
               products.price, products.image
        FROM cart
        JOIN products ON cart.product_id = products.id
        WHERE cart.user_id = ?
    """, (session["user_id"],)).fetchall()

    total = sum(item["price"] * item["quantity"] for item in items)
    return render_template("cart.html", items=items, total=total)


# ── Cart: Add ────────────────────────────────────────────────

@app.route("/cart/add/<int:product_id>", methods=["POST"])
@login_required
def add_to_cart(product_id):
    db = get_db()
    quantity = int(request.form.get("quantity", 1))

    existing = db.execute(
        "SELECT * FROM cart WHERE user_id=? AND product_id=?",
        (session["user_id"], product_id)
    ).fetchone()

    if existing:
        db.execute(
            "UPDATE cart SET quantity=quantity+? WHERE id=?",
            (quantity, existing["id"])
        )
    else:
        db.execute(
            "INSERT INTO cart (user_id, product_id, quantity) VALUES (?,?,?)",
            (session["user_id"], product_id, quantity)
        )

    db.commit()
    flash("Item added to cart! 🛒", "success")
    return redirect(request.referrer or url_for("index"))


# ── Cart: Update Quantity ────────────────────────────────────

@app.route("/cart/update/<int:cart_id>", methods=["POST"])
@login_required
def update_cart(cart_id):
    quantity = int(request.form.get("quantity", 1))
    db = get_db()

    if quantity < 1:
        db.execute("DELETE FROM cart WHERE id=? AND user_id=?", (cart_id, session["user_id"]))
    else:
        db.execute(
            "UPDATE cart SET quantity=? WHERE id=? AND user_id=?",
            (quantity, cart_id, session["user_id"])
        )

    db.commit()
    return redirect(url_for("cart"))


# ── Cart: Remove ─────────────────────────────────────────────

@app.route("/cart/remove/<int:cart_id>")
@login_required
def remove_from_cart(cart_id):
    db = get_db()
    db.execute("DELETE FROM cart WHERE id=? AND user_id=?", (cart_id, session["user_id"]))
    db.commit()
    flash("Item removed from cart.", "info")
    return redirect(url_for("cart"))


# ── Checkout ─────────────────────────────────────────────────

@app.route("/checkout", methods=["GET", "POST"])
@login_required
def checkout():
    db = get_db()
    items = db.execute("""
        SELECT cart.id, cart.quantity,
               products.id AS product_id, products.name,
               products.price, products.image
        FROM cart
        JOIN products ON cart.product_id = products.id
        WHERE cart.user_id = ?
    """, (session["user_id"],)).fetchall()

    if not items:
        flash("Your cart is empty.", "warning")
        return redirect(url_for("cart"))

    total = sum(item["price"] * item["quantity"] for item in items)

    if request.method == "POST":
        address = request.form.get("address", "").strip()
        city    = request.form.get("city", "").strip()
        pincode = request.form.get("pincode", "").strip()
        phone   = request.form.get("phone", "").strip()

        if not address or not city or not pincode or not phone:
            flash("Please fill in all delivery details.", "danger")
            return render_template("checkout.html", items=items, total=total)

        full_address = f"{address}, {city} - {pincode} | Phone: {phone}"
        order_date   = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # Insert order
        cur = db.execute(
            "INSERT INTO orders (user_id, total_price, date, address) VALUES (?,?,?,?)",
            (session["user_id"], total, order_date, full_address)
        )
        order_id = cur.lastrowid

        # Insert order items
        for item in items:
            db.execute(
                "INSERT INTO order_items (order_id, product_id, quantity, price) VALUES (?,?,?,?)",
                (order_id, item["product_id"], item["quantity"], item["price"])
            )

        # Clear cart
        db.execute("DELETE FROM cart WHERE user_id=?", (session["user_id"],))
        db.commit()

        flash("🎉 Order placed successfully! Thank you for shopping with us.", "success")
        return redirect(url_for("order_history"))

    return render_template("checkout.html", items=items, total=total)


# ── Order History ────────────────────────────────────────────

@app.route("/orders")
@login_required
def order_history():
    db = get_db()
    orders = db.execute(
        "SELECT * FROM orders WHERE user_id=? ORDER BY date DESC",
        (session["user_id"],)
    ).fetchall()

    order_data = []
    for order in orders:
        order_items = db.execute("""
            SELECT order_items.quantity, order_items.price,
                   products.name, products.image
            FROM order_items
            JOIN products ON order_items.product_id = products.id
            WHERE order_items.order_id = ?
        """, (order["id"],)).fetchall()
        order_data.append({"order": order, "items": order_items})

    return render_template("orders.html", order_data=order_data)


# ══════════════════════════════════════════════════════════════
#  ADMIN PANEL (Bonus Feature)
# ══════════════════════════════════════════════════════════════

ADMIN_EMAIL = "admin@shopeasy.com"   # Change as needed


def admin_required(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in.", "warning")
            return redirect(url_for("login"))
        user = current_user()
        if not user or user["email"] != ADMIN_EMAIL:
            flash("Admin access only.", "danger")
            return redirect(url_for("index"))
        return f(*args, **kwargs)
    return decorated


@app.route("/admin")
@admin_required
def admin_panel():
    db = get_db()
    products = db.execute("SELECT * FROM products").fetchall()
    users    = db.execute("SELECT id, name, email FROM users").fetchall()
    orders   = db.execute("SELECT * FROM orders ORDER BY date DESC").fetchall()
    return render_template("admin.html", products=products, users=users, orders=orders)


@app.route("/admin/product/add", methods=["GET", "POST"])
@admin_required
def admin_add_product():
    if request.method == "POST":
        name        = request.form.get("name", "").strip()
        price       = request.form.get("price", "0")
        image       = request.form.get("image", "").strip()
        description = request.form.get("description", "").strip()
        category    = request.form.get("category", "General").strip()

        errors = []
        if not name:        errors.append("Product name is required.")
        if not description: errors.append("Description is required.")
        try:
            price = float(price)
            if price <= 0: errors.append("Price must be greater than 0.")
        except ValueError:
            errors.append("Invalid price.")

        if errors:
            for e in errors:
                flash(e, "danger")
            return render_template("admin_product_form.html", action="Add")

        db = get_db()
        db.execute(
            "INSERT INTO products (name, price, image, description, category) VALUES (?,?,?,?,?)",
            (name, price, image, description, category)
        )
        db.commit()
        flash("Product added successfully!", "success")
        return redirect(url_for("admin_panel"))

    return render_template("admin_product_form.html", action="Add")


@app.route("/admin/product/edit/<int:product_id>", methods=["GET", "POST"])
@admin_required
def admin_edit_product(product_id):
    db = get_db()
    product = db.execute("SELECT * FROM products WHERE id=?", (product_id,)).fetchone()
    if not product:
        flash("Product not found.", "danger")
        return redirect(url_for("admin_panel"))

    if request.method == "POST":
        name        = request.form.get("name", "").strip()
        price       = request.form.get("price", "0")
        image       = request.form.get("image", "").strip()
        description = request.form.get("description", "").strip()
        category    = request.form.get("category", "General").strip()

        try:
            price = float(price)
        except ValueError:
            flash("Invalid price.", "danger")
            return render_template("admin_product_form.html", action="Edit", product=product)

        db.execute(
            "UPDATE products SET name=?, price=?, image=?, description=?, category=? WHERE id=?",
            (name, price, image, description, category, product_id)
        )
        db.commit()
        flash("Product updated!", "success")
        return redirect(url_for("admin_panel"))

    return render_template("admin_product_form.html", action="Edit", product=product)


@app.route("/admin/product/delete/<int:product_id>")
@admin_required
def admin_delete_product(product_id):
    db = get_db()
    db.execute("DELETE FROM products WHERE id=?", (product_id,))
    db.commit()
    flash("Product deleted.", "info")
    return redirect(url_for("admin_panel"))


# ── Entry Point ──────────────────────────────────────────────

if __name__ == "__main__":
    init_db()          # Create tables & seed data on first run
    app.run(debug=True)
