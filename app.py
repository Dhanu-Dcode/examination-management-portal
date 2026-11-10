from flask import Flask, render_template, request, redirect, url_for,flash
from models import (db, user, examiner_profile, course, examination, examination_slot, booking, examination_rubric)
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from datetime import datetime

app = Flask(__name__)
app.config['SECRET_KEY'] = 'emp-dev-secret-key'

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///maindb.db'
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
        return "Registration successful!"

    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        existing_user = user.query.filter_by(email=email).first()
        if existing_user and check_password_hash(existing_user.password_hash, password):
            login_user(existing_user)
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
    db.session.delete(selected_course)
    db.session.commit()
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
    db.session.delete(selected_exam)
    db.session.commit()

    return redirect(url_for("manage_examinations"))

# VIEW EXAMINATION RUBRICS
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

# ADMIN - EXAMINER MANAGEMENT
@app.route("/admin/examiners")
@login_required
def manage_examiners():
    if current_user.role != "admin":
        return "Access denied!", 403
    examiners = examiner_profile.query.all()
    return render_template("Admin/Examiner/examiners.html", examiners=examiners)

# APPROVE EXAMINER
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


# DEACTIVATE EXAMINER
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

# REACTIVATE EXAMINER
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

@app.route("/examiner")
@login_required
def examiner_dashboard():
    if current_user.role != "examiner":
        return "Access denied!", 403
    profile = examiner_profile.query.filter_by(user_id=current_user.id).first()
    if not profile or profile.approval_status != "approved":
        return "Your account is in Pending status. Please wait for approval!"
    return "Welcome to the Examiner Dashboard!"

@app.route("/student")
@login_required
def student_dashboard():
    if current_user.role != "student":
        return "Access denied!", 403
    return "Welcome to the Student Dashboard!"

@app.route("/logout")
@login_required
def logout():
    logout_user()
    return "Logged out successfully!"

if __name__ == "__main__":
    app.run(debug=True)