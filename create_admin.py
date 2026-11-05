#This is where we run to create our main admin account
from app import app
from models import db, user
from werkzeug.security import generate_password_hash

with app.app_context():
    #check whether a admin account already exists or nah
    existing_admin = user.query.filter_by(role="admin").first()
    if existing_admin:
        print("Admin account already exists!")
    else:
        admin_username = "admin"
        admin_email = "admin@emp.com"
        admin_password = "admin123"

        new_admin = user(username=admin_username, email=admin_email, password_hash=generate_password_hash(admin_password), role="admin", is_active=True)
        db.session.add(new_admin)
        db.session.commit()
        print("Admin account created successfully!")
