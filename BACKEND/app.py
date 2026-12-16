# from flask import Flask, render_template, request, redirect, url_for, session, flash, send_from_directory
# from werkzeug.security import generate_password_hash, check_password_hash
# # from database import get_db
# from werkzeug.utils import secure_filename
# from datetime import datetime, date
# import mysql.connector
# import os
# import secrets

# app = Flask(__name__)
# app.secret_key = "change-this-secret-key"

# UPLOAD_FOLDER = "uploads"
# ALLOWED_EXTENSIONS = {"pdf", "zip", "doc", "docx", "py", "txt"}
# app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
# os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# # Update these values to match your MySQL installation.
# DB_CONFIG = {
#     "host": "localhost",
#     "user": "root",
#     "password": "root",
#     "database": "mca_studio"
# }

# def get_db():
#     return mysql.connector.connect(**DB_CONFIG)

# def login_required(role=None):
#     if "user_id" not in session:
#         return False
#     if role and session.get("role") != role:
#         return False
#     return True

# def allowed_file(filename):
#     return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

# @app.route("/")
# def home():
#     db = get_db()
#     cur = db.cursor(dictionary=True)
#     cur.execute("SELECT message FROM notices WHERE active=1 ORDER BY created_at DESC")
#     notices = cur.fetchall()
#     cur.close()
#     db.close()
#     return render_template("home.html", notices=notices)

# @app.route("/register", methods=["GET", "POST"])
# def register():
#     if request.method == "POST":
#         name = request.form["name"].strip()
#         email = request.form["email"].strip().lower()
#         role = request.form["role"]
#         password = request.form["password"]
#         confirm = request.form["confirm"]

#         if len(password) < 8:
#             flash("Password must contain at least 8 characters.")
#             return redirect(url_for("register"))
#         if password != confirm:
#             flash("Password and confirm password do not match.")
#             return redirect(url_for("register"))
#         if role not in ["student", "teacher"]:
#             flash("Admin accounts are created by the system administrator.")
#             return redirect(url_for("register"))
        

#         db = get_db()
#         cur = db.cursor()
#         try:
#             cur.execute(
#                 "INSERT INTO users (name,email,password,role) VALUES (%s,%s,%s,%s)",
#                 (name, email, generate_password_hash(password), role)
#             )
#             db.commit()
#             flash("Account created. Please log in.")
#             return redirect(url_for("login"))
#         except mysql.connector.IntegrityError:
#             flash("This email is already registered.")
#         finally:
#             cur.close()
#             db.close()
#     return render_template("register.html")

# @app.route("/login", methods=["GET", "POST"])
# def login():
#     if request.method == "POST":
#         email = request.form["email"].strip().lower()
#         password = request.form["password"]
#         role = request.form["role"]

#         db = get_db()
#         cur = db.cursor(dictionary=True)
#         cur.execute("SELECT * FROM users WHERE email=%s AND role=%s AND status='Active'", (email, role))
#         user = cur.fetchone()
#         cur.close()
#         db.close()

#         if user and check_password_hash(user["password"], password):
#             session["user_id"] = user["id"]
#             session["name"] = user["name"]
#             session["role"] = user["role"]
#             return redirect(url_for("dashboard"))
#         flash("Invalid email, password, or role.")
#     return render_template("login.html")

# @app.route("/dashboard")
# def dashboard():
#     if not login_required():
#         return redirect(url_for("login"))
#     role = session["role"]
#     if role == "student":
#         return redirect(url_for("student_dashboard"))
#     if role == "teacher":
#         return redirect(url_for("teacher_dashboard"))
#     return redirect(url_for("admin_dashboard"))

