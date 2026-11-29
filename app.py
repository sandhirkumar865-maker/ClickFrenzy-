from flask import Flask, request, session, redirect
import sqlite3, os, re, uuid, secrets
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = "clickfrenzy-final-123"
os.makedirs("uploads", exist_ok=True)
DB = "users.db"

def init_db():
    con = sqlite3.connect(DB)
    con.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT UNIQUE, password TEXT, email TEXT, phone TEXT)")
    con.execute("CREATE TABLE IF NOT EXISTS clips (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, guest_id TEXT, filename TEXT)")
    # Purane DB me guest_id column nahi hoga to add kar do
    try:
        con.execute("ALTER TABLE clips ADD COLUMN guest_id TEXT")
        con.commit()
    except: pass
    con.commit()
    con.close()
init_db()

def get_guest_id():
    if "guest_id" not in session:
        session["guest_id"] = "guest_" + str(uuid.uuid4())[:8]
    return session["guest_id"]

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

def page(title, body, subtitle=""):
    return f"""
    <html><head><meta name='viewport' content='width=device-width, initial-scale=1'>
    <style>
    *{{font-family:'Segoe UI',Arial,sans-serif;box-sizing:border-box}} body{{background:#0a0a0a;color:white;margin:0;padding:15px}}
    .box{{max-width:460px;margin:25px auto;background:#161616;padding:28px;border-radius:20px;border:1px solid #2a2a2a;box-shadow:0 10px 40px rgba(0,0,0,0.5)}}
    .section{{background:#1f1f1f;padding:18px;border-radius:14px;margin:15px 0;border:1px solid #2c2c2c}}
    .section h3{{margin:0 0 6px 0;font-size:17px}} .section p{{margin:0;color:#aaa;font-size:13px}}
    h1{{text-align:center;color:#ff2d55;font-size:32px;margin:10px 0}} h2{{text-align:center;margin:0;font-size:24px;font-weight:700}}
    .subtitle{{text-align:center;color:#999;font-size:14px;margin:8px 0 18px 0;line-height:1.5}}
    input{{width:100%;padding:13px;margin:8px 0;border-radius:10px;border:1px solid #444;background:#111;color:white;font-size:15px}}
    input::placeholder{{color:#999}}
    button{{width:100%;padding:13px;background:#ff2d55;color:white;border:none;border-radius:10px;font-size:15px;font-weight:600;cursor:pointer;margin:8px 0}}
    .opt{{display:flex;align-items:center;gap:14px;background:#242424;border:1px solid #333;border-radius:14px;padding:14px 16px;margin:12px 0;text-decoration:none;color:white}}
    .opt-icon{{width:44px;height:44px;min-width:44px;border-radius:12px;display:flex;align-items:center;justify-content:center;font-size:20px}}
    .opt-text{{flex:1}} .opt-text b{{font-size:15px;display:block}} .opt-text span{{font-size:12.5px;color:#aaa}}
    .opt-arrow{{color:#666;font-size:18px}}
    .opt-user .opt-icon{{background:#ff2d5533}} .opt-phone .opt-icon{{background:#25D36633}}
    .opt-google{{background:white !important;color:#1f1f1f !important;border-color:#dadce0 !important}}
    .opt-google .opt-text span{{color:#666}}
    .opt-google svg{{width:22px;height:22px}}
    .gbtn{{background:white !important;color:#1f1f1f !important;border:1px solid #dadce0 !important;display:flex !important;align-items:center !important;justify-content:center !important;gap:10px !important;font-weight:600}}
    .gbtn svg{{width:20px;height:20px}}
    .pbtn{{background:#25D366;color:white}} .back{{background:#333;color:white}} .guestbtn{{background:#333;color:white;border:1px solid #555}}
    a{{color:#ff7a90;text-decoration:none}} .nav{{text-align:center;margin-top:20px;color:#777;font-size:13px}} .nav a{{color:#999}}
    .clip{{background:#2a2a2a;padding:12px;border-radius:10px;margin:10px 0}}
    .pass-box{{position:relative;width:100%}} .pass-box input{{padding-right:48px !important}}
    .eye{{position:absolute !important;right:6px !important;top:50% !important;transform:translateY(-50%) !important;width:38px !important;height:38px !important;min-width:38px !important;padding:0 !important;margin:0 !important;background:transparent !important;border:none !important;font-size:18px !important;display:flex !important;align-items:center !important;justify-content:center !important;cursor:pointer !important;z-index:2}}
    .error{{background:#ff2d5533;border:1px solid #ff2d55;padding:10px;border-radius:8px;text-align:center;font-size:13px}}
    .success{{background:#25D36633;border:1px solid #25D366;padding:10px;border-radius:8px;text-align:center;font-size:13px}}
    .hint{{font-size:12px;color:#aaa;text-align:center}}
    .or-line{{display:flex;align-items:center;gap:10px;color:#666;font-size:12px;margin:16px 0}} .or-line::before,.or-line::after{{content:'';flex:1;height:1px;background:#333}}
    .footer-link{{text-align:center;font-size:14px;color:#aaa;margin-top:16px}}
    .badge{{display:inline-block;background:#ff2d5522;color:#ff7a90;padding:4px 10px;border-radius:20px;font-size:11px;font-weight:700;margin-bottom:10px}}
    .guest-banner{{background:#2a2a00;border:1px solid #555500;padding:10px;border-radius:10px;font-size:13px;text-align:center;margin-bottom:12px}}
    </style>
    <script>
    function toggle(id, btn){{ var x=document.getElementById(id); if(x.type==='password'){{x.type='text'; btn.innerHTML='🙈';}} else {{x.type='password'; btn.innerHTML='👁️';}} }}
    </script>
    </head><body>
    <h1>⚡ ClickFrenzy</h1>
    <div class='box'><div style='text-align:center'><span class='badge'>✦ WELCOME TO CLICKFRENZY</span></div><h2>{title}</h2><div class='subtitle'>{subtitle}</div>{body}</div>
    <div class='nav'><a href='/'>Home</a> &nbsp;•&nbsp; <a href='/library'>My Library</a> &nbsp;•&nbsp; <a href='/logout'>Logout</a></div>
    </body></html>
    """

