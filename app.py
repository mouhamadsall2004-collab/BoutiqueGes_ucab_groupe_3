from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3, os
from functools import wraps
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.environ.get("DATABASE_PATH", os.path.join(BASE_DIR, "boutiquegest.db"))
app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-secret-key-before-production")

def db():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys = ON")
    return con

def init_db():
    with db() as con:
        con.executescript("""
        CREATE TABLE IF NOT EXISTS users(
          id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT UNIQUE NOT NULL,
          password_hash TEXT NOT NULL, role TEXT NOT NULL DEFAULT 'gerant');
        CREATE TABLE IF NOT EXISTS products(
          id INTEGER PRIMARY KEY AUTOINCREMENT, sku TEXT UNIQUE NOT NULL,
          name TEXT NOT NULL, category TEXT DEFAULT '', purchase_price REAL NOT NULL CHECK(purchase_price>=0),
          sale_price REAL NOT NULL CHECK(sale_price>=0), quantity INTEGER NOT NULL DEFAULT 0 CHECK(quantity>=0),
          min_quantity INTEGER NOT NULL DEFAULT 5 CHECK(min_quantity>=0));
        CREATE TABLE IF NOT EXISTS stock_entries(
          id INTEGER PRIMARY KEY AUTOINCREMENT, product_id INTEGER NOT NULL REFERENCES products(id),
          quantity INTEGER NOT NULL CHECK(quantity>0), note TEXT DEFAULT '', created_at TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS sales(
          id INTEGER PRIMARY KEY AUTOINCREMENT, total REAL NOT NULL, created_at TEXT NOT NULL,
          user_id INTEGER REFERENCES users(id));
        CREATE TABLE IF NOT EXISTS sale_items(
          id INTEGER PRIMARY KEY AUTOINCREMENT, sale_id INTEGER NOT NULL REFERENCES sales(id),
          product_id INTEGER NOT NULL REFERENCES products(id), quantity INTEGER NOT NULL CHECK(quantity>0),
          unit_price REAL NOT NULL, subtotal REAL NOT NULL);
        """)
        if not con.execute("SELECT id FROM users LIMIT 1").fetchone():
            con.execute("INSERT INTO users(username,password_hash,role) VALUES(?,?,?)",
                        ("admin", generate_password_hash("Admin123!"), "admin"))
        if not con.execute("SELECT id FROM products LIMIT 1").fetchone():
            con.executemany("""INSERT INTO products(sku,name,category,purchase_price,sale_price,quantity,min_quantity)
                              VALUES(?,?,?,?,?,?,?)""", [
                ("PRD-001","Riz parfumé 5 kg","Alimentation",6500,8000,24,5),
                ("PRD-002","Huile 5 L","Alimentation",7000,8500,12,4),
                ("PRD-003","Sucre 1 kg","Alimentation",550,700,3,8),
            ])

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated

@app.route("/login", methods=["GET","POST"])
def login():
    if request.method == "POST":
        username=request.form.get("username","").strip()
        password=request.form.get("password","")
        with db() as con:
            user=con.execute("SELECT * FROM users WHERE username=?",(username,)).fetchone()
        if user and check_password_hash(user["password_hash"], password):
            session["user_id"]=user["id"]; session["username"]=user["username"]
            flash("Connexion réussie.","success"); return redirect(url_for("dashboard"))
        flash("Identifiants incorrects.","danger")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear(); return redirect(url_for("login"))

@app.route("/")
@login_required
def dashboard():
    with db() as con:
        stats={
          "products":con.execute("SELECT COUNT(*) n FROM products").fetchone()["n"],
          "units":con.execute("SELECT COALESCE(SUM(quantity),0) n FROM products").fetchone()["n"],
          "sales":con.execute("SELECT COUNT(*) n FROM sales").fetchone()["n"],
          "revenue":con.execute("SELECT COALESCE(SUM(total),0) n FROM sales").fetchone()["n"],
          "alerts":con.execute("SELECT COUNT(*) n FROM products WHERE quantity<=min_quantity").fetchone()["n"]
        }
        low=con.execute("SELECT * FROM products WHERE quantity<=min_quantity ORDER BY quantity ASC").fetchall()
        recent=con.execute("""SELECT s.id,s.total,s.created_at,COUNT(i.id) lines
                              FROM sales s LEFT JOIN sale_items i ON i.sale_id=s.id
                              GROUP BY s.id ORDER BY s.id DESC LIMIT 6""").fetchall()
    return render_template("dashboard.html",stats=stats,low=low,recent=recent)

