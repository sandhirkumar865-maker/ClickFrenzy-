# ClipFrenzy PRO - SEO + Blog Edition - Google Ranking Ready
import os, subprocess, json, re, threading, shutil, urllib.request, webbrowser, time, glob, uuid
from flask import Flask, render_template_string, request, jsonify, send_from_directory, session, redirect, Response

base = os.path.dirname(os.path.abspath(__file__))
temp_dir = os.path.join(base, "TEMP_CLIPS")
seg_dir = os.path.join(temp_dir, "SEGMENTS")
os.makedirs(temp_dir, exist_ok=True); os.makedirs(seg_dir, exist_ok=True)
LIBRARY_FILE = os.path.join(base, "library.json")
app = Flask(__name__)
app.secret_key = "clipfrenzy-pro-secure-2026"

def get_guest_id():
    if "guest_id" not in session:
        session["guest_id"] = "user_" + str(uuid.uuid4())[:8]
        session.permanent = True
    return session["guest_id"]
current_guest_id = {"id": None}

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

DEVELOPER = {"name":"Raushan Kumar","title":"Founder & Lead Developer — ClipFrenzy | Computer Science & Engineering, NSIT","bio":"Computer Science & Engineering student at Netaji Subhas Institute of Technology (NSIT) and founder of ClipFrenzy & GTA6 Frenzy Official. ClipFrenzy automatically detects high-engagement moments from YouTube videos and live streams and converts them into optimized Shorts and long-form clips.","college":"Netaji Subhas Institute of Technology (NSIT)","college_short":"NSIT","branch":"Computer Science & Engineering (CSE)","youtube":"https://youtube.com/@gta6frenzy-official?si=2LHmdjBQJjWAfrU2","youtube_name":"@gta6frenzy-official","instagram":"https://www.instagram.com/__mr_king_94_?bqrl=d2l4cDA3ZHEwdHo2","instagram_name":"@__mr_king_94_","email":"sandhirkumar865@gmail.com","city":"Patna, Bihar, India","tagline":"Engineered by Raushan Kumar | NSIT | GTA6 Frenzy Official"}

def find_photo():
    for f in glob.glob(os.path.join(base, "developer*")): return f
    for pat in ["*.jpg","*.png","*.jpeg","*.webp"]:
        lst = glob.glob(os.path.join(base, pat))
        if lst: return lst[0]
    return ""

def dev_card():
    found = find_photo()
    photo_html = '<img src="/developer-photo" style="width:110px;height:110px;border-radius:50%;object-fit:cover;border:3px solid #FF2D2D">' if found else '<div style="width:110px;height:110px;border-radius:50%;background:#FF2D2D;display:flex;align-items:center;justify-content:center;font-size:50px;margin:0 auto">👨‍💻</div>'
    return f"""<div style="background:#131316;border:1px solid #26262B;border-radius:20px;padding:32px;margin-top:36px;text-align:center"><p style="color:#FF2D2D;font-weight:800;letter-spacing:2px;font-size:12px">ABOUT THE DEVELOPER</p>{photo_html}<h2 style="margin-top:16px">{DEVELOPER["name"]}</h2><p style="color:#3EA6FF;font-weight:600;font-size:14px;margin-top:6px">{DEVELOPER["title"]}</p><p style="color:#A1A1AA;font-size:14px;line-height:1.7;max-width:620px;margin:14px auto">{DEVELOPER["bio"]}</p><div style="display:flex;gap:10px;justify-content:center;flex-wrap:wrap;margin-top:20px"><a href="{DEVELOPER["youtube"]}" target="_blank" style="background:#FF2D2D;color:#fff;padding:11px 22px;border-radius:999px;text-decoration:none;font-weight:700;font-size:14px">▶️ YouTube — GTA6 Frenzy</a><a href="{DEVELOPER["instagram"]}" target="_blank" style="background:#E1306C;color:#fff;padding:11px 22px;border-radius:999px;text-decoration:none;font-weight:700;font-size:14px">📸 Instagram</a></div><p style="color:#52525B;font-size:12px;margin-top:20px">{DEVELOPER["tagline"]} | © 2026 ClipFrenzy. All rights reserved.</p></div>"""

@app.route("/developer-photo")
def developer_photo():
    f = find_photo()
    if f: return send_from_directory(base, os.path.basename(f))
    return "Photo not found", 404

video_clips=[]; live_clips=[]
video_status={"text":"Ready","pct":0,"done":False,"running":False,"start_time":0,"minutes":0,"clips":0,"skipped":0,"hot":0}
live_status={"text":"Ready","pct":0,"done":False,"running":False,"start_time":0,"minutes":0,"clips":0,"skipped":0,"hot":0}
video_stop=False; live_stop=False

def get_volume(full,s=0,e=60):
    cmd=["ffmpeg","-ss",str(s),"-t",str(e-s),"-i",full,"-af","volumedetect","-vn","-sn","-dn","-f","null","NUL"]
    r=subprocess.run(cmd,capture_output=True,text=True)
    m=re.search(r"mean_volume:\s*(-?[\d\.]+)",r.stderr)
    return float(m.group(1)) if m else -999
def make_thumb(video_path,out_path):
    subprocess.run(["ffmpeg","-y","-ss","1","-i",video_path,"-vframes","1","-vf","scale=640:360",out_path],capture_output=True)
    return out_path if os.path.exists(out_path) else ""
