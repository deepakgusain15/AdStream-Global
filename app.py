import os, time, random
from flask import Flask, render_template, jsonify, request, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy
from flask_mail import Mail, Message
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
CORS(app)
app.secret_key = 'ADSTREAM_FINAL_GOD_MODE_2026'
app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USERNAME'] = 'Your Email' 
app.config['MAIL_PASSWORD'] = 'Your Password' 
app.config['MAIL_DEFAULT_SENDER'] = ('AdStream Pro', 'deepakgusain2005@gmail.com')
mail = Mail(app)

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///adstream_v25.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

camera_state = {"is_watching": False}

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column(db.String(300), nullable=False)
    balance = db.Column(db.Float, default=0.0) 
    last_update = db.Column(db.Float, default=time.time())

AD_LIST = [
    {
        "url": "https://www.w3schools.com/html/mov_bbb.mp4", 
        "brand": "https://www.nykaa.com"
    },
    {
        "url": "https://vjs.zencdn.net/v/oceans.mp4", 
        "brand": "https://www.lakmeindia.com"
    },
    {
        "url": "https://media.w3.org/2010/05/sintel/trailer.mp4", 
        "brand": "https://www.ralphlauren.global"
    }
]
@app.route('/')
def home(): return render_template('welcome.html')

@app.route('/send_otp', methods=['POST'])
def send_otp():
    data = request.get_json()
    email = data.get('contact')
    otp = str(random.randint(111111, 999999))
    session['auth_otp'] = otp
    try:
        msg = Message('Verification Token', recipients=[email])
        msg.body = f"AdStream Pro Activation Code: {otp}"
        mail.send(msg)
        return jsonify({"status": "success", "msg": "Token Sent!"})
    except Exception as e:
        return jsonify({"status": "error", "msg": str(e)})

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        if request.form.get('otp') == session.get('auth_otp'):
            u = User(username=request.form.get('username'), email=request.form.get('contact'), 
                     password_hash=generate_password_hash(request.form.get('password')))
            db.session.add(u); db.session.commit()
            return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        u = User.query.filter_by(email=request.form.get('contact')).first()
        if u and check_password_hash(u.password_hash, request.form.get('password')):
            session['user_id'] = u.id
            u.last_update = time.time()
            db.session.commit()
            return redirect(url_for('dashboard'))
    return render_template('login.html')

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session: return redirect(url_for('login'))
    u = User.query.get(session.get('user_id'))
    return render_template('index.html', name=u.username)

@app.route('/get_infinite_ads')
def api_ads():
    ads_data = [
        {"url": "/static/nykaa.mp4", "brand": "https://www.nykaa.com"},
        {"url": "/static/lakme.mp4", "brand": "https://www.lakmeindia.com"},
        {"url": "/static/polo.mp4", "brand": "https://www.ralphlauren.global"}
    ]
    return jsonify({"ads": ads_data})

@app.route('/get_ad_link/<vid>')
def api_link(vid): return jsonify({"url": AD_DATA.get(vid, "https://www.google.com")})

@app.route('/update_watching/<status>')
def api_update(status):
    camera_state["is_watching"] = (status == "true") 
    
    u = User.query.get(session.get('user_id'))
    if u:
        now = time.time()
        if camera_state["is_watching"]:
            u.balance += (360.0 / 3600) * (now - u.last_update)
        
        u.last_update = now
        db.session.commit()
    return jsonify({"status": "synced"})

@app.route('/get_data')
def get_data():
    u = User.query.get(session.get('user_id'))
    if u:
        return jsonify({
            "balance": u.balance,
            "watching": camera_state["is_watching"], 
            "name": u.username
        })
    return jsonify({"error": "unauthorized"}), 401
@app.route('/withdraw')
def withdraw(): return render_template('withdraw.html')

@app.route('/logout')
def logout(): session.clear(); return redirect(url_for('home'))

if __name__ == '__main__':
    with app.app_context(): db.create_all()
    app.run(host='0.0.0.0', port=5000, debug=True)