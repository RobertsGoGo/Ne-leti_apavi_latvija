from flask import Flask, render_template
import sqlite3
from pathlib import Path


app = Flask(__name__)


def get_db_connection():
    """
    Izveido un atgriež savienojumu ar SQLite datubāzi.
    """
    # Atrod ceļu uz datubāzes failu (tas atrodas tajā pašā mapē, kur šis fails)
    db = Path(__file__).parent / "miniVeikals.db"

    # Izveido savienojumu ar SQLite datubāzi
    conn = sqlite3.connect(db)

    # Nodrošina, ka rezultāti būs pieejami kā vārdnīcas (piemēram: product["name"])
    conn.row_factory = sqlite3.Row

    # Atgriež savienojumu
    return conn


@app.route("/")
def index():
    return render_template("index.html")


# Maršruts, kas atbild uz pieprasījumu /produkti
@app.route("/produkti")
def products_index():
    conn = get_db_connection()  # Pieslēdzas datubāzei

    # Izpilda SQL vaicājumu, kas atlasa visus produktus
    products = conn.execute("SELECT * FROM products").fetchall()

    conn.close()  # Aizver savienojumu ar datubāzi

    # Atgriežam HTML veidni "products.html", padodot produktus veidnei
    return render_template("products.html", products=products)


# Maršruts, kas atbild uz pieprasījumu, piemēram: /produkti/3
# Šeit <int:product_id> nozīmē, ka URL daļā gaidāms produkta ID kā skaitlis
@app.route("/produkti/<int:product_id>")
def products_show(product_id):
    conn = get_db_connection()  # Pieslēdzas datubāzei

    # Izpilda SQL vaicājumu, kurš atgriež tikai vienu produktu pēc ID
    product = conn.execute(
    """
        SELECT 
           p.*, 
           m.name AS manufacturer,
           a.level AS amortisation_level,
           s.stability AS stability_level, 
           su.surface AS surface_name
       FROM products p
       LEFT JOIN manufacturers m ON p.manufacturer_id = m.id
       LEFT JOIN amortisation a ON p.amortisation_id = a.id
       LEFT JOIN stability s ON p.stability_id = s.id
       LEFT JOIN surface su ON p.surface_id = su.id
       WHERE p.id = ?
    """,
        (product_id,),
    ).fetchone()
    # ? ir vieta, kur tiks ievietota vērtība – šajā gadījumā product_id

    conn.close()  # Aizver savienojumu ar datubāzi

    # Atgriežam HTML veidni 'products_show.html', padodot konkrēto produktu veidnei
    return render_template("products_show.html", product=product)

@app.route("/blog/ka-izveleties-skriesanas-apavus")
def blog_running():
    return render_template("blog_skriesana.html")


@app.route("/par-mums")
def about():
    return render_template("about.html")

from flask import Flask, render_template, request, redirect, url_for # Atjaunini šo rindu!

# ... tavi esošie get_db_connection un pārējie maršruti ...

@app.route("/produkti/pievienot", methods=["GET", "POST"])
def add_product():
    if request.method == "POST":
        name = request.form["name"]
        price = request.form["price"]
        image = request.form["image"]

        conn = get_db_connection()
        conn.execute("INSERT INTO products (name, price, image) VALUES (?, ?, ?)",
                     (name, price, image))
        conn.commit()
        conn.close()

        return redirect(url_for("products_index"))

    return render_template("add_product.html")

@app.route("/produkti/dzest/<int:product_id>", methods=["POST"])
def delete_product(product_id):
    conn = get_db_connection()
    conn.execute("DELETE FROM products WHERE id = ?", (product_id,))
    conn.commit()
    conn.close()
    
    return redirect(url_for("products_index"))

@app.route("/produkti/labot/<int:product_id>", methods=["GET", "POST"])
def edit_product(product_id):
    conn = get_db_connection()
    
    if request.method == "POST":
        name = request.form["name"]
        price = request.form["price"]
        image = request.form["image"]

        conn.execute("UPDATE products SET name = ?, price = ?, image = ? WHERE id = ?",
                     (name, price, image, product_id))
        conn.commit()
        conn.close()
        return redirect(url_for("products_show", product_id=product_id))

    product = conn.execute("SELECT * FROM products WHERE id = ?", (product_id,)).fetchone()
    conn.close()
    return render_template("edit_product.html", product=product)

@app.errorhandler(404)
def page_not_found(e):
    return render_template("404.html")


if __name__ == "__main__":
    app.run(debug=True, port=5001)