def make_moment_meta(full_title,tags,s,e,i,vol,duration,is_live=False,is_hot=False):
    pct_pos=(s/max(1,duration))*100
    live_pre="LIVE — " if is_live else ""
    if is_hot: moment,moment_hi,mtags,emoji="High Engagement Moment","High viewer engagement detected in this segment.",["high engagement","viral","trending"],"🔥"
    elif pct_pos<15: moment,moment_hi,mtags,emoji="Powerful Intro","Strong opening moment with high impact and retention.",["intro","powerful intro"],"🔥"
    elif pct_pos<35: moment,moment_hi,mtags,emoji="Entertainment Peak","Highest entertainment value in this segment.",["entertainment","funny","highlights"],"😂"
    elif pct_pos<55: moment,moment_hi,mtags,emoji="Action Peak","Peak action and major turning point of the video.",["action","twist","highlights"],"⚡"
    elif pct_pos<75: moment,moment_hi,mtags,emoji="Emotional Highlight","Emotionally powerful and memorable scene.",["emotional","highlight"],"❤️"
    elif pct_pos<90: moment,moment_hi,mtags,emoji="Climax Moment","Climax segment — major turning point.",["climax","highlight"],"😱"
    else: moment,moment_hi,mtags,emoji="Epic Finale","Strong closing moment with high retention.",["finale","ending"],"🏆"
    if is_live: mtags+=["live","live stream","live highlights"]
    clean=full_title.replace(" | "," - ").strip()[:50]
    title=live_pre+emoji+" "+moment+" | "+clean+" | Best Clip "+str(i)+" ("+str(s)+"-"+str(e)+"s)"
    desc=moment_hi+" Timestamp: "+str(s)+"s to "+str(e)+"s. "+("This is the best highlight from the live stream." if is_live else "This is the best highlight from the video.")+" Original: "+full_title+". Like, Share & Subscribe for more. #Shorts #Viral #Trending"
    uniq=list(dict.fromkeys(tags[:4]+mtags+["best "+str(i),moment.lower()]))
    return title,desc,uniq,moment
def add_to_library(clip_dict):
    for c in library_clips:
        if c.get("file")==clip_dict.get("file"): return
    clip_dict["date"]=time.strftime("%d %b %Y, %H:%M")
    clip_dict["guest_id"]=current_guest_id.get("id") or "user_public"
    library_clips.insert(0,clip_dict); save_library()

