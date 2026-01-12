from flask import Flask, render_template, request, redirect, url_for
import sqlite3

app = Flask(__name__)

# ---------------- DATABASE ----------------
def get_db_connection():
    conn = sqlite3.connect("kbc.db")
    conn.row_factory = sqlite3.Row
    return conn

def create_table():
    conn = get_db_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS scores (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            score INTEGER
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS questions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            question TEXT,
            option1 TEXT,
            option2 TEXT,
            option3 TEXT,
            option4 TEXT,
            answer TEXT
        )
    """)

    conn.commit()
    conn.close()

create_table()

current_question = 0
score = 0
username = ""

# ---------------- USER LOGIN ----------------
@app.route("/", methods=["GET", "POST"])
def login():
    global username, score, current_question
    if request.method == "POST":
        username = request.form["username"]
        score = 0
        current_question = 0
        return redirect(url_for("game"))
    return render_template("login.html")

# ---------------- GAME ----------------
@app.route("/game", methods=["GET", "POST"])
def game():
    global current_question, score

    conn = get_db_connection()
    questions = conn.execute("SELECT * FROM questions").fetchall()
    conn.close()

    if request.method == "POST":
        ans = request.form.get("answer")
        if ans == questions[current_question]["answer"]:
            score += 1000
        current_question += 1

    if current_question < len(questions):
        q = questions[current_question]
        return render_template(
            "question.html",
            question={
                "question": q["question"],
                "options": [q["option1"], q["option2"], q["option3"], q["option4"]],
            },
            score=score,
            username=username
        )
    else:
        save_score()
        return redirect(url_for("result"))

def save_score():
    conn = get_db_connection()
    conn.execute(
        "INSERT INTO scores (username, score) VALUES (?, ?)",
        (username, score)
    )
    conn.commit()
    conn.close()

# ---------------- RESULT ----------------
@app.route("/result")
def result():
    return render_template("result.html", username=username, score=score)

# ---------------- ADMIN LOGIN ----------------
@app.route("/admin", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        if request.form["username"] == "admin" and request.form["password"] == "admin123":
            return redirect(url_for("admin_panel"))
        else:
            return "Invalid Admin Login"
    return render_template("admin_login.html")

# ---------------- ADMIN PANEL ----------------
@app.route("/admin/panel", methods=["GET", "POST"])
def admin_panel():
    conn = get_db_connection()

    if request.method == "POST":
        conn.execute("""
            INSERT INTO questions
            (question, option1, option2, option3, option4, answer)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            request.form["question"],
            request.form["option1"],
            request.form["option2"],
            request.form["option3"],
            request.form["option4"],
            request.form["answer"]
        ))
        conn.commit()

    questions = conn.execute("SELECT * FROM questions").fetchall()
    conn.close()

    return render_template("admin_panel.html", questions=questions)

if __name__ == "__main__":
    app.run(debug=True)