# @app.route("/student")
# def student_dashboard():
#     if not login_required("student"):
#         return redirect(url_for("login"))
#     db = get_db()
#     cur = db.cursor(dictionary=True)
#     cur.execute("""SELECT a.*, c.name AS classroom FROM assignments a
#                    JOIN classrooms c ON a.classroom_id=c.id
#                    JOIN classroom_students cs ON cs.classroom_id=c.id
#                    WHERE cs.student_id=%s ORDER BY a.deadline""", (session["user_id"],))
#     assignments = cur.fetchall()
#     cur.execute("SELECT COUNT(*) AS total FROM classroom_students WHERE student_id=%s", (session["user_id"],))
#     classes = cur.fetchone()["total"]
#     cur.close()
#     db.close()
#     return render_template("student_dashboard.html", assignments=assignments, classes=classes)

# @app.route("/teacher")
# def teacher_dashboard():
#     if not login_required("teacher"):
#         return redirect(url_for("login"))
#     db = get_db()
#     cur = db.cursor(dictionary=True)
#     cur.execute("SELECT * FROM classrooms WHERE teacher_id=%s", (session["user_id"],))
#     classrooms = cur.fetchall()
#     cur.execute("""SELECT a.*, c.name AS classroom FROM assignments a
#                    JOIN classrooms c ON a.classroom_id=c.id
#                    WHERE c.teacher_id=%s ORDER BY a.created_at DESC""", (session["user_id"],))
#     assignments = cur.fetchall()
#     cur.close()
#     db.close()
#     return render_template("teacher_dashboard.html", classrooms=classrooms, assignments=assignments)

# @app.route("/admin")
# def admin_dashboard():
#     if not login_required("admin"):
#         return redirect(url_for("login"))
#     db = get_db()
#     cur = db.cursor(dictionary=True)
#     cur.execute("SELECT role, COUNT(*) AS total FROM users GROUP BY role")
#     counts = {r["role"]: r["total"] for r in cur.fetchall()}
#     cur.execute("SELECT COUNT(*) AS total FROM classrooms")
#     classes = cur.fetchone()["total"]
#     cur.execute("SELECT * FROM notices ORDER BY created_at DESC")
#     notices = cur.fetchall()
#     cur.close()
#     db.close()
#     return render_template("admin_dashboard.html", counts=counts, classes=classes, notices=notices)

# @app.route("/classroom/create", methods=["GET", "POST"])
# def create_classroom():
#     if not login_required("teacher"):
#         return redirect(url_for("login"))
#     if request.method == "POST":
#         code = secrets.token_hex(3).upper()
#         db = get_db()
#         cur = db.cursor()
#         cur.execute("INSERT INTO classrooms (name,course_code,description,join_code,teacher_id) VALUES (%s,%s,%s,%s,%s)",
#                     (request.form["name"], request.form["course_code"], request.form["description"], code, session["user_id"]))
#         db.commit()
#         cur.close()
#         db.close()
#         flash("Classroom created. Join code: " + code)
#         return redirect(url_for("teacher_dashboard"))
#     return render_template("classroom_create.html")

# @app.route("/classroom/join", methods=["GET", "POST"])
# def join_classroom():
#     if not login_required("student"):
#         return redirect(url_for("login"))
#     if request.method == "POST":
#         db = get_db()
#         cur = db.cursor()
#         cur.execute("SELECT id FROM classrooms WHERE join_code=%s", (request.form["join_code"].strip().upper(),))
#         room = cur.fetchone()
#         if room:
#             try:
#                 cur.execute("INSERT INTO classroom_students (classroom_id,student_id) VALUES (%s,%s)", (room[0], session["user_id"]))
#                 db.commit()
#                 flash("You joined the classroom.")
#             except mysql.connector.IntegrityError:
#                 flash("You are already in this classroom.")
#         else:
#             flash("Classroom code not found.")
#         cur.close()
#         db.close()
#         return redirect(url_for("student_dashboard"))
#     return render_template("join_classroom.html")

