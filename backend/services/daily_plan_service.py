
import math

from datetime import date, timedelta

from bson import ObjectId

from database.connection import get_database

from services.missed_target_service import (
    analyze_missed_targets,
    get_notification_date,
    get_latest_timetable,
    build_topic_lookup,
    resolve_topic,
    get_remaining_topic_minutes
)


db = get_database()


def calculate_priority(topic, today):

    exam_date = topic.get("exam_date")

    days_left = 365

    if exam_date:
        days_left = (
            date.fromisoformat(str(exam_date)[:10])
            - today
        ).days

    urgency = max(
        0,
        100 * (1 - days_left / 30)
    )

    completion = float(
        topic.get("completion") or 0
    )

    difficulty = float(
        topic.get("difficulty") or 3
    )

    backlog_bonus = (
        20 if topic.get("is_backlog") else 0
    )

    score = (
        0.45 * urgency
        + 0.35 * (100 - completion)
        + 0.20 * difficulty * 20
        + backlog_bonus
    )

    return round(score, 2)


def get_daily_available_minutes(
    student_id,
    today
):

    timetable = get_latest_timetable(
        student_id,
        today
    )

    if not timetable:
        return 0

    for day in timetable.get(
        "plan", {}
    ).get("timetable", []):

        if str(day.get("date")) == today.isoformat():

            hours = float(
                day.get("available_hours") or 0
            )

            if not math.isfinite(hours):
                raise ValueError(
                    "Invalid daily availability."
                )

            return min(
                1440,
                max(0, int(hours * 60))
            )

    return 0


def generate_daily_study_plan(student_id):

    if not ObjectId.is_valid(student_id):
        raise ValueError("Invalid student ID.")

    student = db["students"].find_one({
        "_id": ObjectId(student_id)
    })

    if not student:
        raise ValueError("Student not found.")

    today = get_notification_date()

    yesterday = today - timedelta(days=1)

    analysis = analyze_missed_targets(
        student_id,
        yesterday
    )

    available_minutes = (
        get_daily_available_minutes(
            student_id,
            today
        )
    )

    by_id, by_name = build_topic_lookup(student)

    candidates = {}

    skipped_topics = []

    def add_candidate(
        topic,
        minutes,
        session_type,
        is_backlog
    ):

        if minutes <= 0:
            return

        exam_date = topic.get("exam_date")

        if exam_date:
            exam = date.fromisoformat(
                str(exam_date)[:10]
            )

            if exam <= today:

                skipped_topics.append({
                    "topic_name": topic.get(
                        "topic_name"
                    ),
                    "reason": (
                        "Exam is today or has passed."
                    )
                })

                return

        completion = float(
            topic.get("completion") or 0
        )

        if (
            session_type == "study"
            and completion >= 100
        ):
            return

        key = (
            topic["subject_id"],
            topic["topic_id"],
            session_type
        )

        if key not in candidates:

            candidates[key] = {
                **topic,
                "session_type": session_type,
                "backlog_minutes": 0,
                "today_minutes": 0,
                "is_backlog": False
            }

        record = candidates[key]

        if is_backlog:

            record["backlog_minutes"] += minutes

            record["is_backlog"] = True

        else:

            record["today_minutes"] += minutes

    # Add yesterday's missed topics.

    for topic in analysis["missed_topics"]:

        add_candidate(
            topic=topic,
            minutes=int(
                topic["recommended_minutes"]
            ),
            session_type=topic.get(
                "session_type", "study"
            ),
            is_backlog=True
        )

    # Add today's existing scheduled topics.

    for session in analysis[
        "today_scheduled_sessions"
    ]:

        topic = resolve_topic(
            session,
            by_id,
            by_name
        )

        if topic is None:

            skipped_topics.append({
                "topic_name": session.get(
                    "topic_name"
                ),
                "reason": (
                    "Topic could not be uniquely matched."
                )
            })

            continue

        add_candidate(
            topic=topic,
            minutes=int(
                session.get("duration_minutes", 0)
            ),
            session_type=session.get(
                "session_type", "study"
            ),
            is_backlog=False
        )

    ranked_topics = []

    for topic in candidates.values():

        requested = (
            topic["backlog_minutes"]
            + topic["today_minutes"]
        )

        remaining = get_remaining_topic_minutes(
            topic
        )

        if (
            topic["session_type"] == "study"
            and remaining is not None
        ):

            requested = min(
                requested,
                remaining
            )

        if requested <= 0:
            continue

        topic["requested_minutes"] = requested

        topic["priority_score"] = (
            calculate_priority(topic, today)
        )

        ranked_topics.append(topic)

    ranked_topics.sort(
        key=lambda item: (
            item.get("exam_date") or "9999-12-31",
            -item["priority_score"]
        )
    )

    # Allocate study time without exceeding
    # the student's saved daily availability.

    remaining_budget = available_minutes

    daily_plan = []

    deferred_topics = []

    for topic in ranked_topics:

        requested = topic["requested_minutes"]

        allocated = min(
            requested,
            remaining_budget
        )

        deferred = requested - allocated

        catch_up_minutes = min(
            allocated,
            topic["backlog_minutes"]
        )

        if allocated > 0:

            daily_plan.append({
                "subject_id": topic["subject_id"],
                "topic_id": topic["topic_id"],
                "subject_name": topic["subject_name"],
                "module_name": topic["module_name"],
                "topic_name": topic["topic_name"],
                "session_type": topic["session_type"],
                "completion": topic["completion"],
                "exam_date": topic.get("exam_date"),
                "priority_score": topic[
                    "priority_score"
                ],
                "is_backlog": topic["is_backlog"],
                "duration_minutes": allocated,
                "catch_up_minutes": catch_up_minutes,
                "regular_minutes": (
                    allocated - catch_up_minutes
                )
            })

            remaining_budget -= allocated

        if deferred > 0:

            deferred_topics.append({
                "subject_id": topic["subject_id"],
                "topic_id": topic["topic_id"],
                "subject_name": topic["subject_name"],
                "topic_name": topic["topic_name"],
                "session_type": topic["session_type"],
                "remaining_minutes": deferred,
                "exam_date": topic.get("exam_date")
            })

    scheduled_minutes = sum(
        item["duration_minutes"]
        for item in daily_plan
    )

    catch_up_minutes = sum(
        item["catch_up_minutes"]
        for item in daily_plan
    )

    return {
        "status": "success",
        "student_id": str(student["_id"]),
        "user_id": str(student["user_id"]),
        "student_name": student.get("full_name"),
        "date": today.isoformat(),
        "previous_date": yesterday.isoformat(),

        "missed_target": analysis["missed_target"],

        "should_send_email": analysis["missed_target"],

        "yesterday_overview": analysis["overview"],

        "overview": {
            "available_minutes": available_minutes,
            "scheduled_minutes": scheduled_minutes,
            "catch_up_minutes": catch_up_minutes,
            "regular_minutes": (
                scheduled_minutes - catch_up_minutes
            ),
            "unused_minutes": remaining_budget,
            "total_topics": len(daily_plan),
            "deferred_minutes": sum(
                item["remaining_minutes"]
                for item in deferred_topics
            )
        },

        "missed_topics": analysis["missed_topics"],
        "daily_plan": daily_plan,
        "deferred_topics": deferred_topics,
        "skipped_topics": skipped_topics,
        "unmatched_previous_sessions": analysis[
            "unmatched_sessions"
        ]
    }
