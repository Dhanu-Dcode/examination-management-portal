
# Examination Management Portal (EMP)

## Project Description

A web application designed to simplify examination scheduling, examiner availability, slot booking, student participation, and evaluation management for educational institutions.

The system supports three user roles:
- Admin
- Examiner
- Student

## Technologies Used

- Python
- Flask
- Flask-SQLAlchemy
- SQLite
- Flask-Login
- Werkzeug
- HTML
- Jinja2
- Bootstrap 5

## Implemented Features

### Authentication and User Management
- Student and Examiner Registration
- Login and Logout
- Secure Password Hashing
- Role-Based Access Control
- Examiner Approval and Account Management

### Admin Features
- Admin Dashboard with Statistics
- Course Management (CRUD)
- Examination Management (CRUD)
- Examination Rubric Management (CRUD)
- Examination Timeline Configuration
- Examiner Approval, Deactivation, and Reactivation
- Examination Slot Management and Examiner Reassignment
- Booking Management and Rescheduling
- Student Management
- Examination and Booking History
- Search Functionality

### Examiner Features
- Examiner Dashboard
- Examiner Profile Management
- Examination Slot Creation
- View, Edit, and Delete Examination Slots
- View Assigned Examinations
- View Completed Examination Bookings
- Student Evaluation
- Marks and Remarks Submission

### Student Features
- Student Dashboard with Statistics
- View Available Examinations
- View Available Examination Slots
- Book Examination Slots
- View Booking History
- Cancel and Rebook Examination Slots
- View Examination Results
- View Marks and Examiner Remarks

## Database Models

The application uses the following database models:

- User
- ExaminerProfile
- Course
- Examination
- ExaminationRubric
- ExaminationSlot
- Booking
- Evaluation

## Project Status

- **Milestone 0:** GitHub Repository Setup – Completed
- **Milestone 1:** Database Models and Schema Setup – Completed
- **Milestone 2:** Authentication and Role-Based Access – Completed
- **Milestone 3:** Admin Dashboard and Examination Management – Completed
- **Milestone 4:** Examiner Dashboard and Slot Management – Completed
- **Milestone 5:** Student Dashboard and Booking Management – Completed
- **Milestone 6:** Booking History and Evaluation Management – Implemented; Final Testing in Progress

## How to Run

### 1. Clone the Repository

```bash
git clone https://github.com/24f3000316/examination-management-portal.git
cd examination-management-portal
```

### 2. Install Dependencies

```bash
pip install flask flask-sqlalchemy flask-login werkzeug
```

### 3. Run the Application

```bash
python app.py
```

### 4. Open in Browser

Navigate to:

```text
http://127.0.0.1:5000/
```

The SQLite database tables are created automatically when the application starts for the first time.

## Project Objective

The objective of this project is to provide a centralized examination management system that reduces manual coordination, simplifies scheduling and booking, improves examiner availability management, and streamlines student evaluation.
