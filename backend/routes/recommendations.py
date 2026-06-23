"""Study recommendation and study log API routes."""
from datetime import date, datetime

from flask import Blueprint, jsonify, request
from sqlalchemy import func

from backend.auth_utils import get_current_user_id, login_required
from backend.models import Assignment, Exam, StudyLog, Subject, db
from backend.mistral_service import generate_mistral_study_plan

recommendations_bp = Blueprint("recommendations", __name__)


@recommendations_bp.route("/api/recommend", methods=["POST"])
@login_required
def recommend():
    """Generate AI-based study plan from user's subjects, exams, and assignments."""
    user_id = get_current_user_id()
    today = date.today()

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

    plan = generate_mistral_study_plan(subjects, exams_by_subject, assignments_by_subject, today_hours)

    return jsonify({
        "title": "Today's Study Plan",
        "study_plan": plan["study_plan"],
        "priority": plan["priority_list"],
        "revision_suggested": plan["revision_suggested"],
        "daily_goal_hours": plan["daily_goal_hours"],
        "today_study_hours": plan["today_study_hours"],
        "messages": plan["messages"],
        "ai_summary": plan.get("ai_summary", ""),
        "source": plan.get("source", "rules"),
    }), 200


@recommendations_bp.route("/api/study-logs", methods=["GET"])
@login_required
def list_study_logs():
    user_id = get_current_user_id()
    logs = (
        StudyLog.query.filter_by(user_id=user_id)
        .order_by(StudyLog.log_date.desc())
        .limit(50)
        .all()
    )
    return jsonify({"study_logs": [log.to_dict() for log in logs]}), 200


@recommendations_bp.route("/api/study-logs", methods=["POST"])
@login_required
def create_study_log():
    """Log study hours for progress tracking (Study Planner page)."""
    data = request.get_json(silent=True) or {}
    subject_id = data.get("subject_id")
    hours = data.get("hours")
    log_date_str = data.get("log_date")

    if not subject_id:
        return jsonify({"error": "Subject is required."}), 400
    try:
        hours = float(hours)
        if hours <= 0:
            raise ValueError
    except (TypeError, ValueError):
        return jsonify({"error": "Hours must be a positive number."}), 400

    subject = Subject.query.filter_by(id=subject_id, user_id=get_current_user_id()).first()
    if not subject:
        return jsonify({"error": "Subject not found."}), 404

    if log_date_str:
        try:
            log_date = datetime.strptime(log_date_str, "%Y-%m-%d").date()
        except ValueError:
            return jsonify({"error": "Invalid log_date format. Use YYYY-MM-DD."}), 400
    else:
        log_date = date.today()

    log = StudyLog(
        user_id=get_current_user_id(),
        subject_id=subject_id,
        hours=hours,
        log_date=log_date,
    )
    db.session.add(log)
    db.session.commit()
    return jsonify({"message": "Study hours logged.", "study_log": log.to_dict()}), 201
