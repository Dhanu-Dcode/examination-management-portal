# user: Stores user credentials, role, account status and registration date.
    # user -> booking:
    # One student can make multiple bookings.


# examiner_profile: Stores examiner details, department and admin approval status.
    # examiner_profile -> examination_slot:
    # One examiner can create multiple examination slots.


# course: Stores course code, course name and description.
    # course -> examination:
    # One course can have multiple examinations.


# booking: Stores student bookings, selected examination slots and booking status.
    # booking -> evaluation:
    # One booking can have one evaluation.


# examination_slot: Stores examination timings, assigned examiner, capacity and availability.
    # examination_slot -> booking:
    # One slot can have multiple student bookings.


# evaluation: Stores the marks, remarks and evaluation date for each booking.
    # The examiner uses the examination's rubric criteria to evaluate the student.


# examination: Stores examination details, associated course, status and booking timelines.
    # examination -> examination_rubric:
    # One examination can have multiple evaluation criteria.


# examination_rubric: Stores examination assessment criteria, descriptions and maximum marks.
    # Its criteria are used during the evaluation of a student's booking

from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin 
#It gives your existing user model some built-in properties and methods that Flask-Login needs to manage user accounts. s
db = SQLAlchemy()

class user(UserMixin, db.Model):
    id = db.Column(db.Integer(), primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())
    examiner_profile = db.relationship("examiner_profile", backref="user", uselist=False)
    bookings = db.relationship("booking", backref="student", lazy=True)

class examiner_profile(db.Model):
    id = db.Column(db.Integer(), primary_key=True)
    user_id = db.Column(db.Integer(), db.ForeignKey('user.id'), unique=True, nullable=False)
    department = db.Column(db.String(100), nullable=False)
    approval_status = db.Column(db.String(20), nullable=False, default='pending')
    slots = db.relationship('examination_slot', backref='examiner')

class course(db.Model):
    id = db.Column(db.Integer(), primary_key=True)
    course_code = db.Column(db.String(20), unique=True, nullable=False)
    course_name = db.Column(db.String(120), nullable=False)
    description = db.Column(db.Text, nullable=True)
    examinations = db.relationship('examination', backref='course')


class booking(db.Model):
    id = db.Column(db.Integer(), primary_key=True)
    student_id = db.Column(db.Integer(), db.ForeignKey('user.id'), nullable=False)
    slot_id = db.Column(db.Integer(), db.ForeignKey('examination_slot.id'), nullable=False)
    status = db.Column(db.String(20), nullable=False, default='Not Confirmed')
    booked_at = db.Column(db.DateTime, default=db.func.current_timestamp())
    evaluation = db.relationship("evaluation", backref="booking", uselist=False)

class examination_slot(db.Model):
    id = db.Column(db.Integer(), primary_key=True)
    examination_id = db.Column(db.Integer(), db.ForeignKey('examination.id'), nullable=False)
    examiner_id = db.Column(db.Integer(), db.ForeignKey('examiner_profile.id'), nullable=False)
    start_time = db.Column(db.DateTime, nullable=False)
    end_time = db.Column(db.DateTime, nullable=False)
    capacity = db.Column(db.Integer(), nullable=False)
    status = db.Column(db.String(20), nullable=False, default='Available')
    bookings = db.relationship('booking', backref='slot')

class evaluation(db.Model):
    id = db.Column(db.Integer(), primary_key=True)
    booking_id = db.Column(db.Integer(), db.ForeignKey('booking.id'), unique=True, nullable=False)
    marks = db.Column(db.Float, nullable=False)
    remarks = db.Column(db.Text, nullable=True)
    evaluated_at = db.Column(db.DateTime, default=db.func.current_timestamp())

class examination(db.Model):
    id = db.Column(db.Integer(), primary_key=True)
    course_id = db.Column(db.Integer(), db.ForeignKey('course.id'), nullable=False)
    exam_name = db.Column(db.String(120), nullable=False)
    description = db.Column(db.Text, nullable=True)
    status = db.Column(db.String(20), nullable=False, default='Scheduled')
    slot_creation_start = db.Column(db.DateTime, nullable=False)
    slot_creation_end = db.Column(db.DateTime, nullable=False)
    booking_start = db.Column(db.DateTime, nullable=False)
    booking_end = db.Column(db.DateTime, nullable=False)
    slots = db.relationship('examination_slot', backref='examination')
    rubrics = db.relationship('examination_rubric', backref='examination')

class examination_rubric(db.Model):
    id = db.Column(db.Integer(), primary_key=True)
    examination_id = db.Column(db.Integer(), db.ForeignKey('examination.id'), nullable=False)
    criterion = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, nullable=True)
    max_marks = db.Column(db.Float, nullable=False)