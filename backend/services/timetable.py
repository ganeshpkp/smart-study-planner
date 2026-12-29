
from datetime import date, timedelta
import math
import json

from services.topic_scheduler import calculate_topic_priority


# ==========================================
# 1. EXISTING SUBJECT-WISE TIMETABLE ENGINE
# ==========================================

def generate_timetable(study_plan, daily_hours, deadlines):

    timetable = []
    subjects = []

    for item in study_plan:

        subjects.append({
            "subject": item["subject"],
            "priority_score": item["priority_score"],
            "days_to_exam": deadlines[item["subject"]],
            "remaining_blocks": round(
                item["recommended_hours"] * 4
            )
        })

    subjects.sort(
        key=lambda x: (
            x["days_to_exam"],
            -x["priority_score"]
        )
    )

    for day in range(7):

        available_blocks = int(daily_hours[day] * 4)

        sessions = []

        for subject in subjects:

            if available_blocks == 0:
                break

            if day >= subject["days_to_exam"]:
                continue

            if subject["remaining_blocks"] == 0:
                continue

            allocated_blocks = min(
                available_blocks,
                subject["remaining_blocks"]
            )

            sessions.append({
                "subject": subject["subject"],
                "hours": allocated_blocks / 4
            })

            subject["remaining_blocks"] -= allocated_blocks

            available_blocks -= allocated_blocks

        timetable.append({
            "day": f"Day {day + 1}",
            "sessions": sessions,
            "total_hours": sum(
                session["hours"] for session in sessions
            )
        })

    unscheduled = [
        {
            "subject": subject["subject"],
            "hours": subject["remaining_blocks"] / 4
        }
        for subject in subjects
        if subject["remaining_blocks"] > 0
    ]

    return {
        "timetable": timetable,
        "unscheduled": unscheduled
    }


# ==========================================
# 2. ADVANCED TOPIC-WISE TIMETABLE ENGINE
# ==========================================

def generate_daily_timetable(
    topics,
    daily_availability,
    start_date,
    end_date,
    session_minutes=60,
    revision_minutes=30
):

    if isinstance(start_date, str):
        start_date = date.fromisoformat(start_date)

    if isinstance(end_date, str):
        end_date = date.fromisoformat(end_date)

    if end_date < start_date:
        raise ValueError("Invalid date range")

    if (end_date - start_date).days > 365:
        raise ValueError("Date range is too large")

    if not 1 <= session_minutes <= 180:
        raise ValueError("Invalid session duration")

    if not 0 <= revision_minutes <= session_minutes:
        raise ValueError("Invalid revision duration")

    for hours in daily_availability.values():

        if not math.isfinite(hours) or not 0 <= hours <= 24:
            raise ValueError("Invalid daily availability")

    pending_topics = []

    # Prepare topics

    for topic in topics:

        exam_date = date.fromisoformat(
            topic["exam_date"]
        )

        completion = topic["completion"]
        estimated_hours = topic["estimated_hours"]

        if not 0 <= completion <= 100:
            raise ValueError("Invalid completion")

        if not math.isfinite(estimated_hours) or estimated_hours <= 0:
            raise ValueError("Invalid estimated hours")

        if not 1 <= topic["difficulty"] <= 5:
            raise ValueError("Invalid difficulty")

        if topic["risk_level"] not in ["Low", "Medium", "High"]:
            raise ValueError("Invalid risk level")

        remaining_minutes = math.ceil(
            estimated_hours
            * (1 - completion / 100)
            * 60
        )

        pending_topics.append({
            **topic,
            "exam_date": exam_date,
            "remaining_minutes": remaining_minutes,
            "revision_remaining": revision_minutes
        })

    timetable = []

    current_date = start_date

    # Generate date-wise timetable

    while current_date <= end_date:

        day_name = current_date.strftime("%A").lower()

        available_hours = daily_availability.get(
            day_name, 0
        )

        available_minutes = int(
            available_hours * 60
        )

        daily_sessions = []

        while available_minutes > 0:

            eligible_topics = []

            for topic in pending_topics:

                days_to_exam = (
                    topic["exam_date"] - current_date
                ).days

                # Skip topics whose exam has arrived

                if days_to_exam <= 0:
                    continue

                # Skip topics with no remaining work

                if (
                    topic["remaining_minutes"] == 0
                    and topic["revision_remaining"] == 0
                ):
                    continue

                priority = calculate_topic_priority(
                    days_to_exam=days_to_exam,
                    completion=topic["completion"],
                    risk_level=topic["risk_level"],
                    difficulty=topic["difficulty"],
                    estimated_hours=topic["estimated_hours"]
                )

                topic["priority_score"] = priority

                eligible_topics.append(topic)

            if not eligible_topics:
                break

            # Earlier exams first.
            # Within the same deadline, study before revision.

            eligible_topics.sort(
                key=lambda x: (
                    x["exam_date"],
                    x["remaining_minutes"] == 0,
                    -x["priority_score"]
                )
            )

            selected = eligible_topics[0]

            # Study session

            if selected["remaining_minutes"] > 0:

                duration = min(
                    session_minutes,
                    available_minutes,
                    selected["remaining_minutes"]
                )

                session_type = "Study"

                selected["remaining_minutes"] -= duration

            # Revision session

            else:

                duration = min(
                    session_minutes,
                    available_minutes,
                    selected["revision_remaining"]
                )

                session_type = "Revision"

                selected["revision_remaining"] -= duration

            daily_sessions.append({
                "subject_name": selected["subject_name"],
                "module_name": selected["module_name"],
                "topic_name": selected["topic_name"],
                "session_type": session_type,
                "duration_minutes": duration,
                "priority_score": selected["priority_score"],
                "exam_date": selected["exam_date"].isoformat()
            })

            available_minutes -= duration

        timetable.append({
            "date": current_date.isoformat(),
            "day": day_name.title(),
            "available_hours": available_hours,
            "scheduled_minutes": sum(
                session["duration_minutes"]
                for session in daily_sessions
            ),
            "sessions": daily_sessions
        })

        current_date += timedelta(days=1)

    # Identify unscheduled topics

    unscheduled_topics = []

    for topic in pending_topics:

        if (
            topic["remaining_minutes"] > 0
            or topic["revision_remaining"] > 0
        ):

            unscheduled_topics.append({
                "subject_name": topic["subject_name"],
                "module_name": topic["module_name"],
                "topic_name": topic["topic_name"],
                "remaining_study_minutes": topic["remaining_minutes"],
                "remaining_revision_minutes": topic["revision_remaining"],
                "exam_date": topic["exam_date"].isoformat()
            })

    total_scheduled_minutes = sum(
        day["scheduled_minutes"]
        for day in timetable
    )

    return {
        "start_date": start_date.isoformat(),
        "end_date": end_date.isoformat(),
        "total_scheduled_hours": round(
            total_scheduled_minutes / 60, 2
        ),
        "total_sessions": sum(
            len(day["sessions"])
            for day in timetable
        ),
        "timetable": timetable,
        "unscheduled_topics": unscheduled_topics
    }


