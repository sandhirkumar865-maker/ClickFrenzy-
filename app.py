# ClipFrenzy PRO - FINAL - Home Pe Back Nahi, Baki Sab Pe Back Hai
import os, json, time, glob, uuid
from flask import Flask, render_template_string, request, jsonify, send_from_directory, session
base = os.path.dirname(os.path.abspath(__file__))
LIBRARY_FILE = os.path.join(base, "library.json")
app = Flask(__name__)
app.secret_key = "clipfrenzy-pro-secure-2026"
GOOGLE_VERIFICATION = '<meta name="google-site-verification" content="qwY8CiXzCOtZ1sAGIE0AT-SkkrVgEbi1IZK8PHlLrp4" />'

def get_guest_id():
    if "guest_id" not in session:
        session["guest_id"] = "user_" + str(uuid.uuid4())[:8]
        session.permanent = True
    return session["guest_id"]

def load_library():
    if os.path.exists(LIBRARY_FILE):
        try:
            with open(LIBRARY_FILE, "r", encoding="utf-8") as f: return json.load(f)
        except: return []
    return []
def save_library():
    try:
        with open(LIBRARY_FILE, "w", encoding="utf-8") as f: json.dump(library_clips, f, ensure_ascii=False, indent=2)
    except: pass
library_clips = load_library()

DEVELOPER = {"name":"Raushan Kumar","title":"Founder & Lead Developer — ClipFrenzy | Computer Science & Engineering, NSIT","bio":"Computer Science & Engineering student at Netaji Subhas Institute of Technology (NSIT) and founder of ClipFrenzy & GTA6 Frenzy Official. ClipFrenzy automatically detects high-engagement moments from YouTube videos and live streams and converts them into optimized Shorts and long-form clips.","youtube":"https://youtube.com/@gta6frenzy-official?si=2LHmdjBQJjWAfrU2","instagram":"https://www.instagram.com/__mr_king_94_?bqrl=d2l4cDA3ZHEwdHo2","tagline":"Engineered by Raushan Kumar | NSIT | GTA6 Frenzy Official"}

def find_photo():
    for pat in ["developer*","*.jpg","*.png","*.jpeg","*.webp"]:
        lst = glob.glob(os.path.join(base, pat))
        if lst: return lst[0]
    return ""

def dev_card():
    found = find_photo()
    photo_html = '<img src="/developer-photo" style="width:110px;height:110px;border-radius:50%;object-fit:cover;border:3px solid #FF2D2D">' if found else '<div style="width:110px;height:110px;border-radius:50%;background:#FF2D2D;display:flex;align-items:center;justify-content:center;font-size:50px;margin:0 auto">👨‍💻</div>'
    return f"""<div style="background:#131316;border:1px solid #26262B;border-radius:20px;padding:32px;margin-top:36px;text-align:center"><p style="color:#FF2D2D;font-weight:800;letter-spacing:2px;font-size:12px">ABOUT THE DEVELOPER</p>{photo_html}<h2 style="margin-top:16px">{DEVELOPER["name"]}</h2><p style="color:#3EA6FF;font-weight:600;font-size:14px;margin-top:6px">{DEVELOPER["title"]}</p><p style="color:#A1A1AA;font-size:14px;line-height:1.7;max-width:620px;margin:14px auto">{DEVELOPER["bio"]}</p><div style="display:flex;gap:10px;justify-content:center;flex-wrap:wrap;margin-top:20px"><a href="{DEVELOPER["youtube"]}" target="_blank" style="background:#FF2D2D;color:#fff;padding:11px 22px;border-radius:999px;text-decoration:none;font-weight:700;font-size:14px">▶️ YouTube — GTA6 Frenzy</a><a href="{DEVELOPER["instagram"]}" target="_blank" style="background:#E1306C;color:#fff;padding:11px 22px;border-radius:999px;text-decoration:none;font-weight:700;font-size:14px">📸 Instagram</a></div><p style="color:#52525B;font-size:12px;margin-top:20px">{DEVELOPER["tagline"]} | © 2026 ClipFrenzy. All rights reserved.</p></div>"""

