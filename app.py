from flask import Flask, request, session, redirect, url_for
import sqlite3, os, re
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = "clickfrenzy-final-123"
os.makedirs("uploads", exist_ok=True)

DB = "users.db"

def init_db():
    con = sqlite3.connect(DB)
    con.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, username TEXT UNIQUE, password TEXT, email TEXT UNIQUE, phone TEXT UNIQUE)")
    try: con.execute("ALTER TABLE users ADD COLUMN email TEXT")
    except: pass
    try: con.execute("ALTER TABLE users ADD COLUMN phone TEXT")
    except: pass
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
    return f"""
    <html><head><meta name='viewport' content='width=device-width, initial-scale=1'>
    <style>
    *{{font-family:Arial}} body{{background:#0f0f0f;color:white;margin:0;padding:15px}}
    .box{{max-width:450px;margin:20px auto;background:#1e1e1e;padding:20px;border-radius:16px}}
    .section{{background:#2a2a2a;padding:16px;border-radius:12px;margin:15px 0}}
    .section h3{{margin:0 0 12px 0;font-size:16px}}
    h1{{text-align:center;color:#ff2d55;font-size:32px;margin:10px 0}} h2{{text-align:center;margin-top:0}}
    input{{width:100%;padding:12px;margin:8px 0;border-radius:10px;border:none;background:#1e1e1e;color:white;box-sizing:border-box}}
    button{{width:100%;padding:12px;background:#ff2d55;color:white;border:none;border-radius:10px;font-size:16px;font-weight:bold;cursor:pointer;margin:8px 0}}
    .gbtn{{background:white;color:black}}
    .pbtn{{background:#25D366;color:white}}
    .ubtn{{background:#ff2d55;color:white}}
    .back{{background:#444;color:white}}
    a{{color:#ff7a90;text-decoration:none}} .nav{{text-align:center;margin-top:20px}}
    .clip{{background:#2a2a2a;padding:12px;border-radius:10px;margin:10px 0}}
    .pass-box{{position:relative}} .eye{{position:absolute;right:10px;top:50%;transform:translateY(-50%);cursor:pointer;background:none;border:none;width:auto;padding:0;font-size:18px}}
    .error{{background:#ff2d5533;border:1px solid #ff2d55;padding:10px;border-radius:8px;text-align:center;font-size:13px}}
    .hint{{font-size:12px;color:#aaa;text-align:center}}
    </style>
    <script>
    function toggle(id, btn){{ var x=document.getElementById(id); if(x.type==='password'){{x.type='text'; btn.innerHTML='🙈';}} else {{x.type='password'; btn.innerHTML='👁️';}} }}
    </script>
    </head><body>
    <h1>⚡ ClickFrenzy</h1>
    <div class='box'><h2>{title}</h2>{body}</div>
    <div class='nav'><a href='/'>Home</a> | <a href='/library'>My Library</a> | <a href='/logout'>Logout</a></div>
    </body></html>
    """

@app.route("/")
def home():
    u = get_user()
    if not u:
        return redirect(url_for("login"))
    return page(f"Hi {u['username']} 👋", "<form action='/upload' method='post' enctype='multipart/form-data'><input type='file' name='video' required><br><button>Upload Video</button></form><br><center><a href='/library'>📁 My Clips Dekho</a></center>")

# ---------- STEP 1 : SIRF 3 OPTION DIKHEGA ----------
@app.route("/signup")
def signup():
    body = """
    <div class='section'><h3>Signup kaise karna hai? Choose karo 👇</h3>
    <a href='/signup-username'><button class='ubtn' type='button'>👤 Username & Password se Signup</button></a>
    <a href='/google-login'><button class='gbtn' type='button'>G Google se Continue</button></a>
    <a href='/signup-phone'><button class='pbtn' type='button'>📱 Mobile Number se Signup</button></a>
    </div>
    <p><center>Already have account? <a href='/login'>Login</a></center></p>
    """
    return page("Create Account", body)

# ---------- OPTION 1 : SIRF USERNAME WALA KHULEGA ----------
@app.route("/signup-username", methods=["GET","POST"])
def signup_username():
    if request.method == "POST":
        name = request.form.get("username","").strip()
        pw = request.form.get("password","")
        cpw = request.form.get("confirm_password","")
        if len(name) < 4 or not re.match(r'^[a-zA-Z0-9_]+$', name):
            return page("Username Signup", "<div class='error'>Username min 4 ka ho</div><br><center><a href='/signup-username'>Try Again</a></center>")
        if pw != cpw:
            return page("Username Signup", "<div class='error'>Password same nahi hai!</div><br><center><a href='/signup-username'>Try Again</a></center>")
        if len(pw) < 8 or not re.search(r'[A-Z]', pw) or not re.search(r'[0-9]', pw):
            return page("Username Signup", "<div class='error'>Password min 8 ka, 1 Capital + 1 Number chahiye!</div><br><center><a href='/signup-username'>Try Again</a></center>")
        con = sqlite3.connect(DB)
        try:
            con.execute("INSERT INTO users (username,password) VALUES (?,?)", (name, generate_password_hash(pw)))
            con.commit()
            con.close()
        except:
            con.close()
            return page("Username Signup", "<div class='error'>Username pehle se hai!</div><br><center><a href='/signup-username'>Try Again</a></center>")
        return redirect(url_for("login"))
    form = """
    <form method='post'>
    <div class='section'><h3>👤 Username & Password se Signup</h3>
    <input name='username' placeholder='Username' required>
    <div class='pass-box'><input type='password' id='p1' name='password' placeholder='Password' required><button type='button' class='eye' onclick="toggle('p1', this)">👁️</button></div>
    <div class='pass-box'><input type='password' id='p2' name='confirm_password' placeholder='Confirm Password' required><button type='button' class='eye' onclick="toggle('p2', this)">👁️</button></div>
    <p class='hint'>Password: Min 8 char, 1 Capital + 1 Number</p>
    <button>Signup</button>
    </div>
    </form>
    <a href='/signup'><button class='back' type='button'>⬅ Back</button></a>
    """
    return page("Username Signup", form)

