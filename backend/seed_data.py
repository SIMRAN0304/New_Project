"""
Seed sample data for demo and testing.

Run: python -m backend.seed_data
"""
from datetime import date, timedelta

from app import create_app
from backend.models import Assignment, Exam, StudyLog, Subject, User, db


def seed():
    app = create_app()
    with app.app_context():
        if User.query.filter_by(email="student@demo.com").first():
            print("Sample data already exists. Skipping seed.")
            return

        user = User(name="Demo Student", email="student@demo.com")
        user.set_password("demo123")
        db.session.add(user)
        db.session.flush()

        ds = Subject(user_id=user.id, subject_name="Data Science", difficulty="Hard")
        marketing = Subject(user_id=user.id, subject_name="Marketing", difficulty="Easy")
        math = Subject(user_id=user.id, subject_name="Mathematics", difficulty="Medium")
        db.session.add_all([ds, marketing, math])
        db.session.flush()

        today = date.today()
        db.session.add_all([
            Assignment(
                subject_id=ds.id,
                title="Machine Learning Project",
                deadline=today + timedelta(days=1),
                status="Pending",
            ),
            Assignment(
                subject_id=marketing.id,
                title="Campaign Analysis Report",
                deadline=today + timedelta(days=7),
                status="Pending",
            ),
            Assignment(
                subject_id=math.id,
                title="Calculus Problem Set 5",
                deadline=today - timedelta(days=2),
                status="Completed",
            ),
        ])

        db.session.add_all([
            Exam(subject_id=ds.id, exam_date=today + timedelta(days=5)),
            Exam(subject_id=marketing.id, exam_date=today + timedelta(days=20)),
            Exam(subject_id=math.id, exam_date=today + timedelta(days=12)),
        ])

        db.session.add(
            StudyLog(user_id=user.id, subject_id=math.id, hours=2.0, log_date=today)
        )

        db.session.commit()
        print("Sample data seeded successfully.")
        print("  Login: student@demo.com / demo123")


if __name__ == "__main__":
    seed()