# @app.route("/assignment/create", methods=["GET", "POST"])
# def create_assignment():
#     if not login_required("teacher"):
#         return redirect(url_for("login"))
#     db = get_db()
#     cur = db.cursor(dictionary=True)
#     cur.execute("SELECT * FROM classrooms WHERE teacher_id=%s", (session["user_id"],))
#     classrooms = cur.fetchall()
#     if request.method == "POST":
#         cur.execute("""INSERT INTO assignments
#             (title,classroom_id,description,instructions,deadline,max_marks,teacher_id)
#             VALUES (%s,%s,%s,%s,%s,%s,%s)""",
#             (request.form["title"], request.form["classroom_id"], request.form["description"],
#              request.form["instructions"], request.form["deadline"], request.form["max_marks"], session["user_id"]))
#         db.commit()
#         cur.close()
#         db.close()
#         flash("Assignment published.")
#         return redirect(url_for("teacher_dashboard"))
#     cur.close()
#     db.close()
#     return render_template("assignment_create.html", classrooms=classrooms)

# @app.route("/submit/<int:assignment_id>", methods=["GET", "POST"])
# def submit_assignment(assignment_id):
#     if not login_required("student"):
#         return redirect(url_for("login"))
#     db = get_db()
#     cur = db.cursor(dictionary=True)
#     cur.execute("SELECT * FROM assignments WHERE id=%s", (assignment_id,))
#     assignment = cur.fetchone()
#     if not assignment:
#         cur.close(); db.close()
#         flash("Assignment not found.")
#         return redirect(url_for("student_dashboard"))
#     if request.method == "POST":
#         file = request.files.get("file")
#         if not file or file.filename == "":
#             flash("Please choose a file.")
#         elif not allowed_file(file.filename):
#             flash("Allowed files: PDF, ZIP, DOC, DOCX, PY and TXT.")
#         else:
#             filename = secure_filename(file.filename)
#             saved_name = str(session["user_id"]) + "_" + str(assignment_id) + "_" + filename
#             file.save(os.path.join(app.config["UPLOAD_FOLDER"], saved_name))
#             submitted_at = datetime.now()
#             status = "On time" if submitted_at <= assignment["deadline"] else "Late"
#             cur.execute("""INSERT INTO submissions (assignment_id,student_id,file_name,message,submitted_at,status)
#                            VALUES (%s,%s,%s,%s,%s,%s)
#                            ON DUPLICATE KEY UPDATE file_name=VALUES(file_name), message=VALUES(message),
#                            submitted_at=VALUES(submitted_at), status=VALUES(status)""",
#                         (assignment_id, session["user_id"], saved_name, request.form.get("message",""), submitted_at, status))
#             db.commit()
#             flash("Your assignment was submitted.")
#             cur.close(); db.close()
#             return redirect(url_for("student_dashboard"))
#     cur.close()
#     db.close()
#     return render_template("submit_assignment.html", assignment=assignment)

# @app.route("/evaluations")
# def evaluations():
#     if not login_required("teacher"):
#         return redirect(url_for("login"))
#     db = get_db()
#     cur = db.cursor(dictionary=True)
#     cur.execute("""SELECT s.id, s.file_name, s.status, s.submitted_at, a.title, u.name AS student, a.max_marks
#                    FROM submissions s JOIN assignments a ON s.assignment_id=a.id
#                    JOIN users u ON s.student_id=u.id WHERE a.teacher_id=%s ORDER BY s.submitted_at DESC""",
#                 (session["user_id"],))
#     rows = cur.fetchall()
#     cur.close(); db.close()
#     return render_template("evaluations.html", rows=rows)

