# ClipFrenzy PRO - With Login + Separate Library For Every User
# HOME: http://127.0.0.1:5000 | VIDEO: /video | LIVE: /live | LIBRARY: /library
import os, subprocess, json, re, threading, shutil, urllib.request, webbrowser, time, glob
from flask import Flask, render_template_string, request, jsonify, send_from_directory, session, redirect, url_for
from werkzeug.security import generate_password_hash, check_password_hash

base = os.path.dirname(os.path.abspath(__file__))
temp_dir = os.path.join(base, "TEMP_CLIPS")
seg_dir = os.path.join(temp_dir, "SEGMENTS")
os.makedirs(temp_dir, exist_ok=True); os.makedirs(seg_dir, exist_ok=True)
DOWNLOADS = os.path.join(os.path.expanduser("~"), "Downloads", "ClipFrenzy")
os.makedirs(DOWNLOADS, exist_ok=True)

app = Flask(__name__)
app.secret_key = "clipfrenzy-secret-12345-change-this"
USERS_FILE = os.path.join(base, "users.json")

# ---------- USER + LIBRARY SYSTEM (NEW) ----------
def get_user():
    return session.get("user")

def get_library_file():
    user = get_user()
    if not user:
        return os.path.join(base, "library.json")
    safe = user.replace("@","_at_").replace(".","_").replace("/","_")
    return os.path.join(base, f"library_{safe}.json")

def load_users():
    if os.path.exists(USERS_FILE):
        try:
            with open(USERS_FILE, "r") as f:
                return json.load(f)
        except:
            return {}
    return {}

def save_users(users):
    with open(USERS_FILE, "w") as f:
        json.dump(users, f, indent=2)

def load_library():
    f = get_library_file()
    if os.path.exists(f):
        try:
            with open(f, "r", encoding="utf-8") as file:
                return json.load(file)
        except:
            return []
    return []

def save_library():
    try:
        with open(get_library_file(), "w", encoding="utf-8") as f:
            json.dump(library_clips, f, ensure_ascii=False, indent=2)
    except:
        pass

library_clips = load_library()

def need_login():
    if "user" not in session:
        return True
    return False

# ---------- DEVELOPER INFO ----------
DEVELOPER = {
    "name": "Raushan Kumar",
    "title": "Founder & Lead Developer - ClipFrenzy | Computer Science & Engineering, NSIT",
    "bio": "Computer Science & Engineering student at Netaji Subhas Institute of Technology (NSIT) and founder of ClipFrenzy & GTA6 Frenzy Official. ClipFrenzy is built to automatically detect high-engagement moments from YouTube videos and live streams and convert them into optimized Shorts and long-form clips.",
    "college": "Netaji Subhas Institute of Technology (NSIT)",
    "college_short": "NSIT",
    "branch": "Computer Science & Engineering (CSE)",
    "year": "1st Year",
    "photo": "developer.jpg",
    "youtube": "https://youtube.com/@gta6frenzy-official?si=2LHmdjBQJjWAfrU2",
    "youtube_name": "@gta6frenzy-official",
    "instagram": "https://www.instagram.com/__mr_king_94_?bqrl=d2l4cDA3ZHEwdHo2",
    "instagram_name": "@__mr_king_94_",
    "email": "sandhirkumar865@gmail.com",
    "city": "Patna, Bihar, India",
    "tagline": "Engineered by Raushan Kumar | NSIT | GTA6 Frenzy Official",
}

def find_photo():
    for f in glob.glob(os.path.join(base, "developer*")):
        return f
    for pat in ["*.jpg", "*.png", "*.jpeg", "*.webp"]:
        lst = glob.glob(os.path.join(base, pat))
        if lst:
            return lst[0]
    return ""

def dev_card():
    found = find_photo()
    if found:
        photo_html = '<img src="/developer-photo" style="width:110px;height:110px;border-radius:50%;object-fit:cover;border:3px solid #ff0000">'
    else:
        photo_html = '<div style="width:110px;height:110px;border-radius:50%;background:#ff0000;display:flex;align-items:center;justify-content:center;font-size:50px;margin:0 auto">👨‍💻</div>'
    return f"""
    <div style="background:linear-gradient(135deg,#1a0000,#0f0f0f);border:1px solid #303030;border-radius:16px;padding:28px;margin-top:32px;text-align:center">
    <h2 style="color:#ff0000;margin-bottom:4px;letter-spacing:1px">DEVELOPER</h2>
    {photo_html}
    <h2 style="margin-top:14px">{DEVELOPER["name"]}</h2>
    <p style="color:#3ea6ff;font-weight:700">{DEVELOPER["title"]}</p>
    <p style="background:#ff0000;color:#fff;display:inline-block;padding:6px 16px;border-radius:20px;font-weight:800;font-size:13px;margin-top:10px">🎓 {DEVELOPER["college"]}</p>
    <p style="background:#272727;color:#fff;display:inline-block;padding:6px 16px;border-radius:20px;font-weight:700;font-size:13px;margin-top:8px;margin-left:6px">▶️ {DEVELOPER["youtube_name"]} &nbsp; | &nbsp; 📸 {DEVELOPER["instagram_name"]}</p>
    <p style="color:#aaa;font-size:14px;line-height:1.7;max-width:620px;margin:12px auto">{DEVELOPER["bio"]}</p>
    <p style="color:#aaa;font-size:13px">📍 {DEVELOPER["city"]} &nbsp; | &nbsp; 🎓 {DEVELOPER["college_short"]} - {DEVELOPER["branch"]} &nbsp; | &nbsp; 📧 {DEVELOPER["email"]}</p>
    <div style="display:flex;gap:10px;justify-content:center;flex-wrap:wrap;margin-top:18px">
    <a href="{DEVELOPER["youtube"]}" target="_blank" style="background:#ff0000;color:#fff;padding:11px 22px;border-radius:25px;text-decoration:none;font-weight:700">▶️ YouTube - GTA6 Frenzy</a>
    <a href="{DEVELOPER["instagram"]}" target="_blank" style="background:#E1306C;color:#fff;padding:11px 22px;border-radius:25px;text-decoration:none;font-weight:700">📸 Instagram</a>
    <a href="mailto:{DEVELOPER["email"]}" style="background:#272727;color:#fff;padding:11px 22px;border-radius:25px;text-decoration:none;font-weight:700">📧 Contact</a>
    </div>
    <p style="color:#666;font-size:12px;margin-top:18px">{DEVELOPER["tagline"]} | © 2026 ClipFrenzy. All rights reserved.</p>
    </div>
    """

