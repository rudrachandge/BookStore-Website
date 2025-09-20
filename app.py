from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.utils import secure_filename
import os

# === Initialize Flask App ===
app = Flask(__name__, instance_relative_config=True)
app.secret_key = 'supersecretkey'

# === Ensure instance & uploads folder exist ===
os.makedirs(app.instance_path, exist_ok=True)
UPLOAD_FOLDER = os.path.join('static', 'uploads')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# === Configuration ===
app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{os.path.join(app.instance_path, 'app.db')}"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# === Initialize DB ===
db = SQLAlchemy(app)

# === Models ===
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(150), nullable=False)

class Ad(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=False)
    price = db.Column(db.Float, nullable=False)
    image = db.Column(db.String(200))
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))

# === Routes ===
@app.route('/')
def home():
    ads = Ad.query.all()
    return render_template('home.html', ads=ads)

@app.route('/search')
def search():
    query = request.args.get('query')
    return f"Search results for: {query}"

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        existing = User.query.filter_by(email=email).first()
        if existing:
            flash("Email already registered.", "error")
        else:
            user = User(email=email, password=password)
            db.session.add(user)
            db.session.commit()
            flash("Registration successful!", "success")
            return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        user = User.query.filter_by(email=email, password=password).first()
        if user:
            session['user_id'] = user.id
            flash("Login successful!", "success")
            return redirect(url_for('home'))
        else:
            flash("Invalid credentials.", "danger")
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('user_id', None)
    flash("Logged out.", "info")
    return redirect(url_for('home'))

@app.route('/post-ad', methods=['GET', 'POST'])
def post_ad():
    if 'user_id' not in session:
        flash("Please login to post an ad.", "warning")
        return redirect(url_for('login'))

    if request.method == 'POST':
        title = request.form['title']
        description = request.form['description']
        price = float(request.form['price']) if request.form['price'] else 0.0
        image_file = request.files['image']

        filename = ''
        if image_file and image_file.filename != '':
            filename = secure_filename(image_file.filename)
            image_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            image_file.save(image_path)

        ad = Ad(
            title=title,
            description=description,
            price=price,
            image=filename,
            user_id=session['user_id']
        )
        db.session.add(ad)
        db.session.commit()
        flash("Ad posted successfully!", "success")
        return redirect(url_for('home'))

    return render_template('post_ad.html')

# === Run App ===
if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