# NAV - Baki Page Ke Liye (Back Ke Saath)
NAV = """<nav style="background:#000;display:flex;align-items:center;gap:14px;padding:13px 22px;flex-wrap:wrap;position:sticky;top:0;z-index:99"><a href="/" style="color:#fff;text-decoration:none;font-weight:900;font-size:20px">▶️ <span style="color:#FF2D2D">Clip</span>Frenzy<span style="background:#FF2D2D;font-size:10px;padding:3px 7px;border-radius:999px;margin-left:6px">PRO</span></a><a href="/" style="color:#A1A1AA;text-decoration:none">🏠 Home</a><a href="/video" style="color:#A1A1AA;text-decoration:none">🎬 Video</a><a href="/live" style="color:#A1A1AA;text-decoration:none">🔴 Live</a><a href="/library" style="color:#FFD600;text-decoration:none;font-weight:700">📚 Library</a><a href="/blog" style="color:#A1A1AA;text-decoration:none">📝 Blog</a><a href="javascript:history.back()" style="margin-left:auto;background:#1F1F23;border:1px solid #333;color:#fff;padding:8px 16px;border-radius:999px;text-decoration:none;font-size:13px;font-weight:700">← Back</a></nav>"""

# NAV_HOME - Sirf First Page Ke Liye (Back Nahi Hai)
NAV_HOME = """<nav style="background:#000;display:flex;align-items:center;gap:14px;padding:13px 22px;flex-wrap:wrap;position:sticky;top:0;z-index:99"><a href="/" style="color:#fff;text-decoration:none;font-weight:900;font-size:20px">▶️ <span style="color:#FF2D2D">Clip</span>Frenzy<span style="background:#FF2D2D;font-size:10px;padding:3px 7px;border-radius:999px;margin-left:6px">PRO</span></a><a href="/" style="color:#A1A1AA;text-decoration:none">🏠 Home</a><a href="/video" style="color:#A1A1AA;text-decoration:none">🎬 Video</a><a href="/live" style="color:#A1A1AA;text-decoration:none">🔴 Live</a><a href="/library" style="color:#FFD600;text-decoration:none;font-weight:700">📚 Library</a><a href="/blog" style="color:#A1A1AA;text-decoration:none">📝 Blog</a></nav>"""

@app.route("/developer-photo")
def developer_photo():
    f = find_photo()
    if f: return send_from_directory(base, os.path.basename(f))
    return "Photo not found", 404

video_clips=[]; live_clips=[]
video_status={"text":"Ready","pct":0,"done":False,"running":False,"minutes":0,"clips":0,"skipped":0,"hot":0}
live_status={"text":"Ready","pct":0,"done":False,"running":False,"minutes":0,"clips":0,"skipped":0,"hot":0}

