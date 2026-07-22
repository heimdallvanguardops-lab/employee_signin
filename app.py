from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import os

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'change-this-in-production')

# ── Database config ────────────────────────────────────────────────────────────
# PythonAnywhere MySQL (active after upgrade):
#   mysql+pymysql://HeimdallVO:<password>@HeimdallVO.mysql.pythonanywhere-services.com/HeimdallVO$employees
# Local SQLite (for development):
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get(
    'DATABASE_URL',
    'sqlite:///employees.db'
)
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)


# ── Models ─────────────────────────────────────────────────────────────────────
class Employee(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class SignInLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    employee_id = db.Column(db.Integer, db.ForeignKey('employee.id'), nullable=False)
    signed_in_at = db.Column(db.DateTime, default=datetime.utcnow)
    employee = db.relationship('Employee', backref='sign_ins')


# ── Routes ─────────────────────────────────────────────────────────────────────
@app.route('/')
def index():
    return render_template('index.html')


@app.route('/signin', methods=['GET', 'POST'])
def signin():
    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')

        employee = Employee.query.filter_by(email=email).first()
        if employee and employee.check_password(password):
            session['employee_id'] = employee.id
            session['employee_name'] = employee.name
            log = SignInLog(employee_id=employee.id)
            db.session.add(log)
            db.session.commit()
            flash(f'Welcome, {employee.name}!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid email or password.', 'danger')

    return render_template('signin.html')


@app.route('/dashboard')
def dashboard():
    if 'employee_id' not in session:
        return redirect(url_for('signin'))
    return render_template('dashboard.html', name=session['employee_name'])


@app.route('/signout')
def signout():
    session.clear()
    flash('You have been signed out.', 'info')
    return redirect(url_for('index'))


# ── Init DB (run once) ─────────────────────────────────────────────────────────
@app.cli.command('init-db')
def init_db():
    db.create_all()
    print('Database tables created.')


if __name__ == '__main__':
    app.run(debug=True)
