from contextlib import closing
import os
import sqlite3

from flask import Flask, flash, make_response, redirect, render_template, request, url_for

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "local-development-key")
DATABASE_PATH = os.path.join(app.root_path, "example.db")


def connect_db():
    return sqlite3.connect(DATABASE_PATH)


def init_db():
    with closing(connect_db()) as db:
        with db:
            db.execute(
                """
                CREATE TABLE IF NOT EXISTS misali(
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    tavar TEXT NOT NULL,
                    price INTEGER NOT NULL,
                    maglumat TEXT NOT NULL
                )
                """
            )


def get_products():
    with closing(connect_db()) as db:
        db.row_factory = sqlite3.Row
        return db.execute(
            "SELECT id, tavar, price, maglumat FROM misali ORDER BY id DESC"
        ).fetchall()


def add_to_db(name, price, info):
    with closing(connect_db()) as db:
        with db:
            db.execute(
                """
                INSERT INTO misali(tavar, price, maglumat)
                VALUES (?, ?, ?)
                """,
                (name, price, info),
            )


init_db()


@app.route("/")
def homepage():
    response = make_response(render_template("home.html", products=get_products()))
    response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
    return response


@app.route("/about")
def aboutpage():
    return render_template("about.html")


@app.route("/add_product", methods=["GET", "POST"])
def add_pr():
    if request.method == "POST":
        name = request.form.get("tovar", "").strip()
        price = request.form.get("price", type=int)
        info = request.form.get("maglumat", "").strip()

        if not name or price is None or price < 0 or not info:
            flash("Barcha maydonlarni to‘ldiring va narxni to‘g‘ri kiriting.", "error")
            return render_template("add.html"), 400

        add_to_db(name=name, price=price, info=info)
        flash("Mahsulot muvaffaqiyatli qo‘shildi!", "success")
        return redirect(url_for("homepage"))

    return render_template("add.html")


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000)),
        debug=False,
    )
