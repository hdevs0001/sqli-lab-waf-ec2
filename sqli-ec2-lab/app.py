from flask import Flask, request, render_template, redirect, url_for, session
import sqlite3
from pathlib import Path

app = Flask(__name__)
app.secret_key = "replace-this-lab-secret-before-deployment"
DB_PATH = Path(__file__).with_name("lab.db")

def db():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    return con

def init_db():
    with db() as con:
        con.execute("""CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )""")
        con.execute(
            "INSERT OR IGNORE INTO users(username, password) VALUES (?, ?)",
            ("admin", "LabPass123!")
        )

@app.route("/")
def home():
    return render_template("index.html", user=session.get("user"))

@app.route("/vulnerable-login", methods=["GET", "POST"])
def vulnerable_login():
    message = ""
    query = ""
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")
        # INTENTIONALLY VULNERABLE: string concatenation is used for this lab.
        query = (
            "SELECT username FROM users "
            f"WHERE username = '{username}' AND password = '{password}'"
        )
        try:
            with db() as con:
                row = con.execute(query).fetchone()
            if row:
                session["user"] = row["username"]
                return redirect(url_for("success", mode="vulnerable"))
            message = "Login failed."
        except sqlite3.Error as exc:
            message = f"Database error (shown for lab learning): {exc}"
    return render_template(
        "login.html", heading="Vulnerable login", mode="vulnerable",
        message=message, query=query
    )

@app.route("/secure-login", methods=["GET", "POST"])
def secure_login():
    message = ""
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")
        # SAFE: values are bound separately from the SQL statement.
        with db() as con:
            row = con.execute(
                "SELECT username FROM users WHERE username = ? AND password = ?",
                (username, password)
            ).fetchone()
        if row:
            session["user"] = row["username"]
            return redirect(url_for("success", mode="secure"))
        message = "Login failed. The same injection input should not bypass this query."
    return render_template(
        "login.html", heading="Secure login", mode="secure",
        message=message, query=""
    )

@app.route("/success")
def success():
    return render_template("success.html", user=session.get("user"), mode=request.args.get("mode", ""))

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))

@app.route("/health")
def health():
    return {"status": "ok"}

if __name__ == "__main__":
    init_db()
    # Lab server. Use a production WSGI server for anything beyond this exercise.
    app.run(host="0.0.0.0", port=5000, debug=False)
