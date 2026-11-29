from flask import Flask, request, session, redirect
import sqlite3, os, uuid

app = Flask(__name__)
app.secret_key = "clickfrenzy-original-123"
os.makedirs("uploads", exist_ok=True)
DB = "clips.db"

def init_db():
    con = sqlite3.connect(DB)
    con.execute("""CREATE TABLE IF NOT EXISTS clips (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        guest_id TEXT,
        title TEXT,
        description TEXT,
        duration TEXT,
        date TEXT,
        category TEXT,
        filename TEXT
    )""")
    con.commit()
    con.close()
init_db()

def get_guest_id():
    # Piche se chalega, user ko dikhega nahi - sabki library alag rahegi
    if "guest_id" not in session:
        session["guest_id"] = "user_" + str(uuid.uuid4())[:8]
        session.permanent = True
    return session["guest_id"]

def page(body, total):
    return f"""
    <html><head><meta name='viewport' content='width=device-width, initial-scale=1'>
    <style>
    *{{font-family:'Segoe UI',Arial,sans-serif;box-sizing:border-box}} body{{background:#0a0a0a;color:white;margin:0;padding:0}}
    .top{{display:flex;justify-content:space-between;align-items:center;padding:12px 30px;border-bottom:1px solid #222;background:#0f0f0f}}
    .logo{{font-size:18px;font-weight:800}} .logo span{{color:#ff2d55}}
    .top a{{color:#aaa;text-decoration:none;margin-left:20px;font-size:14px}} .top a.active{{color:#ffcc00;font-weight:700}}
    .wrap{{max-width:1100px;margin:0 auto;padding:25px 20px}}
    h1{{font-size:28px;margin:0 0 5px 0}} .total{{color:#aaa;font-size:13px;margin-bottom:15px}}
    .search{{width:100%;padding:13px;border-radius:10px;border:1px solid #333;background:#111;color:white;font-size:14px;margin-bottom:15px}}
    .filters{{display:flex;gap:10px;flex-wrap:wrap;margin-bottom:20px}}
    .f{{padding:9px 16px;border-radius:20px;border:none;font-size:13px;font-weight:700;cursor:pointer;color:white}}
    .f-all{{background:#ff2d55}} .f-shorts{{background:#00c2ff}} .f-long{{background:#00c853}} .f-use{{background:#ffcc00;color:#000}} .f-create{{background:#333}}
    .grid{{display:grid;grid-template-columns:1fr 1fr;gap:18px}}
    @media(max-width:700px){{.grid{{grid-template-columns:1fr}}}}
    .card{{background:#1e1e1e;border:1px solid #2c2c2c;border-radius:14px;padding:18px}}
    .card b{{font-size:15px;line-height:1.4;display:block;min-height:42px}}
    .tags{{display:flex;gap:6px;flex-wrap:wrap;margin:10px 0}}
    .tag{{font-size:11px;padding:4px 8px;border-radius:6px;font-weight:700}}
    .tag-blue{{background:#1a3a5a;color:#5ac8ff}} .tag-yellow{{background:#5a4a00;color:#ffcc00}}
    .meta{{font-size:12px;color:#aaa;margin:8px 0}}
    .desc{{font-size:13px;color:#bbb;line-height:1.5;margin:10px 0;min-height:60px}}
    .btns{{display:flex;gap:8px;margin-top:12px}}
    .btn{{padding:8px 16px;border-radius:20px;border:none;font-size:12px;font-weight:700;cursor:pointer}}
    .b-play{{background:#ff2d55;color:white}} .b-down{{background:#00c2ff;color:white}} .b-copy{{background:#eee;color:#333}}
    </style></head><body>
    <div class='top'><div class='logo'>🎬 Clip<span>Frenzy</span> &nbsp; <a href='/'>Video</a> <a href='/'>Live</a> <a href='/library' class='active'>Library</a></div><div><a href='/'>Home</a></div></div>
    <div class='wrap'>
    <h1>Library / History - All Generated Clips</h1>
    <div class='total'>Total Clips: {total} | Clips are stored permanently and remain available after restart</div>
    <form method='get' action='/library'><input class='search' name='q' placeholder='Search by title, moment or tags...'></form>
    <div class='filters'>
      <a href='/library'><button class='f f-all'>All Clips</button></a>
      <a href='/library?filter=shorts'><button class='f f-shorts'>Shorts Only</button></a>
      <a href='/library?filter=long'><button class='f f-long'>Long Form Only</button></a>
      <a href='/library?filter=use'><button class='f f-use'>Use Only</button></a>
      <a href='/'><button class='f f-create'>+ Create New Clip</button></a>
    </div>
    {body}
    </div></body></html>
    """

