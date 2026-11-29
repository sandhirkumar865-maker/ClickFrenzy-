from flask import Flask, request, session, redirect
import sqlite3, os, uuid
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = "clickfrenzy-no-login-123"
os.makedirs("uploads", exist_ok=True)
DB = "users.db"

def init_db():
    con = sqlite3.connect(DB)
    con.execute("CREATE TABLE IF NOT EXISTS clips (id INTEGER PRIMARY KEY AUTOINCREMENT, guest_id TEXT, filename TEXT)")
    con.commit()
    con.close()
init_db()

def get_guest_id():
    # Har phone / browser ko ek pakka alag ID de denge
    if "guest_id" not in session:
        session["guest_id"] = "user_" + str(uuid.uuid4())[:8]
        session.permanent = True
    return session["guest_id"]

def page(title, body, subtitle=""):
    return f"""
    <html><head><meta name='viewport' content='width=device-width, initial-scale=1'>
    <style>
    *{{font-family:'Segoe UI',Arial,sans-serif;box-sizing:border-box}} body{{background:#0a0a0a;color:white;margin:0;padding:15px}}
    .box{{max-width:460px;margin:25px auto;background:#161616;padding:28px;border-radius:20px;border:1px solid #2a2a2a}}
    h1{{text-align:center;color:#ff2d55;font-size:32px;margin:10px 0}} h2{{text-align:center;margin:0;font-size:24px}}
    .subtitle{{text-align:center;color:#999;font-size:14px;margin:8px 0 18px 0}}
    input{{width:100%;padding:13px;margin:8px 0;border-radius:10px;border:1px solid #444;background:#111;color:white;font-size:15px}}
    button{{width:100%;padding:13px;background:#ff2d55;color:white;border:none;border-radius:10px;font-size:15px;font-weight:600;cursor:pointer;margin:8px 0}}
    .back{{background:#333}} .nav{{text-align:center;margin-top:20px;color:#777;font-size:13px}} .nav a{{color:#999;text-decoration:none}}
    .clip{{background:#242424;padding:14px;border-radius:12px;margin:10px 0;border:1px solid #333;display:flex;justify-content:space-between;align-items:center}}
    .clip b{{font-size:14px}} .clip span{{font-size:12px;color:#888}}
    .badge{{display:inline-block;background:#ff2d5522;color:#ff7a90;padding:4px 10px;border-radius:20px;font-size:11px;font-weight:700;margin-bottom:10px}}
    .myid{{text-align:center;background:#1f1f1f;border:1px solid #333;padding:10px;border-radius:10px;font-size:13px;color:#aaa;margin-bottom:15px}}
    .myid b{{color:#fff}}
    .empty{{text-align:center;color:#888;padding:30px 0}}
    .del{{background:#333;color:#ff7a90;width:auto;padding:8px 12px;font-size:13px;margin:0}}
    </style>
    </head><body>
    <h1>⚡ ClickFrenzy</h1>
    <div class='box'><div style='text-align:center'><span class='badge'>✦ NO LOGIN NEEDED</span></div><h2>{title}</h2><div class='subtitle'>{subtitle}</div>{body}</div>
    <div class='nav'><a href='/'>Home</a> &nbsp;•&nbsp; <a href='/library'>My Library</a></div>
    </body></html>
    """

@app.route("/")
def home():
    gid = get_guest_id()
    return page("Upload Video", f"""
    <div class='myid'>Teri ID: <b>{gid}</b><br>Ye Library sirf teri hai, kisi aur ko nahi dikhegi ✅</div>
    <form action='/upload' method='post' enctype='multipart/form-data'>
    <input type='file' name='video' required>
    <button>Upload Video</button>
    </form>
    <br><center><a href='/library' style='color:#ff7a90;text-decoration:none'><b>📁 My Library Dekho →</b></a></center>
    """, "Bina Login ke Upload karo,<br>teri Library automatic alag rahegi.")

@app.route("/upload", methods=["POST"])
def upload():
    gid = get_guest_id()
    f = request.files.get("video")
    if not f or f.filename == "": return redirect("/")
    name = secure_filename(f.filename)
    # Same naam ki file dobara aaye to overwrite na ho
    if os.path.exists(os.path.join("uploads", name)):
        name = str(uuid.uuid4())[:4] + "_" + name
    f.save(os.path.join("uploads", name))
    con = sqlite3.connect(DB)
    con.execute("INSERT INTO clips (guest_id, filename) VALUES (?,?)", (gid, name))
    con.commit()
    con.close()
    return redirect("/library")

@app.route("/library")
def library():
    gid = get_guest_id()
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    clips = con.execute("SELECT * FROM clips WHERE guest_id=? ORDER BY id DESC", (gid,)).fetchall()
    con.close()
    if not clips:
        items = "<div class='empty'>🎬<br><br>Abhi koi clip nahi hai.<br>Upload karo, yahi dikhega!</div><br><a href='/'><button>Upload Karo</button></a>"
    else:
        items = f"<p style='text-align:center;color:#aaa;font-size:13px'>Total {len(clips)} clips - Sirf teri Library</p>"
        for c in clips:
            items += f"<div class='clip'><div><b>🎬 {c['filename']}</b><br><span>Clip #{c['id']}</span></div><a href='/delete/{c['id']}'><button class='del' type='button'>Delete</button></a></div>"
        items += "<br><a href='/'><button>➕ Aur Upload Karo</button></a>"
    return page("My Library", items, f"Teri ID: {gid}")

@app.route("/delete/<int>:cid")
def delete_clip(cid):
    gid = get_guest_id()
    con = sqlite3.connect(DB)
    row = con.execute("SELECT * FROM clips WHERE id=? AND guest_id=?", (cid, gid)).fetchone()
    if row:
        try: os.remove(os.path.join("uploads", row[1]))
        except: pass
        con.execute("DELETE FROM clips WHERE id=?", (cid,))
        con.commit()
    con.close()
    return redirect("/library")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