# @app.route("/evaluate/<int:submission_id>", methods=["GET", "POST"])
# def evaluate(submission_id):
#     if not login_required("teacher"):
#         return redirect(url_for("login"))
#     db = get_db()
#     cur = db.cursor(dictionary=True)
#     cur.execute("""SELECT s.*, a.title, a.max_marks, u.name AS student FROM submissions s
#                    JOIN assignments a ON s.assignment_id=a.id JOIN users u ON s.student_id=u.id
#                    WHERE s.id=%s AND a.teacher_id=%s""", (submission_id, session["user_id"]))
#     row = cur.fetchone()
#     if not row:
#         cur.close(); db.close()
#         flash("Submission not found.")
#         return redirect(url_for("evaluations"))
#     if request.method == "POST":
#         marks = int(request.form["marks"])
#         if marks < 0 or marks > row["max_marks"]:
#             flash("Marks must be between 0 and maximum marks.")
#         else:
#             cur.execute("UPDATE submissions SET marks=%s, feedback=%s, evaluated=1 WHERE id=%s",
#                         (marks, request.form["feedback"], submission_id))
#             db.commit()
#             flash("Evaluation published.")
#             cur.close(); db.close()
#             return redirect(url_for("evaluations"))
#     cur.close(); db.close()
#     return render_template("evaluate.html", row=row)

# @app.route("/notices", methods=["GET", "POST"])
# def notices():
#     if not login_required("admin"):
#         return redirect(url_for("login"))
#     db = get_db()
#     cur = db.cursor(dictionary=True)
#     if request.method == "POST":
#         cur.execute("INSERT INTO notices (message,active) VALUES (%s,1)", (request.form["message"],))
#         db.commit()
#         flash("Notice added to the announcement ticker.")
#     cur.execute("SELECT * FROM notices ORDER BY created_at DESC")
#     rows = cur.fetchall()
#     cur.close(); db.close()
#     return render_template("notices.html", rows=rows)

# @app.route("/notice/delete/<int:notice_id>", methods=["POST"])
# def delete_notice(notice_id):
#     if not login_required("admin"):
#         return redirect(url_for("login"))
#     db = get_db()
#     cur = db.cursor()
#     cur.execute("DELETE FROM notices WHERE id=%s", (notice_id,))
#     db.commit()
#     cur.close(); db.close()
#     flash("Notice deleted.")
#     return redirect(url_for("notices"))

# @app.route("/monthly-report")
# def monthly_report():
#     if not login_required():
#         return redirect(url_for("login"))
#     db = get_db()
#     cur = db.cursor(dictionary=True)
#     if session["role"] == "student":
#         cur.execute("""SELECT COUNT(*) total, SUM(status='On time') on_time, SUM(status='Late') late,
#                        AVG(marks/max_marks*100) average_score FROM submissions s
#                        JOIN assignments a ON s.assignment_id=a.id WHERE s.student_id=%s""", (session["user_id"],))
#     elif session["role"] == "teacher":
#         cur.execute("""SELECT COUNT(*) total, SUM(status='On time') on_time, SUM(status='Late') late,
#                        AVG(marks/max_marks*100) average_score FROM submissions s
#                        JOIN assignments a ON s.assignment_id=a.id WHERE a.teacher_id=%s""", (session["user_id"],))
#     else:
#         cur.execute("""SELECT COUNT(*) total, SUM(status='On time') on_time, SUM(status='Late') late,
#                        AVG(marks/max_marks*100) average_score FROM submissions s JOIN assignments a ON s.assignment_id=a.id""")
#     report = cur.fetchone()
#     cur.close(); db.close()
#     return render_template("monthly_report.html", report=report)

# @app.route("/uploads/<filename>")
# def download_file(filename):
#     if not login_required():
#         return redirect(url_for("login"))
#     return send_from_directory(app.config["UPLOAD_FOLDER"], filename, as_attachment=True)

# @app.route("/logout")
# def logout():
#     session.clear()
#     return redirect(url_for("home"))

# if __name__ == "__main__":
#     app.run(debug=True)


from flask import Flask, render_template, request, redirect, url_for, session, flash, send_from_directory
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from datetime import datetime, date
import mysql.connector
import os
import secrets
import re
from pathlib import Path

# app = Flask(__name__)
# app.secret_key = "change-this-secret-key"
BASE_DIR = Path(__file__).resolve().parent.parent