@app.route("/developer-photo")
def developer_photo():
    f = find_photo()
    if f:
        return send_from_directory(base, os.path.basename(f))
    return "Photo not found", 404

# ---------- LOGIN / SIGNUP / LOGOUT ----------
LOGIN_STYLE = """
<style>*{margin:0;padding:0;box-sizing:border-box;font-family:'Segoe UI',Arial}body{background:#0f0f0f;color:#fff}
.box{max-width:380px;margin:60px auto;background:#1f1f1f;padding:28px;border-radius:16px;border:1px solid #303030}
h2{text-align:center;margin-bottom:6px} p{text-align:center;color:#aaa;font-size:13px;margin-bottom:18px}
input{width:100%;background:#121212;border:1px solid #303030;color:#fff;padding:13px;border-radius:10px;margin-top:8px;outline:none}
button{width:100%;padding:13px;background:#ff0000;color:#fff;border:0;border-radius:25px;font-weight:800;margin-top:16px;cursor:pointer;font-size:15px}
a{color:#3ea6ff;text-decoration:none}.err{background:#3a0000;border:1px solid red;padding:10px;border-radius:10px;text-align:center;margin-bottom:12px}
.logo{text-align:center;font-size:28px;font-weight:900;margin-bottom:14px}.logo span{color:#ff0000}</style>
"""

@app.route("/login", methods=["GET", "POST"])
def login():
    err = ""
    if request.method == "POST":
        users = load_users()
        email = request.form.get("email","").strip().lower()
        password = request.form.get("password","")
        if email in users and check_password_hash(users[email]["password"], password):
            session["user"] = email
            global library_clips
            library_clips = load_library()
            return redirect("/video")
        err = "Wrong Email / Password"
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Login - ClipFrenzy</title>{LOGIN_STYLE}</head><body>
    <div class="box"><div class="logo">▶️ <span>Clip</span>Frenzy</div><h2>Login</h2><p>Login karo, apne clips dekho</p>
    {'<div class="err">'+err+'</div>' if err else ''}
    <form method="POST"><input name="email" placeholder="Email" required><input type="password" name="password" placeholder="Password" required><button>Login</button></form>
    <p style="margin-top:14px">New ho? <a href="/signup">Signup karo</a></p></div></body></html>"""

@app.route("/signup", methods=["GET", "POST"])
def signup():
    err = ""
    if request.method == "POST":
        users = load_users()
        email = request.form.get("email","").strip().lower()
        password = request.form.get("password","")
        if not email or not password:
            err = "Email aur Password dono bharo"
        elif email in users:
            err = "Ye email pehle se hai. Login karo."
        else:
            users[email] = {"password": generate_password_hash(password)}
            save_users(users)
            session["user"] = email
            global library_clips
            library_clips = load_library()
            return redirect("/video")
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Signup - ClipFrenzy</title>{LOGIN_STYLE}</head><body>
    <div class="box"><div class="logo">▶️ <span>Clip</span>Frenzy</div><h2>Signup</h2><p>Naya account banao - Free</p>
    {'<div class="err">'+err+'</div>' if err else ''}
    <form method="POST"><input name="email" placeholder="Email" required><input type="password" name="password" placeholder="Password (min 4)" required><button>Signup</button></form>
    <p style="margin-top:14px">Pehle se account hai? <a href="/login">Login</a></p></div></body></html>"""

@app.route("/logout")
def logout():
    session.pop("user", None)
    global library_clips
    library_clips = []
    return redirect("/login")

# ---------- MAIN APP VARIABLES ----------
video_clips = []
live_clips = []
video_status = {"text": "Ready", "pct": 0, "done": False, "running": False, "start_time": 0}
live_status = {"text": "Ready", "pct": 0, "done": False, "running": False, "start_time": 0, "chat_speed": "Normal"}
video_stop = False
live_stop = False
video_long_buffer = []
live_long_buffer = []

def get_volume(full, s=0, e=60):
    cmd = ["ffmpeg", "-ss", str(s), "-t", str(e-s), "-i", full, "-af", "volumedetect", "-vn", "-sn", "-dn", "-f", "null", "NUL"]
    r = subprocess.run(cmd, capture_output=True, text=True)
    m = re.search(r"mean_volume:\s*(-?[\d\.]+)", r.stderr)
    return float(m.group(1)) if m else -999

def make_thumb(video_path, out_path):
    subprocess.run(["ffmpeg", "-y", "-ss", "1", "-i", video_path, "-vframes", "1", "-vf", "scale=640:360", out_path], capture_output=True)
    return out_path if os.path.exists(out_path) else ""

def make_moment_meta(full_title, tags, s, e, i, vol, duration, is_live=False, is_hot=False):
    pct_pos = (s / max(1, duration)) * 100
    live_pre = "LIVE - " if is_live else ""
    if is_hot:
        moment, moment_hi, mtags, emoji = "High Engagement Moment", "High viewer engagement detected in this segment.", ["high engagement", "viral", "trending"], "🔥"
    elif pct_pos < 15:
        moment, moment_hi, mtags, emoji = "Powerful Intro", "Strong opening moment with high impact.", ["intro", "powerful intro"], "🔥"
    elif pct_pos < 35:
        moment, moment_hi, mtags, emoji = "Entertainment Peak", "Highest entertainment value in this segment.", ["entertainment", "funny", "highlights"], "😂"
    elif pct_pos < 55:
        moment, moment_hi, mtags, emoji = "Action Peak", "Peak action and turning point of the video.", ["action", "twist", "highlights"], "⚡"
    elif pct_pos < 75:
        moment, moment_hi, mtags, emoji = "Emotional Highlight", "Emotionally powerful scene.", ["emotional", "highlight"], "❤️"
    elif pct_pos < 90:
        moment, moment_hi, mtags, emoji = "Climax Moment", "Climax segment - Major turning point.", ["climax", "highlight"], "😱"
    else:
        moment, moment_hi, mtags, emoji = "Epic Finale", "Strong closing moment.", ["finale", "ending"], "🏆"
    if is_live:
        mtags += ["live", "live stream", "live highlights"]
    clean = full_title.replace(" | ", " - ").strip()[:50]
    title = live_pre + emoji + " " + moment + " | " + clean + " | Best Clip " + str(i) + " (" + str(s) + "-" + str(e) + "s)"
    desc = moment_hi + " Timestamp: " + str(s) + "s to " + str(e) + "s. " + ("This is the best highlight from the live stream." if is_live else "This is the best highlight from the video.") + " Original: " + full_title + ". Like, Share & Subscribe for more. #Shorts #Viral #Trending"
    uniq = list(dict.fromkeys(tags[:4] + mtags + ["best " + str(i), moment.lower()]))
    return title, desc, uniq, moment

