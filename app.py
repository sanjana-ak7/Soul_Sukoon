from flask import Flask, render_template, request, redirect, url_for, flash
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
import os
from datetime import datetime, timezone, timedelta
from dotenv import load_dotenv
import pytz

load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///soul_sukoon.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
migrate = Migrate(app, db)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    journals = db.relationship('Journal', backref='user', lazy=True)


class Mood(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    emotion = db.Column(db.String(50), nullable=False)
    date = db.Column(db.DateTime, default=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)

class Journal(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.Text, nullable=False)
    date = db.Column(db.DateTime, default=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    mood_tag = db.Column(db.String(50), nullable=True)  # optional mood tag

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

@app.route('/')
def home():
    return render_template('home.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        if User.query.filter_by(email=email).first():
            flash('Email already exists')
            return redirect(url_for('register'))
        
        hashed_password = generate_password_hash(password, method='pbkdf2:sha256')
        new_user = User(email=email, password=hashed_password)
        db.session.add(new_user)
        db.session.commit()
        
        return redirect(url_for('login'))
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        user = User.query.filter_by(email=email).first()
        
        if user and check_password_hash(user.password, password):
            login_user(user)
            return redirect(url_for('emotions'))
        else:
            flash('Invalid email or password')
            
    return render_template('login.html')

@app.route('/logout')
def logout():
    logout_user()
    flash('Logged out successfully!')
    response = redirect(url_for('home'))
    response.delete_cookie('session')
    return response

@app.route('/emotions')
@login_required
def emotions():
    return render_template('emotions.html')

@app.route('/recommendations/<emotion>')
@login_required
def recommendations(emotion):
    recommendations = {
        'happy': {
            'spotify': [
                '01khr3zMr3HJXHSWsrM1ia',  # Happy Hits!
                '5diXiyDAOJPn1Y8zrQUX41'   # Happy Pop
            ],
            'youtube': [
                'W7_lafxj8ok',  # Happy - Pharrell Williams
                'z-fJTXyLxlc'   # Happy Together - The Turtles
            ],
            'articles': [
                'https://www.healthline.com/health/how-to-be-happy',
                'https://positivepsychology.com/how-to-express-gratitude/#:~:text=Express%20your%20appreciation%20face%20to,everyone%20to%20feel%20the%20benefits'
            ]
        },
        'sad': {
            'spotify': [
                '5noZA872upZGtV9ikSdVom',  # Sad Hours
                '6MCCgJ0GlaEVfdAD01qSFM'   # Down in the Dumps
            ],
            'youtube': [
                'BloutcYWbJg',  # Dealing with Sadness
                '1oanOmN83fw'   # Meditation for Sadness
            ],
            'articles': [
                'https://jedfoundation.org/resource/how-to-cope-with-sadness-and-depressive-feelings/',
                'https://search.app/?link=https%3A%2F%2Fwww%2Etalkspace%2Ecom%2Fblog%2Fhow%2Dto%2Ddeal%2Dwith%2Dsadness%2F&utm_campaign=57165%2Dor%2Digacx%2Dweb%2Dshrbtn%2Diga%2Dsharing&utm_source=igadl%2Cigatpdl%2Csh%2Fx%2Fgs%2Fm2%2F5'
            ]
        },
        'frustration': {
            'spotify': [
                '6mssd1xf8QkUUfdQVMABfp',  # Life Sucks
                '3undQ3776KpFkkpNHWEv09'   # Stress Relief
            ],
            'youtube': [
                'uNmKzlh55Fo',  # Managing Frustration
                'HfsISCzokxs'   # Dealing with Frustration
            ],
            'articles': [
                'https://search.app/?link=https%3A%2F%2Fmhanational%2Eorg%2F18%2Dways%2Dcope%2Dfrustration&utm_campaign=57165%2Dor%2Digacx%2Dweb%2Dshrbtn%2Diga%2Dsharing&utm_source=igadl%2Cigatpdl%2Csh%2Fx%2Fgs%2Fm2%2F5',
                'https://www.verywellmind.com/ways-to-deal-with-frustration-3144543'
            ]
        },
        'anger': {
            'spotify': [
                '3AMTZJ1T8O0KRyCvEHXLBp',  # Anger Release
                '5tAIk2QuKEETLztlru61tI'   # Peaceful Piano
            ],
            'youtube': [
                'BsVq5R_F6RA',  # Anger Management Techniques
                'eWsBKQ_6L5M'   # Calming Meditation
            ],
            'articles': [
                'https://www.healthline.com/health/mental-health/how-to-control-anger',
                'https://www.verywellmind.com/anger-management-strategies-4178870'
            ]
        },
        'anxiety': {
            'spotify': [
                '2MP1egJOaASLH00fifr6SF',  # Anti-Anxiety
                '20iZBoFAga7CKvzIPSnTvo'   # Calm Down
            ],
            'youtube': [
                '1XCObQjSHIs',  # Anxiety Relief Meditation
                '7cqzSNgNo1M'   # Calming Anxiety
            ],
            'articles': [
                'https://www.mayoclinichealthsystem.org/hometown-health/speaking-of-health/tips-to-help-ease-anxiety',
                'https://www.verywellmind.com/manage-your-anxiety-2584184'
            ]
        },
        'stress': {
            'spotify': [
                '3QUe00yhp9mVVu5PFKFLoD',  # Stress Relief
                '52xaGwhoWW9tT6VcQ0A9Ou'   # Peaceful Meditation
            ],
            'youtube': [
                'oRQYaphAITI',  # Stress Management
                'z6X5oEIg6Ak'   # Stress Relief Meditation
            ],
            'articles': [
                'https://www.mayoclinic.org/healthy-lifestyle/stress-management/in-depth/stress-relievers/art-20047257',
                'https://www.verywellmind.com/tips-to-reduce-stress-3145195'
            ]
        }
    }
    # Add food suggestions for emotions (mapped keys)
    foods = {
        'happy': [
            'Mixed fruit bowl: banana, apple, papaya, pomegranate',
            'Yoghurt parfait: curd + honey + chopped fruits',
            'Nuts trail mix: almonds, peanuts, raisins',
            'Dark chocolate (small piece)',
            'Fruit smoothie: banana + curd + a little honey'
        ],
        'sad': [
            'Banana (instant mood booster)',
            'Warm khichdi (light, comforting)',
            'Masala chai / ginger tea',
            'Dark chocolate',
            'Sweet fruits: mango, grapes, watermelon'
        ],
        'frustration': [
            'Oats bowl: oats + milk + banana',
            'Almonds / walnuts',
            'Warm turmeric milk',
            'Green tea',
            'Spinach sabzi or palak dal',
            'Peanut chikki for slow-release energy'
        ],
        'stressed': [
            'Oats bowl: oats + milk + banana',
            'Almonds / walnuts',
            'Warm turmeric milk',
            'Green tea',
            'Spinach sabzi or palak dal',
            'Peanut chikki for slow-release energy'
        ],
        'anger': [
            'Coconut water',
            'Cucumber + carrot slices',
            'Buttermilk / chaas',
            'Watermelon',
            'Curd rice',
            'Mint lemonade'
        ],
        'anxiety': [
            'Curd or Greek yoghurt',
            'Sprouts with lemon',
            'Warm herbal tea (chamomile/lemongrass)',
            'Pumpkin seeds / flax seeds',
            'Sweet potato (boiled or roasted)',
            'Moong dal khichdi'
        ],
        'tired': [
            'Egg omelette / boiled eggs',
            'Banana or apple',
            'Peanut butter toast',
            'Poha / upma',
            'Sprouts salad',
            'Dates or jaggery chikki'
        ],
        'sick': [
            'Khichdi (moong dal + rice)',
            'Clear vegetable soup / tomato soup',
            'Steamed vegetables',
            'Papaya / orange / mosambi',
            'ORS / electrolyte water',
            'Plain curd'
        ],
        'relaxed': [
            'Fruit bowl',
            'Smoothie (banana/mango + curd)',
            'Popcorn (homemade, light salt)',
            'Paneer salad',
            'Sweet corn',
            'Honey-lemon water'
        ]
    }

    chosen = recommendations.get(emotion.lower(), {})
    chosen['foods'] = foods.get(emotion.lower(), [])

    # record user's mood selection for analytics
    if current_user.is_authenticated:
        try:
            mood_entry = Mood(emotion=emotion.lower(), user_id=current_user.id)
            db.session.add(mood_entry)
            db.session.commit()
        except Exception as e:
            db.session.rollback()
            app.logger.error('Failed to record mood entry: %s', e)

    return render_template('recommendations.html', emotion=emotion, content=chosen)


@app.route('/dashboard')
@login_required
def dashboard():
    # compute mood counts for last 7 and 30 days
    from collections import Counter
    now = datetime.utcnow()
    seven_days_ago = now - timedelta(days=7)
    thirty_days_ago = now - timedelta(days=30)

    moods_7 = Mood.query.filter(Mood.user_id==current_user.id, Mood.date>=seven_days_ago).all()
    moods_30 = Mood.query.filter(Mood.user_id==current_user.id, Mood.date>=thirty_days_ago).all()

    def counts_to_dict(moods):
        c = Counter([m.emotion for m in moods])
        return dict(c)

    counts7 = counts_to_dict(moods_7)
    counts30 = counts_to_dict(moods_30)

    # simple prediction: most common emotion in last 7 days (fallback to 30 days)
    predicted = None
    if counts7:
        predicted = max(counts7.items(), key=lambda x: x[1])[0]
    elif counts30:
        predicted = max(counts30.items(), key=lambda x: x[1])[0]

    return render_template('dashboard.html', counts7=counts7, counts30=counts30, predicted=predicted)

def utc_to_local(utc_dt):
    local_tz = pytz.timezone('Asia/Kolkata')  # Change this to your timezone
    local_dt = utc_dt.replace(tzinfo=timezone.utc).astimezone(local_tz)
    return local_dt

@app.route('/journal', methods=['GET', 'POST'])
@login_required
def journal():
    if request.method == 'POST':
        content = request.form.get('content')
        mood_tag = request.form.get('mood_tag', '').lower()
        new_journal = Journal(content=content, user_id=current_user.id, mood_tag=mood_tag or None)
        db.session.add(new_journal)
        db.session.commit()
        
        # record mood from journal if tagged
        if mood_tag:
            try:
                mood_entry = Mood(emotion=mood_tag, user_id=current_user.id)
                db.session.add(mood_entry)
                db.session.commit()
            except Exception as e:
                db.session.rollback()
                app.logger.error('Failed to record mood from journal: %s', e)
        
        flash('Journal entry saved successfully!')
        return redirect(url_for('journal'))
    
    # Get all journal entries for the current user
    journal_entries = Journal.query.filter_by(user_id=current_user.id).order_by(Journal.date.desc()).all()
    return render_template('journal.html', entries=journal_entries, convert_time=utc_to_local)

@app.after_request
def add_header(response):
    response.cache_control.max_age = 31536000  # 1 year
    return response

@app.route('/test-static')
def test_static():
    import os
    static_path = os.path.join(app.root_path, 'static', 'images')
    files = os.listdir(static_path)
    full_path = os.path.abspath(static_path)
    return f"""
    Path: {full_path}
    Files: {files}
    Working Directory: {os.getcwd()}
    Root Path: {app.root_path}
    """

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/games')
def games():
    return render_template('games.html')

@app.route('/face-emotion')
@login_required
def face_emotion():
    return render_template('face_emotion.html')

@app.route('/export/moods')
@login_required
def export_moods():
    import csv
    from io import StringIO
    from flask import send_file
    from io import BytesIO
    
    moods = Mood.query.filter_by(user_id=current_user.id).order_by(Mood.date.desc()).all()
    output = StringIO()
    writer = csv.writer(output)
    writer.writerow(['Date', 'Emotion', 'Time'])
    for mood in moods:
        dt = utc_to_local(mood.date)
        writer.writerow([dt.strftime('%Y-%m-%d'), mood.emotion, dt.strftime('%H:%M:%S')])
    
    output.seek(0)
    response = BytesIO(output.getvalue().encode('utf-8'))
    response.seek(0)
    return send_file(response, mimetype='text/csv', as_attachment=True, download_name=f'moods_{current_user.id}.csv')

@app.route('/export/journal')
@login_required
def export_journal():
    import csv
    from io import StringIO
    from flask import send_file
    from io import BytesIO
    
    entries = Journal.query.filter_by(user_id=current_user.id).order_by(Journal.date.desc()).all()
    output = StringIO()
    writer = csv.writer(output)
    writer.writerow(['Date', 'Time', 'Mood Tag', 'Content'])
    for entry in entries:
        dt = utc_to_local(entry.date)
        writer.writerow([dt.strftime('%Y-%m-%d'), dt.strftime('%H:%M:%S'), entry.mood_tag or '', entry.content[:200]])
    
    output.seek(0)
    response = BytesIO(output.getvalue().encode('utf-8'))
    response.seek(0)
    return send_file(response, mimetype='text/csv', as_attachment=True, download_name=f'journal_{current_user.id}.csv')

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True) 