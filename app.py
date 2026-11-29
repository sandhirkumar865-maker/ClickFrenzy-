from flask import Flask, request, session, redirect
import sqlite3, os, re
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = "clickfrenzy-final-123"
os.makedirs("uploads", exist_ok=True)
DB = "users.db"

def init_db():
    con = sqlite3.connect(DB)
    con.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT UNIQUE, password TEXT, email TEXT, phone TEXT)")
    con.execute("CREATE TABLE IF NOT EXISTS clips (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, filename TEXT)")
    con.commit()
    con.close()
init_db()

def get_user():
    uid = session.get("user_id")
    if not uid: return None
    try:
        con = sqlite3.connect(DB)
        con.row_factory = sqlite3.Row
        u = con.execute("SELECT * FROM users WHERE id=?", (uid,)).fetchone()
        con.close()
        return u
    except: return None

def page(title, body):
    return f"""
    <html><head><meta name='viewport' content='width=device-width, initial-scale=1'>
    <style>
    *{{font-family:Arial}} body{{background:#0f0f0f;color:white;margin:0;padding:15px}}
    .box{{max-width:450px;margin:20px auto;background:#1e1e1e;padding:20px;border-radius:16px}}
    .section{{background:#2a2a2a;padding:16px;border-radius:12px;margin:15px 0}}
    h1{{text-align:center;color:#ff2d55;font-size:32px;margin:10px 0}} h2{{text-align:center;margin-top:0}}
    input{{width:100%;padding:13px;margin:8px 0;border-radius:10px;border:1px solid #444;background:#111;color:white;box-sizing:border-box;font-size:15px}}
    input::placeholder{{color:#999}}
    button{{width:100%;padding:13px;background:#ff2d55;color:white;border:none;border-radius:10px;font-size:16px;font-weight:bold;cursor:pointer;margin:8px 0}}
    .gbtn{{background:white !important;color:#1f1f1f !important;border:1px solid #dadce0 !important;display:flex !important;align-items:center !important;justify-content:center !important;gap:10px !important;box-shadow:0 1px 3px rgba(0,0,0,0.3);font-weight:600}}
    .gbtn svg{{width:20px;height:20px;flex-shrink:0}}
    .pbtn{{background:#25D366;color:white}} .back{{background:#444;color:white}}
    a{{color:#ff7a90;text-decoration:none}} .nav{{text-align:center;margin-top:20px}}
    .clip{{background:#2a2a2a;padding:12px;border-radius:10px;margin:10px 0}}
    /* --- PASSWORD BOX FIX --- */
    .pass-box{{position:relative;width:100%}}
    .pass-box input{{padding-right:48px !important}}
    .eye{{position:absolute !important;right:6px !important;top:50% !important;transform:translateY(-50%) !important;width:38px !important;height:38px !important;min-width:38px !important;padding:0 !important;margin:0 !important;background:transparent !important;border:none !important;border-radius:8px !important;font-size:18px !important;display:flex !important;align-items:center !important;justify-content:center !important;cursor:pointer !important;z-index:2}}
    .error{{background:#ff2d5533;border:1px solid #ff2d55;padding:10px;border-radius:8px;text-align:center;font-size:13px}}
    .success{{background:#25D36633;border:1px solid #25D366;padding:10px;border-radius:8px;text-align:center;font-size:13px}}
    .hint{{font-size:12px;color:#aaa;text-align:center}}
    .or-line{{display:flex;align-items:center;gap:10px;color:#888;font-size:13px;margin:15px 0}} .or-line::before,.or-line::after{{content:'';flex:1;height:1px;background:#444}}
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

GOOGLE_BTN = """<a href='/google-login' style='text-decoration:none'><button class='gbtn' type='button'><svg viewBox='0 0 24 24'><path fill='#4285F4' d='M23.49 12.27c0-.79-.07-1.54-.19-2.27H12v4.51h6.47c-.29 1.48-1.14 2.73-2.4 3.58v3h3.86c2.26-2.09 3.56-5.17 3.56-8.82z'/><path fill='#34A853' d='M12 24c3.24 0 5.95-1.08 7.93-2.91l-3.86-3c-1.08.72-2.45 1.16-4.07 1.16-3.13 0-5.78-2.11-6.73-4.96H1.29v3.09A11.99 11.99 0 0 0 12 24z'/><path fill='#FBBC05' d='M5.27 14.29c-.25-.72-.38-1.49-.38-2.29s.14-1.57.38-2.29V6.62H1.29a12 12 0 0 0 0 10.76l3.98-3.09z'/><path fill='#EA4335' d='M12 4.75c1.77 0 3.35.61 4.6 1.8l3.42-3.42A11.98 11.98 0 0 0 12 0 11.99 11.99 0 0 0 1.29 6.62l3.98 3.09C6.22 6.86 8.87 4.75 12 4.75z'/></svg> Continue with Google</button></a>"""

@app.route("/")
def home():
    u = get_user()
    if not u: return redirect("/login")
    return page(f"Hi {u['username']} 👋", "<form action='/upload' method='post' enctype='multipart/form-data'><input type='file' name='video' required><br><button>Upload Video</button></form><br><center><a href='/library'>📁 My Clips Dekho</a></center>")

@app.route("/signup")
def signup():
    body = f"""
    <div class='section'><h3>Signup kaise karna hai? Choose karo 👇</h3>
    <a href='/signup-username'><button type='button'>👤 Username & Password se Signup</button></a>
    <div class='or-line'>OR</div>
    {GOOGLE_BTN}
    <div class='or-line'>OR</div>
    <a href='/signup-phone'><button class='pbtn' type='button'>📱 Mobile Number se Signup</button></a>
    </div>
    <p><center>Already have account? <a href='/login'>Login</a></center></p>
    """
    return page("Create Account", body)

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
        except:
            con.close()
            return page("Username Signup", "<div class='error'>Username pehle se hai!</div><br><center><a href='/signup-username'>Try Again</a></center>")
        con.close()
        return redirect("/login")
    return page("Username Signup", """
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
    """)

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
        except:
            con.close()
            return page("Mobile Signup", "<div class='error'>Ye Number pehle se hai!</div><br><center><a href='/signup-phone'>Try Again</a></center>")
        con.close()
        return redirect("/login")
    return page("Mobile Signup", """
    <form method='post'>
    <div class='section'><h3>📱 Mobile Number se Signup</h3>
    <input name='phone' placeholder='Mobile Number - 9876543210' required>
    <div class='pass-box'><input type='password' id='p3' name='password' placeholder='Password' required><button type='button' class='eye' onclick="toggle('p3', this)">👁️</button></div>
    <div class='pass-box'><input type='password' id='p4' name='confirm_password' placeholder='Confirm Password' required><button type='button' class='eye' onclick="toggle('p4', this)">👁️</button></div>
    <button class='pbtn'>Mobile se Signup</button>
    </div>
    </form>
    <a href='/signup'><button class='back' type='button'>⬅ Back</button></a>
    """)

@app.route("/google-login")
def google_login():
    return page("Google Login", """
    <div class='section'><h3>Google se Login</h3>
    <p><center>Google Login jaldi aa raha hai!<br><br>Iske liye Google Cloud se FREE Client ID chahiye.<br>Tab tak Username ya Mobile se Signup kar lo.</center></p>
    </div>
    <a href='/signup'><button class='back' type='button'>⬅ Back</button></a>
    """)

@app.route("/login")
def login():
    body = f"""
    <div class='section'><h3>Login kaise karna hai? Choose karo 👇</h3>
    <a href='/login-username'><button type='button'>👤 Username / Mobile se Login</button></a>
    <div class='or-line'>OR</div>
    {GOOGLE_BTN}
    </div>
    <p><center>New user? <a href='/signup'>Signup</a> | <a href='/forgot-password'>Forgot Password?</a></center></p>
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
            return redirect("/")
        return page("Login", "<div class='error'>Wrong Username / Mobile / Password</div><br><center><a href='/login-username'>Try Again</a></center>")
    return page("Login", """
    <form method='post'>
    <div class='section'><h3>👤 Username / Mobile se Login</h3>
    <input name='username' placeholder='Username ya Mobile' required>
    <div class='pass-box'><input type='password' id='lp' name='password' placeholder='Password' required><button type='button' class='eye' onclick="toggle('lp', this)">👁️</button></div>
    <button>Login</button>
    </div>
    </form>
    <p><center><a href='/forgot-password'>🔑 Password bhool gaye? Forgot Password</a></center></p>
    <a href='/login'><button class='back' type='button'>⬅ Back</button></a>
    """)

