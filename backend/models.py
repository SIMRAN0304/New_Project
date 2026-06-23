"""SQLAlchemy database models."""
from datetime import datetime, date

from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password = db.Column(db.String(256), nullable=False)

    subjects = db.relationship("Subject", backref="user", lazy=True, cascade="all, delete-orphan")
    study_logs = db.relationship("StudyLog", backref="user", lazy=True, cascade="all, delete-orphan")

    def set_password(self, raw_password):
        self.password = generate_password_hash(raw_password)

    def check_password(self, raw_password):
        return check_password_hash(self.password, raw_password)

    def to_dict(self):
        return {"id": self.id, "name": self.name, "email": self.email}


class Subject(db.Model):
    __tablename__ = "subjects"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    subject_name = db.Column(db.String(120), nullable=False)
    difficulty = db.Column(db.String(20), nullable=False)  # Easy, Medium, Hard

    assignments = db.relationship("Assignment", backref="subject", lazy=True, cascade="all, delete-orphan")
    exams = db.relationship("Exam", backref="subject", lazy=True, cascade="all, delete-orphan")
    study_logs = db.relationship("StudyLog", backref="subject", lazy=True, cascade="all, delete-orphan")

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "subject_name": self.subject_name,
            "difficulty": self.difficulty,
        }


class Assignment(db.Model):
    __tablename__ = "assignments"

    id = db.Column(db.Integer, primary_key=True)
    subject_id = db.Column(db.Integer, db.ForeignKey("subjects.id"), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    deadline = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(20), nullable=False, default="Pending")  # Pending, Completed

    def to_dict(self):
        return {
            "id": self.id,
            "subject_id": self.subject_id,
            "subject_name": self.subject.subject_name if self.subject else None,
            "title": self.title,
            "deadline": self.deadline.isoformat(),
            "status": self.status,
        }


class Exam(db.Model):
    __tablename__ = "exams"

    id = db.Column(db.Integer, primary_key=True)
    subject_id = db.Column(db.Integer, db.ForeignKey("subjects.id"), nullable=False)
    exam_date = db.Column(db.Date, nullable=False)

    def to_dict(self):
        return {
            "id": self.id,
            "subject_id": self.subject_id,
            "subject_name": self.subject.subject_name if self.subject else None,
            "exam_date": self.exam_date.isoformat(),
        }


class StudyLog(db.Model):
    """Tracks daily study hours per subject for progress and Rule 4."""

    __tablename__ = "study_logs"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    subject_id = db.Column(db.Integer, db.ForeignKey("subjects.id"), nullable=False)
    hours = db.Column(db.Float, nullable=False, default=0.0)
    log_date = db.Column(db.Date, nullable=False, default=date.today)

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "subject_id": self.subject_id,
            "subject_name": self.subject.subject_name if self.subject else None,
            "hours": self.hours,
            "log_date": self.log_date.isoformat(),
        }
