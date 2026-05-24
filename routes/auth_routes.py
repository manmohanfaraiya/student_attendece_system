from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from models import db, Student, Teacher

auth_bp = Blueprint("auth", __name__)

@auth_bp.route("/")
def home():
    if "user_id" in session:
        if session.get("role") == "student":
            return redirect(url_for("student.student_dashboard")) # Assuming a dashboard route exists or index is fine
        elif session.get("role") == "teacher":
            return redirect(url_for("teacher.teacher_dashboard"))
    return render_template("index.html")

@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")
        role = request.form.get("role")

        if role == "student":
            user = Student.query.filter_by(email=email).first()
        elif role == "teacher":
            user = Teacher.query.filter_by(email=email).first()
        else:
            flash("Invalid role selected", "error")
            return redirect(url_for("auth.login"))

        if user and user.password == password:
            session["user_id"] = user.id
            session["role"] = role
            session["name"] = user.name
            if role == "student":
                return redirect(url_for("student.student_dashboard")) # We need to create this route/template
            else:
                return redirect(url_for("teacher.teacher_dashboard"))
        else:
            flash("Invalid email or password", "error")
            return redirect(url_for("auth.login"))

    return render_template("login.html")

@auth_bp.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("auth.home"))

@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    # Simple registration for testing purposes
    if request.method == "POST":
        name = request.form.get("name")
        email = request.form.get("email")
        password = request.form.get("password")
        role = request.form.get("role")

        if role == "student":
            existing_user = Student.query.filter_by(email=email).first()
            if existing_user:
                flash("Email already exists", "error")
                return redirect(url_for("auth.register"))
            new_user = Student(name=name, email=email, password=password)
        elif role == "teacher":
            existing_user = Teacher.query.filter_by(email=email).first()
            if existing_user:
                flash("Email already exists", "error")
                return redirect(url_for("auth.register"))
            new_user = Teacher(name=name, email=email, password=password)
        else:
            flash("Invalid role", "error")
            return redirect(url_for("auth.register"))
        
        db.session.add(new_user)
        db.session.commit()
        flash("Registration successful! Please login.", "success")
        return redirect(url_for("auth.login"))

    return render_template("register.html") # We'll need to create this or just handle it in login for simplicity? 
    # For now, let's just make a simple register route that returns a template.
    # Actually, to save time, I will just add registration form to login page or create a simple register.html