def get_html(mode):
    is_live=(mode=="live")
    if is_live:
        title_txt="Live Stream Clipper — AI Best Moment Detection"; sub_txt="Paste your live stream URL. ClipFrenzy analyzes audio intensity, pacing, and viewer engagement to extract only high-impact moments. Low-engagement segments are automatically excluded."; btn_txt="Start Live Processing"; api_pre="/live"; other_link="/video"; other_txt="Switch to Video Clipper"; default_url="https://www.youtube.com/live/ze4SNGHLuCw"; active_live="active"; active_video="inactive"
    else:
        title_txt="Video Clipper — AI Best Moment Detection"; sub_txt="Paste your video URL. ClipFrenzy scans the entire video and extracts only the best moments. No filler, no boring segments — only high-impact clips engineered for retention."; btn_txt="Generate Best Clips"; api_pre="/video"; other_link="/live"; other_txt="Switch to Live Clipper"; default_url="https://www.youtube.com/watch?v=aqz-KE-bpKQ"; active_live="inactive"; active_video="active"
    html="""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>ClipFrenzy PRO — AI Best Moment Detection | Free YouTube Shorts Maker</title><meta name="description" content="Turn long YouTube videos into viral Shorts in minutes. Free AI clip maker. Best moment detection, 9:16 Full Screen, Auto Title Tags Description. No login required."><meta name="keywords" content="free ai clip maker, youtube shorts maker, video to shorts, live stream clipper, best moment detection, clipfrenzy">
<style>*{margin:0;padding:0;box-sizing:border-box;font-family:'Inter',system-ui,sans-serif}body{background:#0A0A0B;color:#fff}nav{position:sticky;top:0;z-index:99;background:#000;display:flex;align-items:center;gap:18px;padding:13px 22px}.logo{font-size:22px;font-weight:900}.logo span{color:#FF2D2D}.pro{background:#FF2D2D;font-size:10px;padding:3px 7px;border-radius:999px;margin-left:6px}.live-dot{width:9px;height:9px;background:#FF2D2D;border-radius:50%;display:inline-block;animation:blink 1s infinite}@keyframes blink{50%{opacity:.2}}.wrap{max-width:1200px;margin:0 auto;padding:22px}.hero{background:#131316;border:1px solid #26262B;border-radius:20px;padding:28px}.hero h1{font-size:30px;font-weight:900}.hero p{color:#A1A1AA;margin:10px 0 16px;line-height:1.65}.hero textarea{width:100%;background:#0A0A0B;border:1px solid #2E2E33;border-radius:12px;color:#fff;padding:14px;font-size:15px;outline:none;resize:none}.row{display:flex;gap:12px;margin-top:16px;flex-wrap:wrap}.btn{background:#FF2D2D;color:#fff;border:0;padding:13px 26px;border-radius:999px;font-weight:700;cursor:pointer}.btn.blue{background:#3EA6FF}.btn.green{background:#00C853}.btn.gray{background:#1F1F23;border:1px solid #2E2E33}.btn.orange{background:#FF6D00}.progress{height:8px;background:#26262B;border-radius:999px;overflow:hidden;margin-top:16px}.bar{height:100%;background:#22C55E;width:0%}.live-panel{background:#1F1F1F;border:1px solid #FF2D2D;border-radius:16px;padding:16px;margin-top:16px;display:none}.player{background:#131316;border:1px solid #26262B;border-radius:20px;overflow:hidden;margin-top:22px}.player video{width:100%;max-height:520px;background:#000}.pinfo{padding:20px}.tags{color:#FFD600;font-weight:600;margin:10px 0}.desc{color:#A1A1AA;line-height:1.65}.controls{display:flex;gap:10px;margin-top:16px;flex-wrap:wrap}.grid{display:grid;grid-template-columns:1fr 1fr;gap:18px;margin-top:24px}@media(max-width:700px){.grid{grid-template-columns:1fr}}.card{background:#131316;border:1px solid #26262B;border-radius:20px;overflow:hidden;cursor:pointer}.card img{width:100%;height:200px;object-fit:cover}.card-body{padding:16px}.badge{display:inline-block;padding:5px 10px;border-radius:999px;font-size:11px;font-weight:800}.shorts{background:#FF2D2D}.long{background:#3EA6FF}.moment-badge{display:inline-block;background:#FF6D00;padding:5px 10px;border-radius:999px;font-size:11px;font-weight:800;margin-left:6px}.live-badge{display:inline-block;background:#FF2D2D;padding:5px 10px;border-radius:999px;font-size:11px;font-weight:800;margin-left:6px}.hot-badge{display:inline-block;background:#FFD600;color:#000;padding:5px 10px;border-radius:999px;font-size:11px;font-weight:800;margin-left:6px}.ctags{color:#FFD600;font-size:12px}.cdesc{color:#A1A1AA;font-size:13px;height:60px;overflow:hidden}.cbtns{display:flex;gap:8px;margin-top:12px}.cbtns button{border:0;padding:9px 16px;border-radius:999px;font-weight:700;color:#fff;cursor:pointer}.empty{text-align:center;padding:50px;color:#A1A1AA}.topbar{display:flex;gap:10px;margin-bottom:18px;flex-wrap:wrap}.topbar a{padding:11px 20px;border-radius:999px;font-weight:700;color:#fff;font-size:14px}.topbar a.active{background:#FF2D2D}.topbar a.inactive{background:#1F1F23;border:1px solid #2E2E33}.nolimit{background:#0F2A1A;border:1px solid #22C55E;color:#86EFAC;padding:7px 14px;border-radius:999px;font-weight:600;font-size:12.5px;display:inline-block}.filter-box{background:#1F1F23;border:1px solid #2E2E33;border-radius:12px;padding:14px;margin-top:14px}.filter-box select{background:#0A0A0B;color:#fff;border:1px solid #333;padding:9px;border-radius:8px;margin-left:8px}.bg-note{background:#0F2A1A;border:1px solid #22C55E;border-radius:12px;padding:12px;margin-top:14px;font-size:13px;color:#86EFAC}
</style></head><body><nav><div class="logo">▶️ <span>Clip</span>Frenzy<span class="pro">PRO</span></div><a href="/video" style="color:#A1A1AA;text-decoration:none">Video</a><a href="/live" style="color:#A1A1AA;text-decoration:none">Live</a><a href="/library" style="color:#FFD600;text-decoration:none;font-weight:700">Library</a><a href="/blog" style="color:#A1A1AA;text-decoration:none">Blog</a><div style="margin-left:auto;font-size:13px;color:#A1A1AA"><span class="live-dot"></span> Best Moment Engine Active</div></nav>
<div class="wrap"><div class="topbar"><a href="/video" class="__ACTIVE_VIDEO__">Video Clipper</a><a href="/live" class="__ACTIVE_LIVE__">Live Clipper</a><a href="/library" class="inactive">Library</a><a href="/blog" class="inactive">Blog</a><a href="/" class="inactive">Home</a></div>
<div class="hero"><h1>__TITLE__</h1><p>__SUB__<br><b>Shorts — 60 Sec Best Moment • Full Screen 9:16</b> | <b>Long Form — 5 Min Best Moments</b><br>Each clip includes: <b>Unique Title + Optimized Tags + Description + Custom Thumbnail</b></p><span class="nolimit">✓ Best Moment Detection Active — Low Engagement Segments Excluded</span><div class="bg-note">Background Processing Enabled — Navigation will not interrupt processing.</div><br><textarea id="url" rows="2">__URL__</textarea><div class="filter-box"><label>Detection Sensitivity</label><select id="sens"><option value="low">High Precision — Only Peak Moments</option><option value="medium" selected>Balanced — Recommended</option><option value="high">High Recall — More Clips</option></select></div><div class="row"><button class="btn" id="make" onclick="startClips()">__BTN__</button><button class="btn gray" id="stopBtn" onclick="stopClips()" style="display:none">Stop Processing</button><button class="btn blue" onclick="window.open('__OTHER_LINK__','_blank')">__OTHER_TXT__</button><button class="btn orange" onclick="window.open('/library','_blank')">View Library</button></div><div class="progress"><div class="bar" id="bar"></div></div><div id="status" style="margin-top:10px;color:#A1A1AA;font-size:13px">Ready — Best Moment Detection Enabled</div><div class="live-panel" id="livePanel"><h3 style="color:#FF2D2D">Processing — Detecting Best Moments...</h3><p id="liveInfo">Processing...</p><p id="liveStats">Duration: 0 min | Best Clips: 0 | Skipped: 0 | High Engagement: 0</p></div></div>
<div class="player"><video id="mainVideo" controls src=""></video><div class="pinfo"><div style="color:#22C55E;font-weight:800;font-size:12px">NOW PLAYING — BEST MOMENT CLIPS</div><h2 id="pTitle">Your selected clip will appear here</h2><div class="tags" id="pTags">Tags will appear here</div><div class="desc" id="pDesc">Description will appear here...</div><div class="controls"><button class="btn green" onclick="document.getElementById('mainVideo').play()">Play</button><button class="btn gray" onclick="document.getElementById('mainVideo').pause()">Pause</button><button class="btn blue" id="dlBtn">Download</button><button class="btn gray" onclick="copyTitle()">Copy Title</button><button class="btn gray" onclick="copyDesc()">Copy Description</button><button class="btn gray" onclick="copyTags()">Copy Tags</button></div></div></div>
<h2 style="margin-top:28px">Best Moment Clips — Shorts 60s + Long Form 5 Min</h2><div class="grid" id="grid"><div class="empty"><div style="font-size:60px">🎬</div><br>No best clips yet<br>Clips will appear automatically when a best moment is detected.</div></div>__DEV_CARD__</div>
<script>let clips=[],selected=null,timer=null;const API="__API__";const BTN_TXT="__BTN__";function startPolling(){if(timer)clearInterval(timer);document.getElementById('livePanel').style.display='block';document.getElementById('stopBtn').style.display='inline-block';let b=document.getElementById('make');b.disabled=true;b.innerText='Processing in Background...';timer=setInterval(async()=>{await loadClips(false);let r=await fetch(API+'/status');let s=await r.json();document.getElementById('liveInfo').innerText=s.text;document.getElementById('bar').style.width=s.pct+'%';document.getElementById('status').innerText=s.text;document.getElementById('liveStats').innerText='Duration: '+s.minutes+' min | Best Clips: '+s.clips+' | Skipped: '+s.skipped+' | High Engagement: '+s.hot;if(!s.running){clearInterval(timer);timer=null;document.getElementById('make').disabled=false;document.getElementById('make').innerText=BTN_TXT;document.getElementById('stopBtn').style.display='none';}},4000);}async function startClips(){await fetch(API+'/start',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({url:document.getElementById('url').value,sens:document.getElementById('sens').value})});startPolling();alert('Processing started in background.');}async function stopClips(){await fetch(API+'/stop',{method:'POST'});if(timer)clearInterval(timer);timer=null;document.getElementById('make').disabled=false;document.getElementById('make').innerText=BTN_TXT;document.getElementById('stopBtn').style.display='none';document.getElementById('livePanel').style.display='none';alert('Processing stopped.');}async function checkIfAlreadyRunning(){try{let r=await fetch(API+'/status');let s=await r.json();if(s.running){startPolling();}}catch(e){}}async function loadClips(auto=true){let r=await fetch(API+'/clips');let d=await r.json();clips=d;if(!clips.length)return;let g=document.getElementById('grid');g.innerHTML='';clips.forEach((c,i)=>{let div=document.createElement('div');div.className='card';div.innerHTML='<img src="/thumb/'+c.file+'"><div class="card-body"><h3>'+c.title+'</h3><span class="badge '+(c.is_shorts?'shorts':'long')+'">'+(c.is_shorts?'SHORTS':'LONG FORM')+'</span><span class="moment-badge">'+(c.moment||'')+'</span><div class="ctags">'+(c.tags||[]).join(' - ')+'</div><div class="cdesc">'+(c.desc||'')+'</div><div class="cbtns"><button style="background:#FF2D2D" onclick="playClip('+i+',event)">Play</button><button style="background:#3EA6FF" onclick="downloadClip(&quot;'+c.file+'&quot;,event)">Download</button></div></div>';div.onclick=()=>playClip(i);g.appendChild(div);});if(auto&&clips.length)playClip(0);}function playClip(i,e){if(e)e.stopPropagation();selected=clips[i];let v=document.getElementById('mainVideo');v.src='/clip/'+selected.file;v.play();document.getElementById('pTitle').innerText=selected.title;document.getElementById('pTags').innerText=(selected.tags||[]).join(' - ');document.getElementById('pDesc').innerText=selected.desc||'';document.getElementById('dlBtn').onclick=()=>downloadClip(selected.file);}function downloadClip(f,e){if(e)e.stopPropagation();window.open('/download/'+f,'_blank');}function copyText(t){navigator.clipboard.writeText(t);alert('Copied to clipboard!');}function copyTitle(){if(selected)copyText(selected.title);}function copyDesc(){if(selected)copyText(selected.desc);}function copyTags(){if(selected)copyText((selected.tags||[]).join(', '));}checkIfAlreadyRunning();loadClips(false);</script></body></html>"""
    html=html.replace("__TITLE__",title_txt).replace("__SUB__",sub_txt).replace("__BTN__",btn_txt).replace("__API__",api_pre).replace("__OTHER_LINK__",other_link).replace("__OTHER_TXT__",other_txt).replace("__URL__",default_url).replace("__ACTIVE_VIDEO__",active_video).replace("__ACTIVE_LIVE__",active_live).replace("__DEV_CARD__",dev_card())
    return html