# ==========================================
# 3. DYNAMIC TESTING PROGRAM
# ==========================================

if __name__ == "__main__":

    try:

        topics = []

        number = int(
            input("Enter number of topics: ")
        )

        if number <= 0:
            raise ValueError("Enter at least one topic")

        for i in range(number):

            print(f"\nEnter details for topic {i + 1}")

            topics.append({

                "subject_name": input(
                    "Subject name: "
                ),

                "module_name": input(
                    "Module name: "
                ),

                "topic_name": input(
                    "Topic name: "
                ),

                "exam_date": input(
                    "Exam date (YYYY-MM-DD): "
                ),

                "completion": float(input(
                    "Completion percentage: "
                )),

                "difficulty": int(input(
                    "Difficulty (1-5): "
                )),

                "estimated_hours": float(input(
                    "Estimated study hours: "
                )),

                "risk_level": input(
                    "Risk level (Low/Medium/High): "
                ).strip().title()

            })

        daily_availability = {}

        weekdays = [
            "monday",
            "tuesday",
            "wednesday",
            "thursday",
            "friday",
            "saturday",
            "sunday"
        ]

        print("\nEnter available study hours for each day")

        for day in weekdays:

            daily_availability[day] = float(
                input(f"{day.title()}: ")
            )

        start_date = input(
            "\nStart date (YYYY-MM-DD): "
        )

        end_date = input(
            "End date (YYYY-MM-DD): "
        )

        session_minutes = int(input(
            "Maximum session duration in minutes: "
        ))

        revision_minutes = int(input(
            "Revision minutes per topic: "
        ))

        result = generate_daily_timetable(
            topics=topics,
            daily_availability=daily_availability,
            start_date=start_date,
            end_date=end_date,
            session_minutes=session_minutes,
            revision_minutes=revision_minutes
        )

        print("\nGENERATED STUDY TIMETABLE\n")

        print(json.dumps(result, indent=4))

    except Exception as e:

        print("\nError:", type(e).__name__)
        print(str(e))
