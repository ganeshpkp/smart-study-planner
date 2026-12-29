
from datetime import date

from services.analytics_service import (
    get_current_date,
    calculate_topic_statistics
)

from database.study_session_repository import (
    get_activity_records
)


def generate_student_reminders(
    student,
    preferences
):

    today = get_current_date()

    reminders = []

    # =====================================
    # EXAM REMINDERS
    # =====================================

    if preferences.get("exam_reminders", True):

        reminder_days = preferences.get(
            "reminder_days",
            [1, 3, 7]
        )

        for subject in student.get("subjects", []):

            exam_date = subject.get("exam_date")

            if not exam_date:
                continue

            exam = date.fromisoformat(exam_date)

            days_remaining = (exam - today).days

            if days_remaining < 0:
                continue

            subject_name = subject["subject_name"]

            topics = [

                topic

                for module in subject.get("modules", [])

                for topic in module.get("topics", [])

            ]

            statistics = calculate_topic_statistics(
                topics
            )

            completion = statistics[
                "completion_percentage"
            ]

            pending = statistics["pending_topics"]

            # Upcoming exam reminder

            if (
                days_remaining == 0
                or days_remaining in reminder_days
            ):

                if days_remaining == 0:

                    message = (
                        f"Your {subject_name} exam "
                        "is today."
                    )

                else:

                    message = (
                        f"Your {subject_name} exam is "
                        f"in {days_remaining} day(s)."
                    )

                reminders.append({

                    "type": "exam",

                    "priority": (
                        "High"
                        if days_remaining <= 3
                        else "Medium"
                    ),

                    "title": "Upcoming examination",

                    "message": message,

                    "subject_id":
                        subject["subject_id"],

                    "subject_name": subject_name,

                    "exam_date": exam_date,

                    "days_remaining": days_remaining

                })

            # Incomplete syllabus warning

            if days_remaining <= 7 and pending > 0:

                reminders.append({

                    "type": "syllabus",

                    "priority": "High",

                    "title": "Incomplete syllabus",

                    "message": (
                        f"{subject_name} has "
                        f"{pending} pending topic(s) "
                        "before the examination."
                    ),

                    "subject_id":
                        subject["subject_id"],

                    "completion_percentage":
                        completion,

                    "days_remaining":
                        days_remaining

                })

            # Missing syllabus warning

            if days_remaining <= 7 and not topics:

                reminders.append({

                    "type": "missing_syllabus",

                    "priority": "High",

                    "title": "Syllabus not available",

                    "message": (
                        f"Add syllabus topics for "
                        f"{subject_name} before "
                        "the upcoming exam."
                    ),

                    "subject_id":
                        subject["subject_id"]

                })

    # =====================================
    # DAILY STUDY REMINDERS
    # =====================================

    if preferences.get("daily_reminders", True):

        sessions = get_activity_records(

            str(student["_id"]),

            student["user_id"]

        )

        today_minutes = sum(

            session["duration_minutes"]

            for session in sessions

            if session["study_date"] == today.isoformat()

        )

        weekday = today.strftime("%A").lower()

        target_hours = preferences.get(

            "daily_availability", {}

        ).get(weekday, 0)

        target_minutes = round(target_hours * 60)

        remaining_minutes = max(

            0,

            target_minutes - today_minutes

        )

        if target_minutes > 0:

            if remaining_minutes > 0:

                reminders.append({

                    "type": "daily_study",

                    "priority": "Medium",

                    "title": "Daily study goal",

                    "message": (
                        f"You have {remaining_minutes} "
                        "minutes remaining to reach "
                        "today's study target."
                    ),

                    "target_minutes": target_minutes,

                    "completed_minutes": today_minutes,

                    "remaining_minutes": remaining_minutes

                })

            else:

                reminders.append({

                    "type": "achievement",

                    "priority": "Low",

                    "title": "Daily goal completed",

                    "message": (
                        "You have achieved today's "
                        "study time target."
                    )

                })

    # SORT REMINDERS

    priority_order = {

        "High": 0,

        "Medium": 1,

        "Low": 2

    }

    reminders.sort(

        key=lambda item:
            priority_order[item["priority"]]

    )

    return {

        "status": "success",

        "generated_on": today.isoformat(),

        "total_reminders": len(reminders),

        "high_priority_count": sum(

            item["priority"] == "High"

            for item in reminders

        ),

        "reminders": reminders

    }

