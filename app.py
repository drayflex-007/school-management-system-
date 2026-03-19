

school_mgmt/
│
├── app.py
├── models.py
├── config.py
├── requirements.txt
├── templates/
│   ├── login.html
│   ├── dashboard.html
│   ├── students.html
│   ├── teachers.html
│   ├── attendance.html
│   ├── results.html
│   ├── report.html


---

⚙️ requirements.txt

Flask
Flask-SQLAlchemy
Flask-Login
Werkzeug
gunicorn


---

⚙️ config.py

class Config:
    SECRET_KEY = "secretkey"
    SQLALCHEMY_DATABASE_URI = "sqlite:///school.db"
    SQLALCHEMY_TRACK_MODIFICATIONS = False

SCHOOL_NAME = "De Esteem Core Value"


---

⚙️ models.py

from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin

db = SQLAlchemy()

class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50))
    password = db.Column(db.String(200))
    role = db.Column(db.String(20))  # admin or teacher

class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    class_name = db.Column(db.String(50))

class Attendance(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer)
    date = db.Column(db.String(50))
    status = db.Column(db.String(10))

class Result(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer)
    subject = db.Column(db.String(50))
    score = db.Column(db.Integer)


---

🚀 app.py (MAIN SYSTEM)

from flask import Flask, render_template, request, redirect
from config import Config, SCHOOL_NAME
from models import db, User, Student, Attendance, Result
from flask_login import LoginManager, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)

login_manager = LoginManager(app)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


 LOGIN 
@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user = User.query.filter_by(username=request.form['username']).first()
        if user and check_password_hash(user.password, request.form['password']):
            login_user(user)
            return redirect('/dashboard')
    return render_template('login.html', school_name=SCHOOL_NAME)


 DASHBOARD 
@app.route('/dashboard')
@login_required
def dashboard():
    students = Student.query.count()
    teachers = User.query.filter_by(role="teacher").count()

    return render_template(
        'dashboard.html',
        school_name=SCHOOL_NAME,
        students=students,
        teachers=teachers
    )


 STUDENTS 
@app.route('/students', methods=['GET', 'POST'])
@login_required
def students():
    if request.method == 'POST':
        s = Student(
            name=request.form['name'],
            class_name=request.form['class']
        )
        db.session.add(s)
        db.session.commit()

    return render_template(
        'students.html',
        school_name=SCHOOL_NAME,
        students=Student.query.all()
    )


 TEACHERS 
@app.route('/teachers', methods=['GET', 'POST'])
@login_required
def teachers():
    if request.method == 'POST':
        t = User(
            username=request.form['username'],
            password=generate_password_hash(request.form['password']),
            role="teacher"
        )
        db.session.add(t)
        db.session.commit()

    return render_template(
        'teachers.html',
        school_name=SCHOOL_NAME,
        teachers=User.query.filter_by(role="teacher").all()
    )


 ATTENDANCE
@app.route('/attendance', methods=['GET', 'POST'])
@login_required
def attendance():
    if request.method == 'POST':
        a = Attendance(
            student_id=request.form['student_id'],
            date=request.form['date'],
            status=request.form['status']
        )
        db.session.add(a)
        db.session.commit()

    return render_template(
        'attendance.html',
        school_name=SCHOOL_NAME,
        students=Student.query.all()
    )


RESULTS 
@app.route('/results', methods=['GET', 'POST'])
@login_required
def results():
    if request.method == 'POST':
        r = Result(
            student_id=request.form['student_id'],
            subject=request.form['subject'],
            score=request.form['score']
        )
        db.session.add(r)
        db.session.commit()

    return render_template(
        'results.html',
        school_name=SCHOOL_NAME,
        students=Student.query.all()
    )


REPORT 
@app.route('/report')
@login_required
def report():
    results = Result.query.all()
    return render_template(
        'report.html',
        school_name=SCHOOL_NAME,
        results=results
    )


 LOGOUT 
@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect('/')


 INIT DB 
if __name__ == "__main__":
    with app.app_context():
        db.create_all()

        # CREATE ADMIN ACCOUNT (ONLY ON FIRST RUN)
        if not User.query.filter_by(username="admin").first():
            admin = User(
                username="admin",
                password=generate_password_hash("admin123"),
                role="admin"
            )
            db.session.add(admin)
            db.session.commit()

    app.run(debug=True)


---

🖥️ TEMPLATE EXAMPLE (login.html)

<h2>{{ school_name }}</h2>
<form method="POST">
  <input name="username" placeholder="Username">
  <input name="password" type="password" placeholder="Password">
  <button>Login</button>
</form>

