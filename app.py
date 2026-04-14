from flask import Flask, render_template, request, redirect, session
import sqlite3
import requests

app = Flask(__name__)
app.secret_key = "secret"

# DATABASE
def init_db():
    conn = sqlite3.connect("database.db")
    c = conn.cursor()
    c.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, username TEXT, password TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS history (id INTEGER PRIMARY KEY AUTOINCREMENT, user TEXT, query TEXT)")
    conn.commit()
    conn.close()

init_db()

@app.route("/")
def home():
    return redirect("/login")

# SIGNUP
@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        user = request.form["username"]
        pwd = request.form["password"]

        conn = sqlite3.connect("database.db")
        c = conn.cursor()
        c.execute("INSERT INTO users (username,password) VALUES (?,?)", (user, pwd))
        conn.commit()
        conn.close()

        return redirect("/login")
    return render_template("signup.html")

# LOGIN
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = request.form["username"]
        pwd = request.form["password"]

        conn = sqlite3.connect("database.db")
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE username=? AND password=?", (user, pwd))
        data = c.fetchone()
        conn.close()

        if data:
            session["user"] = user
            return redirect("/dashboard")
        else:
            return "Invalid Login"

    return render_template("login.html")

# FREE REAL ANSWER FUNCTION
def get_answer(query):
    try:
        url = "https://api.duckduckgo.com/"
        params = {
            "q": query,
            "format": "json"
        }
        res = requests.get(url, params=params).json()

        # Try direct answer
        if res.get("AbstractText"):
            return res["AbstractText"]

        # Try related topics
        if res.get("RelatedTopics"):
            for topic in res["RelatedTopics"]:
                if "Text" in topic:
                    return topic["Text"]

        return f"🔎 No direct answer found.\nTry searching: {query}"

    except:
        return "❌ Error fetching answer"

# DASHBOARD
@app.route("/dashboard", methods=["GET", "POST"])
def dashboard():
    if "user" not in session:
        return redirect("/login")

    if request.method == "POST":
        query = request.form["query"]

        result = get_answer(query)

        # SAVE HISTORY
        conn = sqlite3.connect("database.db")
        c = conn.cursor()
        c.execute("INSERT INTO history (user,query) VALUES (?,?)", (session["user"], query))
        conn.commit()
        conn.close()

        return render_template("result.html", result=result)

    return render_template("dashboard.html")

# HISTORY
@app.route("/history")
def history():
    if "user" not in session:
        return redirect("/login")

    conn = sqlite3.connect("database.db")
    c = conn.cursor()
    c.execute("SELECT id, query FROM history WHERE user=?", (session["user"],))
    history = c.fetchall()
    conn.close()

    return render_template("history.html", history=history)

# DELETE
@app.route("/delete/<int:id>")
def delete(id):
    conn = sqlite3.connect("database.db")
    c = conn.cursor()
    c.execute("DELETE FROM history WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect("/history")

# LOGOUT
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

if __name__ == "__main__":
    app.run(debug=True)