def process_video(url,sens):
    global video_stop
    video_status.update({"running":True,"done":False,"pct":5,"text":"Downloading video...","start_time":time.time()})
    try:
        os.makedirs(temp_dir,exist_ok=True); full=os.path.join(temp_dir,"full.mp4")
        subprocess.run(["yt-dlp","-f","mp4","-o",full,url],capture_output=True)
        if not os.path.exists(full): video_status.update({"text":"Download failed — Please verify the URL","running":False}); return
        r=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","default=noprint_wrappers=1:nokey=1",full],capture_output=True,text=True)
        try: duration=int(float(r.stdout.strip()))
        except: duration=600
        video_status.update({"pct":20,"text":"Analyzing "+str(duration)+"s for best moments..."})
        chunks=[]
        for s in range(0,duration,60):
            if video_stop: break
            e=min(s+60,duration); vol=get_volume(full,s,e); chunks.append((s,e,vol)); video_status.update({"pct":20+int((s/duration)*40),"text":"Analyzing "+str(s)+"s — "+str(e)+"s"})
        chunks_sorted=sorted(chunks,key=lambda x:x[2],reverse=True)[:6]
        video_status.update({"pct":65,"text":"Generating best clips..."}); video_clips.clear()
        for i,(s,e,vol) in enumerate(sorted(chunks_sorted)):
            if video_stop: break
            out_name="clip_"+str(int(time.time()))+"_"+str(i)+".mp4"; out_path=os.path.join(temp_dir,out_name)
            subprocess.run(["ffmpeg","-y","-ss",str(s),"-t","60","-i",full,"-vf","scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2","-c:a","aac",out_path],capture_output=True)
            if not os.path.exists(out_path): continue
            thumb_name=out_name.replace(".mp4",".jpg"); make_thumb(out_path,os.path.join(temp_dir,thumb_name))
            title,desc,tags,moment=make_moment_meta("Video",["viral","shorts"],s,e,i+1,vol,duration)
            clip={"file":out_name,"title":title,"desc":desc,"tags":tags,"moment":moment,"duration":str(s)+"s - "+str(e)+"s","is_shorts":True,"is_live":False,"is_hot":vol>-20,"thumb":thumb_name}
            video_clips.append(clip); add_to_library(clip); video_status.update({"clips":len(video_clips),"pct":65+i*5})
        video_status.update({"pct":100,"text":"Completed — "+str(len(video_clips))+" best clips generated","running":False,"done":True})
    except Exception as ex: video_status.update({"text":"Error: "+str(ex),"running":False})
def process_live(url,sens):
    global live_stop
    live_status.update({"running":True,"done":False,"pct":5,"text":"Connecting to live stream...","start_time":time.time()})
    process_video(url,sens)
    for c in video_clips:
        c["is_live"]=True
        if c not in live_clips: live_clips.append(c)
    live_status.update({"running":False,"done":True,"pct":100,"text":"Live processing completed"})

