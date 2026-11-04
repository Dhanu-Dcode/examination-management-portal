from flask import Flask, render_template, request
from models import db, user, examiner_profile
from werkzeug.security import generate_password_hash
from flask_login import LoginManager

app = Flask(__name__)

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
    return user.query.get(int(user_id))

@app.route("/")
def home():
    return render_template("base.html")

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

if __name__ == "__main__":
    app.run(debug=True)