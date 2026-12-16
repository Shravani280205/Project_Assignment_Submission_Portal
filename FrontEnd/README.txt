MCA STUDIO - ASSIGNMENT SUBMISSION PORTAL
=========================================

TECHNOLOGIES
- HTML
- CSS
- JavaScript
- Python Flask
- MySQL

1. INSTALL SOFTWARE
   Install Python 3 and MySQL Server / MySQL Workbench.

2. CREATE DATABASE
   Open MySQL Workbench.
   Open schema.sql and run the complete script.

3. SET MYSQL PASSWORD
   Open app.py.
   Find DB_CONFIG.
   Replace YOUR_MYSQL_PASSWORD with your MySQL root password.

4. INSTALL PYTHON PACKAGES
   Open Command Prompt in this project folder and run:
       pip install -r requirements.txt

5. RUN THE PROJECT
       python app.py
   Open this address in your browser:
       http://127.0.0.1:5000

6. CREATE ADMIN ACCOUNT
   Register a normal account as Student or Teacher.
   In MySQL Workbench run:
       USE mca_studio;
       UPDATE users SET role='admin' WHERE email='your-email@example.com';
   Log out and log in again using the Admin role.

FEATURES
- Student, Teacher and Admin login.
- Registration for students and teachers.
- Password minimum 8 characters and confirm-password check.
- Student can join classroom using a six-character code.
- Teacher can create classroom and assignments.
- Student can upload assignment files.
- Teacher can view submissions, assign marks and publish feedback.
- Admin can publish and delete announcements.
- Announcement ticker moves continuously from right to left.
- Monthly report summary for each role.

BEGINNER NOTES
- HTML files are inside templates/.
- CSS files are inside static/css/.
- JavaScript files are inside static/js/.
- Flask routes and database operations are in app.py.
- Database table creation is in schema.sql.

IMPORTANT
This is a learning-project starter. Before public deployment, add CSRF protection,
stronger admin account setup, file size limits, stricter permissions and production
configuration. The demo does not include email verification or password reset.
