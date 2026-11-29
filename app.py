from flask import Flask, render_template_string

app = Flask(__name__)

# Tumhara Google Verification Code yaha daal diya hai
GOOGLE_VERIFICATION = '<meta name="google-site-verification" content="qwY8CiXzCOtZ1sAGIE0AT-SkkrVgEbi1IZK8PHlLrp4" />'

HTML_PAGE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    """ + GOOGLE_VERIFICATION + """
    <title>ClickFrenzy - Viral Clips & Memes</title>
    <style>
        body { font-family: Arial, sans-serif; text-align: center; padding: 40px; background: #f5f5f5; }
        h1 { color: #111; font-size: 32px; }
        p { color: #555; font-size: 18px; }
        .btn { display: inline-block; padding: 12px 25px; background: #000; color: #fff; text-decoration: none; border-radius: 8px; margin-top: 20px; }
    </style>
</head>
<body>
    <h1>🔥 ClickFrenzy 🔥</h1>
    <p>Best Viral Clips, Memes & Trending Videos</p>
    <a class="btn" href="/">Home</a>
</body>
</html>
"""

@app.route('/')
def home():
    return render_template_string(HTML_PAGE)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=10000)