app = Flask(
    __name__,
    template_folder=str(BASE_DIR / "FRONTEND" / "templates"),
    static_folder=str(BASE_DIR / "FRONTEND" / "static")
)
UPLOAD_FOLDER = "uploads"
ALLOWED_EXTENSIONS = {"pdf", "zip", "doc", "docx", "py", "txt"}
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# MySQL Database Configuration
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "root",
    "database": "mca_studio"
}

def get_db():
    return mysql.connector.connect(**DB_CONFIG)


def login_required(role=None):
    if "user_id" not in session:
        return False
    if role and session.get("role") != role:
        return False
    return True


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


# HOME PAGE
@app.route("/")
def home():
    db = get_db()
    cur = db.cursor(dictionary=True)
    cur.execute("SELECT message FROM notices WHERE active=1 ORDER BY created_at DESC")
    notices = cur.fetchall()
    cur.close()
    db.close()
    return render_template("home.html", notices=notices)


# REGISTRATION
@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        name = request.form["name"].strip()
        email = request.form["email"].strip().lower()
        role = request.form["role"]
        password = request.form["password"]
        confirm = request.form["confirm"]

        # Minimum 8 characters
        if len(password) < 8:
            flash("Password must contain at least 8 characters.", "error")
            return redirect(url_for("register"))

        # First character must be capital
        if not re.match(r"^[A-Z]", password):
            flash("Password must start with a capital letter.", "error")
            return redirect(url_for("register"))

        # At least one number
        if not re.search(r"[0-9]", password):
            flash("Password must contain at least one number.", "error")
            return redirect(url_for("register"))

        # At least one special character
        if not re.search(r"[!@#$%^&*(),.?\":{}|<>_\-+=\[\]\\/]", password):
            flash("Password must contain at least one special character.", "error")
            return redirect(url_for("register"))

        # Password confirmation
        if password != confirm:
            flash("Password and Confirm Password do not match.", "error")
            return redirect(url_for("register"))

        # Role validation
        if role not in ["student", "teacher"]:
            flash("Admin accounts are created by the system administrator.", "error")
            return redirect(url_for("register"))

        db = get_db()
        cur = db.cursor()

        try:
            cur.execute(
                "INSERT INTO users (name,email,password,role) VALUES (%s,%s,%s,%s)",
                (name, email, generate_password_hash(password), role)
            )

            db.commit()
            flash("Account created successfully. Please log in.", "success")
            return redirect(url_for("login"))

        except mysql.connector.IntegrityError:
            flash("This email is already registered.", "error")

        finally:
            cur.close()
            db.close()

    return render_template("register.html")


# LOGIN
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form["email"].strip().lower()
        password = request.form["password"]
        role = request.form["role"]

        db = get_db()
        cur = db.cursor(dictionary=True)

        cur.execute(
            "SELECT * FROM users WHERE email=%s AND role=%s AND status='Active'",
            (email, role)
        )

        user = cur.fetchone()
        cur.close()
        db.close()

        if user and check_password_hash(user["password"], password):
            session["user_id"] = user["id"]
            session["name"] = user["name"]
            session["role"] = user["role"]
            return redirect(url_for("dashboard"))

        flash("Invalid email, password, or role.", "error")

    return render_template("login.html")


# DASHBOARD ROUTING
@app.route("/dashboard")
def dashboard():

    if not login_required():
        return redirect(url_for("login"))

    role = session["role"]

    if role == "student":
        return redirect(url_for("student_dashboard"))

    if role == "teacher":
        return redirect(url_for("teacher_dashboard"))

    return redirect(url_for("admin_dashboard"))


# STUDENT DASHBOARD
@app.route("/student")
def student_dashboard():

    if not login_required("student"):
        return redirect(url_for("login"))

    db = get_db()
    cur = db.cursor(dictionary=True)

    cur.execute("""
        SELECT a.*, c.name AS classroom
        FROM assignments a
        JOIN classrooms c ON a.classroom_id=c.id
        JOIN classroom_students cs ON cs.classroom_id=c.id
        WHERE cs.student_id=%s
        ORDER BY a.deadline
    """, (session["user_id"],))

    assignments = cur.fetchall()

    cur.execute(
        "SELECT COUNT(*) AS total FROM classroom_students WHERE student_id=%s",
        (session["user_id"],)
    )

    classes = cur.fetchone()["total"]

    cur.close()
    db.close()

    return render_template(
        "student_dashboard.html",
        assignments=assignments,
        classes=classes
    )


