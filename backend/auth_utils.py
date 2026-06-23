"""Authentication helpers."""
from functools import wraps

from flask import jsonify, session


def login_required(f):
    """Decorator to protect API routes that require authentication."""

    @wraps(f)
    def decorated(*args, **kwargs):
        if "user_id" not in session:
            return jsonify({"error": "Authentication required. Please log in."}), 401
        return f(*args, **kwargs)

    return decorated


def get_current_user_id():
    return session.get("user_id")
