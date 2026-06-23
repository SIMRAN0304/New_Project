"""Application configuration."""
import os

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DATABASE_PATH = os.path.join(BASE_DIR, "instance", "study_planner.db")
FRONTEND_DIR = os.path.join(BASE_DIR, "frontend")


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "smart-study-planner-secret-key-change-in-production")
    SQLALCHEMY_DATABASE_URI = f"sqlite:///{DATABASE_PATH}"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    # Daily study goal in hours (used by Rule 4)
    DAILY_STUDY_GOAL_HOURS = 6

    # Mistral AI (set MISTRAL_API_KEY env var or add to .env)
    MISTRAL_API_KEY = os.environ.get("MISTRAL_API_KEY", "")
    MISTRAL_MODEL = os.environ.get("MISTRAL_MODEL", "mistral-small-latest")
