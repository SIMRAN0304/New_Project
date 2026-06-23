"""Assignment CRUD API routes."""
from datetime import datetime

from flask import Blueprint, jsonify, request

from backend.auth_utils import get_current_user_id, login_required
from backend.models import Assignment, Subject, db

assignments_bp = Blueprint("assignments", __name__)

VALID_STATUSES = {"Pending", "Completed"}


def _parse_date(value, field_name):
    if not value:
        return None, f"{field_name} is required."
    try:
        return datetime.strptime(value, "%Y-%m-%d").date(), None
    except ValueError:
        return None, f"Invalid {field_name} format. Use YYYY-MM-DD."


def _subject_owned(subject_id, user_id):
    return Subject.query.filter_by(id=subject_id, user_id=user_id).first()


@assignments_bp.route("/api/assignments", methods=["GET"])
@login_required
def list_assignments():
    user_id = get_current_user_id()
    assignments = (
        Assignment.query.join(Subject)
        .filter(Subject.user_id == user_id)
        .order_by(Assignment.deadline)
        .all()
    )
    return jsonify({"assignments": [a.to_dict() for a in assignments]}), 200


@assignments_bp.route("/api/assignments", methods=["POST"])
@login_required
def create_assignment():
    data = request.get_json(silent=True) or {}
    subject_id = data.get("subject_id")
    title = (data.get("title") or "").strip()
    status = (data.get("status") or "Pending").strip()

    if not subject_id:
        return jsonify({"error": "Subject is required."}), 400
    if not title:
        return jsonify({"error": "Assignment title is required."}), 400
    if status not in VALID_STATUSES:
        return jsonify({"error": "Status must be Pending or Completed."}), 400

    if not _subject_owned(subject_id, get_current_user_id()):
        return jsonify({"error": "Subject not found."}), 404

    deadline, err = _parse_date(data.get("deadline"), "Deadline")
    if err:
        return jsonify({"error": err}), 400

    assignment = Assignment(subject_id=subject_id, title=title, deadline=deadline, status=status)
    db.session.add(assignment)
    db.session.commit()
    return jsonify({"message": "Assignment created.", "assignment": assignment.to_dict()}), 201


@assignments_bp.route("/api/assignments/<int:assignment_id>", methods=["PUT"])
@login_required
def update_assignment(assignment_id):
    user_id = get_current_user_id()
    assignment = (
        Assignment.query.join(Subject)
        .filter(Assignment.id == assignment_id, Subject.user_id == user_id)
        .first()
    )
    if not assignment:
        return jsonify({"error": "Assignment not found."}), 404

    data = request.get_json(silent=True) or {}
    if "subject_id" in data:
        sid = data["subject_id"]
        if not _subject_owned(sid, user_id):
            return jsonify({"error": "Subject not found."}), 404
        assignment.subject_id = sid
    if "title" in data:
        title = (data["title"] or "").strip()
        if not title:
            return jsonify({"error": "Title cannot be empty."}), 400
        assignment.title = title
    if "deadline" in data:
        deadline, err = _parse_date(data["deadline"], "Deadline")
        if err:
            return jsonify({"error": err}), 400
        assignment.deadline = deadline
    if "status" in data:
        status = (data["status"] or "").strip()
        if status not in VALID_STATUSES:
            return jsonify({"error": "Status must be Pending or Completed."}), 400
        assignment.status = status

    db.session.commit()
    return jsonify({"message": "Assignment updated.", "assignment": assignment.to_dict()}), 200


@assignments_bp.route("/api/assignments/<int:assignment_id>", methods=["DELETE"])
@login_required
def delete_assignment(assignment_id):
    user_id = get_current_user_id()
    assignment = (
        Assignment.query.join(Subject)
        .filter(Assignment.id == assignment_id, Subject.user_id == user_id)
        .first()
    )
    if not assignment:
        return jsonify({"error": "Assignment not found."}), 404

    db.session.delete(assignment)
    db.session.commit()
    return jsonify({"message": "Assignment deleted."}), 200
