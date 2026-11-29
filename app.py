# ClipFrenzy PRO - With Login + Separate Library For Every User - FIXED

import os, sqlite3, uuid
from flask import Flask, render_template_string, request, redirect, url_for, session, send_from_directory, flash
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = "clickfrenzy-secret-key-12345"
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 500 * 1024 * 1024
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs('static/clips', exist_ok=True)

DB = 'users.db'

def init_db():
    con = sqlite3.connect(DB)
    con.execute('CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, username TEXT UNIQUE, password TEXT)')
    con.execute('CREATE TABLE IF NOT EXISTS clips (id INTEGER PRIMARY KEY, user_id INTEGER, filename TEXT, original TEXT)')
    con.commit()
    con.close()

# Sirf DB banate hai, yaha session use NAHI karte - yahi pehle wali galti thi
init_db()

def get_db():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con

def current_user():
    # Ye function sirf request ke andar hi chalega
    uid = session.get('user_id')
    if not uid:
        return None
    con = get_db()
    user = con.execute('SELECT * FROM users WHERE id=?', (uid,)).fetchone()
    con.close()
    return user

BASE = """
<!DOCTYPE html><html><head><meta name="viewport" content="width=device-width, initial-scale=1">
<title>ClickFrenzy</title>
<style>body{font-family:Arial;background:#0f0f0f;color:white;padding:20px} a{color:#00d4ff} input,button{padding:10px;margin:5px;border-radius:8px;border:none} button{background:#00d4ff;font-weight:bold} .box{background:#1e1e1e;padding:20px;border-radius:12px;max-width:500px;margin:auto}</style>
</head><body><div class="box">
<h1>🎬 ClickFrenzy</h1>
{% if user %} <p>Hi, {{user['username']}} | <a href="/logout">Logout</a> | <a href="/library">My Clips</a></p> {% endif %}
%s
</div></body></html>
"""

@app.route('/')
def home():
    user = current_user()
    if not user:
        return redirect(url_for('login'))
    body = f"<h2>Welcome {user['username']}</h2><p><a href='/library'>📚 My Library</a></p><form action='/upload' method='post' enctype='multipart/form-data'><input type='file' name='video' required><br><button>Upload & Generate Clips</button></form>"
    return render_template_string(BASE % body, user=user)

@app.route('/signup', methods=['GET','POST'])
def signup():
    if request.method == 'POST':
        u = request.form.get('username','').strip()
        p = request.form.get('password','')
        if not u or not p:
            flash('Fill all fields')
            return redirect(url_for('signup'))
        con = get_db()
        try:
            con.execute('INSERT INTO users (username,password) VALUES (?,?)', (u, generate_password_hash(p)))
            con.commit()
            con.close()
        except:
            con.close()
            flash('Username already taken')
            return redirect(url_for('signup'))
        return redirect(url_for('login'))
    body = "<h2>Signup</h2><form method='post'><input name='username' placeholder='Username'><br><input type='password' name='password' placeholder='Password'><br><button>Signup</button></form><p>Already have account? <a href='/login'>Login</a></p>"
    return render_template_string(BASE % body, user=None)

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        u = request.form.get('username','').strip()
        p = request.form.get('password','')
        con = get_db()
        user = con.execute('SELECT * FROM users WHERE username=?', (u,)).fetchone()
        con.close()
        if user and check_password_hash(user['password'], p):
            session['user_id'] = user['id']
            return redirect(url_for('home'))
        flash('Wrong username/password')
        return redirect(url_for('login'))
    body = "<h2>Login</h2><form method='post'><input name='username' placeholder='Username'><br><input type='password' name='password' placeholder='Password'><br><button>Login</button></form><p>New user? <a href='/signup'>Signup</a></p>"
    return render_template_string(BASE % body, user=None)

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/upload', methods=['POST'])
def upload():
    user = current_user()
    if not user:
        return redirect(url_for('login'))
    f = request.files.get('video')
    if not f:
        return redirect(url_for('home'))
    name = secure_filename(f.filename)
    f.save(os.path.join(app.config['UPLOAD_FOLDER'], name))
    con = get_db()
    con.execute('INSERT INTO clips (user_id, filename, original) VALUES (?,?,?)', (user['id'], name, name))
    con.commit()
    con.close()
    return redirect(url_for('library'))

@app.route('/library')
def library():
    user = current_user()
    if not user:
        return redirect(url_for('login'))
    con = get_db()
    clips = con.execute('SELECT * FROM clips WHERE user_id=? ORDER BY id DESC', (user['id'],)).fetchall()
    con.close()
    items = "".join([f"<p>🎥 {c['filename']}</p>" for c in clips]) or "<p>No clips yet. Upload one!</p>"
    body = f"<h2>My Clips - Only Yours</h2>{items}<p><a href='/'>⬅ Back to Upload</a></p>"
    return render_template_string(BASE % body, user=user)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=10000)
