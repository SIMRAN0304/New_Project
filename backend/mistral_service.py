"""Mistral AI integration for personalized study recommendations."""
import json
import os
import re
from datetime import date

from backend.config import Config
from backend.recommendation_engine import generate_study_plan


def _build_student_context(subjects, exams_by_subject, assignments_by_subject, today_hours):
    """Format student data as context for the Mistral prompt."""
    today = date.today().isoformat()
    lines = [
        f"Today's date: {today}",
        f"Today's logged study hours: {today_hours}",
        f"Daily study goal: {Config.DAILY_STUDY_GOAL_HOURS} hours",
        "",
        "STUDENT DATA:",
    ]

    if not subjects:
        lines.append("- No subjects registered yet.")
        return "\n".join(lines)

    for subject in subjects:
        sid = subject.id
        lines.append(f"\nSubject: {subject.subject_name}")
        lines.append(f"  Difficulty: {subject.difficulty}")

        subject_exams = exams_by_subject.get(sid, [])
        upcoming = sorted([e for e in subject_exams if e.exam_date >= date.today()], key=lambda e: e.exam_date)
        if upcoming:
            days = (upcoming[0].exam_date - date.today()).days
            lines.append(f"  Nearest exam: {upcoming[0].exam_date.isoformat()} ({days} days away)")
        else:
            lines.append("  Nearest exam: none scheduled")

        pending = [a for a in assignments_by_subject.get(sid, []) if a.status == "Pending"]
        if pending:
            lines.append("  Pending assignments:")
            for a in sorted(pending, key=lambda x: x.deadline):
                days = (a.deadline - date.today()).days
                lines.append(f"    - {a.title} (deadline {a.deadline.isoformat()}, {days} days away)")
        else:
            lines.append("  Pending assignments: none")

    return "\n".join(lines)


def _extract_json(text):
    """Parse JSON from Mistral response, handling markdown fences."""
    text = text.strip()
    fence = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", text)
    if fence:
        text = fence.group(1).strip()
    return json.loads(text)


def generate_mistral_study_plan(subjects, exams_by_subject, assignments_by_subject, today_hours=0.0):
    """
    Generate study plan using Mistral AI.
    Falls back to rule-based engine if API key is missing or request fails.
    """
    rule_plan = generate_study_plan(subjects, exams_by_subject, assignments_by_subject, today_hours)
    api_key = os.environ.get("MISTRAL_API_KEY") or Config.MISTRAL_API_KEY

    if not api_key:
        rule_plan["source"] = "rules"
        rule_plan["messages"] = rule_plan.get("messages", []) + [
            "Mistral AI is not configured. Set MISTRAL_API_KEY in your environment for AI-powered recommendations."
        ]
        return rule_plan

    context = _build_student_context(subjects, exams_by_subject, assignments_by_subject, today_hours)
    baseline = json.dumps({
        "study_plan": rule_plan["study_plan"],
        "priority": rule_plan["priority_list"],
    }, indent=2)

    system_prompt = """You are an expert academic study coach. Create personalized daily study plans for students.

Apply these rules strictly:
1. IF exam is within 7 days THEN increase study hours for that subject.
2. IF subject difficulty is Hard THEN allocate more study time than Easy subjects.
3. IF assignment deadline is tomorrow THEN give that subject highest priority.
4. IF daily study goal is already completed THEN suggest revision instead of heavy new material.

Respond ONLY with valid JSON (no markdown) in this exact schema:
{
  "study_plan": [
    {"subject": "string", "hours": number, "difficulty": "Easy|Medium|Hard", "exam_days_away": number|null, "focus": "brief study focus tip"}
  ],
  "priority": [
    {"rank": number, "subject": "string", "reason": "string"}
  ],
  "revision_suggested": boolean,
  "ai_summary": "2-3 sentence personalized coaching message",
  "messages": ["optional tip strings"]
}"""

    user_prompt = f"""{context}

Baseline rule-based plan (use as reference, refine with your reasoning):
{baseline}

Generate today's optimized study plan. Total recommended hours should be realistic (typically 4-8 hours).
Return JSON only."""

    try:
        from mistralai.client import Mistral

        client = Mistral(api_key=api_key)
        response = client.chat.complete(
            model=Config.MISTRAL_MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            response_format={"type": "json_object"},
            temperature=0.3,
        )
        content = response.choices[0].message.content
        parsed = _extract_json(content)

        study_plan = []
        for item in parsed.get("study_plan", []):
            study_plan.append({
                "subject": item.get("subject", "Unknown"),
                "hours": float(item.get("hours", 1)),
                "difficulty": item.get("difficulty", "Medium"),
                "exam_days_away": item.get("exam_days_away"),
                "focus": item.get("focus", ""),
            })

        priority = []
        for item in parsed.get("priority", []):
            priority.append({
                "rank": item.get("rank", len(priority) + 1),
                "subject": item.get("subject", "Unknown"),
                "reason": item.get("reason", "AI recommended"),
            })

        if not study_plan and rule_plan["study_plan"]:
            study_plan = rule_plan["study_plan"]
            priority = rule_plan["priority_list"]

        return {
            "study_plan": study_plan,
            "priority_list": priority,
            "revision_suggested": parsed.get("revision_suggested", rule_plan["revision_suggested"]),
            "daily_goal_hours": rule_plan["daily_goal_hours"],
            "today_study_hours": rule_plan["today_study_hours"],
            "messages": parsed.get("messages", rule_plan.get("messages", [])),
            "ai_summary": parsed.get("ai_summary", ""),
            "source": "mistral",
        }
    except Exception as exc:
        rule_plan["source"] = "rules"
        rule_plan["messages"] = rule_plan.get("messages", []) + [
            f"Mistral AI unavailable ({exc.__class__.__name__}). Showing rule-based plan."
        ]
        return rule_plan
