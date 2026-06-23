"""Exam CRUD API routes."""
from datetime import datetime

from flask import Blueprint, jsonify, request

from backend.auth_utils import get_current_user_id, login_required
from backend.models import Exam, Subject, db

exams_bp = Blueprint("exams", __name__)


def _parse_date(value, field_name):
    if not value:
        return None, f"{field_name} is required."
    try:
        return datetime.strptime(value, "%Y-%m-%d").date(), None
    except ValueError:
        return None, f"Invalid {field_name} format. Use YYYY-MM-DD."


def _subject_owned(subject_id, user_id):
    return Subject.query.filter_by(id=subject_id, user_id=user_id).first()


@exams_bp.route("/api/exams", methods=["GET"])
@login_required
def list_exams():
    user_id = get_current_user_id()
    exams = (
        Exam.query.join(Subject)
        .filter(Subject.user_id == user_id)
        .order_by(Exam.exam_date)
        .all()
    )
    return jsonify({"exams": [e.to_dict() for e in exams]}), 200


@exams_bp.route("/api/exams", methods=["POST"])
@login_required
def create_exam():
    data = request.get_json(silent=True) or {}
    subject_id = data.get("subject_id")

    if not subject_id:
        return jsonify({"error": "Subject is required."}), 400

    if not _subject_owned(subject_id, get_current_user_id()):
        return jsonify({"error": "Subject not found."}), 404

    exam_date, err = _parse_date(data.get("exam_date"), "Exam date")
    if err:
        return jsonify({"error": err}), 400

    exam = Exam(subject_id=subject_id, exam_date=exam_date)
    db.session.add(exam)
    db.session.commit()
    return jsonify({"message": "Exam created.", "exam": exam.to_dict()}), 201


@exams_bp.route("/api/exams/<int:exam_id>", methods=["PUT"])
@login_required
def update_exam(exam_id):
    user_id = get_current_user_id()
    exam = (
        Exam.query.join(Subject)
        .filter(Exam.id == exam_id, Subject.user_id == user_id)
        .first()
    )
    if not exam:
        return jsonify({"error": "Exam not found."}), 404

    data = request.get_json(silent=True) or {}
    if "subject_id" in data:
        sid = data["subject_id"]
        if not _subject_owned(sid, user_id):
            return jsonify({"error": "Subject not found."}), 404
        exam.subject_id = sid
    if "exam_date" in data:
        exam_date, err = _parse_date(data["exam_date"], "Exam date")
        if err:
            return jsonify({"error": err}), 400
        exam.exam_date = exam_date

    db.session.commit()
    return jsonify({"message": "Exam updated.", "exam": exam.to_dict()}), 200


@exams_bp.route("/api/exams/<int:exam_id>", methods=["DELETE"])
@login_required
def delete_exam(exam_id):
    user_id = get_current_user_id()
    exam = (
        Exam.query.join(Subject)
        .filter(Exam.id == exam_id, Subject.user_id == user_id)
        .first()
    )
    if not exam:
        return jsonify({"error": "Exam not found."}), 404

    db.session.delete(exam)
    db.session.commit()
    return jsonify({"message": "Exam deleted."}), 200
