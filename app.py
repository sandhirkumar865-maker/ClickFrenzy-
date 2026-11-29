from flask import Flask, request, session, redirect, url_for

app = Flask(__name__)
app.secret_key = "test123"

@app.route('/')
def home():
    if 'user' not in session:
        return '<h1>ClickFrenzy Test OK</h1><a href="/login">Login</a>'
    return f"<h1>Hi {session['user']} - App is LIVE!</h1><a href='/logout'>Logout</a>"

@app.route('/login')
def login():
    session['user'] = 'testuser'
    return redirect(url_for('home'))

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('home'))

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=10000)