# ---------- OPTION 3 : SIRF MOBILE WALA KHULEGA ----------
@app.route("/signup-phone", methods=["GET","POST"])
def signup_phone():
    if request.method == "POST":
        phone = request.form.get("phone","").strip()
        pw = request.form.get("password","")
        cpw = request.form.get("confirm_password","")
        if len(phone) < 10:
            return page("Mobile Signup", "<div class='error'>Sahi Mobile Number likho!</div><br><center><a href='/signup-phone'>Try Again</a></center>")
        if pw != cpw:
            return page("Mobile Signup", "<div class='error'>Password same nahi hai!</div><br><center><a href='/signup-phone'>Try Again</a></center>")
        if len(pw) < 8:
            return page("Mobile Signup", "<div class='error'>Password min 8 ka chahiye!</div><br><center><a href='/signup-phone'>Try Again</a></center>")
        con = sqlite3.connect(DB)
        try:
            con.execute("INSERT INTO users (username,password,phone) VALUES (?,?,?)", (f"user_{phone}", generate_password_hash(pw), phone))
            con.commit()
            con.close()
        except:
            con.close()
            return page("Mobile Signup", "<div class='error'>Ye Number pehle se hai!</div><br><center><a href='/signup-phone'>Try Again</a></center>")
        return redirect(url_for("login"))
    form = """
    <form method='post'>
    <div class='section'><h3>📱 Mobile Number se Signup</h3>
    <input name='phone' placeholder='Mobile Number - 9876543210' required>
    <div class='pass-box'><input type='password' id='p3' name='password' placeholder='Password' required><button type='button' class='eye' onclick="toggle('p3', this)">👁️</button></div>
    <div class='pass-box'><input type='password' id='p4' name='confirm_password' placeholder='Confirm Password' required><button type='button' class='eye' onclick="toggle('p4', this)">👁️</button></div>
    <button class='pbtn'>Mobile se Signup</button>
    </div>
    </form>
    <a href='/signup'><button class='back' type='button'>⬅ Back</button></a>
    """
    return page("Mobile Signup", form)

# ---------- OPTION 2 : SIRF GOOGLE WALA ----------
@app.route("/google-login")
def google_login():
    body = """
    <div class='section'><h3>G Google se Login</h3>
    <p><center>Google Login jaldi aa raha hai!<br><br>Iske liye Google Cloud se FREE Client ID chahiye.<br>Tab tak Username ya Mobile se Signup kar lo.</center></p>
    </div>
    <a href='/signup'><button class='back' type='button'>⬅ Back</button></a>
    """
    return page("Google Login", body)

# ---------- LOGIN BHI SAME - PEHLE CHOOSE, FIR SIRF WAHI KHULE ----------
@app.route("/login")
def login_choose():
    body = """
    <div class='section'><h3>Login kaise karna hai? Choose karo 👇</h3>
    <a href='/login-username'><button class='ubtn' type='button'>👤 Username / Mobile se Login</button></a>
    <a href='/google-login'><button class='gbtn' type='button'>G Google se Login</button></a>
    </div>
    <p><center>New user? <a href='/signup'>Signup</a></center></p>
    """
    return page("Welcome Back", body)

@app.route("/login-username", methods=["GET","POST"])
def login_username():
    if request.method == "POST":
        login_id = request.form.get("username","").strip()
        pw = request.form.get("password","")
        con = sqlite3.connect(DB)
        con.row_factory = sqlite3.Row
        u = con.execute("SELECT * FROM users WHERE username=? OR phone=?", (login_id, login_id)).fetchone()
        con.close()
        if u and check_password_hash(u["password"], pw):
            session["user_id"] = u["id"]
            return redirect(url_for("home"))
        return page("Login", "<div class='error'>Wrong Username / Mobile / Password</div><br><center><a href='/login-username'>Try Again</a></center>")
    form = """
    <form method='post'>
    <div class='section'><h3>👤 Username / Mobile se Login</h3>
    <input name='username' placeholder='Username ya Mobile' required>
    <div class='pass-box'><input type='password' id='lp' name='password' placeholder='Password' required><button type='button' class='eye' onclick="toggle('lp', this)">👁️</button></div>
    <button>Login</button>
    </div>
    </form>
    <a href='/login'><button class='back' type='button'>⬅ Back</button></a>
    """
    return page("Login", form)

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
        items = "<p><center>Abhi koi clip nahi hai. Upload karo!</center></p>"
    else:
        items = "".join([f"<div class='clip'>🎬 {c['filename']}</div>" for c in clips])
    return page(f"My Library - {u['username']}", items)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