# TEACHER DASHBOARD
@app.route("/teacher")
def teacher_dashboard():

    if not login_required("teacher"):
        return redirect(url_for("login"))

    db = get_db()
    cur = db.cursor(dictionary=True)

    cur.execute(
        "SELECT * FROM classrooms WHERE teacher_id=%s",
        (session["user_id"],)
    )

    classrooms = cur.fetchall()

    cur.execute("""
        SELECT a.*, c.name AS classroom
        FROM assignments a
        JOIN classrooms c ON a.classroom_id=c.id
        WHERE c.teacher_id=%s
        ORDER BY a.created_at DESC
    """, (session["user_id"],))

    assignments = cur.fetchall()

    cur.close()
    db.close()

    return render_template(
        "teacher_dashboard.html",
        classrooms=classrooms,
        assignments=assignments
    )


# ADMIN DASHBOARD
@app.route("/admin")
def admin_dashboard():

    if not login_required("admin"):
        return redirect(url_for("login"))

    db = get_db()
    cur = db.cursor(dictionary=True)

    cur.execute("SELECT role, COUNT(*) AS total FROM users GROUP BY role")
    counts = {r["role"]: r["total"] for r in cur.fetchall()}

    cur.execute("SELECT COUNT(*) AS total FROM classrooms")
    classes = cur.fetchone()["total"]

    cur.execute("SELECT * FROM notices ORDER BY created_at DESC")
    notices = cur.fetchall()

    cur.close()
    db.close()

    return render_template(
        "admin_dashboard.html",
        counts=counts,
        classes=classes,
        notices=notices
    )


# CREATE CLASSROOM
@app.route("/classroom/create", methods=["GET", "POST"])
def create_classroom():

    if not login_required("teacher"):
        return redirect(url_for("login"))

    if request.method == "POST":

        code = secrets.token_hex(3).upper()

        db = get_db()
        cur = db.cursor()

        cur.execute("""
            INSERT INTO classrooms
            (name,course_code,description,join_code,teacher_id)
            VALUES (%s,%s,%s,%s,%s)
        """, (
            request.form["name"],
            request.form["course_code"],
            request.form["description"],
            code,
            session["user_id"]
        ))

        db.commit()
        cur.close()
        db.close()

        flash("Classroom created. Join code: " + code, "success")

        return redirect(url_for("teacher_dashboard"))

    return render_template("classroom_create.html")


# JOIN CLASSROOM
@app.route("/classroom/join", methods=["GET", "POST"])
def join_classroom():

    if not login_required("student"):
        return redirect(url_for("login"))

    if request.method == "POST":

        db = get_db()
        cur = db.cursor()

        cur.execute(
            "SELECT id FROM classrooms WHERE join_code=%s",
            (request.form["join_code"].strip().upper(),)
        )

        room = cur.fetchone()

        if room:

            try:
                cur.execute(
                    "INSERT INTO classroom_students (classroom_id,student_id) VALUES (%s,%s)",
                    (room[0], session["user_id"])
                )

                db.commit()
                flash("You joined the classroom.", "success")

            except mysql.connector.IntegrityError:
                flash("You are already in this classroom.", "error")

        else:
            flash("Classroom code not found.", "error")

        cur.close()
        db.close()

        return redirect(url_for("student_dashboard"))

    return render_template("join_classroom.html")