@app.route('/')
def home():
    html = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">{GOOGLE_VERIFICATION}<title>ClipFrenzy PRO — AI Best Moment Detection | Free YouTube Shorts Maker</title><meta name="description" content="Turn long YouTube videos into viral Shorts. Free AI clip maker. Video Clipper, Live Clipper, Library."><style>*{{margin:0;padding:0;box-sizing:border-box;font-family:'Inter',system-ui,sans-serif}}body{{background:#0A0A0B;color:#fff}} .wrap{{max-width:1200px;margin:0 auto;padding:22px}} .hero{{background:linear-gradient(180deg,#3A0A0A,#1A0505);border:1px solid #4A1010;border-radius:20px;padding:40px 28px;text-align:center}} .hero h1{{font-size:32px;font-weight:900}} .hero h1 span{{color:#FF2D2D}} .hero p{{color:#E5E5E5;margin-top:12px;line-height:1.7}} .hero .choose{{color:#FFD600;font-weight:700;margin-top:12px}} .grid{{display:grid;grid-template-columns:1fr 1fr 1fr;gap:18px;margin-top:22px}}@media(max-width:700px){{.grid{{grid-template-columns:1fr}}}} .card{{background:#1A1A1E;border:1px solid #26262B;border-radius:20px;padding:28px;text-align:center}} .card .icon{{font-size:50px}} .card h2{{margin:14px 0 10px;font-size:22px}} .card p{{color:#A1A1AA;font-size:14px;line-height:1.6}} .btn{{display:inline-block;margin-top:18px;padding:12px 24px;border-radius:999px;font-weight:800;color:#fff;text-decoration:none}} .red{{background:#FF2D2D}} .blue{{background:#3EA6FF}} .yellow{{background:#FFD600;color:#000}}</style></head><body>{NAV_HOME}<div class="wrap"><div class="hero"><h1>⬜ Clip<span>Frenzy</span> PRO</h1><p>Best Moment Detection - Low Engagement Segments Skipped<br>Shorts 60 Sec Full Screen 9:16 | Long Form 5 Min Best Moments</p><p class="choose">Choose kya karna hai 👇</p></div><div class="grid"><div class="card"><div class="icon">🎬</div><h2>Video Clipper</h2><p>Paste your video URL. ClipFrenzy scans the entire video and extracts only the best moments.</p><a class="btn red" href="/video">Open Video Clipper →</a></div><div class="card"><div class="icon">🔴</div><h2>Live Clipper</h2><p>Paste your live stream URL. High-engagement moments from live stream - Low-engagement skipped.</p><a class="btn blue" href="/live">Open Live Clipper →</a></div><div class="card"><div class="icon">📚</div><h2>Library / History</h2><p>All your generated clips in one place. Play, Download, Copy Title, Tags & Description.</p><a class="btn yellow" href="/library">Open Library →</a></div></div>{dev_card()}</div></body></html>"""
    return render_template_string(html)