GOOGLE_BTN = """<a href='/google-login' style='text-decoration:none'><button class='gbtn' type='button'><svg viewBox='0 0 24 24'><path fill='#4285F4' d='M23.49 12.27c0-.79-.07-1.54-.19-2.27H12v4.51h6.47c-.29 1.48-1.14 2.73-2.4 3.58v3h3.86c2.26-2.09 3.56-5.17 3.56-8.82z'/><path fill='#34A853' d='M12 24c3.24 0 5.95-1.08 7.93-2.91l-3.86-3c-1.08.72-2.45 1.16-4.07 1.16-3.13 0-5.78-2.11-6.73-4.96H1.29v3.09A11.99 11.99 0 0 0 12 24z'/><path fill='#FBBC05' d='M5.27 14.29c-.25-.72-.38-1.49-.38-2.29s.14-1.57.38-2.29V6.62H1.29a12 12 0 0 0 0 10.76l3.98-3.09z'/><path fill='#EA4335' d='M12 4.75c1.77 0 3.35.61 4.6 1.8l3.42-3.42A11.98 11.98 0 0 0 12 0 11.99 11.99 0 0 0 1.29 6.62l3.98 3.09C6.22 6.86 8.87 4.75 12 4.75z'/></svg> Continue with Google</button></a>"""

@app.route("/")
def home():
    u = get_user()
    guest_id = get_guest_id()
    if u:
        name = u['username']
        banner = ""
    else:
        name = "Guest"
        banner = "<div class='guest-banner'>👋 Guest Mode me ho - Teri Library sirf is phone me rahegi.<br><a href='/login'><b>Login karo</b></a> to Library hamesha ke liye save ho jayegi.</div>"
    return page(f"Hi {name} 👋", f"{banner}<form action='/upload' method='post' enctype='multipart/form-data'><input type='file' name='video' required><br><button>Upload Video</button></form><br><center><a href='/library'>📁 My Library Dekho</a></center><br><center><a href='/login'>Login / Signup</a></center>", "Upload and manage your clips")