# CREATE ASSIGNMENT
@app.route("/assignment/create", methods=["GET", "POST"])
def create_assignment():

    if not login_required("teacher"):
        return redirect(url_for("login"))

    db = get_db()
    cur = db.cursor(dictionary=True)

    cur.execute(
        "SELECT * FROM classrooms WHERE teacher_id=%s",
        (session["user_id"],)
    )

    classrooms = cur.fetchall()

    if request.method == "POST":

        cur.execute("""
            INSERT INTO assignments
            (title,classroom_id,description,instructions,deadline,max_marks,teacher_id)
            VALUES (%s,%s,%s,%s,%s,%s,%s)
        """, (
            request.form["title"],
            request.form["classroom_id"],
            request.form["description"],
            request.form["instructions"],
            request.form["deadline"],
            request.form["max_marks"],
            session["user_id"]
        ))

        db.commit()
        cur.close()
        db.close()

        flash("Assignment published.", "success")

        return redirect(url_for("teacher_dashboard"))

    cur.close()
    db.close()

    return render_template(
        "assignment_create.html",
        classrooms=classrooms
    )


# SUBMIT ASSIGNMENT
@app.route("/submit/<int:assignment_id>", methods=["GET", "POST"])
def submit_assignment(assignment_id):

    if not login_required("student"):
        return redirect(url_for("login"))

    db = get_db()
    cur = db.cursor(dictionary=True)

    cur.execute(
        "SELECT * FROM assignments WHERE id=%s",
        (assignment_id,)
    )

    assignment = cur.fetchone()

    if not assignment:
        cur.close()
        db.close()
        flash("Assignment not found.", "error")
        return redirect(url_for("student_dashboard"))

    if request.method == "POST":

        file = request.files.get("file")

        if not file or file.filename == "":
            flash("Please choose a file.", "error")

        elif not allowed_file(file.filename):
            flash("Allowed files: PDF, ZIP, DOC, DOCX, PY and TXT.", "error")

        else:

            filename = secure_filename(file.filename)

            saved_name = (
                str(session["user_id"]) + "_"
                + str(assignment_id) + "_"
                + filename
            )

            file.save(
                os.path.join(app.config["UPLOAD_FOLDER"], saved_name)
            )

            submitted_at = datetime.now()

            status = (
                "On time"
                if submitted_at <= assignment["deadline"]
                else "Late"
            )

            cur.execute("""
                INSERT INTO submissions
                (assignment_id,student_id,file_name,message,submitted_at,status)
                VALUES (%s,%s,%s,%s,%s,%s)
                ON DUPLICATE KEY UPDATE
                file_name=VALUES(file_name),
                message=VALUES(message),
                submitted_at=VALUES(submitted_at),
                status=VALUES(status)
            """, (
                assignment_id,
                session["user_id"],
                saved_name,
                request.form.get("message", ""),
                submitted_at,
                status
            ))

            db.commit()

            flash("Your assignment was submitted.", "success")

            cur.close()
            db.close()

            return redirect(url_for("student_dashboard"))

    cur.close()
    db.close()

    return render_template(
        "submit_assignment.html",
        assignment=assignment
    )


# TEACHER EVALUATIONS
@app.route("/evaluations")
def evaluations():

    if not login_required("teacher"):
        return redirect(url_for("login"))

    db = get_db()
    cur = db.cursor(dictionary=True)

    cur.execute("""
        SELECT s.id, s.file_name, s.status, s.submitted_at,
               a.title, u.name AS student, a.max_marks
        FROM submissions s
        JOIN assignments a ON s.assignment_id=a.id
        JOIN users u ON s.student_id=u.id
        WHERE a.teacher_id=%s
        ORDER BY s.submitted_at DESC
    """, (session["user_id"],))

    rows = cur.fetchall()

    cur.close()
    db.close()

    return render_template("evaluations.html", rows=rows)


