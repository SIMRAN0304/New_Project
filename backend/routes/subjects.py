"""Subject CRUD API routes."""
from flask import Blueprint, jsonify, request

from backend.auth_utils import get_current_user_id, login_required
from backend.models import Subject, db

subjects_bp = Blueprint("subjects", __name__)

VALID_DIFFICULTIES = {"Easy", "Medium", "Hard"}


@subjects_bp.route("/api/subjects", methods=["GET"])
@login_required
def list_subjects():
    user_id = get_current_user_id()
    subjects = Subject.query.filter_by(user_id=user_id).order_by(Subject.subject_name).all()
    return jsonify({"subjects": [s.to_dict() for s in subjects]}), 200


@subjects_bp.route("/api/subjects", methods=["POST"])
@login_required
def create_subject():
    data = request.get_json(silent=True) or {}
    subject_name = (data.get("subject_name") or "").strip()
    difficulty = (data.get("difficulty") or "Medium").strip()

    if not subject_name:
        return jsonify({"error": "Subject name is required."}), 400
    if difficulty not in VALID_DIFFICULTIES:
        return jsonify({"error": "Difficulty must be Easy, Medium, or Hard."}), 400

    subject = Subject(
        user_id=get_current_user_id(),
        subject_name=subject_name,
        difficulty=difficulty,
    )
    db.session.add(subject)
    db.session.commit()
    return jsonify({"message": "Subject created.", "subject": subject.to_dict()}), 201


@subjects_bp.route("/api/subjects/<int:subject_id>", methods=["PUT"])
@login_required
def update_subject(subject_id):
    subject = Subject.query.filter_by(id=subject_id, user_id=get_current_user_id()).first()
    if not subject:
        return jsonify({"error": "Subject not found."}), 404

    data = request.get_json(silent=True) or {}
    if "subject_name" in data:
        name = (data["subject_name"] or "").strip()
        if not name:
            return jsonify({"error": "Subject name cannot be empty."}), 400
        subject.subject_name = name
    if "difficulty" in data:
        diff = (data["difficulty"] or "").strip()
        if diff not in VALID_DIFFICULTIES:
            return jsonify({"error": "Difficulty must be Easy, Medium, or Hard."}), 400
        subject.difficulty = diff

    db.session.commit()
    return jsonify({"message": "Subject updated.", "subject": subject.to_dict()}), 200


@subjects_bp.route("/api/subjects/<int:subject_id>", methods=["DELETE"])
@login_required
def delete_subject(subject_id):
    subject = Subject.query.filter_by(id=subject_id, user_id=get_current_user_id()).first()
    if not subject:
        return jsonify({"error": "Subject not found."}), 404

    db.session.delete(subject)
    db.session.commit()
    return jsonify({"message": "Subject deleted."}), 200