@app.route("/signup")
def signup():
    body = f"""
    <a href='/signup-username' class='opt opt-user'><div class='opt-icon'>👤</div><div class='opt-text'><b>Continue with Username</b><span>Create account with username & password</span></div><div class='opt-arrow'>›</div></a>
    <div class='or-line'>OR</div>
    <a href='/google-login' class='opt opt-google'><div class='opt-icon' style='background:transparent'><svg viewBox='0 0 24 24'><path fill='#4285F4' d='M23.49 12.27c0-.79-.07-1.54-.19-2.27H12v4.51h6.47c-.29 1.48-1.14 2.73-2.4 3.58v3h3.86c2.26-2.09 3.56-5.17 3.56-8.82z'/><path fill='#34A853' d='M12 24c3.24 0 5.95-1.08 7.93-2.91l-3.86-3c-1.08.72-2.45 1.16-4.07 1.16-3.13 0-5.78-2.11-6.73-4.96H1.29v3.09A11.99 11.99 0 0 0 12 24z'/><path fill='#FBBC05' d='M5.27 14.29c-.25-.72-.38-1.49-.38-2.29s.14-1.57.38-2.29V6.62H1.29a12 12 0 0 0 0 10.76l3.98-3.09z'/><path fill='#EA4335' d='M12 4.75c1.77 0 3.35.61 4.6 1.8l3.42-3.42A11.98 11.98 0 0 0 12 0 11.99 11.99 0 0 0 1.29 6.62l3.98 3.09C6.22 6.86 8.87 4.75 12 4.75z'/></svg></div><div class='opt-text'><b>Continue with Google</b><span>Fast & secure signup with Google</span></div><div class='opt-arrow' style='color:#999'>›</div></a>
    <div class='or-line'>OR</div>
    <a href='/signup-phone' class='opt opt-phone'><div class='opt-icon'>📱</div><div class='opt-text'><b>Continue with Mobile</b><span>Signup using your mobile number</span></div><div class='opt-arrow'>›</div></a>
    <div class='footer-link'>Already have an account? <a href='/login'><b>Log in</b></a></div>
    <p class='hint' style='margin-top:12px'>By continuing, you agree to our Terms & Privacy Policy</p>
    """
    return page("Create Account", body, "Join ClickFrenzy and start sharing<br>your amazing clips with the world.")

@app.route("/signup-username", methods=["GET","POST"])
def signup_username():
    if request.method == "POST":
        name = request.form.get("username","").strip()
        pw = request.form.get("password","")
        cpw = request.form.get("confirm_password","")
        if len(name) < 4 or not re.match(r'^[a-zA-Z0-9_]+$', name):
            return page("Username Signup", "<div class='error'>Username min 4 ka ho</div><br><center><a href='/signup-username'>Try Again</a></center>", "Choose a unique username")
        if pw != cpw:
            return page("Username Signup", "<div class='error'>Password same nahi hai!</div><br><center><a href='/signup-username'>Try Again</a></center>", "Choose a unique username")
        if len(pw) < 8 or not re.search(r'[A-Z]', pw) or not re.search(r'[0-9]', pw):
            return page("Username Signup", "<div class='error'>Password min 8 ka, 1 Capital + 1 Number chahiye!</div><br><center><a href='/signup-username'>Try Again</a></center>", "Choose a unique username")
        con = sqlite3.connect(DB)
        try:
            con.execute("INSERT INTO users (username,password) VALUES (?,?)", (name, generate_password_hash(pw)))
            con.commit()
        except:
            con.close()
            return page("Username Signup", "<div class='error'>Username pehle se hai!</div><br><center><a href='/signup-username'>Try Again</a></center>", "Choose a unique username")
        con.close()
        return redirect("/login")
    return page("Username Signup", """
    <form method='post'>
    <div class='section'><h3>👤 Username & Password</h3><p>Create your account in 10 seconds</p><br>
    <input name='username' placeholder='Username' required>
    <div class='pass-box'><input type='password' id='p1' name='password' placeholder='Password' required><button type='button' class='eye' onclick="toggle('p1', this)">👁️</button></div>
    <div class='pass-box'><input type='password' id='p2' name='confirm_password' placeholder='Confirm Password' required><button type='button' class='eye' onclick="toggle('p2', this)">👁️</button></div>
    <p class='hint'>Password: Min 8 char, 1 Capital + 1 Number</p>
    <button>Create Account</button>
    </div>
    </form>
    <a href='/signup'><button class='back' type='button'>⬅ Back</button></a>
    """, "Choose a unique username for your profile")

@app.route("/signup-phone", methods=["GET","POST"])
def signup_phone():
    if request.method == "POST":
        phone = request.form.get("phone","").strip()
        pw = request.form.get("password","")
        cpw = request.form.get("confirm_password","")
        if len(phone) < 10:
            return page("Mobile Signup", "<div class='error'>Sahi Mobile Number likho!</div><br><center><a href='/signup-phone'>Try Again</a></center>", "Signup with mobile")
        if pw != cpw:
            return page("Mobile Signup", "<div class='error'>Password same nahi hai!</div><br><center><a href='/signup-phone'>Try Again</a></center>", "Signup with mobile")
        if len(pw) < 8:
            return page("Mobile Signup", "<div class='error'>Password min 8 ka chahiye!</div><br><center><a href='/signup-phone'>Try Again</a></center>", "Signup with mobile")
        con = sqlite3.connect(DB)
        try:
            con.execute("INSERT INTO users (username,password,phone) VALUES (?,?,?)", (f"user_{phone}", generate_password_hash(pw), phone))
            con.commit()
        except:
            con.close()
            return page("Mobile Signup", "<div class='error'>Ye Number pehle se hai!</div><br><center><a href='/signup-phone'>Try Again</a></center>", "Signup with mobile")
        con.close()
        return redirect("/login")
    return page("Mobile Signup", """
    <form method='post'>
    <div class='section'><h3>📱 Mobile Number</h3><p>Quick signup with your phone</p><br>
    <input name='phone' placeholder='Mobile Number - 9876543210' required>
    <div class='pass-box'><input type='password' id='p3' name='password' placeholder='Password' required><button type='button' class='eye' onclick="toggle('p3', this)">👁️</button></div>
    <div class='pass-box'><input type='password' id='p4' name='confirm_password' placeholder='Confirm Password' required><button type='button' class='eye' onclick="toggle('p4', this)">👁️</button></div>
    <button class='pbtn'>Create Account</button>
    </div>
    </form>
    <a href='/signup'><button class='back' type='button'>⬅ Back</button></a>
    """, "Signup using your mobile number")

