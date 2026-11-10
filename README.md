# Examination Management Portal (EMP)

## Project Description
A web application that simplifies examination scheduling, slot booking, examiner availability, and evaluation management for Admins, Examiners, and Students.

The system supports three roles:
- Admin
- Examiner
- Student

## Technologies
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
- Student and Examiner Registration/Login
- Password Hashing
- Role-Based Access Control
- Admin Dashboard
- Course Management (CRUD)
- Examination Management (CRUD)
- Examination Rubric Management (CRUD)
- Examination Timeline Configuration

## Database Models
- User
- ExaminerProfile
- Course
- Examination
- ExaminationRubric
- ExaminationSlot
- Booking
- Evaluation

## Project Status

**Milestone 0:** GitHub Repository Setup – Completed

**Milestone 1:** Database Models and Schema Setup – Completed

**Milestone 2:** Authentication and Role-Based Access – Completed

**Milestone 3:** Admin Dashboard and Examination Management – In Progress

### Remaining Features
- Examiner Management
- Slot Creation and Booking
- Booking Management and Rescheduling
- Search Functionality
- Examination and Booking History

## How to Run

Install dependencies:

```bash
pip install flask flask-sqlalchemy flask-login werkzeug