from datetime import date

from services.analytics_service import (
    get_current_date,
    calculate_topic_statistics
)

from database.study_session_repository import (
    get_activity_records
)


def generate_student_reminders(
    student,
    preferences
):

    today = get_current_date()

    reminders = []

    # =====================================
    # EXAM REMINDERS
    # =====================================

    if preferences.get("exam_reminders", True):

        reminder_days = preferences.get(
            "reminder_days",
            [1, 3, 7]
        )

        for subject in student.get("subjects", []):

            exam_date = subject.get("exam_date")

            if not exam_date:
                continue

            exam = date.fromisoformat(exam_date)

            days_remaining = (exam - today).days

            if days_remaining < 0:
                continue

            subject_name = subject["subject_name"]

            topics = [

                topic

                for module in subject.get("modules", [])

                for topic in module.get("topics", [])

            ]

            statistics = calculate_topic_statistics(
                topics
            )

            completion = statistics[
                "completion_percentage"
            ]

            pending = statistics["pending_topics"]

            # Upcoming exam reminder

            if (
                days_remaining == 0
                or days_remaining in reminder_days
            ):

                if days_remaining == 0:

                    message = (
                        f"Your {subject_name} exam "
                        "is today."
                    )

                else:

                    message = (
                        f"Your {subject_name} exam is "
                        f"in {days_remaining} day(s)."
                    )

                reminders.append({

                    "type": "exam",

                    "priority": (
                        "High"
                        if days_remaining <= 3
                        else "Medium"
                    ),

                    "title": "Upcoming examination",

                    "message": message,

                    "subject_id":
                        subject["subject_id"],

                    "subject_name": subject_name,

                    "exam_date": exam_date,

                    "days_remaining": days_remaining

                })

            # Incomplete syllabus warning

            if days_remaining <= 7 and pending > 0:

                reminders.append({

                    "type": "syllabus",

                    "priority": "High",

                    "title": "Incomplete syllabus",

                    "message": (
                        f"{subject_name} has "
                        f"{pending} pending topic(s) "
                        "before the examination."
                    ),

                    "subject_id":
                        subject["subject_id"],

                    "completion_percentage":
                        completion,

                    "days_remaining":
                        days_remaining

                })

            # Missing syllabus warning

            if days_remaining <= 7 and not topics:

                reminders.append({

                    "type": "missing_syllabus",

                    "priority": "High",

                    "title": "Syllabus not available",

                    "message": (
                        f"Add syllabus topics for "
                        f"{subject_name} before "
                        "the upcoming exam."
                    ),

                    "subject_id":
                        subject["subject_id"]

                })

    # =====================================
    # DAILY STUDY REMINDERS
    # =====================================

    if preferences.get("daily_reminders", True):

        sessions = get_activity_records(

            str(student["_id"]),

            student["user_id"]

        )

        today_minutes = sum(

            session["duration_minutes"]

            for session in sessions

            if session["study_date"] == today.isoformat()

        )

        weekday = today.strftime("%A").lower()

        target_hours = preferences.get(

            "daily_availability", {}

        ).get(weekday, 0)

        target_minutes = round(target_hours * 60)

        remaining_minutes = max(

            0,

            target_minutes - today_minutes

        )

        if target_minutes > 0:

            if remaining_minutes > 0:

                reminders.append({

                    "type": "daily_study",

                    "priority": "Medium",

                    "title": "Daily study goal",

                    "message": (
                        f"You have {remaining_minutes} "
                        "minutes remaining to reach "
                        "today's study target."
                    ),

                    "target_minutes": target_minutes,

                    "completed_minutes": today_minutes,

                    "remaining_minutes": remaining_minutes

                })

            else:

                reminders.append({

                    "type": "achievement",

                    "priority": "Low",

                    "title": "Daily goal completed",

                    "message": (
                        "You have achieved today's "
                        "study time target."
                    )

                })

    # SORT REMINDERS

    priority_order = {

        "High": 0,

        "Medium": 1,

        "Low": 2

    }

    reminders.sort(

        key=lambda item:
            priority_order[item["priority"]]

    )

    return {

        "status": "success",

        "generated_on": today.isoformat(),

        "total_reminders": len(reminders),

        "high_priority_count": sum(

            item["priority"] == "High"

            for item in reminders

        ),

        "reminders": reminders

    }
