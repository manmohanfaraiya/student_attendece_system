from flask import Blueprint, render_template, request, session, redirect, url_for, flash
from datetime import datetime
from config import CLASS_LAT, CLASS_LON, RADIUS
from utils.distance_calculator import calculate_distance
from models import db, Attendance, Student

student_bp = Blueprint("student", __name__)

@student_bp.route("/student_dashboard")
def student_dashboard():
    if "user_id" not in session or session.get("role") != "student":
        return redirect(url_for("auth.login"))
    
    student_id = session["user_id"]
    student = Student.query.get(student_id)
    attendances = Attendance.query.filter_by(student_id=student_id).order_by(Attendance.date.desc()).all()
    
    return render_template("student_dashboard.html", student=student, attendances=attendances)

@student_bp.route("/mark_attendance", methods=["POST"])
def mark_attendance():
    if "user_id" not in session or session.get("role") != "student":
        return redirect(url_for("auth.login"))

    name = session.get("name") # Use name from session or DB
    student_id = session["user_id"]
    
    try:
        lat = float(request.form["latitude"])
        lon = float(request.form["longitude"])
    except (ValueError, KeyError):
        flash("Invalid location data.", "error")
        return redirect(url_for("student.student_dashboard"))

    distance = calculate_distance(lat, lon, CLASS_LAT, CLASS_LON)

    if distance <= RADIUS:
        status = "Present"
    else:
        status = "Absent"

    # Check if attendance already marked for today? (Optional improvement for later)
    
    new_attendance = Attendance(
        student_id=student_id,
        status=status,
        latitude=lat,
        longitude=lon,
        date=datetime.utcnow()
    )
    
    db.session.add(new_attendance)
    db.session.commit()

    return render_template("attendance_result.html",
                           status=status,
                           distance=round(distance, 2))
