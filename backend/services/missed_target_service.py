
import os
import math

from datetime import datetime, timedelta
from collections import defaultdict
from zoneinfo import ZoneInfo

from database.connection import get_database

db = get_database()

def get_notification_date():

    timezone = os.getenv(
        "NOTIFICATION_TIMEZONE",
        "Asia/Kolkata"
    )

    return datetime.now(
        ZoneInfo(timezone)
    ).date()

def normalize_name(value):

    return " ".join(
        str(value or "").strip().casefold().split()
    )

def get_latest_timetable(student_id, target_date):

    target = target_date.isoformat()

    return db["timetables"].find_one(
        {
            "student_id": str(student_id),
            "plan.start_date": {"$lte": target},
            "plan.end_date": {"$gte": target}
        },
        sort=[
            ("created_at", -1),
            ("_id", -1)
        ]
    )

def get_scheduled_sessions(timetable, target_date):

    if not timetable:
        return []

    target = target_date.isoformat()

    plan = timetable.get("plan", {})

    sessions = []

    for day in plan.get("timetable", []):

        if str(day.get("date")) == target:

            sessions.extend(
                day.get("sessions", [])
            )

    return sessions

def get_actual_sessions(student, target_date):

    return list(
        db["study_sessions"].find(
            {
                "student_id": str(student["_id"]),
                "user_id": str(student["user_id"]),
                "study_date": target_date.isoformat()
            }
        )
    )

def build_topic_lookup(student):

    by_id = {}

    by_name = defaultdict(list)

    for subject in student.get("subjects", []):

        subject_id = subject.get("subject_id")

        subject_name = subject.get("subject_name")

        for module in subject.get("modules", []):

            module_name = module.get("module_name")

            for topic in module.get("topics", []):

                topic_id = topic.get("topic_id")

                topic_name = topic.get("topic_name")

                record = {
                    "subject_id": subject_id,
                    "subject_name": subject_name,
                    "module_name": module_name,
                    "topic_id": topic_id,
                    "topic_name": topic_name,
                    "completion": float(
                        topic.get("completion") or 0
                    ),
                    "estimated_hours": topic.get(
                        "estimated_hours"
                    ),
                    "difficulty": topic.get("difficulty"),
                    "exam_date": subject.get("exam_date")
                }

                if topic_id:

                    by_id[
                        (subject_id, topic_id)
                    ] = record

                key = (
                    normalize_name(subject_name),
                    normalize_name(topic_name)
                )

                by_name[key].append(record)

    return by_id, by_name

def resolve_topic(session, by_id, by_name):

    subject_id = session.get("subject_id")

    topic_id = session.get("topic_id")

    if subject_id and topic_id:

        record = by_id.get(
            (subject_id, topic_id)
        )

        if record:
            return record

    key = (
        normalize_name(session.get("subject_name")),
        normalize_name(session.get("topic_name"))
    )

    candidates = by_name.get(key, [])

    module_name = normalize_name(
        session.get("module_name")
    )

    if module_name:

        candidates = [
            item for item in candidates
            if normalize_name(
                item.get("module_name")
            ) == module_name
        ]

    if len(candidates) == 1:
        return candidates[0]

    return None

def get_remaining_topic_minutes(topic):

    if not topic:
        return None

    completion = float(
        topic.get("completion") or 0
    )

    estimated_hours = topic.get("estimated_hours")

    if estimated_hours is None:
        return None

    remaining_hours = (
        float(estimated_hours)
        * (1 - completion / 100)
    )

    return max(
        0,
        math.ceil(remaining_hours * 60)
    )

