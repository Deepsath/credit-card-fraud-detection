from flask import Flask, render_template, request, redirect, url_for
import sqlite3
from datetime import datetime

app = Flask(__name__)
DB_NAME = "transactions.db"

# --- DATABASE ---
def get_db():
    return sqlite3.connect(DB_NAME)

def create_table():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            time TEXT,
            amount REAL,
            per_day INTEGER,
            fraud_percent REAL,
            result TEXT
        )
    """)
    conn.commit()
    conn.close()

create_table()

# --- ROUTES ---
@app.route("/")
def index():
    return render_template("index.html")

@app.route("/predict", methods=["POST"])
def predict():
    time_str = request.form["time"]
    amount = float(request.form["amount"])
    per_day = int(request.form["perday"])

    hours = int(time_str.split(":")[0])
    time_display = datetime.strptime(time_str, "%H:%M").strftime("%I:%M %p")

    # --- FRAUD LOGIC ---
    fraud_percent = 0
    if amount > 100000: fraud_percent += 40
    if per_day > 5: fraud_percent += 30
    if hours < 6 or hours > 22: fraud_percent += 30

    if fraud_percent >= 60: result = "Fraud Transaction"
    elif fraud_percent >= 30: result = "Suspicious Transaction"
    else: result = "Legitimate Transaction"

    # --- SAVE TO DB ---
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO transactions (time, amount, per_day, fraud_percent, result)
        VALUES (?, ?, ?, ?, ?)
    """, (time_display, amount, per_day, fraud_percent, result))
    conn.commit()
    conn.close()

    # Redirect with query parameters
    return redirect(url_for("index") + f"?result={result}&percent={fraud_percent}&time={time_display}")

@app.route("/history")
def history():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM transactions ORDER BY id DESC")
    rows = cur.fetchall()
    conn.close()
    return render_template("history.html", rows=rows)

if __name__ == "__main__":
    app.run(debug=True)