@app.route("/google-login")
def google_login():
    return page("Google Login", """
    <div class='section'><h3>Google se Login</h3>
    <p><center>Google Login jaldi aa raha hai!<br><br>Tab tak Username ya Mobile se Signup kar lo.</center></p>
    </div>
    <a href='/signup'><button class='back' type='button'>⬅ Back</button></a>
    """, "Continue with your Google account")

@app.route("/login")
def login():
    body = f"""
    <a href='/login-username' class='opt opt-user'><div class='opt-icon'>👤</div><div class='opt-text'><b>Continue with Username</b><span>Login with username or mobile number</span></div><div class='opt-arrow'>›</div></a>
    <div class='or-line'>OR</div>
    <a href='/google-login' class='opt opt-google'><div class='opt-icon' style='background:transparent'><svg viewBox='0 0 24 24'><path fill='#4285F4' d='M23.49 12.27c0-.79-.07-1.54-.19-2.27H12v4.51h6.47c-.29 1.48-1.14 2.73-2.4 3.58v3h3.86c2.26-2.09 3.56-5.17 3.56-8.82z'/><path fill='#34A853' d='M12 24c3.24 0 5.95-1.08 7.93-2.91l-3.86-3c-1.08.72-2.45 1.16-4.07 1.16-3.13 0-5.78-2.11-6.73-4.96H1.29v3.09A11.99 11.99 0 0 0 12 24z'/><path fill='#FBBC05' d='M5.27 14.29c-.25-.72-.38-1.49-.38-2.29s.14-1.57.38-2.29V6.62H1.29a12 12 0 0 0 0 10.76l3.98-3.09z'/><path fill='#EA4335' d='M12 4.75c1.77 0 3.35.61 4.6 1.8l3.42-3.42A11.98 11.98 0 0 0 12 0 11.99 11.99 0 0 0 1.29 6.62l3.98 3.09C6.22 6.86 8.87 4.75 12 4.75z'/></svg></div><div class='opt-text'><b>Continue with Google</b><span>Fast & secure login with Google</span></div><div class='opt-arrow' style='color:#999'>›</div></a>
    <div class='footer-link'>New here? <a href='/signup'><b>Create Account</b></a> &nbsp;•&nbsp; <a href='/forgot-password'><b>Forgot Password?</b></a></div>
    <a href='/'><button class='guestbtn' type='button'>👋 Bina Login ke Continue karo (Guest)</button></a>
    """
    return page("Welcome Back", body, "Log in to continue creating<br>and sharing your clips.")

@app.route("/login-username", methods=["GET","POST"])
def login_username():
    if request.method == "POST":
        login_id = request.form.get("username","").strip()
        pw = request.form.get("password","")
        con = sqlite3.connect(DB)
        con.row_factory = sqlite3.Row
        u = con.execute("SELECT * FROM users WHERE username=? OR phone=?", (login_id, login_id)).fetchone()
        if u and check_password_hash(u["password"], pw):
            # --- GUEST LIBRARY KO ACCOUNT ME SHIFT KARO ---
            guest_id = session.get("guest_id")
            if guest_id:
                con.execute("UPDATE clips SET user_id=?, guest_id=NULL WHERE guest_id=?", (u["id"], guest_id))
                con.commit()
            con.close()
            session["user_id"] = u["id"]
            return redirect("/library")
        con.close()
        return page("Login", "<div class='error'>Wrong Username / Mobile / Password</div><br><center><a href='/login-username'>Try Again</a></center>", "Enter your details")
    return page("Login", """
    <form method='post'>
    <div class='section'><h3>👤 Username / Mobile</h3><p>Welcome back, please login</p><br>
    <input name='username' placeholder='Username ya Mobile' required>
    <div class='pass-box'><input type='password' id='lp' name='password' placeholder='Password' required><button type='button' class='eye' onclick="toggle('lp', this)">👁️</button></div>
    <button>Log In</button>
    </div>
    </form>
    <p><center><a href='/forgot-password'>Forgot Password?</a></center></p>
    <a href='/login'><button class='back' type='button'>⬅ Back</button></a>
    """, "Enter your details to continue")