def add_to_library(clip_dict):
    global library_clips
    # reload to avoid mixing users
    library_clips = load_library()
    for c in library_clips:
        if c.get("file") == clip_dict.get("file"):
            return clip_dict.get("date","")
    clip_dict["date"] = time.strftime("%d %b %Y, %H:%M")
    clip_dict["owner"] = get_user()
    library_clips.insert(0, clip_dict)
    save_library()

def get_html(mode):
    is_live = (mode == "live")
    if is_live:
        title_txt = "Live Stream Clipper - Best Moment Detection"
        sub_txt = "Paste your live stream URL. ClipFrenzy analyzes audio intensity and viewer growth to extract only high-engagement moments. Low-engagement segments are automatically skipped."
        btn_txt = "Start Live Processing"
        api_pre = "/live"
        other_link = "/video"
        other_txt = "Go to Video Clipper"
        default_url = "https://www.youtube.com/live/ze4SNGHLuCw"
        active_live = "active"
        active_video = "inactive"
    else:
        title_txt = "Video Clipper - Best Moment Detection"
        sub_txt = "Paste your video URL. ClipFrenzy scans the entire video and extracts only the best moments. No boring segments - Only high-impact clips."
        btn_txt = "Generate Best Clips (Video)"
        api_pre = "/video"
        other_link = "/live"
        other_txt = "Go to Live Clipper"
        default_url = "https://www.youtube.com/watch?v=aqz-KE-bpKQ"
        active_live = "inactive"
        active_video = "active"
    html = """<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>ClipFrenzy - Best Moment Detection</title>
    <style>*{margin:0;padding:0;box-sizing:border-box;font-family:'Segoe UI',Arial,sans-serif}body{background:#0f0f0f;color:#fff}
    nav{position:sticky;top:0;z-index:99;background:#000;display:flex;align-items:center;gap:16px;padding:12px 20px}.logo{font-size:24px;font-weight:900}.logo span{color:#ff0000}.pro{background:#ff0000;font-size:11px;padding:3px 7px;border-radius:4px;margin-left:6px}
    .live-dot{width:12px;height:12px;background:#ff0000;border-radius:50%;display:inline-block;animation:blink 1s infinite}@keyframes blink{50%{opacity:.2}}
    .wrap{max-width:1200px;margin:0 auto;padding:20px}.hero{background:linear-gradient(135deg,#1a0000,#0f0f0f);border:1px solid #303030;border-radius:16px;padding:24px}.hero h1{font-size:28px}.hero p{color:#aaa;margin:8px 0 16px;line-height:1.6}.hero textarea{width:100%;background:#121212;border:1px solid #303030;border-radius:12px;color:#fff;padding:14px;font-size:15px;outline:none;resize:none}
    .row{display:flex;gap:12px;align-items:center;margin-top:14px;flex-wrap:wrap}.row input{width:60px;background:#121212;border:1px solid #303030;color:#fff;padding:10px;border-radius:8px;text-align:center;font-weight:700}
    .btn{background:#ff0000;color:#fff;border:0;padding:13px 28px;border-radius:25px;font-weight:800;font-size:15px;cursor:pointer}.btn.blue{background:#3ea6ff}.btn.green{background:#00c853}.btn.gray{background:#272727}.btn.orange{background:#FF6D00}
    .progress{height:10px;background:#272727;border-radius:10px;overflow:hidden;margin-top:14px}.bar{height:100%;background:#00c853;width:0%;transition:.3s}#status{margin-top:8px;color:#aaa;font-size:13px}
    .live-panel{background:#1f1f1f;border:2px solid #ff0000;border-radius:16px;padding:16px;margin-top:16px;display:none}
    .player{background:#1f1f1f;border:1px solid #303030;border-radius:16px;overflow:hidden;margin-top:20px}.player video{width:100%;max-height:520px;background:#000;display:block}.pinfo{padding:18px}.pinfo h2{font-size:20px}.tags{color:#ffd600;font-weight:700;margin:10px 0;font-size:13px}.desc{color:#aaa;font-size:14px;line-height:1.6}.controls{display:flex;gap:10px;margin-top:14px;flex-wrap:wrap}
    .grid{display:grid;grid-template-columns:1fr 1fr;gap:18px;margin-top:24px}@media(max-width:700px){.grid{grid-template-columns:1fr}}
    .card{background:#1f1f1f;border:1px solid #303030;border-radius:16px;overflow:hidden;cursor:pointer}.card:hover{transform:translateY(-3px);border-color:#555}.card img{width:100%;height:200px;object-fit:cover;display:block;background:#000}.card-body{padding:14px}.card-body h3{font-size:16px;min-height:52px}
    .badge{display:inline-block;padding:4px 10px;border-radius:20px;font-size:12px;font-weight:800;margin:8px 0}.shorts{background:#ff0000}.long{background:#3ea6ff}.moment-badge{display:inline-block;background:#FF6D00;padding:4px 10px;border-radius:20px;font-size:12px;font-weight:800;margin:8px 0 8px 6px}.live-badge{display:inline-block;background:#ff0000;padding:4px 10px;border-radius:20px;font-size:12px;font-weight:800;margin:8px 0 8px 6px}.hot-badge{display:inline-block;background:#FFD600;color:#000;padding:4px 10px;border-radius:20px;font-size:12px;font-weight:800;margin:8px 0 8px 6px}
    .ctags{color:#ffd600;font-size:12px;font-weight:700;margin:6px 0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.cdesc{color:#aaa;font-size:13px;height:60px;overflow:hidden}.cbtns{display:flex;gap:8px;margin-top:12px;flex-wrap:wrap}.cbtns button{border:0;padding:9px 14px;border-radius:20px;font-weight:700;cursor:pointer;color:#fff;font-size:13px}
    .empty{text-align:center;padding:50px;color:#aaa}.empty div{font-size:60px}
    .thumb-wrap{position:relative}.thumb-wrap span{position:absolute;bottom:8px;right:8px;background:#000;padding:3px 8px;border-radius:6px;font-size:12px;font-weight:700}
    .topbar{display:flex;gap:10px;margin-bottom:16px;flex-wrap:wrap}.topbar a{padding:12px 20px;border-radius:25px;font-weight:800;text-decoration:none;color:#fff}.topbar a.active{background:#ff0000}.topbar a.inactive{background:#272727}
    .nolimit{background:#00c853;color:#fff;padding:6px 14px;border-radius:20px;font-weight:800;font-size:13px;display:inline-block;margin-top:8px}
    .filter-box{background:#272727;border-radius:12px;padding:14px;margin-top:12px}.filter-box label{font-size:13px;color:#aaa}.filter-box select{background:#121212;color:#fff;border:1px solid #444;padding:8px;border-radius:8px;margin-left:8px}
    .bg-note{background:#003300;border:1px solid #00c853;border-radius:10px;padding:10px;margin-top:12px;font-size:13px;color:#90EE90}
    </style></head><body>
    <nav><div class="logo">▶️ <span>Clip</span>Frenzy<span class="pro">PRO</span></div><a href="/video" style="color:#aaa;text-decoration:none">Video</a><a href="/live" style="color:#aaa;text-decoration:none">Live</a><a href="/library" style="color:#FFD600;text-decoration:none;font-weight:800">Library</a><div style="margin-left:auto"><span style="color:#aaa;font-size:13px">__USER__</span> &nbsp; <a href="/logout" style="color:#fff;background:#333;padding:8px 14px;border-radius:20px;text-decoration:none;font-size:13px">Logout</a></div></nav>
    <div class="wrap"><div class="topbar"><a href="/video" class="__ACTIVE_VIDEO__">Video Clipper</a><a href="/live" class="__ACTIVE_LIVE__">Live Clipper</a><a href="/library" class="inactive">Library / History</a><a href="/" class="inactive">Home</a></div>
    <div class="hero"><h1>__TITLE__</h1><p>__SUB__<br><b>Shorts - 60 Sec Best Moment - Full Screen 9:16</b> &nbsp; | &nbsp; <b>Long Form - 5 Min Best Moments</b><br>Each clip includes: <b>Unique Title + Optimized Tags + Description + Custom Thumbnail</b></p><span class="nolimit">Best Moment Detection Active - Low Engagement Segments Skipped</span><div class="bg-note">Background Processing Enabled - Navigation will not interrupt processing. Processing stops only when you click <b>Stop Processing</b>.</div><br>
    <textarea id="url" rows="2">__URL__</textarea>
    <div class="filter-box"><label>Detection Sensitivity</label><select id="sens"><option value="low">High Precision - Only Peak Moments (Fewer Clips)</option><option value="medium" selected>Balanced - Recommended</option><option value="high">High Recall - More Clips Including Moderate Moments</option></select></div>
    <div class="row"><button class="btn" id="make" onclick="startClips()">__BTN__</button><button class="btn gray" id="stopBtn" onclick="stopClips()" style="display:none">Stop Processing</button><button class="btn blue" onclick="window.open('__OTHER_LINK__','_blank')">__OTHER_TXT__ (New Tab)</button><button class="btn orange" onclick="window.open('/library','_blank')">View Library</button></div>
    <div class="progress"><div class="bar" id="bar"></div></div><div id="status">Ready - Best Moment Detection Enabled</div>
    <div class="live-panel" id="livePanel"><h3 style="color:#ff0000"><span class="live-dot"></span> Processing - Detecting Best Moments...</h3><p id="liveInfo" style="color:#aaa;margin:8px 0">Processing...</p><p id="liveStats" style="font-weight:700">Time: 0 min | Best Clips: 0 | Skipped: 0 | High Engagement: 0</p></div></div>
    <div class="player"><video id="mainVideo" controls src=""></video><div class="pinfo"><div style="color:#00c853;font-weight:800;font-size:13px">NOW PLAYING - BEST MOMENT CLIPS</div><h2 id="pTitle">Title will appear here</h2><div style="margin:8px 0"><img id="pThumb" src="" style="width:100%;max-height:200px;object-fit:cover;border-radius:12px;display:none"></div><div class="tags" id="pTags">Tags will appear here</div><div class="desc" id="pDesc">Description will appear here...</div><div class="controls"><button class="btn green" onclick="document.getElementById('mainVideo').play()">Play</button><button class="btn gray" onclick="document.getElementById('mainVideo').pause()">Pause</button><button class="btn blue" id="dlBtn">Download</button><button class="btn gray" onclick="copyTitle()">Copy Title</button><button class="btn gray" onclick="copyDesc()">Copy Description</button><button class="btn gray" onclick="copyTags()">Copy Tags</button></div></div></div>
    <h2 style="margin-top:28px">Best Moment Clips - Shorts 60s Full Screen + Long Form 5 Min</h2><p style="color:#aaa;font-size:13px">Low-engagement segments are skipped. Only high-impact moments are converted to clips. All clips are also saved in <a href="/library" style="color:#FFD600">Library</a>.</p><div class="grid" id="grid"><div class="empty"><div>🎬</div><br>No best clips yet - Clips will appear automatically when a best moment is detected.</div></div>
    __DEV_CARD__ </div>
    <script> let clips=[], selected=null, timer=null; const API = "__API__"; const BTN_TXT = "__BTN__";
    function startPolling(){ if(timer) clearInterval(timer); document.getElementById('livePanel').style.display='block'; document.getElementById('stopBtn').style.display='inline-block'; let b=document.getElementById('make'); b.disabled=true; b.innerText='Processing in Background... (Click Stop Processing to stop)'; timer=setInterval(async()=>{ await loadClips(false); let r=await fetch(API+'/status'); let s=await r.json(); document.getElementById('liveInfo').innerText=s.text; document.getElementById('bar').style.width=s.pct+'%'; document.getElementById('status').innerText=s.text + ' | Running in background'; document.getElementById('liveStats').innerText='Time: '+s.minutes+' min | Best Clips: '+s.clips+' | Skipped: '+s.skipped+' | High Engagement: '+s.hot; if(!s.running){ clearInterval(timer); timer=null; document.getElementById('make').disabled=false; document.getElementById('make').innerText=BTN_TXT; document.getElementById('stopBtn').style.display='none'; } },4000); }
    async function startClips(){ await fetch(API+'/start',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({url:document.getElementById('url').value,sens:document.getElementById('sens').value})}); startPolling(); alert('Processing started in background.'); }
    async function stopClips(){ await fetch(API+'/stop',{method:'POST'}); if(timer) clearInterval(timer); timer=null; document.getElementById('make').disabled=false; document.getElementById('make').innerText=BTN_TXT; document.getElementById('stopBtn').style.display='none'; document.getElementById('livePanel').style.display='none'; alert('Processing stopped.'); }
    async function checkIfAlreadyRunning(){ try{ let r=await fetch(API+'/status'); let s=await r.json(); if(s.running){ startPolling(); } }catch(e){} }
    async function loadClips(auto=true){let r=await fetch(API+'/clips');let nc=await r.json();clips=nc;let g=document.getElementById('grid');g.innerHTML='';if(!clips.length){g.innerHTML='<div class="empty"><div>🎬</div><br>No best clips yet.</div>';return;}clips.forEach((c,i)=>{let d=document.createElement('div');d.className='card';let badgeClass=c.type.includes('SHORTS')?'shorts':'long';let liveBadge=c.is_live?'<span class="live-badge">LIVE</span>':'';let hotBadge=c.is_hot?'<span class="hot-badge">HIGH ENGAGEMENT</span>':'';d.innerHTML='<div class="thumb-wrap"><img src="/thumb/'+c.thumb+'"><span>'+c.time+'</span></div><div class="card-body"><h3>'+c.name+'</h3><span class="badge '+badgeClass+'">'+c.type+'</span><span class="moment-badge">'+c.moment+'</span>'+liveBadge+hotBadge+'<div class="ctags">'+c.tags.slice(0,5).join(', ')+'</div><div class="cdesc">'+c.desc.slice(0,150)+'...</div><div class="cbtns"><button style="background:#ff0000" onclick="event.stopPropagation();play('+i+')">Play</button><button style="background:#3ea6ff" onclick="event.stopPropagation();downloadClip('+i+')">Download</button><button style="background:#333" onclick="event.stopPropagation();copyText(\\''+c.full_title.replace(/'/g,'')+'\\')">Copy Title</button></div></div>';d.onclick=()=>play(i);g.appendChild(d);});}
    function play(i){selected=clips[i];let v=document.getElementById('mainVideo');v.src='/video/'+selected.file;v.play();document.getElementById('pTitle').innerText=selected.full_title;document.getElementById('pTags').innerText=selected.tags.join(' • ');document.getElementById('pDesc').innerText=selected.desc;let th=document.getElementById('pThumb');th.src='/thumb/'+selected.thumb;th.style.display='block';document.getElementById('dlBtn').onclick=()=>downloadClip(i);window.scrollTo({top:0,behavior:'smooth'});}
    function downloadClip(i){window.open('/download/'+clips[i].file,'_blank');}
    function copyTitle(){if(selected)navigator.clipboard.writeText(selected.full_title);alert('Title copied!');}
    function copyDesc(){if(selected)navigator.clipboard.writeText(selected.desc);alert('Description copied!');}
    function copyTags(){if(selected)navigator.clipboard.writeText(selected.tags.join(', '));alert('Tags copied!');}
    function copyText(t){navigator.clipboard.writeText(t);alert('Title copied!');}
    loadClips(); checkIfAlreadyRunning(); setInterval(loadClips,8000); </script></body></html> """
    html = html.replace("__TITLE__", title_txt).replace("__SUB__", sub_txt).replace("__BTN__", btn_txt).replace("__API__", api_pre).replace("__OTHER_LINK__", other_link).replace("__OTHER_TXT__", other_txt).replace("__URL__", default_url).replace("__ACTIVE_VIDEO__", active_video).replace("__ACTIVE_LIVE__", active_live).replace("__DEV_CARD__", dev_card()).replace("__USER__", get_user() or "")
    return html

