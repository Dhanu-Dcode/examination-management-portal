from flask import Flask, render_template, request, redirect, url_for,flash
from models import (db, user, examiner_profile, course, examination, examination_slot, booking, examination_rubric, evaluation)
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from sqlalchemy import or_
import os
from datetime import datetime


app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'emp-dev-secret-key')
database_url = os.environ.get('DATABASE_URL', 'sqlite:///maindb.db')
if database_url.startswith('postgres://'):
    database_url = database_url.replace('postgres://', 'postgresql://', 1)
app.config['SQLALCHEMY_DATABASE_URI'] = database_url
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"

with app.app_context():
    db.create_all()
    print("Database tables created!")

@login_manager.user_loader
def load_user(user_id):
    return db.session.get(user, int(user_id))

@app.route("/")
def home():
    if current_user.is_authenticated:
        if current_user.role == "admin":
            return redirect(url_for("admin_dashboard"))
        elif current_user.role == "examiner":
            return redirect(url_for("examiner_dashboard"))
        elif current_user.role == "student":
            return redirect(url_for("student_dashboard"))
    return render_template("home.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        email = request.form["email"]
        password = request.form["password"]
        role = request.form["role"]

        # Allow only student and examiner registration
        if role not in ["student", "examiner"]:
            return "Invalid registration role!"

        # Check if username already exists
        existing_username = user.query.filter_by(username=username).first()

        if existing_username:
            return "Username already exists!"

        #checking if the email already exists (gets the first user with the same email)
        existing_user = user.query.filter_by(email=email).first()

        if existing_user:
            return "User with that email already exists!"
        

        #creating new user
        new_user = user(username=username, email=email, password_hash=generate_password_hash(password), role=role)

        #adding to the database
        db.session.add(new_user)
        db.session.flush()
        if role == "student":
            print("Student registered successfully!")
        elif role == "examiner":
            new_profile = examiner_profile(user_id=new_user.id, department=request.form["department"], approval_status="pending")
            db.session.add(new_profile)

        db.session.commit()
        flash("Registered", "Sucess")
        return redirect(url_for("login"))

    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        existing_user = user.query.filter_by(email=email).first()
        if existing_user and check_password_hash(existing_user.password_hash, password):
            login_user(existing_user)
            flash("login_animation", "auth_login")
            if existing_user.role == "admin":
                return redirect(url_for("admin_dashboard"))
            elif existing_user.role == "examiner":
                return redirect(url_for("examiner_dashboard"))
            elif existing_user.role == "student":
                return redirect(url_for("student_dashboard"))
        else:
            flash("Invalid email or password!", "danger")
            return redirect(url_for("login"))
    return render_template("login.html")

@app.route("/admin")
@login_required
def admin_dashboard():
    if current_user.role != "admin":
        return "Access denied!", 403
    t_courses = course.query.count()
    t_examinations = examination.query.count()
    t_examiners = examiner_profile.query.count()
    t_students = user.query.filter_by(role="student").count()
    t_slots = examination_slot.query.count()
    t_bookings = booking.query.count()
    return render_template("Admin/admin_dashboard.html", total_courses=t_courses, total_examinations=t_examinations, total_examiners=t_examiners, total_students=t_students, total_slots=t_slots, total_bookings=t_bookings)

@app.route("/admin/courses")
@login_required
def manage_courses():
    if current_user.role != "admin":
        return "Access denied!", 403
    courses = course.query.all()
    return render_template("Admin/Course/courses.html", courses=courses)

@app.route("/admin/courses/add", methods=["GET", "POST"])
@login_required
def add_course():
    if current_user.role != "admin":
        return "Access denied!", 403
    if request.method == "POST":
        course_code = request.form["course_code"]
        course_name = request.form["course_name"]
        description = request.form["description"]
        existing_course = course.query.filter_by(course_code=course_code).first()
        if existing_course:
            return "Course code already exists!"
        
        new_course = course(course_code=course_code, course_name=course_name, description=description)
        db.session.add(new_course)
        db.session.commit()

        return redirect(url_for("manage_courses"))
    return render_template("Admin/Course/add_course.html")

@app.route("/admin/courses/edit/<int:course_id>", methods=["GET", "POST"])
@login_required
def edit_course(course_id):
    if current_user.role != "admin":
        return "Access denied!", 403
    selected_course = course.query.get_or_404(course_id) #get_or_404() searches for a database record using its primary key
    if request.method == "POST":
        selected_course.course_code = request.form["course_code"]
        selected_course.course_name = request.form["course_name"]
        selected_course.description = request.form["description"]
        db.session.commit()
        return redirect(url_for("manage_courses"))
    return render_template("Admin/Course/edit_course.html", selected_course=selected_course)

@app.route("/admin/courses/delete/<int:course_id>", methods=["POST"])
@login_required
def  delete_course(course_id):
    if current_user.role != "admin":
        return "Access denied!", 403
    selected_course = course.query.get_or_404(course_id)
    if examination.query.filter_by(course_id=selected_course.id).first():
        flash("Cannot delete this course because examinations are linked to it!", "danger")
        return redirect(url_for("manage_courses"))
    db.session.delete(selected_course)
    db.session.commit()
    flash("Course deleted successfully!", "success")
    return redirect(url_for("manage_courses"))

@app.route("/admin/examinations")
@login_required
def manage_examinations():
    if current_user.role != "admin":
        return "Access denied", 403
    examinations = examination.query.all()
    return render_template("Admin/Examination/examinations.html", examinations=examinations)

@app.route("/admin/examinations/add", methods=["GET", "POST"])
@login_required
def add_examination():
    if current_user.role != "admin":
        return "Access denied!", 403
    courses = course.query.all()
    if request.method == "POST":
        course_id = int(request.form["course_id"])
        exam_name = request.form["exam_name"]
        description = request.form["description"]
        status = request.form["status"]
        slot_start = datetime.fromisoformat(request.form["slot_creation_start"])
        slot_end = datetime.fromisoformat(request.form["slot_creation_end"])
        booking_start = datetime.fromisoformat(request.form["booking_start"])
        booking_end = datetime.fromisoformat(request.form["booking_end"])

        new_exam = examination(course_id=course_id, exam_name=exam_name, description=description,status=status, slot_creation_start=slot_start, slot_creation_end=slot_end, booking_start=booking_start, booking_end=booking_end)
        db.session.add(new_exam)
        db.session.commit()
        return redirect(url_for("manage_examinations"))
    return render_template("Admin/Examination/add_examination.html", courses=courses)

@app.route("/admin/examinations/edit/<int:exam_id>", methods=["GET", "POST"])
@login_required
def edit_examination(exam_id):
    if current_user.role != "admin":
        return "Access denied!", 403
    selected_exam = examination.query.get_or_404(exam_id)
    courses = course.query.all()

    if request.method == "POST":

        selected_exam.course_id = int(request.form["course_id"])
        selected_exam.exam_name = request.form["exam_name"]
        selected_exam.description = request.form["description"]
        selected_exam.status = request.form["status"]

        selected_exam.slot_creation_start = datetime.fromisoformat(request.form["slot_creation_start"])
        selected_exam.slot_creation_end = datetime.fromisoformat(request.form["slot_creation_end"])
        selected_exam.booking_start = datetime.fromisoformat(request.form["booking_start"])
        selected_exam.booking_end = datetime.fromisoformat(request.form["booking_end"])

        db.session.commit()
        return redirect(url_for("manage_examinations"))
    return render_template("Admin/Examination/edit_examination.html", selected_exam=selected_exam, courses=courses)

@app.route("/admin/examinations/delete/<int:exam_id>", methods=["POST"])
@login_required
def delete_examination(exam_id):
    if current_user.role != "admin":
        return "Access denied!", 403
    selected_exam = examination.query.get_or_404(exam_id)
    if selected_exam.rubrics:
        flash("Cannot delete this examination because rubrics are linked to it!", "danger")
        return redirect(url_for("manage_examinations"))
    if selected_exam.slots:
        flash("Cannot delete this examination because slots are linked to it!", "danger")
        return redirect(url_for("manage_examinations"))
    db.session.delete(selected_exam)
    db.session.commit()
    flash("Examination deleted successfully!", "success")
    return redirect(url_for("manage_examinations"))

@app.route("/admin/examinations/<int:exam_id>/rubrics")
@login_required
def manage_rubrics(exam_id):
    if current_user.role != "admin":
        return "Access denied!", 403
    selected_exam = examination.query.get_or_404(exam_id)
    rubrics = examination_rubric.query.filter_by(examination_id=exam_id).all()
    return render_template("Admin/Rubric/rubrics.html", selected_exam=selected_exam, rubrics=rubrics)

@app.route("/admin/examinations/<int:exam_id>/rubrics/add", methods=["GET", "POST"])
@login_required
def add_rubric(exam_id):
    if current_user.role != "admin":
        return "Access denied!", 403
    selected_exam = examination.query.get_or_404(exam_id)
    if request.method == "POST":
        criterion = request.form["criterion"].strip()
        description = request.form["description"]

        try:
            max_marks = float(request.form["max_marks"])
        except (ValueError, TypeError):
            return "Invalid maximum marks!", 400

        if not criterion or max_marks <= 0:
            return "Invalid rubric details!", 400
        new_rubric = examination_rubric(examination_id=exam_id, criterion=criterion, description=description, max_marks=max_marks)
        db.session.add(new_rubric)
        db.session.commit()
        return redirect(url_for("manage_rubrics", exam_id=exam_id))
    return render_template("Admin/Rubric/add_rubric.html", selected_exam=selected_exam)

@app.route("/admin/rubrics/edit/<int:rubric_id>", methods=["GET", "POST"])
@login_required
def edit_rubric(rubric_id):
    if current_user.role != "admin":
        return "Access denied!", 403
    selected_rubric = examination_rubric.query.get_or_404(rubric_id)
    selected_exam = examination.query.get_or_404(selected_rubric.examination_id)

    if request.method == "POST":
        criterion = request.form["criterion"].strip()
        description = request.form["description"]

        try:
            max_marks = float(request.form["max_marks"])
        except(ValueError, TypeError):
            return "Invalid maximum marks!!", 400

        if not criterion or max_marks <= 0:
            return "Invalid rubric details!", 400
        
        selected_rubric.criterion = criterion
        selected_rubric.description = description
        selected_rubric.max_marks = max_marks

        db.session.commit()
        return redirect(url_for("manage_rubrics", exam_id=selected_exam.id))
    return render_template("Admin/Rubric/edit_rubric.html", selected_rubric=selected_rubric, selected_exam=selected_exam)

@app.route("/admin/rubrics/delete/<int:rubric_id>", methods=["POST"])
@login_required
def delete_rubric(rubric_id):
    if current_user.role != "admin":
        return "Access denied!", 403
    selected_rubric = examination_rubric.query.get_or_404(rubric_id)
    exam_id = selected_rubric.examination_id
    db.session.delete(selected_rubric)
    db.session.commit()
    return redirect(url_for("manage_rubrics", exam_id=exam_id))

@app.route("/admin/examiners")
@login_required
def manage_examiners():
    if current_user.role != "admin":
        return "Access denied!", 403
    examiners = examiner_profile.query.all()
    return render_template("Admin/Examiner/examiners.html", examiners=examiners)

@app.route("/admin/examiners/approve/<int:examiner_id>", methods=["POST"])
@login_required
def approve_examiner(examiner_id):
    if current_user.role != "admin":
        return "Access denied!", 403
    selected_examiner = examiner_profile.query.get_or_404(examiner_id)
    selected_examiner.approval_status = "approved"
    db.session.commit()
    flash("Examiner approved successfully!", "success")
    return redirect(url_for("manage_examiners"))

@app.route("/admin/examiners/deactivate/<int:examiner_id>", methods=["POST"])
@login_required
def deactivate_examiner(examiner_id):
    if current_user.role != "admin":
        return "Access denied!", 403
    selected_examiner = examiner_profile.query.get_or_404(examiner_id)
    selected_examiner.user.is_active = False
    db.session.commit()
    flash("Examiner deactivated successfully!", "warning")
    return redirect(url_for("manage_examiners"))


@app.route("/admin/examiners/activate/<int:examiner_id>", methods=["POST"])
@login_required
def activate_examiner(examiner_id):
    if current_user.role != "admin":
        return "Access denied!", 403
    selected_examiner = examiner_profile.query.get_or_404(examiner_id)
    selected_examiner.user.is_active = True
    db.session.commit()
    flash("Examiner activated successfully!", "success")
    return redirect(url_for("manage_examiners")) 

@app.route("/admin/slots")
@login_required
def manage_slots():
    if current_user.role != "admin":
        return "Access denied!", 403
    slots = examination_slot.query.order_by(examination_slot.start_time).all()
    examiners = examiner_profile.query.filter_by(approval_status="approved").all()
    return render_template("Admin/Slot/slots.html", slots=slots, examiners=examiners)

@app.route("/admin/slots/change-examiner/<int:slot_id>", methods=["POST"])
@login_required
def change_slot_examiner(slot_id):
    if current_user.role != "admin":
        return "Access denied!", 403
    slot = examination_slot.query.get_or_404(slot_id)
    examiner_id = request.form.get("examiner_id", type=int)
    examiner = examiner_profile.query.filter_by(id=examiner_id, approval_status="approved").first()
    if not examiner:
        flash("Invalid examiner selected!", "danger")
        return redirect(url_for("manage_slots"))
    slot.examiner_id = examiner.id
    db.session.commit()
    flash("Examiner reassigned successfully!", "success")
    return redirect(url_for("manage_slots"))

@app.route("/admin/bookings")
@login_required
def manage_bookings():
    if current_user.role != "admin":
        return "Access denied!", 403
    
    search = request.args.get("search", "").strip()
    bookings_query = booking.query.join(booking.student).join(booking.slot).join(examination_slot.examination).join(examination.course)
    slots = examination_slot.query.all()
    if search:
        bookings_query = bookings_query.filter(or_(user.username.ilike(f"%{search}%"), course.course_code.ilike(f"%{search}%"), examination.exam_name.ilike(f"%{search}%"), booking.status.ilike(f"%{search}%")))
    bookings = bookings_query.order_by(booking.booked_at.desc()).all()
    return render_template("Admin/Booking/bookings.html", bookings=bookings, search=search, slots=slots)

@app.route("/admin/bookings/reschedule/<int:booking_id>", methods=["POST"])
@login_required
def reschedule_booking(booking_id):
    if current_user.role != "admin":
        return "Access denied!", 403
    current_booking = booking.query.get_or_404(booking_id)
    new_slot_id = request.form.get("slot_id", type=int)
    new_slot = examination_slot.query.get(new_slot_id)
    if not new_slot:
        flash("Invalid slot selected!", "danger")
        return redirect(url_for("manage_bookings"))
    elif new_slot.start_time <= datetime.now():
        flash("Cannot reschedule to a slot that has already started!", "danger")
        return redirect(url_for("manage_bookings"))
    elif current_booking.status.lower() == "cancelled":
        flash("Cancelled bookings cannot be rescheduled!", "danger")
        return redirect(url_for("manage_bookings"))
    elif new_slot.examination_id != current_booking.slot.examination_id:
        flash("Select a slot from the same examination!", "danger")
        return redirect(url_for("manage_bookings"))
    elif new_slot.id == current_booking.slot_id:
        flash("This is already the current slot!", "warning")
        return redirect(url_for("manage_bookings"))
    booked_count = booking.query.filter(booking.slot_id == new_slot.id, db.func.lower(booking.status) != "cancelled").count()
    if booked_count >= new_slot.capacity:
        flash("Selected slot - full!!", "danger")
        return redirect(url_for("manage_bookings"))
    old_slot = current_booking.slot
    current_booking.slot_id = new_slot.id
    old_count = booking.query.filter(booking.slot_id == old_slot.id, db.func.lower(booking.status) != "cancelled").count()
    new_count = booked_count + 1
    old_slot.status = "Full" if old_count >= old_slot.capacity else "Available"
    new_slot.status = "Full" if new_count >= new_slot.capacity else "Available"
    db.session.commit()
    flash("Booking rescheduled successfully!", "success")
    return redirect(url_for("manage_bookings"))

@app.route("/admin/history")
@login_required
def historical_records():
    if current_user.role != "admin":
        return "Access denied!", 403
    search = request.args.get("search", "").strip()
    history_query = booking.query.join(booking.student).join(booking.slot).join(examination_slot.examination).join(examination.course).outerjoin(booking.evaluation).filter(or_( examination_slot.end_time < datetime.now(),evaluation.id.isnot(None)))
    if search:
        history_query = history_query.filter(or_(user.username.ilike(f"%{search}%"), course.course_code.ilike(f"%{search}%"), examination.exam_name.ilike(f"%{search}%"), booking.id == int(search) if search.isdigit() else False))
    history = history_query.order_by(examination_slot.start_time.desc()).all()
    return render_template("Admin/Booking/history.html", history=history, search=search)

@app.route("/examiner")
@login_required
def examiner_dashboard():
    if current_user.role != "examiner":
        return "Access denied!", 403
    profile = examiner_profile.query.filter_by(user_id=current_user.id).first()
    if not profile or profile.approval_status != "approved":
        return render_template("Examiner/pending_approval.html")
    slots = examination_slot.query.filter_by(examiner_id=profile.id).order_by(examination_slot.start_time).all()
    total_slots = len(slots)
    total_bookings = booking.query.join(examination_slot).filter(examination_slot.examiner_id == profile.id, db.func.lower(booking.status) != "cancelled").count()
    upcoming_slots = examination_slot.query.filter(examination_slot.examiner_id == profile.id, examination_slot.start_time >= datetime.now(), examination_slot.end_time >= datetime.now()).count()
    completed_slots = examination_slot.query.join(examination).filter(examination_slot.examiner_id == profile.id, or_(examination_slot.end_time < datetime.now(), examination.status == "Completed")).count()
    return render_template("Examiner/examiner_dashboard.html", profile=profile, slots=slots, total_slots=total_slots, total_bookings=total_bookings, upcoming_slots=upcoming_slots, completed_slots=completed_slots)

@app.route("/examiner/slots/add", methods=["GET", "POST"])
@login_required
def examiner_add_slot():
    if current_user.role != "examiner":
        return "Access denied!", 403
    profile = examiner_profile.query.filter_by(user_id=current_user.id).first()

    if not profile or profile.approval_status != "approved":
        flash("Your account is pending approval", "warning")
        return redirect(url_for("examiner_dashboard"))
    
    current_time = datetime.now()
    examinations = examination.query.filter(examination.status == "Ongoing", examination.slot_creation_start <= current_time, examination.slot_creation_end >= current_time).all()
    if request.method == "POST":
        try:
            examination_id = int(request.form.get("examination_id"))
            start_time = datetime.strptime(request.form.get("start_time"), "%Y-%m-%dT%H:%M")
            end_time = datetime.strptime(request.form.get("end_time"), "%Y-%m-%dT%H:%M")
            capacity = int(request.form.get("capacity"))
        except (ValueError, TypeError):
            flash("Please enter valid slot details!", "danger")
            return redirect(url_for("examiner_add_slot"))

        selected_exam = examination.query.filter(examination.id == examination_id, examination.status == "Ongoing", examination.slot_creation_start <= current_time, examination.slot_creation_end >= current_time).first()
        if not selected_exam:
            flash("Invalid examination or slot creation period has ended!", "danger")
            return redirect(url_for("examiner_add_slot"))
        elif start_time <= current_time or end_time <= start_time:
            flash("Please enter valid start and end times!", "danger")
            return redirect(url_for("examiner_add_slot"))
        elif capacity <= 0:
            flash("Capacity must be greater than zero!", "danger")
            return redirect(url_for("examiner_add_slot"))

        new_slot = examination_slot(examination_id=selected_exam.id, examiner_id=profile.id, start_time=start_time, end_time=end_time, capacity=capacity, status="Available")
        db.session.add(new_slot)
        db.session.commit()
        flash("Slot Have been created successfully!", "success")
        return redirect(url_for("examiner_dashboard"))
    return render_template("Examiner/add_slot_examiner.html", examinations=examinations)

@app.route("/examiner/slots")
@login_required
def examiner_slots():
    if current_user.role != "examiner":
        return "Access denied!", 403
    profile = examiner_profile.query.filter_by(user_id=current_user.id).first()
    if not profile or profile.approval_status != "approved":
        flash("Your account is pending approval", "warning")
        return redirect(url_for("examiner_dashboard"))
    slots = examination_slot.query.filter_by(examiner_id=profile.id).order_by(examination_slot.start_time).all()
    return render_template("Examiner/my_exam_slots.html", slots=slots, now=datetime.now())

@app.route("/examiner/slots/edit/<int:slot_id>", methods=["GET", "POST"])
@login_required
def examiner_edit_slot(slot_id):
    if current_user.role != "examiner":
        return "Access denied!", 403
    profile = examiner_profile.query.filter_by(user_id=current_user.id).first()
    if not profile or profile.approval_status != "approved":
        flash("Your account is pending approval", "warning")
        return redirect(url_for("examiner_dashboard"))
    slot = examination_slot.query.filter_by(id=slot_id, examiner_id=profile.id).first_or_404()
    active_bookings = booking.query.filter(booking.slot_id == slot.id, db.func.lower(booking.status) != "cancelled").count()
    if request.method == "POST":
        try:
            start_time = datetime.strptime(request.form.get("start_time"), "%Y-%m-%dT%H:%M")
            end_time = datetime.strptime(request.form.get("end_time"), "%Y-%m-%dT%H:%M")
            capacity = int(request.form.get("capacity"))
        except (ValueError, TypeError):
            flash("Please enter valid slot details!", "danger")
            return redirect(url_for("examiner_edit_slot", slot_id=slot.id))
        if start_time <= datetime.now() or end_time <= start_time:
            flash("This examination slot has already been completed and cannot be modified!", "danger")
            return redirect(url_for("examiner_edit_slot", slot_id=slot.id))
        elif capacity <= 0 or capacity < active_bookings:
            flash("Capacity cannot be less than existing bookings!", "danger")
            return redirect(url_for("examiner_edit_slot", slot_id=slot.id))
        slot.start_time = start_time
        slot.end_time = end_time
        slot.capacity = capacity
        db.session.commit()
        flash("Examination slot updated successfully!", "success")
        return redirect(url_for("examiner_slots"))
    return render_template("Examiner/edit_slot_examiner.html", slot=slot)

@app.route("/examiner/slots/delete/<int:slot_id>", methods=["POST"])
@login_required
def examiner_delete_slot(slot_id):
    if current_user.role != "examiner":
        return "Access denied!", 403
    profile = examiner_profile.query.filter_by(user_id=current_user.id).first()

    if not profile or profile.approval_status != "approved":
        flash("Your account is pending approval", "warning")
        return redirect(url_for("examiner_dashboard"))
    
    slot = examination_slot.query.filter_by(id=slot_id, examiner_id=profile.id).first_or_404()
    existing_bookings = booking.query.filter_by(slot_id=slot.id).first()
    if slot.end_time < datetime.now():
        flash("Completed slots cannot be deleted!", "danger")
        return redirect(url_for("examiner_slots"))
    
    elif existing_bookings:
        flash("Cannot delete a slot that has existing bookings!", "danger")
        return redirect(url_for("examiner_slots"))
    
    db.session.delete(slot)
    db.session.commit()

    flash("Examination slot deleted successfully!", "success")
    return redirect(url_for("examiner_slots"))

@app.route("/examiner/examinations")
@login_required
def examiner_examinations():
    if current_user.role != "examiner":
        return "Access denied!", 403
    profile = examiner_profile.query.filter_by(user_id=current_user.id).first()
    if not profile or profile.approval_status != "approved":
        flash("Your account is pending approval", "warning")
        return redirect(url_for("examiner_dashboard"))
    examinations = examination.query.join(examination_slot).filter(examination_slot.examiner_id == profile.id).distinct().all()
    return render_template("Examiner/my_examinations.html", examinations=examinations)

@app.route("/student")
@login_required
def student_dashboard():
    if current_user.role != "student":
        return "Access denied!", 403
    bookings = booking.query.filter_by(student_id=current_user.id).order_by(booking.booked_at.desc()).all()
    total_bookings = len(bookings)
    upcoming_bookings = booking.query.join(examination_slot).filter(booking.student_id == current_user.id, examination_slot.start_time >= datetime.now(), booking.status != "Cancelled").count()
    completed_bookings = booking.query.join(examination_slot).join(examination).filter(booking.student_id == current_user.id, booking.status != "Cancelled", or_(examination_slot.end_time < datetime.now(), examination.status == "Completed")).count()
    return render_template("Student/student_dashboard.html", bookings=bookings, total_bookings=total_bookings, upcoming_bookings=upcoming_bookings, completed_bookings=completed_bookings)

@app.route("/student/examinations")
@login_required
def student_examinations():
    if current_user.role != "student":
        return "Access denied!", 403
    current_time = datetime.now()
    examinations = examination.query.filter( examination.status == "Ongoing", examination.booking_start <= current_time, examination.booking_end >= current_time).all()
    return render_template("Student/student_examinations.html", examinations=examinations)

@app.route("/student/slots/<int:exam_id>")
@login_required
def student_slots(exam_id):
    if current_user.role != "student":
        return "Access denied!", 403
    current_time = datetime.now()
    selected_exam = examination.query.filter(examination.id == exam_id, examination.status == "Ongoing", examination.booking_start <= current_time, examination.booking_end >= current_time).first_or_404()
    slots = examination_slot.query.filter(examination_slot.examination_id == exam_id, examination_slot.status == "Available", examination_slot.start_time > current_time).all()
    available_slots = [slot for slot in slots if booking.query.filter_by(slot_id=slot.id).filter(booking.status != "Cancelled").count() < slot.capacity]
    return render_template("Student/student_slots.html", selected_exam=selected_exam, slots=available_slots)

@app.route("/student/book/<int:slot_id>", methods=["POST"])
@login_required
def student_book_slot(slot_id):
    if current_user.role != "student":
        return "Access denied!", 403
    current_time = datetime.now()
    slot = examination_slot.query.get_or_404(slot_id)
    exam = examination.query.filter(examination.id == slot.examination_id, examination.status == "Ongoing", examination.booking_start <= current_time, examination.booking_end >= current_time).first()
    existing_booking = booking.query.filter_by(student_id=current_user.id, slot_id=slot.id).filter(booking.status != "Cancelled").first()
    total_bookings = booking.query.filter_by(slot_id=slot.id).filter(booking.status != "Cancelled").count()
    if slot.status != "Available":
        flash("This slot is not available!", "danger")
        return redirect(url_for("student_dashboard"))
    elif slot.start_time <= current_time:
        flash("This slot has already started!", "danger")
        return redirect(url_for("student_dashboard"))
    if not exam:
        flash("Booking period has ended!", "danger")
        return redirect(url_for("student_dashboard"))
    elif existing_booking:
        flash("You have already booked this slot!", "warning")
        return redirect(url_for("student_slots", exam_id=slot.examination_id))
    elif total_bookings >= slot.capacity:
        flash("This slot is full!", "danger")
        return redirect(url_for("student_slots", exam_id=slot.examination_id))
    new_booking = booking(student_id=current_user.id, slot_id=slot.id, status="Confirmed")
    db.session.add(new_booking)
    slot.status = "Full" if total_bookings + 1 >= slot.capacity else "Available"
    db.session.commit()
    flash("Examination slot booked successfully!", "success")
    return redirect(url_for("student_dashboard"))

@app.route("/student/bookings")
@login_required
def student_bookings():
    if current_user.role != "student":
        return "Access denied!", 403
    bookings = booking.query.filter_by(student_id=current_user.id).order_by(booking.booked_at.desc()).all()
    return render_template("Student/student_bookings.html", bookings=bookings, now=datetime.now())

@app.route("/student/cancel/<int:booking_id>", methods=["POST"])
@login_required
def student_cancel_booking(booking_id):
    if current_user.role != "student":
        return "Access denied!", 403
    selected_booking = booking.query.filter_by(id=booking_id, student_id=current_user.id).first_or_404()
    if selected_booking.status == "Cancelled":
        flash("This booking is already cancelled!", "warning")
        return redirect(url_for("student_bookings"))
    elif selected_booking.slot.start_time <= datetime.now():
        flash("You cannot cancel a booking that has already started!", "danger")
        return redirect(url_for("student_bookings"))
    selected_booking.status = "Cancelled"
    active_bookings = booking.query.filter(booking.slot_id == selected_booking.slot_id, booking.status != "Cancelled").count()
    selected_booking.slot.status = "Full" if active_bookings >= selected_booking.slot.capacity else "Available"
    db.session.commit()
    flash("Booking cancelled successfully!", "success")
    return redirect(url_for("student_bookings"))


@app.route("/examiner/completed-bookings")
@login_required
def examiner_completed_bookings():
    if current_user.role != "examiner":
        return "Access denied!", 403
    profile = examiner_profile.query.filter_by(user_id=current_user.id).first()
    if not profile or profile.approval_status != "approved":
        flash("Your account is pending approval", "warning")
        return redirect(url_for("examiner_dashboard"))
    completed_bookings = booking.query.join(examination_slot).join(examination).filter(examination_slot.examiner_id == profile.id, booking.status != "Cancelled", or_(examination_slot.end_time < datetime.now(), examination.status == "Completed")).order_by(examination_slot.end_time.desc()).all()
    return render_template("Examiner/completed_bookings.html", bookings=completed_bookings)

@app.route("/admin/students")
@login_required
def manage_students():
    if current_user.role != "admin":
        return "Access denied!", 403
    search = request.args.get("search", "").strip()
    student_query = user.query.filter_by(role="student")
    if search:
        student_query = student_query.filter(or_(user.username.ilike(f"%{search}%"), user.id == int(search) if search.isdigit() else False))
    students = student_query.order_by(user.id).all()
    return render_template("Admin/Student/students.html", students=students, search=search)

@app.route("/examiner/evaluate/<int:booking_id>", methods=["GET", "POST"])
@login_required
def examiner_evaluate_booking(booking_id):
    if current_user.role != "examiner":
        return "Access denied!", 403
    profile = examiner_profile.query.filter_by(user_id=current_user.id).first()
    if not profile or profile.approval_status != "approved":
        flash("Your account is pending approval", "warning")
        return redirect(url_for("examiner_dashboard"))
    selected_booking = booking.query.join(examination_slot).join(examination).filter(booking.id == booking_id, examination_slot.examiner_id == profile.id, or_(examination_slot.end_time < datetime.now(), examination.status == "Completed"), booking.status != "Cancelled").first_or_404()
    if selected_booking.evaluation:
        flash("This booking has already been evaluated.", "warning")
        return redirect(url_for("examiner_completed_bookings"))
    if request.method == "POST":
        try:
            marks = float(request.form.get("marks"))
        except (ValueError, TypeError):
            flash("Please enter valid marks.", "danger")
            return redirect(url_for("examiner_evaluate_booking", booking_id=booking_id))
        remarks = request.form.get("remarks")
        if marks < 0:
            flash("Marks cannot be negative.", "danger")
            return redirect(url_for("examiner_evaluate_booking", booking_id=booking_id))
        total_max_marks = sum(r.max_marks for r in selected_booking.slot.examination.rubrics)
        if selected_booking.slot.examination.rubrics and marks > total_max_marks:
            flash("Marks cannot exceed the maximum examination marks!", "danger")
            return redirect(url_for("examiner_evaluate_booking", booking_id=booking_id))
        new_evaluation = evaluation(booking_id=selected_booking.id, marks=marks, remarks=remarks)
        db.session.add(new_evaluation)
        db.session.commit()
        flash("Evaluation submitted successfully!", "success")
        return redirect(url_for("examiner_completed_bookings"))
    return render_template("Examiner/evaluate_booking.html", booking=selected_booking)

@app.route("/student/results")
@login_required
def student_results():
    if current_user.role != "student":
        return "Access denied!", 403
    student_bookings = booking.query.filter_by(student_id=current_user.id).order_by(booking.booked_at.desc()).all()
    return render_template("Student/results.html", bookings=student_bookings)
@app.route("/logout")
@login_required
def logout():
    logout_user()
    flash("logout_animation", "auth_logout")
    return redirect(url_for("home"))

if __name__ == "__main__":
    app.run(debug=True)