def get_html(mode):
    is_live=(mode=="live")
    if is_live:
        title_txt="Live Stream Clipper — AI Best Moment Detection"; sub_txt="Paste your live stream URL. ClipFrenzy analyzes audio intensity, pacing, and viewer engagement to extract only high-impact moments. Low-engagement segments are automatically excluded."; btn_txt="Start Live Processing"; api_pre="/live"; other_link="/video"; other_txt="Switch to Video Clipper"; default_url="https://www.youtube.com/live/ze4SNGHLuCw"; active_live="active"; active_video="inactive"
    else:
        title_txt="Video Clipper — AI Best Moment Detection"; sub_txt="Paste your video URL. ClipFrenzy scans the entire video and extracts only the best moments. No filler, no boring segments — only high-impact clips engineered for retention."; btn_txt="Generate Best Clips"; api_pre="/video"; other_link="/live"; other_txt="Switch to Live Clipper"; default_url="https://www.youtube.com/watch?v=aqz-KE-bpKQ"; active_live="inactive"; active_video="active"
    html="""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">__GOOGLE_VERIFICATION__<title>ClipFrenzy PRO — AI Best Moment Detection | Free YouTube Shorts Maker</title><meta name="description" content="Turn long YouTube videos into viral Shorts in minutes. Free AI clip maker. Best moment detection, 9:16 Full Screen, Auto Title Tags Description. No login required.">
<style>*{margin:0;padding:0;box-sizing:border-box;font-family:'Inter',system-ui,sans-serif}body{background:#0A0A0B;color:#fff}.wrap{max-width:1200px;margin:0 auto;padding:22px}.hero{background:#131316;border:1px solid #26262B;border-radius:20px;padding:28px}.hero h1{font-size:30px;font-weight:900}.hero p{color:#A1A1AA;margin:10px 0 16px;line-height:1.65}.hero textarea{width:100%;background:#0A0A0B;border:1px solid #2E2E33;border-radius:12px;color:#fff;padding:14px;font-size:15px;outline:none;resize:none}.row{display:flex;gap:12px;margin-top:16px;flex-wrap:wrap}.btn{background:#FF2D2D;color:#fff;border:0;padding:13px 26px;border-radius:999px;font-weight:700;cursor:pointer;text-decoration:none;display:inline-block}.btn.blue{background:#3EA6FF}.btn.green{background:#00C853}.btn.gray{background:#1F1F23;border:1px solid #2E2E33}.btn.orange{background:#FF6D00}.progress{height:8px;background:#26262B;border-radius:999px;overflow:hidden;margin-top:16px}.bar{height:100%;background:#22C55E;width:0%}.live-panel{background:#1F1F1F;border:1px solid #FF2D2D;border-radius:16px;padding:16px;margin-top:16px;display:none}.player{background:#131316;border:1px solid #26262B;border-radius:20px;overflow:hidden;margin-top:22px}.player video{width:100%;max-height:520px;background:#000}.pinfo{padding:20px}.tags{color:#FFD600;font-weight:600;margin:10px 0}.desc{color:#A1A1AA;line-height:1.65}.controls{display:flex;gap:10px;margin-top:16px;flex-wrap:wrap}.grid{display:grid;grid-template-columns:1fr 1fr;gap:18px;margin-top:24px}@media(max-width:700px){.grid{grid-template-columns:1fr}}.card{background:#131316;border:1px solid #26262B;border-radius:20px;overflow:hidden;cursor:pointer}.card img{width:100%;height:200px;object-fit:cover}.card-body{padding:16px}.badge{display:inline-block;padding:5px 10px;border-radius:999px;font-size:11px;font-weight:800}.shorts{background:#FF2D2D}.long{background:#3EA6FF}.moment-badge{display:inline-block;background:#FF6D00;padding:5px 10px;border-radius:999px;font-size:11px;font-weight:800;margin-left:6px}.topbar{display:flex;gap:10px;margin-bottom:18px;flex-wrap:wrap}.topbar a{padding:11px 20px;border-radius:999px;font-weight:700;color:#fff;font-size:14px;text-decoration:none}.topbar a.active{background:#FF2D2D}.topbar a.inactive{background:#1F1F23;border:1px solid #2E2E33}.nolimit{background:#0F2A1A;border:1px solid #22C55E;color:#86EFAC;padding:7px 14px;border-radius:999px;font-weight:600;font-size:12.5px;display:inline-block}.filter-box{background:#1F1F23;border:1px solid #2E2E33;border-radius:12px;padding:14px;margin-top:14px}.filter-box select{background:#0A0A0B;color:#fff;border:1px solid #333;padding:9px;border-radius:8px;margin-left:8px}.bg-note{background:#0F2A1A;border:1px solid #22C55E;border-radius:12px;padding:12px;margin-top:14px;font-size:13px;color:#86EFAC}.empty{text-align:center;padding:50px;color:#A1A1AA}
</style></head><body>__NAV__
<div class="wrap"><div class="topbar"><a href="/video" class="__ACTIVE_VIDEO__">🎬 Video Clipper</a><a href="/live" class="__ACTIVE_LIVE__">🔴 Live Clipper</a><a href="/library" class="inactive">📚 Library</a><a href="/blog" class="inactive">📝 Blog</a><a href="/" class="inactive">🏠 Home</a></div>
<div class="hero"><h1>__TITLE__</h1><p>__SUB__<br><b>Shorts — 60 Sec Best Moment • Full Screen 9:16</b> | <b>Long Form — 5 Min Best Moments</b><br>Each clip includes: <b>Unique Title + Optimized Tags + Description + Custom Thumbnail</b></p><span class="nolimit">✓ Best Moment Detection Active — Low Engagement Segments Excluded</span><div class="bg-note">Background Processing Enabled — Navigation will not interrupt processing.</div><br><textarea id="url" rows="2">__URL__</textarea><div class="filter-box"><label>Detection Sensitivity</label><select id="sens"><option value="low">High Precision — Only Peak Moments</option><option value="medium" selected>Balanced — Recommended</option><option value="high">High Recall — More Clips</option></select></div><div class="row"><button class="btn" id="make" onclick="startClips()">__BTN__</button><button class="btn gray" id="stopBtn" onclick="stopClips()" style="display:none">Stop Processing</button><button class="btn blue" onclick="window.open('__OTHER_LINK__','_blank')">__OTHER_TXT__</button><button class="btn orange" onclick="window.open('/library','_blank')">View Library</button></div><div class="progress"><div class="bar" id="bar"></div></div><div id="status" style="margin-top:10px;color:#A1A1AA;font-size:13px">Ready — Best Moment Detection Enabled</div><div class="live-panel" id="livePanel"><h3 style="color:#FF2D2D">Processing — Detecting Best Moments...</h3><p id="liveInfo">Processing...</p><p id="liveStats">Duration: 0 min | Best Clips: 0 | Skipped: 0 | High Engagement: 0</p></div></div>
<div class="player"><video id="mainVideo" controls src=""></video><div class="pinfo"><div style="color:#22C55E;font-weight:800;font-size:12px">NOW PLAYING — BEST MOMENT CLIPS</div><h2 id="pTitle">Your selected clip will appear here</h2><div class="tags" id="pTags">Tags will appear here</div><div class="desc" id="pDesc">Description will appear here...</div><div class="controls"><button class="btn green" onclick="document.getElementById('mainVideo').play()">Play</button><button class="btn gray" onclick="document.getElementById('mainVideo').pause()">Pause</button><button class="btn blue" id="dlBtn">Download</button><button class="btn gray" onclick="copyTitle()">Copy Title</button><button class="btn gray" onclick="copyDesc()">Copy Description</button><button class="btn gray" onclick="copyTags()">Copy Tags</button></div></div></div>
<h2 style="margin-top:28px">Best Moment Clips — Shorts 60s + Long Form 5 Min</h2><div class="grid" id="grid"><div class="empty"><div style="font-size:60px">🎬</div><br>No best clips yet<br>Clips will appear automatically when a best moment is detected.</div></div>__DEV_CARD__</div>
<script>let clips=[],selected=null,timer=null;const API="__API__";const BTN_TXT="__BTN__";function startPolling(){if(timer)clearInterval(timer);document.getElementById('livePanel').style.display='block';document.getElementById('stopBtn').style.display='inline-block';let b=document.getElementById('make');b.disabled=true;b.innerText='Processing in Background...';timer=setInterval(async()=>{await loadClips(false);let r=await fetch(API+'/status');let s=await r.json();document.getElementById('liveInfo').innerText=s.text;document.getElementById('bar').style.width=s.pct+'%';document.getElementById('status').innerText=s.text;document.getElementById('liveStats').innerText='Duration: '+s.minutes+' min | Best Clips: '+s.clips+' | Skipped: '+s.skipped+' | High Engagement: '+s.hot;if(!s.running){clearInterval(timer);timer=null;document.getElementById('make').disabled=false;document.getElementById('make').innerText=BTN_TXT;document.getElementById('stopBtn').style.display='none';}},4000);}async function startClips(){await fetch(API+'/start',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({url:document.getElementById('url').value,sens:document.getElementById('sens').value})});startPolling();alert('Processing started in background.');}async function stopClips(){await fetch(API+'/stop',{method:'POST'});if(timer)clearInterval(timer);timer=null;document.getElementById('make').disabled=false;document.getElementById('make').innerText=BTN_TXT;document.getElementById('stopBtn').style.display='none';document.getElementById('livePanel').style.display='none';alert('Processing stopped.');}async function checkIfAlreadyRunning(){try{let r=await fetch(API+'/status');let s=await r.json();if(s.running){startPolling();}}catch(e){}}async function loadClips(auto=true){let r=await fetch(API+'/clips');let d=await r.json();clips=d;if(!clips.length)return;let g=document.getElementById('grid');g.innerHTML='';clips.forEach((c,i)=>{let div=document.createElement('div');div.className='card';div.innerHTML='<img src="/thumb/'+c.file+'"><div class="card-body"><h3>'+c.title+'</h3><span class="badge '+(c.is_shorts?'shorts':'long')+'">'+(c.is_shorts?'SHORTS':'LONG FORM')+'</span><span class="moment-badge">'+(c.moment||'')+'</span><div style="color:#FFD600;font-size:12px">'+(c.tags||[]).join(' - ')+'</div><div style="color:#A1A1AA;font-size:13px;height:60px;overflow:hidden">'+(c.desc||'')+'</div><div style="display:flex;gap:8px;margin-top:12px"><button style="background:#FF2D2D;color:#fff;border:0;padding:9px 16px;border-radius:999px" onclick="playClip('+i+',event)">Play</button><button style="background:#3EA6FF;color:#fff;border:0;padding:9px 16px;border-radius:999px" onclick="downloadClip(&quot;'+c.file+'&quot;,event)">Download</button></div></div>';div.onclick=()=>playClip(i);g.appendChild(div);});if(auto&&clips.length)playClip(0);}function playClip(i,e){if(e)e.stopPropagation();selected=clips[i];let v=document.getElementById('mainVideo');v.src='/clip/'+selected.file;v.play();document.getElementById('pTitle').innerText=selected.title;document.getElementById('pTags').innerText=(selected.tags||[]).join(' - ');document.getElementById('pDesc').innerText=selected.desc||'';document.getElementById('dlBtn').onclick=()=>downloadClip(selected.file);}function downloadClip(f,e){if(e)e.stopPropagation();window.open('/download/'+f,'_blank');}function copyText(t){navigator.clipboard.writeText(t);alert('Copied!');}function copyTitle(){if(selected)copyText(selected.title);}function copyDesc(){if(selected)copyText(selected.desc);}function copyTags(){if(selected)copyText((selected.tags||[]).join(', '));}checkIfAlreadyRunning();loadClips(false);</script></body></html>"""
    html=html.replace("__NAV__", NAV).replace("__GOOGLE_VERIFICATION__", GOOGLE_VERIFICATION).replace("__TITLE__",title_txt).replace("__SUB__",sub_txt).replace("__BTN__",btn_txt).replace("__API__",api_pre).replace("__OTHER_LINK__",other_link).replace("__OTHER_TXT__",other_txt).replace("__URL__",default_url).replace("__ACTIVE_VIDEO__",active_video).replace("__ACTIVE_LIVE__",active_live).replace("__DEV_CARD__",dev_card())
    return html