def get_library_html():
    # hamesha current user ki file se load karo
    cur = load_library()
    cards = ""
    if not cur:
        cards = '<div style="text-align:center;padding:60px;color:#aaa"><div style="font-size:60px">📚</div><br>Library is empty - Generate your first clip, it will appear here.</div>'
    else:
        for c in cur:
            thumb = c.get("thumb", "")
            badge = "shorts" if "SHORTS" in c.get("type","") else "long"
            live_b = '<span style="background:#ff0000;padding:4px 10px;border-radius:20px;font-size:12px;font-weight:800;margin-left:6px">LIVE</span>' if c.get("is_live") else ""
            hot_b = '<span style="background:#FFD600;color:#000;padding:4px 10px;border-radius:20px;font-size:12px;font-weight:800;margin-left:6px">HIGH ENGAGEMENT</span>' if c.get("is_hot") else ""
            cards += f"""
            <div style="background:#1f1f1f;border:1px solid #303030;border-radius:16px;overflow:hidden">
            <img src="/thumb/{thumb}" style="width:100%;height:200px;object-fit:cover;background:#000" onerror="this.style.display='none'">
            <div style="padding:14px"><h3 style="font-size:16px;min-height:52px">{c.get("full_title","")}</h3>
            <span style="display:inline-block;padding:4px 10px;border-radius:20px;font-size:12px;font-weight:800;background:{'#ff0000' if badge=='shorts' else '#3ea6ff'}">{c.get("type","")}</span>
            <span style="display:inline-block;background:#FF6D00;padding:4px 10px;border-radius:20px;font-size:12px;font-weight:800;margin-left:6px">{c.get("moment","")}</span>{live_b}{hot_b}
            <p style="color:#aaa;font-size:12px;margin-top:8px">{c.get("date","")} | {c.get("time","")}</p>
            <p style="color:#ffd600;font-size:12px;font-weight:700;margin:6px 0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">{', '.join(c.get("tags",[])[:5])}</p>
            <p style="color:#aaa;font-size:13px;height:60px;overflow:hidden">{c.get("desc","")[:150]}...</p>
            <div style="display:flex;gap:8px;margin-top:12px;flex-wrap:wrap">
            <a href="/video/{c.get("file","")}" target="_blank" style="background:#ff0000;color:#fff;padding:9px 14px;border-radius:20px;font-weight:700;text-decoration:none;font-size:13px">Play</a>
            <a href="/download/{c.get("file","")}" style="background:#3ea6ff;color:#fff;padding:9px 14px;border-radius:20px;font-weight:700;text-decoration:none;font-size:13px">Download</a>
            </div></div></div>
            """
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>ClipFrenzy - Library</title>
    <style>*{{margin:0;padding:0;box-sizing:border-box;font-family:'Segoe UI',Arial}}body{{background:#0f0f0f;color:#fff}}nav{{background:#000;display:flex;gap:16px;padding:12px 20px;align-items:center}}nav a{{color:#aaa;text-decoration:none}}.wrap{{max-width:1200px;margin:0 auto;padding:20px}}.grid{{display:grid;grid-template-columns:1fr 1fr;gap:18px;margin-top:20px}}@media(max-width:700px){{.grid{{grid-template-columns:1fr}}}}.btn{{background:#ff0000;color:#fff;border:0;padding:10px 20px;border-radius:25px;font-weight:800;cursor:pointer;text-decoration:none;display:inline-block}}input{{background:#121212;border:1px solid #303030;color:#fff;padding:12px;border-radius:10px;width:100%;margin-top:12px}}</style></head><body>
    <nav><div style="font-size:22px;font-weight:900">▶️ <span style="color:#ff0000">Clip</span>Frenzy</div><a href="/video">Video</a><a href="/live">Live</a><a href="/library" style="color:#FFD600;font-weight:800">Library</a><a href="/logout" style="margin-left:auto;color:#fff;background:#333;padding:8px 14px;border-radius:20px">Logout ({get_user()})</a></nav>
    <div class="wrap"><h1>Library / History - My Clips</h1><p style="color:#aaa;margin-top:8px">Total Clips: <b style="color:#FFD600">{len(cur)}</b> | Sirf tumhare clips - Dusre user ko nahi dikhenge.</p>
    <input id="search" placeholder="Search by title, moment or tags..." oninput="filterLib()">
    <div style="display:flex;gap:10px;margin-top:14px;flex-wrap:wrap"><a href="/video" class="btn" style="background:#272727">+ Create New Clip</a></div>
    <div class="grid" id="grid">{cards}</div> {dev_card()} </div>
    <script> function filterLib(){{let q=document.getElementById('search').value.toLowerCase();document.querySelectorAll('#grid > div').forEach(d=>{{d.style.display=d.innerText.toLowerCase().includes(q)?'block':'none';}});}} </script></body></html>"""

HOME_HTML = """<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>ClipFrenzy - Home</title>
<style>*{margin:0;padding:0;box-sizing:border-box;font-family:'Segoe UI',Arial}body{background:#0f0f0f;color:#fff;text-align:center;padding:40px 20px}.logo{font-size:40px;font-weight:900}.logo span{color:#ff0000}.box{max-width:800px;margin:30px auto;display:grid;grid-template-columns:1fr 1fr;gap:20px}@media(max-width:600px){.box{grid-template-columns:1fr}}.card{background:#1f1f1f;border-radius:16px;padding:30px;text-decoration:none;color:#fff;display:block}.card:hover{transform:translateY(-5px)}.card div{font-size:60px}.card h2{margin:12px 0}.card p{color:#aaa;font-size:14px;line-height:1.6}.card button{margin-top:16px;border:0;padding:12px 24px;border-radius:25px;font-weight:800;color:#fff;cursor:pointer;font-size:15px}.v button{background:#3ea6ff}.l button{background:#ff0000}.lib button{background:#FF6D00}.note{color:#aaa;margin-top:20px;font-size:13px}</style></head><body>
<div class="logo">▶️ <span>Clip</span>Frenzy</div><p style="color:#aaa;margin-top:8px">AI-Powered Best Moment Detection - Video + Live + Library</p>
<div class="box"><a class="card v" href="/video"><div>📹</div><h2>Video Clipper</h2><p>Best Moment Detection<br>Shorts 60s Full Screen + Long Form 5 Min</p><button>Open Video Clipper</button></a>
<a class="card l" href="/live"><div>🔴</div><h2>Live Clipper</h2><p>Real-Time Best Moment Detection<br>Shorts 60s Full Screen + Long Form 5 Min</p><button>Open Live Clipper</button></a></div>
<div class="box" style="grid-template-columns:1fr"><a class="card lib" href="/library"><div>📚</div><h2>Library / History</h2><p>My Clips - Only Yours</p><button>Open Library</button></a></div>
<p><a href="/logout" style="color:#aaa">Logout</a></p></body></html> """

@app.route("/")
def home():
    if need_login():
        return redirect("/login")
    return render_template_string(HOME_HTML)

@app.route("/video")
def video_page():
    if need_login():
        return redirect("/login")
    return render_template_string(get_html("video"))

@app.route("/live")
def live_page():
    if need_login():
        return redirect("/login")
    return render_template_string(get_html("live"))

@app.route("/library")
def library_page():
    if need_login():
        return redirect("/login")
    return render_template_string(get_library_html())

@app.route("/library/clips")
def library_api():
    if need_login():
        return jsonify([])
    out=[]
    for c in load_library():
        out.append({**c,"thumb":os.path.basename(c.get("clip_thumb",""))})
    return jsonify(out)

def get_threshold(sens):
    if sens == "low":
        return -20.0
    if sens == "high":
        return -30.0
    return -25.0

@app.route("/video/clips")
def v_clips():
    if need_login():
        return jsonify([])
    out=[]
    for c in video_clips:
        out.append({**c,"thumb":os.path.basename(c.get("clip_thumb",""))})
    return jsonify(out)

@app.route("/live/clips")
def l_clips():
    if need_login():
        return jsonify([])
    out=[]
    for c in live_clips:
        out.append({**c,"thumb":os.path.basename(c.get("clip_thumb",""))})
    return jsonify(out)

@app.route("/video/status")
def v_status():
    elapsed=int((time.time()-video_status.get("start_time",time.time()))/60) if video_status.get("start_time") else 0
    return jsonify({"running":video_status["running"],"text":video_status["text"],"pct":video_status["pct"],"minutes":elapsed,"clips":len(video_clips),"hot":sum(1 for c in video_clips if c.get("is_hot")),"skipped":video_status.get("skipped",0)})

@app.route("/live/status")
def l_status():
    elapsed=int((time.time()-live_status.get("start_time",time.time()))/60) if live_status.get("start_time") else 0
    return jsonify({"running":live_status["running"],"text":live_status["text"],"pct":live_status["pct"],"minutes":elapsed,"clips":len(live_clips),"hot":sum(1 for c in live_clips if c.get("is_hot")),"skipped":live_status.get("skipped",0),"chat_speed":live_status.get("chat_speed","Normal")})

@app.route("/video/<name>")
def video_file(name):
    if need_login():
        return redirect("/login")
    return send_from_directory(temp_dir,name)

@app.route("/thumb/<name>")
def thumb(name):
    return send_from_directory(temp_dir,name)

@app.route("/download/<name>")
def download(name):
    if need_login():
        return redirect("/login")
    src=os.path.join(temp_dir,name); dst=os.path.join(DOWNLOADS,name)
    try:
        shutil.copy(src,dst)
    except:
        pass
    clip=next((x for x in video_clips+live_clips+load_library() if x.get("file")==name),None)
    if clip:
        if clip.get("clip_thumb") and os.path.exists(clip["clip_thumb"]):
            try:
                shutil.copy(clip["clip_thumb"], os.path.join(DOWNLOADS, name.replace(".mp4","_THUMBNAIL.jpg")))
            except:
                pass
        try:
            with open(os.path.join(DOWNLOADS,name.replace(".mp4","_INFO.txt")),"w",encoding="utf-8") as f:
                f.write("TITLE: " + clip['full_title'] + "\n\nMOMENT: " + clip.get('moment','') + "\nTIME: " + clip['time'] + "\nTYPE: " + clip['type'] + "\nLIVE: " + str(clip.get('is_live')) + "\n\nTAGS: " + ', '.join(clip['tags']) + "\n\nDESCRIPTION:\n" + clip['desc'])
        except:
            pass
    return send_from_directory(DOWNLOADS,name,as_attachment=True)

def create_both_clips(seg_path, s, e, full_title, tags, i, vol, duration, is_live, is_hot, thumb_path, live_min=None):
    global video_long_buffer, live_long_buffer
    clips_list = live_clips if is_live else video_clips
    long_buf = live_long_buffer if is_live else video_long_buffer
    title, desc, utags, moment = make_moment_meta(full_title, tags, s, e, i, vol, duration, is_live, is_hot)
    pre = "LIVE_" if is_live else "VIDEO_"
    out_s = "SHORTS_" + pre + str(i) + ".mp4"; sp=os.path.join(temp_dir,out_s)
    subprocess.run(["ffmpeg","-y","-i",seg_path,"-t","60","-c:v","libx264","-c:a","aac","-vf","scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920",sp],capture_output=True,cwd=base)
    ct_s=os.path.join(temp_dir,"clip_thumb_" + str(len(clips_list)) + "_SHORTS_" + pre + ".jpg"); make_thumb(sp,ct_s)
    d1={"name":title,"full_title":title,"desc":desc,"tags":utags,"moment":moment,"is_live":is_live,"is_hot":is_hot,"type":"SHORTS - 60s Best Moment","time":"60s","file":out_s,"clip_thumb":ct_s,"thumb_path":thumb_path,"thumb":os.path.basename(ct_s)}
    clips_list.append(d1); add_to_library(dict(d1))
    long_buf.append(seg_path)
    if len(long_buf) > 5:
        long_buf = long_buf[-5:]
    if is_live:
        live_long_buffer = long_buf
    else:
        video_long_buffer = long_buf
    if len(long_buf) >= 5:
        list_file = os.path.join(temp_dir, "long_list_" + pre + ".txt")
        with open(list_file, "w") as f:
            for p in long_buf:
                f.write("file '" + p + "'\n")
        out_l = "LONG_" + pre + str(i) + ".mp4"; lp=os.path.join(temp_dir,out_l)
        subprocess.run(["ffmpeg","-y","-f","concat","-safe","0","-i",list_file,"-c","copy",lp],capture_output=True,cwd=base)
        if not os.path.exists(lp) or os.path.getsize(lp) < 50000:
            subprocess.run(["ffmpeg","-y","-f","concat","-safe","0","-i",list_file,"-c:v","libx264","-c:a","aac",lp],capture_output=True,cwd=base)
        ct_l=os.path.join(temp_dir,"clip_thumb_" + str(len(clips_list)) + "_LONG_" + pre + ".jpg"); make_thumb(lp,ct_l)
        long_title = title.replace("Best Clip", "Long Form - Best Moments")
        long_desc = desc + "\n\nThis is a long-form compilation of the best moments (5 Minutes)."
        d2={"name":long_title,"full_title":long_title,"desc":long_desc,"tags":utags,"moment":moment,"is_live":is_live,"is_hot":is_hot,"type":"LONG FORM - 5 Min Best Moments","time":"5 Min","file":out_l,"clip_thumb":ct_l,"thumb_path":thumb_path,"thumb":os.path.basename(ct_l)}
        clips_list.append(d2); add_to_library(dict(d2))
    return moment

@app.route("/video/start", methods=["POST"])
def video_start():
    global video_stop, video_long_buffer
    if need_login():
        return jsonify({"ok":False,"msg":"Login required"})
    if video_status.get("running"):
        return jsonify({"ok":True,"msg":"Already running in background"})
    data=request.json; urls=[u.strip() for u in data.get("url","").splitlines() if u.strip()]
    sens = data.get("sens","medium")
    threshold = get_threshold(sens)
    video_stop=False; video_long_buffer=[]
    def work():
        global video_clips; video_clips.clear()
        video_status.update({"running":True,"start_time":time.time(),"text":"Scanning video - Detecting best moments...","pct":2,"done":False,"skipped":0})
        for idx,url in enumerate(urls,1):
            if video_stop:
                break
            try:
                video_status.update({"text":"Fetching video metadata...","pct":5})
                cmd=["python","-m","yt_dlp","--dump-json","--no-playlist","--extractor-args","youtube:player_client=android;player_skip=js",url]
                r=subprocess.run(cmd,capture_output=True,text=True,cwd=base)
                try:
                    info=json.loads(r.stdout)
                except:
                    info={}
                full_title=info.get("title","Video "+str(idx)); tags=info.get("tags",[]) or [w for w in re.findall(r"\w+",full_title) if len(w)>3][:10]
                thumb_url=info.get("thumbnail",""); thumb_path=os.path.join(temp_dir,"YT_THUMB_"+str(idx)+".jpg")
                try:
                    if thumb_url:
                        urllib.request.urlretrieve(thumb_url,thumb_path)
                except:
                    pass
                duration=int(info.get("duration",300)) or 300
                url_cmd=["python","-m","yt_dlp","-g","-f","best[height<=720]/best","--extractor-args","youtube:player_client=android;player_skip=js",url]
                ur=subprocess.run(url_cmd,capture_output=True,text=True,cwd=base)
                stream_url=ur.stdout.strip().splitlines()[-1] if ur.stdout.strip() else url
                total_segments = max(1, duration // 60 + (1 if duration % 60 else 0))
                video_status.update({"text":"Scanning "+str(total_segments)+" segments - Only high-engagement moments will be converted to clips.","pct":10})
                skipped = 0; best_count = 0
                for seg_num in range(1, total_segments+1):
                    if video_stop:
                        break
                    s=(seg_num-1)*60; e=min(s+60, duration)
                    seg_path=os.path.join(seg_dir,"video_seg_"+str(seg_num).zfill(4)+".mp4")
                    pct = 10 + int(80 * seg_num / max(1,total_segments))
                    video_status.update({"text":"Analyzing segment "+str(seg_num)+"/"+str(total_segments)+" - Best: "+str(best_count)+" | Skipped: "+str(skipped),"pct":pct,"skipped":skipped})
                    subprocess.run(["ffmpeg","-y","-ss",str(s),"-i",stream_url,"-t","60","-c","copy",seg_path],capture_output=True,cwd=base,timeout=90)
                    if not os.path.exists(seg_path) or os.path.getsize(seg_path)<50000:
                        continue
                    vol=get_volume(seg_path,0,60)
                    is_best = (vol > threshold)
                    if not is_best:
                        skipped += 1
                        video_status.update({"text":"Skipped segment "+str(seg_num)+" - Low engagement (Volume "+str(int(vol))+") - Best: "+str(best_count)+" | Skipped: "+str(skipped),"pct":pct,"skipped":skipped})
                        try:
                            os.remove(seg_path)
                        except:
                            pass
                        continue
                    best_count += 1
                    is_hot=(vol > -20)
                    create_both_clips(seg_path,s,e,full_title,tags,seg_num,vol,duration,False,is_hot,thumb_path)
                    video_status.update({"text":"Best Moment Detected - Segment "+str(seg_num)+" (Volume "+str(int(vol))+") - Best: "+str(best_count)+" | Skipped: "+str(skipped)+" | Total Clips: "+str(len(video_clips)),"pct":pct,"skipped":skipped})
                    time.sleep(1)
            except Exception as e:
                print(e); continue
        video_status.update({"running":False,"text":"Processing Complete - "+str(len(video_clips))+" best clips generated.","pct":100,"done":True})
    threading.Thread(target=work,daemon=True).start()
    return jsonify({"ok":True})

@app.route("/video/stop", methods=["POST"])
def video_stop_route():
    global video_stop; video_stop=True; video_status["running"]=False; video_status["text"]="Processing stopped by user"; return jsonify({"ok":True})

@app.route("/live/start", methods=["POST"])
def live_start():
    global live_stop, live_long_buffer
    if need_login():
        return jsonify({"ok":False,"msg":"Login required"})
    if live_status.get("running"):
        return jsonify({"ok":True,"msg":"Already running in background"})
    data=request.json; url=data.get("url",""); sens=data.get("sens","medium"); threshold=get_threshold(sens)
    live_stop=False; live_long_buffer=[]
    live_status.update({"running":True,"start_time":time.time(),"chat_speed":"Analyzing...","text":"Connecting to live stream - Detecting best moments...","pct":5,"done":False,"skipped":0})
    for f in glob.glob(os.path.join(seg_dir,"live_*.mp4")):
        try:
            os.remove(f)
        except:
            pass
    def live_work():
        try:
            cmd=["python","-m","yt_dlp","--dump-json","--no-playlist","--extractor-args","youtube:player_client=android;player_skip=js",url]
            r=subprocess.run(cmd,capture_output=True,text=True,cwd=base)
            try:
                info=json.loads(r.stdout)
            except:
                info={}
            full_title=info.get("title","Live Stream"); tags=info.get("tags",[]) or [w for w in re.findall(r"\w+",full_title) if len(w)>3][:10]
            thumb_url=info.get("thumbnail",""); thumb_path=os.path.join(temp_dir,"LIVE_THUMB.jpg")
            try:
                if thumb_url:
                    urllib.request.urlretrieve(thumb_url,thumb_path)
            except:
                pass
            viewers=info.get("concurrent_view_count",0)
            url_cmd=["python","-m","yt_dlp","-g","-f","best[height<=720]/best","--extractor-args","youtube:player_client=android;player_skip=js",url]
            ur=subprocess.run(url_cmd,capture_output=True,text=True,cwd=base)
            stream_url=ur.stdout.strip().splitlines()[-1] if ur.stdout.strip() else url
            live_status.update({"text":"Live stream connected - Monitoring for best moments.","pct":10})
            seg_num=0; live_start=time.time(); skipped=0; best_count=0
            while not live_stop:
                seg_num+=1; seg_path=os.path.join(seg_dir,"live_seg_"+str(seg_num).zfill(4)+".mp4")
                live_status.update({"text":"Analyzing live segment "+str(seg_num)+" - Best: "+str(best_count)+" | Skipped: "+str(skipped),"pct":20,"skipped":skipped})
                subprocess.run(["ffmpeg","-y","-i",stream_url,"-t","60","-c","copy",seg_path],capture_output=True,cwd=base,timeout=90)
                if not os.path.exists(seg_path) or os.path.getsize(seg_path)<50000:
                    time.sleep(3); continue
                vol=get_volume(seg_path,0,60)
                try:
                    cmd2=["python","-m","yt_dlp","--dump-json","--no-playlist","--skip-download",url]
                    r2=subprocess.run(cmd2,capture_output=True,text=True,cwd=base,timeout=20)
                    info2=json.loads(r2.stdout) if r2.stdout.strip().startswith("{") else {}
                    nv=info2.get("concurrent_view_count",viewers); grew=nv>viewers*1.05; viewers=nv
                except:
                    grew=False
                is_best = (vol > threshold) or grew
                if not is_best:
                    skipped += 1
                    live_status.update({"text":"Skipped live segment "+str(seg_num)+" - Low engagement (Volume "+str(int(vol))+")","pct":20,"skipped":skipped})
                    try:
                        os.remove(seg_path)
                    except:
                        pass
                    time.sleep(1); continue
                best_count += 1
                is_hot=(vol>-20) or grew
                live_status["chat_speed"]="High Engagement" if is_hot else "Normal"
                live_min=int((time.time()-live_start)/60)
                create_both_clips(seg_path,0,60,full_title,tags,seg_num,vol,60,True,is_hot,thumb_path,live_min=live_min)
                live_status.update({"text":"Best Moment Detected - Live Segment "+str(seg_num),"pct":30,"skipped":skipped})
                time.sleep(1)
            live_status.update({"running":False,"text":"Live processing stopped - "+str(len(live_clips))+" best clips generated.","pct":100,"done":True})
        except Exception as e:
            print(e); live_status.update({"running":False,"text":"Live processing error: "+str(e)[:100],"pct":50,"done":True})
    threading.Thread(target=live_work,daemon=True).start()
    return jsonify({"ok":True})

@app.route("/live/stop", methods=["POST"])
def live_stop_route():
    global live_stop; live_stop=True; live_status["running"]=False; live_status["text"]="Processing stopped by user"; return jsonify({"ok":True})

if __name__=="__main__":
    port = int(os.environ.get("PORT", 5000))
    print("ClipFrenzy PRO is running...")
    app.run(host="0.0.0.0", port=port, debug=False, threaded=True)
