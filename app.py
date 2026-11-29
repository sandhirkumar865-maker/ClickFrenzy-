from flask import Flask, request, session, redirect, url_for
import sqlite3, os
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = "clickfrenzy-final-123"
os.makedirs("uploads", exist_ok=True)

DB = "users.db"

def init_db():
    con = sqlite3.connect(DB)
    con.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, username TEXT UNIQUE, password TEXT)")
    con.execute("CREATE TABLE IF NOT EXISTS clips (id INTEGER PRIMARY KEY, user_id INTEGER, filename TEXT)")
    con.commit()
    con.close()

init_db()

def get_user():
    uid = session.get("user_id")
    if not uid:
        return None
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    u = con.execute("SELECT * FROM users WHERE id=?", (uid,)).fetchone()
    con.close()
    return u

def page(title, body):
    return f"<h1>ClickFrenzy</h1><h2>{title}</h2>{body}<hr><p><a href='/'>Home</a> | <a href='/library'>My Library</a> | <a href='/logout'>Logout</a></p>"

@app.route("/")
def home():
    u = get_user()
    if not u:
        return redirect(url_for("login"))
    return page(f"Hi {u['username']}", "<form action='/upload' method='post' enctype='multipart/form-data'><input type='file' name='video' required><br><br><button>Upload Video</button></form><br><a href='/library'>My Clips Dekho</a>")

@app.route("/signup", methods=["GET","POST"])
def signup():
    if request.method == "POST":
        name = request.form.get("username","").strip()
        pw = request.form.get("password","")
        if not name or not pw:
            return page("Signup", "<p>Fill all fields</p><a href='/signup'>Try Again</a>")
        con = sqlite3.connect(DB)
        try:
            con.execute("INSERT INTO users (username,password) VALUES (?,?)", (name, generate_password_hash(pw)))
            con.commit()
            con.close()
        except:
            con.close()
            return page("Signup", "<p>Username already taken!</p><a href='/signup'>Try Again</a>")
        return redirect(url_for("login"))
    return page("Signup", "<form method='post'><input name='username' placeholder='Username'><br><br><input type='password' name='password' placeholder='Password'><br><br><button>Signup</button></form><p>Already have account? <a href='/login'>Login</a></p>")

@app.route("/login", methods=["GET","POST"])
def login():
    if request.method == "POST":
        name = request.form.get("username","").strip()
        pw = request.form.get("password","")
        con = sqlite3.connect(DB)
        con.row_factory = sqlite3.Row
        u = con.execute("SELECT * FROM users WHERE username=?", (name,)).fetchone()
        con.close()
        if u and check_password_hash(u["password"], pw):
            session["user_id"] = u["id"]
            return redirect(url_for("home"))
        return page("Login", "<p>Wrong username/password</p><a href='/login'>Try Again</a>")
    return page("Login", "<form method='post'><input name='username' placeholder='Username'><br><br><input type='password' name='password' placeholder='Password'><br><br><button>Login</button></form><p>New user? <a href='/signup'>Signup</a></p>")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

@app.route("/upload", methods=["POST"])
def upload():
    u = get_user()
    if not u:
        return redirect(url_for("login"))
    f = request.files.get("video")
    if not f:
        return redirect(url_for("home"))
    name = secure_filename(f.filename)
    f.save(os.path.join("uploads", name))
    con = sqlite3.connect(DB)
    con.execute("INSERT INTO clips (user_id, filename) VALUES (?,?)", (u["id"], name))
    con.commit()
    con.close()
    return redirect(url_for("library"))

@app.route("/library")
def library():
    u = get_user()
    if not u:
        return redirect(url_for("login"))
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    clips = con.execute("SELECT * FROM clips WHERE user_id=? ORDER BY id DESC", (u["id"],)).fetchall()
    con.close()
    if not clips:
        items = "<p>Abhi koi clip nahi hai. Upload karo!</p>"
    else:
        items = "".join([f"<p>Video: {c['filename']}</p>" for c in clips])
    return page(f"My Library - {u['username']} (Sirf Tumhara)", items)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