@app.route("/products", methods=["GET","POST"])
@login_required
def products():
    if request.method=="POST":
        try:
            data=(request.form["sku"].strip(),request.form["name"].strip(),request.form.get("category",""),
                  float(request.form["purchase_price"]),float(request.form["sale_price"]),
                  int(request.form.get("quantity",0)),int(request.form.get("min_quantity",5)))
            if not data[0] or not data[1] or data[4]<0 or data[5]<0 or data[6]<0: raise ValueError()
            with db() as con:
                con.execute("""INSERT INTO products(sku,name,category,purchase_price,sale_price,quantity,min_quantity)
                               VALUES(?,?,?,?,?,?,?)""",data)
            flash("Produit ajouté.","success")
        except sqlite3.IntegrityError: flash("Référence déjà utilisée.","danger")
        except (ValueError,KeyError): flash("Données invalides : vérifiez les champs numériques.","danger")
        return redirect(url_for("products"))
    q=request.args.get("q","").strip()
    with db() as con:
        rows=con.execute("SELECT * FROM products WHERE name LIKE ? OR sku LIKE ? ORDER BY name",
                         (f"%{q}%",f"%{q}%")).fetchall()
    return render_template("products.html",products=rows,q=q)

@app.route("/products/<int:pid>/edit", methods=["POST"])
@login_required
def edit_product(pid):
    try:
        with db() as con:
            con.execute("""UPDATE products SET name=?,category=?,purchase_price=?,sale_price=?,min_quantity=?
                           WHERE id=?""",(request.form["name"],request.form.get("category",""),
                           float(request.form["purchase_price"]),float(request.form["sale_price"]),
                           int(request.form["min_quantity"]),pid))
        flash("Produit mis à jour.","success")
    except (ValueError,KeyError): flash("Modification invalide.","danger")
    return redirect(url_for("products"))

@app.route("/stock", methods=["GET","POST"])
@login_required
def stock():
    if request.method=="POST":
        try:
            pid=int(request.form["product_id"]); qty=int(request.form["quantity"])
            if qty<=0: raise ValueError()
            with db() as con:
                cur=con.execute("UPDATE products SET quantity=quantity+? WHERE id=?",(qty,pid))
                if cur.rowcount==0: raise ValueError()
                con.execute("INSERT INTO stock_entries(product_id,quantity,note,created_at) VALUES(?,?,?,?)",
                            (pid,qty,request.form.get("note",""),datetime.now().isoformat(timespec="seconds")))
            flash("Entrée en stock enregistrée.","success")
        except (ValueError,KeyError): flash("Quantité ou produit invalide.","danger")
        return redirect(url_for("stock"))
    with db() as con:
        products=con.execute("SELECT id,name,sku,quantity FROM products ORDER BY name").fetchall()
        entries=con.execute("""SELECT e.*,p.name,p.sku FROM stock_entries e JOIN products p ON p.id=e.product_id
                               ORDER BY e.id DESC LIMIT 20""").fetchall()
    return render_template("stock.html",products=products,entries=entries)

@app.route("/sales", methods=["GET","POST"])
@login_required
def sales():
    if request.method=="POST":
        try:
            pid=int(request.form["product_id"]); qty=int(request.form["quantity"])
            if qty<=0: raise ValueError()
            with db() as con:
                p=con.execute("SELECT * FROM products WHERE id=?",(pid,)).fetchone()
                if not p or p["quantity"]<qty:
                    flash("Vente refusée : produit absent ou stock insuffisant.","danger")
                    return redirect(url_for("sales"))
                total=round(p["sale_price"]*qty,2)
                cur=con.execute("INSERT INTO sales(total,created_at,user_id) VALUES(?,?,?)",
                                (total,datetime.now().isoformat(timespec="seconds"),session["user_id"]))
                sid=cur.lastrowid
                con.execute("INSERT INTO sale_items(sale_id,product_id,quantity,unit_price,subtotal) VALUES(?,?,?,?,?)",
                            (sid,pid,qty,p["sale_price"],total))
                con.execute("UPDATE products SET quantity=quantity-? WHERE id=?",(qty,pid))
            flash(f"Vente #{sid} enregistrée : {total:,.0f} FCFA.","success")
        except (ValueError,KeyError): flash("Quantité ou produit invalide.","danger")
        return redirect(url_for("sales"))
    with db() as con:
        products=con.execute("SELECT * FROM products WHERE quantity>0 ORDER BY name").fetchall()
        rows=con.execute("""SELECT s.id,s.total,s.created_at,GROUP_CONCAT(p.name || ' x' || i.quantity, ', ') detail
                            FROM sales s JOIN sale_items i ON i.sale_id=s.id JOIN products p ON p.id=i.product_id
                            GROUP BY s.id ORDER BY s.id DESC LIMIT 30""").fetchall()
    return render_template("sales.html",products=products,sales=rows)

@app.route("/alerts")
@login_required
def alerts():
    with db() as con:
        rows=con.execute("SELECT * FROM products WHERE quantity<=min_quantity ORDER BY quantity").fetchall()
    return render_template("alerts.html",products=rows)

@app.route("/health")
def health():
    return {"status":"ok","application":"BoutiqueGest"}

if __name__=="__main__":
    init_db()
    app.run(debug=os.environ.get("FLASK_DEBUG","0")=="1")