def analyze_missed_targets(
    student_id,
    target_date=None
):

    if target_date is None:

        target_date = (
            get_notification_date()
            - timedelta(days=1)
        )

    from bson import ObjectId

    if not ObjectId.is_valid(student_id):

        raise ValueError("Invalid student ID.")

    student = db["students"].find_one(
        {
            "_id": ObjectId(student_id)
        }
    )

    if not student:

        raise ValueError("Student not found.")

    if not student.get("user_id"):

        raise ValueError(
            "Student has no linked user account."
        )

    timetable = get_latest_timetable(
        student_id,
        target_date
    )

    planned_sessions = get_scheduled_sessions(
        timetable,
        target_date
    )

    actual_sessions = get_actual_sessions(
        student,
        target_date
    )

    planned_minutes = sum(
        int(item.get("duration_minutes", 0))
        for item in planned_sessions
    )

    actual_minutes = sum(
        int(item.get("duration_minutes", 0))
        for item in actual_sessions
    )

    deficit_minutes = max(
        0,
        planned_minutes - actual_minutes
    )

    adherence = (
        round(
            actual_minutes / planned_minutes * 100,
            2
        )
        if planned_minutes > 0
        else None
    )

    by_id, by_name = build_topic_lookup(student)

    actual_topic_minutes = defaultdict(int)

    for session in actual_sessions:

        topic = resolve_topic(
            session,
            by_id,
            by_name
        )

        if topic is None:
            continue

        session_type = session.get(
            "session_type", "study"
        )

        key = (
            topic["subject_id"],
            topic["topic_id"],
            session_type
        )

        actual_topic_minutes[key] += int(
            session.get("duration_minutes", 0)
        )

    planned_topics = {}

    unmatched_sessions = []

    for session in planned_sessions:

        topic = resolve_topic(
            session,
            by_id,
            by_name
        )

        if topic is None:

            unmatched_sessions.append({
                "subject_name": session.get(
                    "subject_name"
                ),
                "topic_name": session.get(
                    "topic_name"
                ),
                "duration_minutes": session.get(
                    "duration_minutes", 0
                ),
                "reason": "Topic could not be uniquely matched."
            })

            continue

        session_type = session.get(
            "session_type", "study"
        )

        key = (
            topic["subject_id"],
            topic["topic_id"],
            session_type
        )

        if key not in planned_topics:

            planned_topics[key] = {
                **topic,
                "session_type": session_type,
                "planned_minutes": 0
            }

        planned_topics[key]["planned_minutes"] += int(
            session.get("duration_minutes", 0)
        )

    missed_topics = []

    for key, topic in planned_topics.items():

        scheduled = topic["planned_minutes"]

        studied = actual_topic_minutes.get(key, 0)

        shortfall = max(
            0,
            scheduled - studied
        )

        completion = topic["completion"]

        session_type = topic["session_type"]

        if shortfall == 0:
            continue

        # Completed topics do not need additional
        # initial study, but revision may still be due.

        if completion >= 100 and session_type == "study":
            continue

        remaining = get_remaining_topic_minutes(topic)

        if session_type == "study" and remaining is not None:

            recommended = min(
                shortfall,
                remaining
            )

        else:

            recommended = shortfall

        if recommended <= 0:
            continue

        missed_topics.append({
            **topic,
            "actual_minutes": studied,
            "deficit_minutes": shortfall,
            "remaining_topic_minutes": remaining,
            "recommended_minutes": recommended
        })

    missed_topics.sort(
        key=lambda item: (
            item.get("exam_date") or "9999-12-31",
            -item["recommended_minutes"]
        )
    )

    today = get_notification_date()

    today_timetable = get_latest_timetable(
        student_id,
        today
    )

    today_sessions = get_scheduled_sessions(
        today_timetable,
        today
    )

    missed_target = (
        planned_minutes > 0
        and (
            deficit_minutes > 0
            or len(missed_topics) > 0
        )
    )

    return {
        "status": "success",

        "student_id": str(student["_id"]),

        "student_name": student.get("full_name"),

        "user_id": str(student["user_id"]),

        "target_date": target_date.isoformat(),

        "today": today.isoformat(),

        "has_timetable": timetable is not None,

        "timetable_id": (
            str(timetable["_id"])
            if timetable
            else None
        ),

        "missed_target": missed_target,

        "overview": {
            "planned_minutes": planned_minutes,
            "actual_minutes": actual_minutes,
            "deficit_minutes": deficit_minutes,
            "adherence_percentage": adherence,
            "missed_topic_count": len(missed_topics),

            "topic_backlog_minutes": sum(
                item["recommended_minutes"]
                for item in missed_topics
            )
        },

        "missed_topics": missed_topics,

        "unmatched_sessions": unmatched_sessions,

        "today_scheduled_sessions": today_sessions
    }