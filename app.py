
from datetime import datetime
from datetime import datetime
from flask import Flask, render_template, request
import requests
import sqlite3
from config import API_KEY

app = Flask(__name__)

def init_db():
    conn = sqlite3.connect("watchlist.db")
    cursor = conn.cursor()

    # Watchlist table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS watchlist (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            year TEXT,
            poster TEXT,
            rating INTEGER
        )
    """)

    # Watch history table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT
        )
    """)

    conn.commit()
    conn.close()


@app.route("/", methods=["GET", "POST"])
def home():
    movie_data = None

    if request.method == "POST":
        movie_name = request.form["movie_name"].strip()

        url = "https://www.omdbapi.com/"
        params = {
            "t": movie_name,
            "apikey": API_KEY
        }

        response = requests.get(url, params=params)
        movie_data = response.json()

        # Save to watch history
        if movie_data.get("Response") == "True":
            conn = sqlite3.connect("watchlist.db")
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO history (title) VALUES (?)",
                (movie_name,)
            )
            conn.commit()
            conn.close()

    return render_template("index.html", movie=movie_data)


@app.route("/add_to_watchlist", methods=["POST"])
def add_to_watchlist():
    title = request.form["title"]
    year = request.form["year"]
    poster = request.form["poster"]
    rating = request.form["rating"]

    conn = sqlite3.connect("watchlist.db")
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO watchlist (title, year, poster, rating) VALUES (?, ?, ?, ?)",
        (title, year, poster, rating)
    )
    conn.commit()
    conn.close()

    return "Movie added to Watchlist with Rating ⭐"


@app.route("/watchlist")
def view_watchlist():
    rating = request.args.get("rating")

    conn = sqlite3.connect("watchlist.db")
    cursor = conn.cursor()

    if rating:
        cursor.execute(
            "SELECT * FROM watchlist WHERE rating = ?",
            (rating,)
        )
    else:
        cursor.execute("SELECT * FROM watchlist")

    movies = cursor.fetchall()
    conn.close()

    return render_template("watchlist.html", movies=movies)

@app.route("/history")
def view_history():
    conn = sqlite3.connect("watchlist.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM history ORDER BY id DESC")
    history = cursor.fetchall()
    conn.close()

    return render_template("history.html", history=history)
@app.route("/upcoming")
def upcoming():
    current_year = datetime.now().year

    url = "https://www.omdbapi.com/"
    params = {
        "apikey": API_KEY,
        "s": "movie",
        "y": current_year,
        "type": "movie"
    }

    response = requests.get(url, params=params)
    data = response.json()

    movies = data.get("Search", [])

    return render_template("upcoming.html", movies=movies)

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