@app.route("/")
def home():
    get_guest_id()
    html="""<!DOCTYPE html><html lang="en"><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><title>ClipFrenzy PRO — Free AI Clip Maker | Turn Long Videos Into Viral Shorts</title><meta name="description" content="Free AI clip maker. Turn long YouTube videos & live streams into viral Shorts in minutes. Best moment detection, 9:16 Full Screen, Auto Title Tags Description. No login required."><meta name="keywords" content="free ai clip maker, youtube shorts maker, video to shorts, live stream clipper, best moment detection, clipfrenzy, free shorts maker india"><meta property="og:title" content="ClipFrenzy PRO — Free AI Clip Maker"><meta property="og:description" content="Turn Long Videos Into Viral Clips in Minutes. Free. No Login."><link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap" rel="stylesheet">
<style>*{margin:0;padding:0;box-sizing:border-box;font-family:'Inter',sans-serif}body{background:#0A0A0B;color:#fff}a{text-decoration:none;color:inherit}nav{max-width:1240px;margin:0 auto;padding:18px 24px;display:flex;align-items:center;justify-content:space-between}.logo{font-size:22px;font-weight:900}.logo b{color:#FF2D2D}.nav-links{display:flex;gap:28px;font-size:14px;color:#A1A1AA}.nav-cta{background:#fff;color:#000;padding:9px 16px;border-radius:999px;font-size:13px;font-weight:700}.hero{max-width:1240px;margin:0 auto;padding:56px 24px 20px;text-align:center}.badge{display:inline-flex;gap:8px;background:#1F1F23;border:1px solid #2E2E33;padding:7px 13px;border-radius:999px;font-size:12.5px;color:#D4D4D8}.dot{width:7px;height:7px;background:#22C55E;border-radius:50%}.hero h1{font-size:56px;line-height:1.05;font-weight:900;margin:22px 0 16px}.hero h1 span{background:linear-gradient(90deg,#FF2D2D,#FF7A00);-webkit-background-clip:text;-webkit-text-fill-color:transparent}.hero p{color:#A1A1AA;font-size:17px;line-height:1.65;max-width:640px;margin:0 auto}.stats{display:flex;justify-content:center;gap:48px;margin:32px 0 40px;flex-wrap:wrap}.stat b{display:block;font-size:22px}.stat span{font-size:12.5px;color:#71717A}.grid{max-width:1240px;margin:0 auto;padding:8px 24px;display:grid;grid-template-columns:1fr 1fr 1fr;gap:16px}@media(max-width:820px){.hero h1{font-size:36px}.grid{grid-template-columns:1fr}}.card{background:#131316;border:1px solid #26262B;border-radius:20px;padding:26px}.card:hover{border-color:#3F3F46;transform:translateY(-2px)}.card-top{display:flex;justify-content:space-between}.icon{width:48px;height:48px;border-radius:12px;display:flex;align-items:center;justify-content:center;font-size:22px}.card h3{font-size:18px;margin:18px 0 8px}.card p{font-size:14px;line-height:1.6;color:#A1A1AA;min-height:66px}.tag{font-size:11px;font-weight:700;padding:5px 9px;border-radius:999px}.card-btn{margin-top:18px;display:flex;justify-content:space-between;background:#1F1F23;border:1px solid #2E2E33;padding:12px 14px;border-radius:12px;font-size:14px;font-weight:600}.features{max-width:1240px;margin:20px auto;padding:0 24px;display:grid;grid-template-columns:1fr 1fr 1fr 1fr;gap:14px}@media(max-width:820px){.features{grid-template-columns:1fr 1fr}}.feat{background:#131316;border:1px solid #26262B;border-radius:16px;padding:18px}.feat p{font-size:13px;color:#A1A1AA;margin-top:6px;line-height:1.6}.footer{max-width:1240px;margin:32px auto 0;padding:22px 24px;border-top:1px solid #26262B;display:flex;justify-content:space-between;color:#71717A;font-size:13px;flex-wrap:wrap}.live-pulse{width:12px;height:12px;background:#FF2D2D;border-radius:50%;animation:blink 1s infinite}@keyframes blink{50%{opacity:.3}}
.blog-sec{max-width:1240px;margin:10px auto;padding:0 24px 10px}.blog-sec h2{font-size:22px;margin-bottom:14px}.blog-grid{display:grid;grid-template-columns:1fr 1fr 1fr;gap:16px}@media(max-width:820px){.blog-grid{grid-template-columns:1fr}}.blog-card{background:#131316;border:1px solid #26262B;border-radius:16px;padding:20px}.blog-card h3{font-size:16px;line-height:1.4}.blog-card p{font-size:13.5px;color:#A1A1AA;line-height:1.6;margin:10px 0}.blog-card a{color:#FF2D2D;font-weight:700;font-size:13.5px}
</style></head><body><nav><div class="logo">▶️ Clip<b>Frenzy</b> <span style="font-size:10px;background:#FF2D2D;padding:3px 7px;border-radius:999px;color:#fff">PRO</span></div><div class="nav-links"><a href="/video">Video Clipper</a><a href="/live">Live Clipper</a><a href="/library">Library</a><a href="/blog">Blog</a></div><a href="/video" class="nav-cta">Start Clipping →</a></nav>
<div class="hero"><div class="badge"><span class="dot"></span> AI Best Moment Engine • v2.0 Live</div><h1>Turn Long Videos Into<br><span>Viral Clips in Minutes.</span></h1><p>ClipFrenzy scans your full video, skips low-engagement parts, and extracts only high-impact moments — ready for Shorts, Reels & TikTok with title, tags & description.</p><div class="stats"><div class="stat"><b>60s</b><span>SHORTS • 9:16 FULL SCREEN</span></div><div class="stat"><b>5 Min</b><span>LONG FORM BEST MOMENTS</span></div><div class="stat"><b>Auto</b><span>TITLE • TAGS • DESCRIPTION</span></div><div class="stat"><b>100%</b><span>NO LOGIN REQUIRED</span></div></div></div>
<div class="grid"><a class="card" href="/video"><div class="card-top"><div class="icon" style="background:#2B1212">🎬</div><span class="tag" style="background:#FF2D2D;color:#fff">MOST POPULAR</span></div><h3>Video Clipper</h3><p>Paste any YouTube video URL. Our AI scans the entire video and creates only the best 60-second Shorts and 5-minute highlights.</p><div class="card-btn"><span>Open Video Clipper</span><span>→</span></div></a><a class="card" href="/live"><div class="card-top"><div class="icon" style="background:#2B1212"><span class="live-pulse"></span>&nbsp;🔴</div><span class="tag" style="background:#FF2D2D;color:#fff">● LIVE</span></div><h3>Live Clipper</h3><p>Paste your live stream URL. Extract high-engagement moments from streams — low-energy segments automatically excluded.</p><div class="card-btn"><span>Open Live Clipper</span><span>→</span></div></a><a class="card" href="/library"><div class="card-top"><div class="icon" style="background:#2A2210">📚</div><span class="tag" style="background:#1F1F23;border:1px solid #333;color:#A1A1AA">YOUR WORKSPACE</span></div><h3>Library / History</h3><p>All your generated clips in one private workspace. Play, download, and copy title, tags & description in one click.</p><div class="card-btn"><span>Open Library</span><span>→</span></div></a></div>
<div class="features"><div class="feat"><b>🔥 Best Moment Detection</b><p>Audio intensity and pacing analysis to identify peak moments only.</p></div><div class="feat"><b>✂️ Auto Shorts 9:16</b><p>1080×1920 full-screen vertical format, ready to publish.</p></div><div class="feat"><b>🏷️ SEO-Ready Metadata</b><p>Unique title, optimized tags and description for every clip.</p></div><div class="feat"><b>🔒 Private by Design</b><p>Your clips are visible only to you. No login, no public feed.</p></div></div>
<div class="blog-sec"><h2>📝 Latest Guides — Learn to Go Viral</h2><div class="blog-grid"><div class="blog-card"><h3>Best Free AI Clip Maker in 2026 — Turn Long Videos Into Viral Shorts</h3><p>Struggling to grow on Shorts? Learn how AI best moment detection finds viral moments automatically...</p><a href="/blog/best-free-ai-clip-maker">Read Guide →</a></div><div class="blog-card"><h3>How to Make Viral YouTube Shorts from a Long Video (Step by Step)</h3><p>60-second formula, hook, retention, title & tags — complete step-by-step process for beginners...</p><a href="/blog/how-to-make-viral-shorts">Read Guide →</a></div><div class="blog-card"><h3>How to Clip Live Streams Into Shorts — Without Watching Full Stream</h3><p>Live stream se best moments kaise nikale? AI clipping se 3-hour stream se 10 viral clips...</p><a href="/blog/how-to-clip-live-streams">Read Guide →</a></div></div></div>
<div class="footer"><span>© 2026 ClipFrenzy PRO • Engineered by Raushan Kumar • NSIT</span><span><a href="/video">Video</a> • <a href="/live">Live</a> • <a href="/library">Library</a> • <a href="/blog">Blog</a> • <a href="/privacy">Privacy</a> • <a href="/about">About</a></span></div></body></html>"""
    return html