@app.route("/forgot-password", methods=["GET","POST"])
def forgot_password():
    if request.method == "POST":
        login_id = request.form.get("username","").strip()
        pw = request.form.get("new_password","")
        cpw = request.form.get("confirm_password","")
        if pw != cpw:
            return page("Forgot Password", "<div class='error'>Naya Password aur Confirm Password same nahi hai!</div><br><center><a href='/forgot-password'>Try Again</a></center>", "Reset your password")
        if len(pw) < 8 or not re.search(r'[A-Z]', pw) or not re.search(r'[0-9]', pw):
            return page("Forgot Password", "<div class='error'>Naya Password min 8 ka, 1 Capital + 1 Number chahiye!</div><br><center><a href='/forgot-password'>Try Again</a></center>", "Reset your password")
        con = sqlite3.connect(DB)
        con.row_factory = sqlite3.Row
        u = con.execute("SELECT * FROM users WHERE username=? OR phone=?", (login_id, login_id)).fetchone()
        if not u:
            con.close()
            return page("Forgot Password", "<div class='error'>Ye Username / Mobile mila nahi!</div><br><center><a href='/forgot-password'>Try Again</a></center>", "Reset your password")
        con.execute("UPDATE users SET password=? WHERE id=?", (generate_password_hash(pw), u["id"]))
        con.commit()
        con.close()
        return page("Forgot Password", "<div class='success'>✅ Password badal gaya!</div><br><center><a href='/login-username'>Login Karo →</a></center>", "Reset your password")
    return page("Forgot Password", """
    <form method='post'>
    <div class='section'><h3>🔑 Reset Password</h3><p>Enter your username and new password</p><br>
    <input name='username' placeholder='Username ya Mobile Number' required>
    <div class='pass-box'><input type='password' id='f1' name='new_password' placeholder='New Password' required><button type='button' class='eye' onclick="toggle('f1', this)">👁️</button></div>
    <div class='pass-box'><input type='password' id='f2' name='confirm_password' placeholder='Confirm New Password' required><button type='button' class='eye' onclick="toggle('f2', this)">👁️</button></div>
    <p class='hint'>New Password: Min 8 char, 1 Capital + 1 Number</p>
    <button>Reset Password</button>
    </div>
    </form>
    <a href='/login'><button class='back' type='button'>⬅ Back to Login</button></a>
    """, "Don't worry, you can reset it easily")

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

@app.route("/upload", methods=["POST"])
def upload():
    u = get_user()
    guest_id = get_guest_id()
    f = request.files.get("video")
    if not f: return redirect("/")
    name = secure_filename(f.filename)
    f.save(os.path.join("uploads", name))
    con = sqlite3.connect(DB)
    if u:
        con.execute("INSERT INTO clips (user_id, guest_id, filename) VALUES (?,?,?)", (u["id"], None, name))
    else:
        con.execute("INSERT INTO clips (user_id, guest_id, filename) VALUES (?,?,?)", (None, guest_id, name))
    con.commit()
    con.close()
    return redirect("/library")

@app.route("/library")
def library():
    u = get_user()
    guest_id = get_guest_id()
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    if u:
        clips = con.execute("SELECT * FROM clips WHERE user_id=? ORDER BY id DESC", (u["id"],)).fetchall()
        title = f"My Library"
        subtitle = f"All clips by {u['username']} - Saved in your account ✅"
    else:
        clips = con.execute("SELECT * FROM clips WHERE guest_id=? ORDER BY id DESC", (guest_id,)).fetchall()
        title = "My Library (Guest)"
        subtitle = "Guest Mode - Login karo to ye Library hamesha save ho jayegi"
    con.close()
    if not clips:
        items = "<p><center>Abhi koi clip nahi hai. Upload karo!</center></p><br><center><a href='/'><button type='button'>Upload Karo</button></a></center>"
    else:
        items = "".join([f"<div class='clip'>🎬 {c['filename']}</div>" for c in clips])
        if not u:
            items += "<br><a href='/login'><button type='button'>🔐 Login karke Library Save Karo</button></a>"
    return page(title, items, subtitle)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
