from flask import Flask, request, redirect, session
from werkzeug.security import generate_password_hash
from werkzeug.security import check_password_hash
import sqlite3
import re

app = Flask(__name__)
app.secret_key = "change-this-development-secret"


def connect_db():
    return sqlite3.connect("users.db")


def create_table():
    db = connect_db()
    cursor = db.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)

    db.commit()
    db.close()


@app.route("/")
def home():
    if "username" in session:
        return f"""
        <h1>Welcome {session['username']}!</h1>
        <a href='/logout'>Logout</a>
        """

    return """
    <h1>Secure Login System</h1>
    <a href='/register'>Register</a><br><br>
    <a href='/login'>Login</a>
    """


@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        username = request.form["username"].strip()
        password = request.form["password"]

        if not re.fullmatch(r"[A-Za-z0-9_]{3,20}", username):
            return "Username must be 3-20 characters."

        if len(password) < 8:
            return "Password must contain at least 8 characters."

        hashed_password = generate_password_hash(password)

        db = connect_db()
        cursor = db.cursor()

        try:
            cursor.execute(
                "INSERT INTO users (username, password) VALUES (?, ?)",
                (username, hashed_password)
            )
            db.commit()
            message = "Registration successful! Please login."

        except sqlite3.IntegrityError:
            message = "Username already exists."

        finally:
            db.close()

        return message

    return """
    <h2>User Registration</h2>
    <form method="POST">
        Username: <input name="username" required><br><br>
        Password: <input type="password" name="password" required><br><br>
        <button type="submit">Register</button>
    </form>
    <a href="/">Home</a>
    """


@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form["username"].strip()
        password = request.form["password"]

        db = connect_db()
        cursor = db.cursor()

        cursor.execute(
            "SELECT password FROM users WHERE username = ?",
            (username,)
        )

        result = cursor.fetchone()
        db.close()

        if result and check_password_hash(result[0], password):
            session.clear()
            session["username"] = username
            return redirect("/")

        return "Invalid username or password."

    return """
    <h2>User Login</h2>
    <form method="POST">
        Username: <input name="username" required><br><br>
        Password: <input type="password" name="password" required><br><br>
        <button type="submit">Login</button>
    </form>
    <a href="/">Home</a>
    """


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


if __name__ == "__main__":
    create_table()
    app.run(debug=True)