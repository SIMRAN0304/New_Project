"""
Rule-based AI Study Recommendation Engine.

Rules:
  1. Exam within 7 days -> increase study hours
  2. Hard difficulty -> allocate more study time
  3. Assignment deadline tomorrow -> highest priority
  4. Daily goal completed -> suggest revision
"""
from datetime import date, timedelta

from backend.config import Config

DIFFICULTY_WEIGHT = {"Easy": 1.0, "Medium": 1.25, "Hard": 1.5}
BASE_HOURS = 1.0


def _days_until(target_date):
    if target_date is None:
        return None
    return (target_date - date.today()).days


def _exam_multiplier(days_until_exam):
    """Rule 1: increase hours when exam is within 7 days."""
    if days_until_exam is None:
        return 1.0
    if days_until_exam <= 0:
        return 2.0
    if days_until_exam <= 7:
        return 1.5
    if days_until_exam <= 14:
        return 1.2
    return 1.0


def _assignment_priority(assignments_for_subject):
    """Rule 3: assignment due tomorrow gets highest priority boost."""
    for assignment in assignments_for_subject:
        if assignment.status == "Pending":
            days = _days_until(assignment.deadline)
            if days is not None and days <= 0:
                return 100  # overdue
            if days == 1:
                return 50  # tomorrow
            if days is not None and days <= 3:
                return 20
    return 0


def generate_study_plan(subjects, exams_by_subject, assignments_by_subject, today_hours=0.0):
    """
    Build prioritized study plan for all user subjects.

    Returns dict with study_plan, priority_list, revision_suggested, messages.
    """
    daily_goal = Config.DAILY_STUDY_GOAL_HOURS
    goal_completed = today_hours >= daily_goal

    scored_subjects = []

    for subject in subjects:
        sid = subject.id
        difficulty = subject.difficulty or "Medium"
        diff_weight = DIFFICULTY_WEIGHT.get(difficulty, 1.5)  # Rule 2

        # Nearest upcoming exam for this subject
        subject_exams = exams_by_subject.get(sid, [])
        nearest_exam_days = None
        if subject_exams:
            future_exams = [e for e in subject_exams if e.exam_date >= date.today()]
            if future_exams:
                nearest = min(future_exams, key=lambda e: e.exam_date)
                nearest_exam_days = _days_until(nearest.exam_date)

        exam_mult = _exam_multiplier(nearest_exam_days)  # Rule 1
        assign_boost = _assignment_priority(assignments_by_subject.get(sid, []))  # Rule 3

        # Compute recommended hours
        hours = BASE_HOURS * diff_weight * exam_mult
        if assign_boost >= 50:
            hours += 0.75
        elif assign_boost >= 20:
            hours += 0.25

        hours = round(hours, 1)

        # Priority score for ordering (higher = more urgent)
        priority_score = assign_boost
        priority_score += diff_weight * 10
        if nearest_exam_days is not None:
            if nearest_exam_days <= 7:
                priority_score += (8 - max(nearest_exam_days, 0)) * 5
            else:
                priority_score += max(0, 30 - nearest_exam_days)

        scored_subjects.append({
            "subject_id": sid,
            "subject_name": subject.subject_name,
            "difficulty": difficulty,
            "exam_days_away": nearest_exam_days,
            "recommended_hours": round(hours, 1),
            "priority_score": priority_score,
            "assignment_urgent": assign_boost >= 50,
        })

    # Sort by priority (descending)
    scored_subjects.sort(key=lambda x: x["priority_score"], reverse=True)

    # Rule 4: if daily goal met, shift focus to revision (reduce new material hours)
    revision_suggested = goal_completed
    messages = []
    if goal_completed:
        messages.append(
            f"Daily goal of {daily_goal} hours completed. Focus on revision for weaker topics."
        )
        for item in scored_subjects:
            item["recommended_hours"] = round(max(0.5, item["recommended_hours"] * 0.5), 1)

    study_plan = [
        {
            "subject": s["subject_name"],
            "hours": s["recommended_hours"],
            "difficulty": s["difficulty"],
            "exam_days_away": s["exam_days_away"],
        }
        for s in scored_subjects
    ]

    priority_list = [
        {
            "rank": idx + 1,
            "subject": s["subject_name"],
            "reason": _priority_reason(s),
        }
        for idx, s in enumerate(scored_subjects)
    ]

    if not study_plan:
        messages.append("Add subjects, exams, and assignments to generate a personalized plan.")

    return {
        "study_plan": study_plan,
        "priority_list": priority_list,
        "revision_suggested": revision_suggested,
        "daily_goal_hours": daily_goal,
        "today_study_hours": today_hours,
        "messages": messages,
    }


def _priority_reason(subject_data):
    """Human-readable explanation for priority ranking."""
    reasons = []
    if subject_data.get("assignment_urgent"):
        reasons.append("assignment due soon")
    if subject_data.get("exam_days_away") is not None and subject_data["exam_days_away"] <= 7:
        reasons.append(f"exam in {subject_data['exam_days_away']} days")
    if subject_data.get("difficulty") == "Hard":
        reasons.append("hard subject")
    if not reasons:
        reasons.append("regular study schedule")
    return ", ".join(reasons)