@app.route("/")
def home():
    get_guest_id()
    # Home pe Create New Clip wala form - jaisa starting me tha
    return page("""
    <div style='background:#161616;padding:25px;border-radius:14px;border:1px solid #2a2a2a'>
    <h2 style='margin:0 0 15px 0'>Create New Clip</h2>
    <form action='/create' method='post'>
    <input name='title' placeholder='Clip Title - jaise Powerful Intro | EXPLORING GTA 6...' style='width:100%;padding:12px;border-radius:8px;border:1px solid #333;background:#111;color:white;margin-bottom:10px' required>
    <input name='description' placeholder='Description...' style='width:100%;padding:12px;border-radius:8px;border:1px solid #333;background:#111;color:white;margin-bottom:10px'>
    <input name='duration' placeholder='Duration - jaise 2160s - 2220s' style='width:100%;padding:12px;border-radius:8px;border:1px solid #333;background:#111;color:white;margin-bottom:10px'>
    <button style='width:100%;padding:13px;background:#ff2d55;color:white;border:none;border-radius:10px;font-weight:700;cursor:pointer'>Generate Clip</button>
    </form></div>
    """, "0")

@app.route("/create", methods=["POST"])
def create():
    gid = get_guest_id()
    title = request.form.get("title","")
    desc = request.form.get("description","")
    dur = request.form.get("duration","")
    con = sqlite3.connect(DB)
    con.execute("INSERT INTO clips (guest_id, title, description, duration, date, category, filename) VALUES (?,?,?,?,?,?,?)", (gid, title, desc, dur, "23 Nov 2026", "Long Form", "clip.mp4"))
    con.commit()
    con.close()
    return redirect("/library")

@app.route("/library")
def library():
    gid = get_guest_id()
    q = request.args.get("q","").lower()
    filt = request.args.get("filter","")
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    # SIRF ISI USER KE CLIPS - YAHI EK CHANGE HAI, BAAKI SAB SAME HAI
    clips = con.execute("SELECT * FROM clips WHERE guest_id=? ORDER BY id DESC", (gid,)).fetchall()
    con.close()
    if q:
        clips = [c for c in clips if q in c["title"].lower() or q in c["description"].lower()]
    if filt == "shorts":
        clips = [c for c in clips if "short" in c["category"].lower()]
    if filt == "long":
        clips = [c for c in clips if "long" in c["category"].lower()]

    if not clips:
        body = "<p style='text-align:center;color:#888;padding:40px'>Abhi koi clip nahi hai.<br>Create New Clip dabake apna pehla clip banao!</p>"
    else:
        cards = ""
        for c in clips:
            cards += f"""
            <div class='card'>
              <b>🔥 {c['title']}</b>
              <div class='tags'><span class='tag tag-blue'>LONG FORM - {c['category']}</span><span class='tag tag-yellow'>Powerful Intro</span></div>
              <div class='meta'>{c['date']} | {c['duration']}</div>
              <div class='desc'>{c['description'] or 'Strong opening moment with high impact. This is the best highlight from the video.'}</div>
              <div class='btns'><button class='btn b-play'>▶ Play</button><button class='btn b-down'>⬇ Download</button><button class='btn b-copy'>Copy Title</button></div>
            </div>
            """
        body = f"<div class='grid'>{cards}</div>"
    return page(body, len(clips))

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
