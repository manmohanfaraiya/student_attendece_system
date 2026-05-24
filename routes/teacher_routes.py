from flask import Blueprint, render_template, session, redirect, url_for
from models import Attendance, Student

teacher_bp = Blueprint("teacher", __name__)

@teacher_bp.route("/teacher_dashboard")
def teacher_dashboard():
    if "user_id" not in session or session.get("role") != "teacher":
        return redirect(url_for("auth.login"))

    attendances = Attendance.query.join(Student).add_columns(
        Student.name, Attendance.date, Attendance.status, Attendance.latitude, Attendance.longitude
    ).order_by(Attendance.date.desc()).all()

    return render_template("teacher_dashboard.html", attendances=attendances)