@app.route('/video')
def video_page():
    get_guest_id()
    return render_template_string(get_html("video"))

@app.route('/live')
def live_page():
    get_guest_id()
    return render_template_string(get_html("live"))

@app.route('/blog')
    <div class="card"><h2>How to Write Viral Titles for Shorts & Reels?</h2><p>Title hi decide karta hai ki log tumhara video kholenge ya skip karenge. Hamesha title me curiosity rakho - jaise "Ye Galti Mat Karna" ya "Last Tak Dekho". Title 5-7 words ka rakho, bada title log padhte nahi. Ek number ya sawaal add karo, jaise "3 Secrets" ya "Kya Tumhe Pata Hai?" ClipFrenzy me har clip ke saath ready title milta hai, usko thoda apne style me badal ke use karo - views 2x badhenge.</p></div>
def blog():
    html = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">{GOOGLE_VERIFICATION}<title>Blog - ClipFrenzy | Free AI Clip Maker & Viral Tricks</title><meta name="description" content="Learn how to make viral clips, free AI tools and trending tricks on ClipFrenzy Blog."><style>body{{background:#0A0A0B;color:#fff;font-family:Arial,sans-serif;margin:0}} .wrap{{max-width:800px;margin:0 auto;padding:22px}} .card{{background:#131316;border:1px solid #26262B;border-radius:16px;padding:22px;margin-bottom:18px}} h1{{font-size:28px}} p{{color:#A1A1AA;line-height:1.7}} .btn{{display:inline-block;background:#FF2D2D;color:#fff;padding:12px 24px;border-radius:999px;text-decoration:none;font-weight:700;margin:5px}}</style></head><body>{NAV}<div class="wrap"><h1>📝 ClipFrenzy Blog</h1><div class="card"><h2>1. How to Make Viral Clips for Free?</h2><p>Use ClipFrenzy to detect best moments automatically. Pick trending audio, add captions, and post daily. Best moments get 3x more retention than random clips.</p></div><div class="card"><h2>2. Top 5 Free AI Tools for Creators in 2026</h2><p>ClipFrenzy for clipping, CapCut for editing, Canva for thumbnails, ChatGPT for scripts, ElevenLabs for voice. All have free plans.</p></div><div class="card"><h2>3. How to Grow on Instagram Fast?</h2><p>Post 1 reel daily, use 3 trending hashtags, reply to comments in first 30 minutes, and keep your videos under 30 seconds.</p></div><div class="card"><h2>4. Live Stream Se Best Clips Kaise Nikale?</h2><p>Live stream ka pura video upload mat karo. ClipFrenzy Live Clipper se sirf high-engagement moments nikalo, Shorts banao aur reach badhao.</p></div><a class="btn" href="/video">🎬 Try Video Clipper</a>{dev_card()}</div></body></html>"""
    return render_template_string(html)

