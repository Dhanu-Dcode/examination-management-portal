from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class user(db.Model):
    id = db.Column(db.Integer(), primary_key=True)
    username = db.column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role =  db.Column(db.String(20), nullable=False, default='user')
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())

class examinerprofile(db.Model):
    id = db.Column(db.Integer(), primary_key=True)
    user_id = db.Column(db.String(50), db.ForeignKey('user.id'), nullable=False)
    department = db.Column(db.String(100), nullable=False)
    approval_status = db.Column(db.String(20), nullable=False, default='pending')

class course(db.Model):
    id = db.Column(db.Integer(), primary_key=True)
    course_code = db.Column(db.String(20), unique=True, nullable=False)
    course_name = db.Column(db.String(120), nullable=False)
    description = db.Column(db.Text, nullable=True)

class booking(db.Model):
    id = db.Column(db.Integer(), primary_key=True)
    student_id = db.Column(db.String(50), db.ForeignKey('user.id'), nullable=False)
    slot_id = db.Column(db.String(50), db.ForeignKey('slot.id'), nullable=False)
    status = db.Column(db.String(20), nullable=False, default='Not Confirmed')
    booked_at = db.Column(db.DateTime, default=db.func.current_timestamp())

class evaluation(db.Model):
    id = db.Column(db.String(50), primary_key=True)
    booking_id = db.Column(db.Integer(), db.ForeignKey('booking.id'), nullable=False)
    marks = db.Column(db.Float, nullable=False)
    remarks = db.Column(db.Text, nullable=True)
    evaluated_at = db.Column(db.DateTime, default=db.func.current_timestamp())
