"""
Smart Study Planner and Schedule Recommendation System
Main Flask application entry point.
"""
import os

from dotenv import load_dotenv
from flask import Flask, send_from_directory
from flask_cors import CORS

load_dotenv()

from backend.config import Config, FRONTEND_DIR
from backend.models import db
from backend.routes.auth import auth_bp
from backend.routes.subjects import subjects_bp
from backend.routes.assignments import assignments_bp
from backend.routes.exams import exams_bp
from backend.routes.dashboard import dashboard_bp
from backend.routes.recommendations import recommendations_bp


def create_app():
    app = Flask(__name__, static_folder=FRONTEND_DIR, static_url_path="")
    app.config.from_object(Config)

    # Ensure instance folder exists for SQLite database
    instance_dir = os.path.join(os.path.dirname(__file__), "instance")
    os.makedirs(instance_dir, exist_ok=True)

    CORS(app, supports_credentials=True)
    db.init_app(app)

    # Register API blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(subjects_bp)
    app.register_blueprint(assignments_bp)
    app.register_blueprint(exams_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(recommendations_bp)

    # Create database tables
    with app.app_context():
        db.create_all()

    # Serve frontend HTML pages
    @app.route("/")
    def index():
        return send_from_directory(FRONTEND_DIR, "index.html")

    @app.route("/<path:page>")
    def serve_page(page):
        # Serve HTML pages and static assets (css, js)
        if page.endswith(".html") or page.startswith("css/") or page.startswith("js/"):
            return send_from_directory(FRONTEND_DIR, page)
        return send_from_directory(FRONTEND_DIR, "index.html")

    return app


if __name__ == "__main__":
    application = create_app()
    print("Smart Study Planner running at http://127.0.0.1:5000")
    application.run(debug=True, host="0.0.0.0", port=5000)