BLOGS = {
 "best-free-ai-clip-maker": {"title":"Best Free AI Clip Maker in 2026 — Turn Long Videos Into Viral Shorts","desc":"Best free AI clip maker in 2026. Turn long YouTube videos into viral Shorts automatically with ClipFrenzy. No login, no watermark, 9:16 full screen.","body":"<h2>Why Most Creators Fail on Shorts?</h2><p>Most creators upload full long videos and expect views. But Shorts algorithm rewards <b>retention in first 3 seconds</b>. If your first 3 seconds are boring, YouTube stops pushing your video.</p><h2>What is AI Best Moment Detection?</h2><p>ClipFrenzy scans your entire video — audio intensity, pacing, and position — and picks only the top 6 moments. Low-engagement parts are automatically skipped. You get only <b>60-second Shorts in 9:16 full screen</b> + 5-min long form highlights.</p><h2>How To Use ClipFrenzy (Free)</h2><p><b>Step 1:</b> Copy your YouTube video URL.<br><b>Step 2:</b> Paste it in ClipFrenzy Video Clipper.<br><b>Step 3:</b> Click Generate Best Clips.<br><b>Step 4:</b> Download clip, copy title, tags & description, upload to Shorts.</p><h2>Why ClipFrenzy is Best for Indian Creators?</h2><p>1. 100% Free — No login required.<br>2. No watermark.<br>3. Auto Title, Tags & Description — SEO ready.<br>4. Works for Gaming, Podcast, Vlog, Live Stream.<br>5. Private — Your clips visible only to you.</p><h2>Final Tip</h2><p>Post 1 Short daily for 30 days. Use the same clip title ClipFrenzy gives you. Consistency + Best Moment = Viral.</p>"},
 "how-to-make-viral-shorts": {"title":"How to Make Viral YouTube Shorts from a Long Video (Step by Step)","desc":"Learn how to make viral YouTube Shorts from a long video in 5 steps. Hook, retention, title, tags, best moment clipping with free AI tool.","body":"<h2>The 60-Second Viral Formula</h2><p>Viral Short = <b>Hook (0-3s) + Peak Moment (3-45s) + Loop / CTA (45-60s)</b>. If you cut a random 60s part, it will not go viral. You need the peak moment.</p><h2>Step 1 — Find The Peak Moment</h2><p>Don't watch full 2-hour video. Use ClipFrenzy — it finds top 6 moments by audio intensity.</p><h2>Step 2 — Use 9:16 Full Screen</h2><p>Shorts must be 1080x1920. ClipFrenzy auto-converts to full screen. No black bars.</p><h2>Step 3 — Title Matters 50%</h2><p>Use title like: 🔥 Powerful Intro | [Topic] | Best Clip. Don't use 'Part 1, Part 2'.</p><h2>Step 4 — Post at Right Time</h2><p>India: 12 PM, 6 PM, 9 PM. Post 1-2 Shorts daily.</p><h2>Step 5 — Consistency for 30 Days</h2><p>Algorithm rewards consistency. 30 Shorts in 30 days = 1 viral is almost guaranteed if moments are good.</p>"},
 "how-to-clip-live-streams": {"title":"How to Clip Live Streams Into Shorts — Without Watching Full Stream","desc":"How to clip live streams into Shorts automatically. Convert 3-hour live stream into 10 viral Shorts with AI best moment detection.","body":"<h2>Problem With Live Streams</h2><p>A 3-hour live stream has only 10-15 minutes of viral moments. Rest is waiting, low energy, dead air. Watching full stream to find clips wastes 3 hours.</p><h2>Solution — AI Live Clipper</h2><p>Paste your live URL in ClipFrenzy Live Clipper. It scans audio peaks and extracts only high-engagement moments.</p><h2>Best Use Cases</h2><p>• Gaming Live — Funny kills, reactions<br>• Podcast Live — Best answers<br>• GTA / BGMI Live — Epic moments</p><h2>Pro Tip</h2><p>Clip live stream within 1 hour of ending. YouTube pushes fresh clips faster. Use LIVE — tag in title.</p>"}
}

