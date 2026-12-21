from flask import Flask, render_template, request, redirect, url_for, session, flash, abort
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
from datetime import datetime
import os

app = Flask(__name__)
# Local development uses SQLite. On Render, DATABASE_URL points to managed PostgreSQL.
database_url = os.environ.get('DATABASE_URL', 'sqlite:///student_portal.db')
if database_url.startswith('postgres://'):
    database_url = database_url.replace('postgres://', 'postgresql+psycopg://', 1)
elif database_url.startswith('postgresql://'):
    database_url = database_url.replace('postgresql://', 'postgresql+psycopg://', 1)

app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'local-development-key-change-before-deployment')
app.config['SQLALCHEMY_DATABASE_URI'] = database_url
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
app.config['SESSION_COOKIE_SECURE'] = bool(os.environ.get('RENDER_EXTERNAL_HOSTNAME'))
db = SQLAlchemy(app)

class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    roll_no = db.Column(db.String(30), unique=True, nullable=False)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    phone = db.Column(db.String(20))
    dob = db.Column(db.String(20))
    gender = db.Column(db.String(30))
    address = db.Column(db.Text)
    department = db.Column(db.String(100))
    course = db.Column(db.String(100))
    year = db.Column(db.String(20))
    semester = db.Column(db.String(20))
    cgpa = db.Column(db.Float)
    attendance = db.Column(db.Float)
    guardian_name = db.Column(db.String(120))
    guardian_phone = db.Column(db.String(20))

class Complaint(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student.id'), nullable=False)
    category = db.Column(db.String(80), nullable=False)
    subject = db.Column(db.String(160), nullable=False)
    description = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(30), default='Submitted', nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    student = db.relationship('Student', backref='complaints')

class Admin(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)


def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if 'student_id' not in session and 'admin_id' not in session:
            return redirect(url_for('login'))
        return fn(*args, **kwargs)
    return wrapper

def admin_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if 'admin_id' not in session:
            abort(403)
        return fn(*args, **kwargs)
    return wrapper

@app.route('/')
def home():
    if 'student_id' in session: return redirect(url_for('dashboard'))
    if 'admin_id' in session: return redirect(url_for('admin_dashboard'))
    return redirect(url_for('login'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        roll = request.form['roll_no'].strip()
        email = request.form['email'].strip().lower()
        if Student.query.filter((Student.roll_no == roll) | (Student.email == email)).first():
            flash('That roll number or email is already registered.', 'error')
            return render_template('register.html')
        student = Student(roll_no=roll, name=request.form['name'].strip(), email=email,
                          password_hash=generate_password_hash(request.form['password']),
                          department=request.form.get('department'), course=request.form.get('course'))
        db.session.add(student); db.session.commit()
        flash('Account created. Please log in.', 'success')
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        role = request.form.get('role')
        if role == 'admin':
            user = Admin.query.filter_by(username=request.form['username'].strip()).first()
            if user and check_password_hash(user.password_hash, request.form['password']):
                session.clear(); session['admin_id'] = user.id
                return redirect(url_for('admin_dashboard'))
        else:
            user = Student.query.filter_by(roll_no=request.form['username'].strip()).first()
            if user and check_password_hash(user.password_hash, request.form['password']):
                session.clear(); session['student_id'] = user.id
                return redirect(url_for('dashboard'))
        flash('Invalid login details.', 'error')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear(); return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    if 'admin_id' in session: return redirect(url_for('admin_dashboard'))
    student = db.session.get(Student, session['student_id'])
    return render_template('dashboard.html', student=student, complaints=Complaint.query.filter_by(student_id=student.id).order_by(Complaint.created_at.desc()).all())

@app.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    if 'admin_id' in session: return redirect(url_for('admin_dashboard'))
    student = db.session.get(Student, session['student_id'])
    if request.method == 'POST':
        fields = ['name','phone','dob','gender','address','department','course','year','semester','guardian_name','guardian_phone']
        for field in fields: setattr(student, field, request.form.get(field, '').strip())
        cgpa = request.form.get('cgpa', '').strip(); attendance = request.form.get('attendance', '').strip()
        student.cgpa = float(cgpa) if cgpa else None
        student.attendance = float(attendance) if attendance else None
        db.session.commit(); flash('Profile updated.', 'success')
        return redirect(url_for('profile'))
    return render_template('profile.html', student=student)

@app.route('/complaints', methods=['GET', 'POST'])
@login_required
def complaints():
    if 'admin_id' in session: return redirect(url_for('admin_dashboard'))
    student = db.session.get(Student, session['student_id'])
    if request.method == 'POST':
        item = Complaint(student_id=student.id, category=request.form['category'], subject=request.form['subject'].strip(), description=request.form['description'].strip())
        db.session.add(item); db.session.commit(); flash('Complaint submitted successfully.', 'success')
        return redirect(url_for('complaints'))
    items = Complaint.query.filter_by(student_id=student.id).order_by(Complaint.created_at.desc()).all()
    return render_template('complaints.html', complaints=items)

@app.route('/admin')
@admin_required
def admin_dashboard():
    return render_template('admin.html', students=Student.query.order_by(Student.name).all(), complaints=Complaint.query.order_by(Complaint.created_at.desc()).all())

@app.route('/admin/complaint/<int:complaint_id>', methods=['POST'])
@admin_required
def update_complaint(complaint_id):
    item = db.session.get(Complaint, complaint_id) or abort(404)
    status = request.form.get('status')
    if status not in ['Submitted', 'Under Review', 'Resolved', 'Rejected']: abort(400)
    item.status = status; db.session.commit(); flash('Complaint status updated.', 'success')
    return redirect(url_for('admin_dashboard'))

with app.app_context():
    db.create_all()
    # Create an admin only when credentials are explicitly supplied as environment variables.
    admin_username = os.environ.get('ADMIN_USERNAME')
    admin_password = os.environ.get('ADMIN_PASSWORD')
    if admin_username and admin_password and not Admin.query.filter_by(username=admin_username).first():
        db.session.add(Admin(username=admin_username, password_hash=generate_password_hash(admin_password)))
        db.session.commit()

if __name__ == '__main__':
    app.run(debug=True)
