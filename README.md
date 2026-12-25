
# Examination Management Portal

A full-stack web-based Examination Management Portal developed using Flask as part of the IIT Madras BS Degree Programme's Modern Application Development I (MAD-I) course.

The application provides a centralized platform for managing examinations, examiner assignments, examination slots, student bookings, and examination results.

It supports three user roles — **Admin, Examiner, and Student** — each with dedicated dashboards and role-specific functionalities.

The project demonstrates practical implementation of backend development, database management, authentication, role-based access control, and full-stack web application development.

---

## Table of Contents

1. [Project Overview](#1-project-overview)
2. [Technologies Used](#2-technologies-used)
3. [User Roles and Functionalities](#3-user-roles-and-functionalities)
4. [Application Screenshots](#4-application-screenshots)
5. [Application Workflows](#5-application-workflows)
6. [Database Design](#6-database-design)
7. [Authentication and Access Control](#7-authentication-and-access-control)
8. [Project Structure](#8-project-structure)
9. [Installation and Setup](#9-installation-and-setup)
10. [Current Project Status](#10-current-project-status)
11. [Future Improvements](#11-future-improvements)

---

## 1. Project Overview

The Examination Management Portal is designed to simplify the process of organizing and managing examinations within an academic institution.

The application brings examination scheduling, student registrations, examiner assignments, examination bookings, and result management together through a single web-based platform.

Each user interacts with the application according to their assigned role.

### Main Objectives

- Provide a centralized examination management system.
- Allow administrators to manage courses, examinations, examiners, students, and examination slots.
- Enable students to browse available examinations and book examination slots.
- Allow examiners to manage assigned slots and evaluate completed examinations.
- Maintain examination booking history and evaluation records.
- Implement authentication and role-based access control.
- Provide a responsive and user-friendly interface.

---

## 2. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend application development |
| Flask | Web application framework |
| Flask-SQLAlchemy | Database ORM and management |
| SQLite | Relational database |
| Flask-Login | User authentication and session management |
| Werkzeug | Password hashing and security utilities |
| HTML5 | Webpage structure |
| CSS3 | Styling and interface design |
| Bootstrap 5 | Responsive layouts and UI components |
| Jinja2 | Dynamic HTML rendering |

---

## 3. User Roles and Functionalities

The application supports three primary user roles.

### 3.1 Administrator

The administrator manages the overall examination system and has access to administrative functionalities.

**Functionalities:**

- View the administrator dashboard and system statistics.
- Manage academic courses.
- Create, update, and manage examinations.
- Manage examiner accounts and approval status.
- Manage examination slots and examiner assignments.
- View and manage student bookings.
- Access historical examination records.
- Monitor examination activities.

### 3.2 Examiner

Examiners are responsible for handling assigned examination slots and evaluating completed examinations.

**Functionalities:**

- Register for an examiner account.
- Wait for administrator approval before accessing examiner functionality.
- View the examiner dashboard.
- View assigned examination slots.
- Monitor examination bookings.
- Access completed examination bookings.
- Evaluate eligible examination bookings.
- Submit examination marks and evaluation records.

### 3.3 Student

Students use the application to access available examinations, book examination slots, and view their results.

**Functionalities:**

- Register and log in to the application.
- Access the student dashboard.
- Browse available examinations.
- View available examination slots.
- Book eligible examination slots.
- View existing bookings.
- Cancel eligible bookings.
- Access completed examination results.
- Check whether examination results are pending or evaluated.

---

## 4. Application Screenshots

The following screenshots demonstrate the main interfaces and workflows implemented in the application.

### 4.1 Home Page

![Home Page](UI_images/home_page.png)

The home page acts as the main entry point to the application.

It introduces the Examination Management Portal and provides navigation to the authentication and registration pages.

### 4.2 Registration Page

![Registration Page](UI_images/registration_page.png)

The registration page allows new users to create accounts.

The registration form collects:

- Username
- Email address
- Password
- Department
- User role

Users can register as either students or examiners.

Examiner accounts require administrator approval before full examiner functionality becomes accessible.

### 4.3 Administrator Dashboard

![Admin Dashboard](UI_images/admin_dashboard.png)

The administrator dashboard provides an overview of the examination management system.

It displays dynamically retrieved system statistics and provides navigation to the main administrative modules.

The administrator can access:

- Course Management
- Examination Management
- Examiner Management
- Examination Slot Management
- Booking Management
- Student Management
- Historical Records

### 4.4 Examination Management

![Manage Examinations](UI_images/manage_examinations.png)

This interface allows administrators to manage examinations within the system.

It provides functionality for maintaining examination information and associating examinations with their respective academic courses.

Administrators can manage examination records through the available management operations.

### 4.5 Historical Examination Records

![Historical Records](UI_images/historical_records_admin.png)

The historical records interface provides administrators with access to previously recorded examination and booking information.

It helps maintain a record of examination activity and allows administrators to review historical data rather than relying only on currently active examination records.

### 4.6 Examiner Dashboard

![Examiner Dashboard](UI_images/examiner_dashboard.png)

The examiner dashboard provides an overview of the examiner's assigned examination activities.

It displays information such as:

- Total assigned slots.
- Total bookings, excluding cancelled bookings.
- Upcoming examination slots.
- Completed examination slots.

The dashboard also provides navigation to examination slots, bookings, and completed examination records.

### 4.7 Completed Examination Bookings

![Completed Bookings](UI_images/completed_bookings_examiner.png)

This interface allows examiners to view bookings associated with completed or already-ended examinations.

Cancelled bookings are excluded from the completed booking list.

Examiners can access eligible bookings for evaluation through this interface.

### 4.8 Examination Evaluation Portal

![Evaluation Portal](UI_images/evaluation_portal.png)

The evaluation portal allows an examiner to submit marks for an eligible examination booking.

The application validates the submitted marks before saving the evaluation.

The evaluation process includes:

- Checking whether the examiner is authorized to evaluate the booking.
- Verifying that the booking belongs to one of the examiner's assigned slots.
- Checking that the examination is completed or the examination slot has ended.
- Preventing evaluation of cancelled bookings.
- Preventing duplicate evaluations.
- Validating that submitted marks are non-negative and do not exceed the maximum permitted marks.

Once submitted successfully, the evaluation is stored and becomes available through the student's results section.

### 4.9 Student Dashboard

![Student Dashboard](UI_images/student_dashboard.png)

The student dashboard provides an overview of the student's examination activities.

It displays relevant booking information and provides navigation to:

- Available examinations.
- My Bookings.
- My Results.

The dashboard helps students monitor their examination activity from a single interface.

### 4.10 Student Examination Booking

![Exam Booking](UI_images/exam_booking_student.png)

This interface allows students to browse and book available examination slots.

The application performs several checks before confirming a booking.

These include:

- Verifying that the examination is ongoing.
- Checking whether the booking period is valid.
- Checking the examination slot's availability and status.
- Ensuring the examination slot has not already started.
- Preventing duplicate active bookings for the same slot.
- Checking the available booking capacity.

When all conditions are satisfied, the booking is created with a confirmed status.

### 4.11 Student Examination Results

![Examination Results](UI_images/examination_results.png)

The student results interface displays examination evaluation records.

It allows students to distinguish between examinations that have already been evaluated and those for which results are still pending.

Cancelled bookings are excluded from the student's examination results.

---

## 5. Application Workflows

### 5.1 User Registration and Authentication

1. A new user accesses the registration page.
2. The user enters the required registration details.
3. The selected role determines the user's access permissions.
4. The application stores the account information.
5. Users log in using their registered email and password.
6. The application redirects authenticated users to the appropriate role-specific dashboard.

Examiner accounts initially remain pending approval. The administrator must approve an examiner before full examiner functionality becomes accessible.

### 5.2 Examiner Registration and Approval Process

The application implements an approval mechanism for examiner accounts to ensure that examiner-specific functionality is accessible only to administrators-approved examiners.

The approval workflow operates as follows:

1. A new user registers by selecting the Examiner role.
2. The application creates the user account and an associated examiner profile.
3. The examiner profile is initially assigned a `pending` approval status.
4. After registration, the examiner cannot access protected examiner functionality.
5. The examiner is directed to a dedicated Pending Approval page while awaiting administrator review.
6. The administrator accesses the examiner management interface to review registered examiner accounts.
7. The administrator can approve an examiner account through the available approval functionality.
8. Once approved, the examiner profile's approval status is updated to `approved`.
9. The examiner can then access the examiner dashboard and authorized functionality.

The approval status is checked through backend access-control logic, rather than relying only on frontend restrictions.

This ensures that pending examiner accounts cannot access protected examiner operations before administrator approval.

### 5.3 Examination Creation and Slot Management

1. The administrator manages the academic courses.
2. Examinations are created and associated with their respective courses.
3. Examination slots are created for the examinations.
4. Examiners are assigned to the appropriate examination slots.
5. Students can browse eligible examinations and available slots.

### 5.4 Student Booking Workflow

1. A student selects an available examination.
2. The application displays eligible examination slots.
3. The student selects a suitable slot.
4. The backend validates the booking conditions.
5. If all checks pass, a booking record is created.
6. The student can view the booking through the My Bookings section.

### 5.5 Booking Cancellation

1. The student accesses their existing bookings.
2. The student selects an eligible booking for cancellation.
3. The booking status is updated to Cancelled.
4. The booking record is retained instead of being permanently deleted.
5. The available slot capacity is recalculated.

This preserves the booking history while updating the slot's availability.

### 5.6 Examination Evaluation Workflow

1. The examiner accesses the completed examination bookings.
2. The examiner selects an eligible booking.
3. The application verifies the examiner's authorization and booking status.
4. The examiner enters the examination marks.
5. The application validates the submitted marks.
6. A successful evaluation is stored in the database.
7. The student can view the evaluation through the results interface.

---

## 6. Database Design

The application uses SQLite as its relational database and Flask-SQLAlchemy for database operations and object-relational mapping.

The system is organized around eight primary database models.

| Model | Description |
|---|---|
| `user` | Stores user account information, authentication details, and roles. |
| `examiner_profile` | Stores examiner-specific information and approval status. |
| `course` | Maintains academic course information. |
| `examination` | Stores examination details associated with courses. |
| `examination_rubric` | Maintains examination evaluation criteria and maximum marks. |
| `examination_slot` | Stores scheduled examination slots and examiner assignments. |
| `booking` | Maintains student examination booking records and booking statuses. |
| `evaluation` | Stores examination evaluation and submitted marks. |

### Database Relationships

The database uses relationships between the models to maintain consistency across the application.

- A user account can have an associated examiner profile.
- A course can be associated with multiple examinations.
- An examination can have associated evaluation rubrics.
- An examination can contain multiple examination slots.
- An examiner profile can be assigned to examination slots.
- Examination slots can have multiple student bookings, subject to their capacity.
- A booking is associated with a student and an examination slot.
- An evaluation is associated with an examination booking.

These relationships allow the application to retrieve related information efficiently and maintain structured examination records.

---

## 7. Authentication and Access Control

Authentication and authorization are implemented using Flask-Login and backend role checks.

The application uses:

- Login and logout functionality.
- Password hashing using Werkzeug.
- Session-based user authentication.
- Role-based access control.
- Examiner approval checks.
- Backend validation of booking and evaluation operations.

Access to protected application routes is restricted to authenticated users with the appropriate role.

Examiner-specific operations additionally require an approved examiner profile.

The application also performs backend validation for booking and evaluation operations rather than relying solely on frontend restrictions.

---

## 8. Project Structure

The main application structure is organized as follows:

```text
MAD_1/
│
├── app.py
├── models.py
├── create_admin.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── static/
│   └── css/
│
├── templates/
│   ├── Admin/
│   ├── Examiner/
│   ├── Student/
│   ├── base.html
│   ├── home.html
│   ├── login.html
│   └── register.html
│
└── UI_images/
    ├── admin_dashboard.png
    ├── completed_bookings_examiner.png
    ├── evaluation_portal.png
    ├── examination_results.png
    ├── examiner_dashboard.png
    ├── exam_booking_student.png
    ├── historical_records_admin.png
    ├── home_page.png
    ├── manage_examinations.png
    ├── registration_page.png
    └── student_dashboard.png
```

**Note:** This represents the main project structure. Additional templates, static assets, and application files are maintained within their respective directories.

---

## 9. Installation and Setup

Follow the steps below to run the application locally.

### Prerequisites

- Python 3.x
- Git
- pip (Python package manager)

### Step 1: Clone the Repository

```bash
git clone https://github.com/Dhanu-Dcode/examination-management-portal.git
```

Navigate into the project directory:

```bash
cd examination-management-portal
```

### Step 2: Create a Virtual Environment

```bash
python -m venv .venv
```

### Step 3: Activate the Virtual Environment

For Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

For Windows Command Prompt:

```cmd
.venv\Scripts\activate
```

### Step 4: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 5: Configure the Application

Review the application configuration in `app.py`.

Ensure that the database configuration and any required environment variables are set correctly for your local environment.

The local SQLite database must be initialized using the application's database setup procedure before accessing the system.

### Step 6: Run the Application

```bash
python app.py
```

Open the following address in your browser:

```text
http://127.0.0.1:5000/
```

The application should now be accessible locally.

---

## 10. Current Project Status

The application implements the main examination management workflows, including:

- User registration and authentication.
- Role-based dashboards.
- Administrator examination and course management.
- Examiner registration and approval.
- Examination slot management.
- Student examination bookings.
- Booking cancellation.
- Historical examination records.
- Examiner evaluation of completed bookings.
- Student examination results.

The application is a functional academic project developed to demonstrate full-stack web development, backend logic, database relationships, and role-specific application workflows.

---

## 11. Future Improvements

Some areas that could be extended in future versions include:

- Email notifications for booking confirmations and examination reminders.
- Automated examination scheduling.
- More detailed examination analytics and reporting.
- Exporting examination results and historical records.
- Improved administrative reporting tools.
- More detailed evaluation interfaces with individual rubric-level scoring.
- Enhanced deployment and production configuration.
- Additional automated testing and validation.

---

## Acknowledgement

Developed as part of the IIT Madras BS Degree Programme — Modern Application Development I (MAD-I)

**Thank you for visiting this repository!**