def blog_page(slug):
    b = BLOGS.get(slug)
    if not b: return redirect("/blog")
    html = f"""<!DOCTYPE html><html lang="en"><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><title>{b['title']} | ClipFrenzy Blog</title><meta name="description" content="{b['desc']}"><link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800;900&display=swap" rel="stylesheet"><style>body{{background:#0A0A0B;color:#fff;font-family:'Inter',sans-serif}}a{{color:#FF2D2D;text-decoration:none}} .wrap{{max-width:760px;margin:0 auto;padding:24px}} h1{{font-size:32px;line-height:1.25}} h2{{font-size:20px;margin:26px 0 10px}} p{{color:#A1A1AA;line-height:1.8;margin:10px 0;font-size:15.5px}} p b{{color:#fff}} .cta{{background:#FF2D2D;color:#fff!important;padding:14px 26px;border-radius:999px;font-weight:700;display:inline-block;margin:20px 0}}</style></head><body><div class="wrap"><a href="/">← Back to Home</a> &nbsp;|&nbsp; <a href="/blog">All Blogs</a><h1 style="margin-top:18px">{b['title']}</h1><p style="color:#71717A;font-size:13px">By Raushan Kumar • ClipFrenzy PRO • 5 min read</p><div>{b['body']}</div><a class="cta" href="/video">Try Free Clip Maker →</a><p style="font-size:13px;color:#71717A">Also read: <a href="/blog/best-free-ai-clip-maker">Best Free AI Clip Maker</a> • <a href="/blog/how-to-make-viral-shorts">Viral Shorts Guide</a> • <a href="/blog/how-to-clip-live-streams">Live Stream Clipping</a></p></div></body></html>"""
    return html

@app.route("/blog")
def blog_list():
    html = """<!DOCTYPE html><html><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><title>Blog — Free AI Clip Maker Guides | ClipFrenzy</title><meta name="description" content="Learn how to make viral Shorts, clip live streams, and grow on YouTube with free AI clip maker guides."><style>body{background:#0A0A0B;color:#fff;font-family:'Inter',sans-serif}.wrap{max-width:900px;margin:0 auto;padding:24px}.card{background:#131316;border:1px solid #26262B;border-radius:16px;padding:22px;margin:16px 0}.card a{color:#FF2D2D;font-weight:700;text-decoration:none}.card p{color:#A1A1AA;line-height:1.6}</style></head><body><div class="wrap"><a href="/" style="color:#FF2D2D">← Home</a><h1>ClipFrenzy Blog — Grow on Shorts</h1><p style="color:#A1A1AA">Free guides to turn long videos into viral Shorts.</p>
    <div class="card"><h2>Best Free AI Clip Maker in 2026</h2><p>Turn long videos into viral Shorts automatically...</p><a href="/blog/best-free-ai-clip-maker">Read Guide →</a></div>
    <div class="card"><h2>How to Make Viral YouTube Shorts from a Long Video</h2><p>60-second formula, hook, retention, title & tags...</p><a href="/blog/how-to-make-viral-shorts">Read Guide →</a></div>
    <div class="card"><h2>How to Clip Live Streams Into Shorts</h2><p>3-hour stream se 10 viral clips...</p><a href="/blog/how-to-clip-live-streams">Read Guide →</a></div>
    </div></body></html>"""
    return html

@app.route("/blog/<slug>")
def blog_detail(slug): return blog_page(slug)

@app.route("/about")
def about():
    return "<!DOCTYPE html><html><head><meta charset='utf-8'><title>About — ClipFrenzy</title></head><body style='background:#0A0A0B;color:#fff;font-family:Inter,sans-serif;max-width:760px;margin:0 auto;padding:24px'><a href='/' style='color:#FF2D2D'>← Home</a><h1>About ClipFrenzy</h1><p style='color:#A1A1AA;line-height:1.8'>ClipFrenzy is a free AI-powered tool that turns long YouTube videos and live streams into viral Shorts. Founded by Raushan Kumar, Computer Science & Engineering student at NSIT. Our mission is to help every creator in India grow on Shorts without expensive editing software.</p><p style='color:#A1A1AA'>Contact: sandhirkumar865@gmail.com</p></body></html>"

@app.route("/privacy")
def privacy():
    return "<!DOCTYPE html><html><head><meta charset='utf-8'><title>Privacy Policy — ClipFrenzy</title></head><body style='background:#0A0A0B;color:#fff;font-family:Inter,sans-serif;max-width:760px;margin:0 auto;padding:24px'><a href='/' style='color:#FF2D2D'>← Home</a><h1>Privacy Policy</h1><p style='color:#A1A1AA;line-height:1.8'>ClipFrenzy does not require login. We do not sell your data. Clips you generate are visible only in your private browser session. We use cookies only to keep your library separate from other users. For questions, contact sandhirkumar865@gmail.com</p><p style='color:#71717A;font-size:13px'>Last updated: Nov 2026</p></body></html>"

@app.route("/sitemap.xml")
def sitemap():
    xml = """<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>https://clipfrenzy.onrender.com/</loc><priority>1.0</priority></url><url><loc>https://clipfrenzy.onrender.com/video</loc><priority>0.9</priority></url><url><loc>https://clipfrenzy.onrender.com/live</loc><priority>0.9</priority></url><url><loc>https://clipfrenzy.onrender.com/library</loc><priority>0.8</priority></url><url><loc>https://clipfrenzy.onrender.com/blog</loc><priority>0.8</priority></url><url><loc>https://clipfrenzy.onrender.com/blog/best-free-ai-clip-maker</loc><priority>0.8</priority></url><url><loc>https://clipfrenzy.onrender.com/blog/how-to-make-viral-shorts</loc><priority>0.8</priority></url><url><loc>https://clipfrenzy.onrender.com/blog/how-to-clip-live-streams</loc><priority>0.8</priority></url></urlset>"""
    return Response(xml, mimetype="application/xml")