@app.route('/library')
def library_page():
    cards = ""
    for c in library_clips:
        cards += f"""<div style="background:#131316;border:1px solid #26262B;border-radius:16px;padding:18px;margin-bottom:14px"><h3>{c.get('title','Clip')}</h3><p style="color:#A1A1AA;font-size:13px">{c.get('desc','')[:200]}</p><p style="color:#FFD600;font-size:12px">{', '.join(c.get('tags',[])[:5])}</p></div>"""
    if not cards: cards = "<p style='color:#A1A1AA;text-align:center;padding:40px'>No clips in library yet. Generate clips from Video / Live page.</p>"
    html = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">{GOOGLE_VERIFICATION}<title>Library - ClipFrenzy</title><style>body{{background:#0A0A0B;color:#fff;font-family:Arial;margin:0}} .wrap{{max-width:800px;margin:0 auto;padding:22px}} .btn{{display:inline-block;background:#FF2D2D;color:#fff;padding:12px 24px;border-radius:999px;text-decoration:none;font-weight:700;margin:5px}}</style></head><body>{NAV}<div class="wrap"><h1>📚 My Library</h1>{cards}<div style="margin-top:20px"><a class="btn" href="/video">🎬 Video Clipper</a><a class="btn" style="background:#3EA6FF" href="/live">🔴 Live Clipper</a></div>{dev_card()}</div></body></html>"""
    return render_template_string(html)

