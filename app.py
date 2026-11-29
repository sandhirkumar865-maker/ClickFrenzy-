from flask import Flask, render_template_string

app = Flask(__name__)

GOOGLE_VERIFICATION = '<meta name="google-site-verification" content="qwY8CiXzCOtZ1sAGIE0AT-SkkrVgEbi1IZK8PHlLrp4" />'

BASE_STYLE = """
<style>
    body { font-family: Arial, sans-serif; text-align: center; padding: 20px; background: #f5f5f5; margin: 0; }
    .nav { background: #000; padding: 15px; }
    .nav a { color: #fff; text-decoration: none; margin: 0 15px; font-weight: bold; }
    h1 { color: #111; font-size: 32px; }
    p { color: #555; font-size: 18px; line-height: 1.6; }
    .card { background: #fff; padding: 20px; margin: 20px auto; max-width: 700px; border-radius: 12px; text-align: left; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
    .btn { display: inline-block; padding: 12px 25px; background: #000; color: #fff; text-decoration: none; border-radius: 8px; margin-top: 10px; }
</style>
"""

@app.route('/')
def home():
    html = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        {GOOGLE_VERIFICATION}
        <title>ClickFrenzy - Viral Clips, Memes & Trending Videos</title>
        <meta name="description" content="ClickFrenzy - Best Viral Clips, Funny Memes, Trending Videos and Free AI Tools.">
        {BASE_STYLE}
    </head>
    <body>
        <div class="nav">
            <a href="/">Home</a>
            <a href="/blog">Blog</a>
        </div>
        <h1>🔥 ClickFrenzy 🔥</h1>
        <p>Best Viral Clips, Memes & Trending Videos</p>
        <div class="card">
            <h2>🔥 Trending Now</h2>
            <p>Daily new viral clips and memes. Stay tuned for fresh content every day!</p>
            <a class="btn" href="/blog">Read Blog</a>
        </div>
    </body>
    </html>
    """
    return render_template_string(html)

@app.route('/blog')
def blog():
    html = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        {GOOGLE_VERIFICATION}
        <title>Blog - ClickFrenzy | Free AI Clip Maker & Viral Tricks</title>
        <meta name="description" content="Learn how to make viral clips, free AI tools and trending tricks on ClickFrenzy Blog.">
        {BASE_STYLE}
    </head>
    <body>
        <div class="nav">
            <a href="/">Home</a>
            <a href="/blog">Blog</a>
        </div>
        <h1>📝 ClickFrenzy Blog</h1>
        <div class="card">
            <h2>1. How to Make Viral Clips for Free?</h2>
            <p>Use free AI tools like CapCut, Canva and ChatGPT to create viral reels in 10 minutes. Pick trending audio, add captions, and post daily.</p>
        </div>
        <div class="card">
            <h2>2. Top 5 Free AI Tools for Creators in 2026</h2>
            <p>CapCut for editing, Canva for thumbnails, ChatGPT for scripts, ElevenLabs for voice, and Pika for AI video. All have free plans.</p>
        </div>
        <div class="card">
            <h2>3. How to Grow on Instagram Fast?</h2>
            <p>Post 1 reel daily, use 3 trending hashtags, reply to comments in first 30 minutes, and keep your videos under 30 seconds.</p>
        </div>
        <a class="btn" href="/">Back to Home</a>
    </body>
    </html>
    """
    return render_template_string(html)

@app.route('/sitemap.xml')
def sitemap():
    xml = """<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url>
    <loc>https://clickfrenzy.onrender.com/</loc>
    <lastmod>2026-11-29</lastmod>
    <changefreq>daily</changefreq>
    <priority>1.0</priority>
  </url>
  <url>
    <loc>https://clickfrenzy.onrender.com/blog</loc>
    <lastmod>2026-11-29</lastmod>
    <changefreq>daily</changefreq>
    <priority>0.8</priority>
  </url>
</urlset>"""
    return xml, 200, {'Content-Type': 'application/xml'}

@app.route('/robots.txt')
def robots():
    txt = "User-agent: *\nAllow: /\nSitemap: https://clickfrenzy.onrender.com/sitemap.xml"
    return txt, 200, {'Content-Type': 'text/plain'}

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=10000)