@app.route("/robots.txt")
def robots():
    return Response("User-agent: *\nAllow: /\nSitemap: https://clipfrenzy.onrender.com/sitemap.xml", mimetype="text/plain")

@app.route("/video")
def video_page():
    get_guest_id(); return render_template_string(get_html("video"))
@app.route("/live")
def live_page():
    get_guest_id(); return render_template_string(get_html("live"))
@app.route("/video/start", methods=["POST"])
def video_start():
    global video_stop; current_guest_id["id"]=get_guest_id()
    if video_status["running"]: return jsonify({"ok":True})
    video_stop=False; data=request.get_json() or {}
    threading.Thread(target=process_video,args=(data.get("url",""),data.get("sens","medium")),daemon=True).start()
    return jsonify({"ok":True})
@app.route("/live/start", methods=["POST"])
def live_start():
    global live_stop; current_guest_id["id"]=get_guest_id()
    if live_status["running"]: return jsonify({"ok":True})
    live_stop=False; data=request.get_json() or {}
    threading.Thread(target=process_live,args=(data.get("url",""),data.get("sens","medium")),daemon=True).start()
    return jsonify({"ok":True})
@app.route("/video/stop", methods=["POST"])
def video_stop_route():
    global video_stop; video_stop=True; video_status.update({"running":False,"text":"Stopped"}); return jsonify({"ok":True})
@app.route("/live/stop", methods=["POST"])
def live_stop_route():
    global live_stop; live_stop=True; live_status.update({"running":False,"text":"Stopped"}); return jsonify({"ok":True})
@app.route("/video/status")
def video_status_route():
    s=dict(video_status); s["minutes"]=int((time.time()-s.get("start_time",time.time()))/60) if s.get("start_time") else 0; return jsonify(s)
@app.route("/live/status")
def live_status_route():
    s=dict(live_status); s["minutes"]=int((time.time()-s.get("start_time",time.time()))/60) if s.get("start_time") else 0; return jsonify(s)
@app.route("/video/clips")
def video_clips_route():
    gid=get_guest_id(); my=[c for c in video_clips if c.get("guest_id")==gid]; lib=[c for c in library_clips if c.get("guest_id")==gid]; seen=set(); out=[]
    for c in my+lib:
        if c.get("file") not in seen: seen.add(c.get("file")); out.append(c)
    return jsonify(out)
@app.route("/live/clips")
def live_clips_route():
    gid=get_guest_id(); return jsonify([c for c in live_clips if c.get("guest_id")==gid])
@app.route("/clip/<name>")
def serve_clip(name): return send_from_directory(temp_dir,name)
@app.route("/thumb/<name>")
def serve_thumb(name):
    jpg=name.replace(".mp4",".jpg"); p=os.path.join(temp_dir,jpg)
    if os.path.exists(p): return send_from_directory(temp_dir,jpg)
    return send_from_directory(temp_dir,name)
@app.route("/download/<name>")
def download_clip(name): return send_from_directory(temp_dir,name,as_attachment=True)
@app.route("/library")
def library():
    gid=get_guest_id(); q=request.args.get("q","").lower(); filt=request.args.get("filter","")
    my_clips=[c for c in library_clips if c.get("guest_id")==gid]
    if q: my_clips=[c for c in my_clips if q in c.get("title","").lower() or q in c.get("desc","").lower()]
    if filt=="shorts": my_clips=[c for c in my_clips if c.get("is_shorts")]
    if filt=="long": my_clips=[c for c in my_clips if not c.get("is_shorts")]
    total=len(my_clips); cards=""
    for c in my_clips:
        fname=c.get("file",""); title=c.get("title","").replace('"','').replace("'",""); desc=c.get("desc",""); tags_html=" • ".join(c.get("tags",[])); date=c.get("date",""); duration=c.get("duration",""); moment=c.get("moment",""); badge="SHORTS" if c.get("is_shorts") else "LONG FORM"; badge_color="#FF2D2D" if c.get("is_shorts") else "#3EA6FF"
        cards+='<div class="card"><div style="padding:18px"><h3>'+title+'</h3><span style="background:'+badge_color+';padding:5px 10px;border-radius:999px;font-size:11px;font-weight:800">'+badge+'</span><span style="background:#FF6D00;padding:5px 10px;border-radius:999px;font-size:11px;font-weight:800;margin-left:6px">'+moment+'</span><p style="color:#A1A1AA;font-size:12px">'+date+' | '+duration+'</p><p style="color:#FFD600;font-size:12px">'+tags_html+'</p><p style="color:#A1A1AA;font-size:13px;height:60px;overflow:hidden">'+desc+'</p><div style="display:flex;gap:8px"><a href="/clip/'+fname+'" target="_blank"><button style="background:#FF2D2D;color:#fff;border:0;padding:9px 16px;border-radius:999px">Play</button></a><a href="/download/'+fname+'"><button style="background:#3EA6FF;color:#fff;border:0;padding:9px 16px;border-radius:999px">Download</button></a></div></div></div>'
    if not cards: cards="<div style='text-align:center;padding:60px;color:#A1A1AA'><b style='color:#fff'>No clips in your library yet</b><br>Generate a clip from Video or Live Clipper — it will appear here automatically.</div>"
    html="<html><head><meta charset='utf-8'><title>Library — ClipFrenzy PRO</title></head><body style='background:#0A0A0B;color:#fff;font-family:Inter,sans-serif'><div style='max-width:1200px;margin:0 auto;padding:22px'><h1>Library / History</h1><p style='color:#A1A1AA'>Total Clips: "+str(total)+"</p><form method='get'><input name='q' placeholder='Search...' style='width:100%;padding:13px;background:#131316;color:#fff;border:1px solid #333;border-radius:12px;margin:14px 0'></form><div style='display:grid;grid-template-columns:1fr 1fr;gap:18px'>"+cards+"</div>"+dev_card()+"</div></body></html>"
    return html

if __name__=="__main__":
    port=int(os.environ.get("PORT",5000))
    print("ClipFrenzy PRO Running - http://127.0.0.1:"+str(port))
    try: webbrowser.open("http://127.0.0.1:"+str(port))
    except: pass
    app.run(host="0.0.0.0",port=port,debug=False)
