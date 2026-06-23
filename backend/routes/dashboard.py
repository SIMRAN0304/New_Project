"""Dashboard summary API."""
from datetime import date

from flask import Blueprint, jsonify
from sqlalchemy import func

from backend.auth_utils import get_current_user_id, login_required
from backend.models import Assignment, Exam, StudyLog, Subject
from backend.recommendation_engine import generate_study_plan

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/api/dashboard", methods=["GET"])
@login_required
def dashboard():
    user_id = get_current_user_id()
    today = date.today()

    total_subjects = Subject.query.filter_by(user_id=user_id).count()

    pending_assignments = (
        Assignment.query.join(Subject)
        .filter(Subject.user_id == user_id, Assignment.status == "Pending")
        .count()
    )

    upcoming_exams = (
        Exam.query.join(Subject)
        .filter(Subject.user_id == user_id, Exam.exam_date >= today)
        .count()
    )

    today_hours = (
        StudyLog.query.filter_by(user_id=user_id, log_date=today)
        .with_entities(func.coalesce(func.sum(StudyLog.hours), 0.0))
        .scalar()
    )

    subjects = Subject.query.filter_by(user_id=user_id).all()
    exams = Exam.query.join(Subject).filter(Subject.user_id == user_id).all()
    assignments = Assignment.query.join(Subject).filter(Subject.user_id == user_id).all()

    exams_by_subject = {}
    for exam in exams:
        exams_by_subject.setdefault(exam.subject_id, []).append(exam)

    assignments_by_subject = {}
    for assignment in assignments:
        assignments_by_subject.setdefault(assignment.subject_id, []).append(assignment)

    plan = generate_study_plan(subjects, exams_by_subject, assignments_by_subject, today_hours)
    priority_subjects = [p["subject"] for p in plan["priority_list"][:5]]

    return jsonify({
        "total_subjects": total_subjects,
        "pending_assignments": pending_assignments,
        "upcoming_exams": upcoming_exams,
        "today_study_hours": round(float(today_hours or 0), 1),
        "priority_subjects": priority_subjects,
        "daily_goal_hours": plan["daily_goal_hours"],
    }), 200