# EVALUATE ASSIGNMENT
@app.route("/evaluate/<int:submission_id>", methods=["GET", "POST"])
def evaluate(submission_id):

    if not login_required("teacher"):
        return redirect(url_for("login"))

    db = get_db()
    cur = db.cursor(dictionary=True)

    cur.execute("""
        SELECT s.*, a.title, a.max_marks, u.name AS student
        FROM submissions s
        JOIN assignments a ON s.assignment_id=a.id
        JOIN users u ON s.student_id=u.id
        WHERE s.id=%s AND a.teacher_id=%s
    """, (submission_id, session["user_id"]))

    row = cur.fetchone()

    if not row:
        cur.close()
        db.close()
        flash("Submission not found.", "error")
        return redirect(url_for("evaluations"))

    if request.method == "POST":

        marks = int(request.form["marks"])

        if marks < 0 or marks > row["max_marks"]:
            flash("Marks must be between 0 and maximum marks.", "error")

        else:

            cur.execute("""
                UPDATE submissions
                SET marks=%s, feedback=%s, evaluated=1
                WHERE id=%s
            """, (
                marks,
                request.form["feedback"],
                submission_id
            ))

            db.commit()

            flash("Evaluation published.", "success")

            cur.close()
            db.close()

            return redirect(url_for("evaluations"))

    cur.close()
    db.close()

    return render_template("evaluate.html", row=row)


# ADMIN NOTICES
@app.route("/notices", methods=["GET", "POST"])
def notices():

    if not login_required("admin"):
        return redirect(url_for("login"))

    db = get_db()
    cur = db.cursor(dictionary=True)

    if request.method == "POST":

        cur.execute(
            "INSERT INTO notices (message,active) VALUES (%s,1)",
            (request.form["message"],)
        )

        db.commit()
        flash("Notice added to the announcement ticker.", "success")

    cur.execute("SELECT * FROM notices ORDER BY created_at DESC")

    rows = cur.fetchall()

    cur.close()
    db.close()

    return render_template("notices.html", rows=rows)


# DELETE NOTICE
@app.route("/notice/delete/<int:notice_id>", methods=["POST"])
def delete_notice(notice_id):

    if not login_required("admin"):
        return redirect(url_for("login"))

    db = get_db()
    cur = db.cursor()

    cur.execute(
        "DELETE FROM notices WHERE id=%s",
        (notice_id,)
    )

    db.commit()
    cur.close()
    db.close()

    flash("Notice deleted.", "success")

    return redirect(url_for("notices"))


# MONTHLY REPORT
@app.route("/monthly-report")
def monthly_report():

    if not login_required():
        return redirect(url_for("login"))

    db = get_db()
    cur = db.cursor(dictionary=True)

    if session["role"] == "student":

        cur.execute("""
            SELECT COUNT(*) total,
                   SUM(status='On time') on_time,
                   SUM(status='Late') late,
                   AVG(marks/max_marks*100) average_score
            FROM submissions s
            JOIN assignments a ON s.assignment_id=a.id
            WHERE s.student_id=%s
        """, (session["user_id"],))

    elif session["role"] == "teacher":

        cur.execute("""
            SELECT COUNT(*) total,
                   SUM(status='On time') on_time,
                   SUM(status='Late') late,
                   AVG(marks/max_marks*100) average_score
            FROM submissions s
            JOIN assignments a ON s.assignment_id=a.id
            WHERE a.teacher_id=%s
        """, (session["user_id"],))

    else:

        cur.execute("""
            SELECT COUNT(*) total,
                   SUM(status='On time') on_time,
                   SUM(status='Late') late,
                   AVG(marks/max_marks*100) average_score
            FROM submissions s
            JOIN assignments a ON s.assignment_id=a.id
        """)

    report = cur.fetchone()

    cur.close()
    db.close()

    return render_template("monthly_report.html", report=report)


# DOWNLOAD SUBMITTED FILE
@app.route("/uploads/<filename>")
def download_file(filename):

    if not login_required():
        return redirect(url_for("login"))

    return send_from_directory(
        app.config["UPLOAD_FOLDER"],
        filename,
        as_attachment=True
    )


# LOGOUT
@app.route("/logout")
def logout():

    session.clear()

    return redirect(url_for("home"))


if __name__ == "__main__":
    app.run(debug=True)