@app.route('/video/status')
def video_status_api(): return jsonify(video_status)
@app.route('/live/status')
def live_status_api(): return jsonify(live_status)
@app.route('/video/clips')
def video_clips_api(): return jsonify(video_clips)
@app.route('/live/clips')
def live_clips_api(): return jsonify(live_clips)
@app.route('/video/start', methods=['POST'])
def video_start():
    video_status.update({"running":True,"text":"Processing started - Demo mode on Render. Use local version for full ffmpeg processing.","pct":10})
    return jsonify({"ok":True})
@app.route('/live/start', methods=['POST'])
def live_start():
    live_status.update({"running":True,"text":"Live processing started - Demo mode on Render.","pct":10})
    return jsonify({"ok":True})
@app.route('/video/stop', methods=['POST'])
def video_stop_api():
    video_status.update({"running":False,"text":"Stopped"})
    return jsonify({"ok":True})
@app.route('/live/stop', methods=['POST'])
def live_stop_api():
    live_status.update({"running":False,"text":"Stopped"})
    return jsonify({"ok":True})

@app.route('/sitemap.xml')
def sitemap():
    xml = """<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url><loc>https://clickfrenzy.onrender.com/</loc><changefreq>daily</changefreq><priority>1.0</priority></url>
  <url><loc>https://clickfrenzy.onrender.com/video</loc><changefreq>daily</changefreq><priority>0.9</priority></url>
  <url><loc>https://clickfrenzy.onrender.com/live</loc><changefreq>daily</changefreq><priority>0.9</priority></url>
  <url><loc>https://clickfrenzy.onrender.com/library</loc><changefreq>daily</changefreq><priority>0.8</priority></url>
  <url><loc>https://clickfrenzy.onrender.com/blog</loc><changefreq>daily</changefreq><priority>0.8</priority></url>
</urlset>"""
    return xml, 200, {'Content-Type': 'application/xml'}

@app.route('/robots.txt')
def robots():
    txt = "User-agent: *\nAllow: /\nSitemap: https://clickfrenzy.onrender.com/sitemap.xml"
    return txt, 200, {'Content-Type': 'text/plain'}

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 10000))
    app.run(host='0.0.0.0', port=port)