@app.route("/forgot-password", methods=["GET","POST"])
def forgot_password():
    if request.method == "POST":
        login_id = request.form.get("username","").strip()
        pw = request.form.get("new_password","")
        cpw = request.form.get("confirm_password","")
        if pw != cpw:
            return page("Forgot Password", "<div class='error'>Naya Password aur Confirm Password same nahi hai!</div><br><center><a href='/forgot-password'>Try Again</a></center>")
        if len(pw) < 8 or not re.search(r'[A-Z]', pw) or not re.search(r'[0-9]', pw):
            return page("Forgot Password", "<div class='error'>Naya Password min 8 ka, 1 Capital + 1 Number chahiye!</div><br><center><a href='/forgot-password'>Try Again</a></center>")
        con = sqlite3.connect(DB)
        con.row_factory = sqlite3.Row
        u = con.execute("SELECT * FROM users WHERE username=? OR phone=?", (login_id, login_id)).fetchone()
        if not u:
            con.close()
            return page("Forgot Password", "<div class='error'>Ye Username / Mobile mila nahi!</div><br><center><a href='/forgot-password'>Try Again</a></center>")
        con.execute("UPDATE users SET password=? WHERE id=?", (generate_password_hash(pw), u["id"]))
        con.commit()
        con.close()
        return page("Forgot Password", "<div class='success'>✅ Password badal gaya!</div><br><center><a href='/login-username'>Login Karo →</a></center>")
    return page("Forgot Password", """
    <form method='post'>
    <div class='section'><h3>🔑 Forgot Password</h3>
    <input name='username' placeholder='Username ya Mobile Number' required>
    <div class='pass-box'><input type='password' id='f1' name='new_password' placeholder='Naya Password' required><button type='button' class='eye' onclick="toggle('f1', this)">👁️</button></div>
    <div class='pass-box'><input type='password' id='f2' name='confirm_password' placeholder='Confirm Naya Password' required><button type='button' class='eye' onclick="toggle('f2', this)">👁️</button></div>
    <p class='hint'>Naya Password: Min 8 char, 1 Capital + 1 Number</p>
    <button>Reset Password</button>
    </div>
    </form>
    <a href='/login'><button class='back' type='button'>⬅ Back to Login</button></a>
    """)

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

@app.route("/upload", methods=["POST"])
def upload():
    u = get_user()
    if not u: return redirect("/login")
    f = request.files.get("video")
    if not f: return redirect("/")
    name = secure_filename(f.filename)
    f.save(os.path.join("uploads", name))
    con = sqlite3.connect(DB)
    con.execute("INSERT INTO clips (user_id, filename) VALUES (?,?)", (u["id"], name))
    con.commit()
    con.close()
    return redirect("/library")

@app.route("/library")
def library():
    u = get_user()
    if not u: return redirect("/login")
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
