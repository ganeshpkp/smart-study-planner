
from datetime import date, timedelta

from collections import defaultdict

from services.analytics_service import (
    get_current_date
)


# CALCULATE CURRENT STUDY STREAK

def calculate_current_streak(
    study_dates,
    today
):

    streak = 0

    current_day = today

    # Preserve streak if student has
    # not studied yet today.

    if current_day not in study_dates:

        current_day -= timedelta(days=1)

    while current_day in study_dates:

        streak += 1

        current_day -= timedelta(days=1)

    return streak


# CALCULATE LONGEST STUDY STREAK

def calculate_longest_streak(study_dates):

    sorted_dates = sorted(study_dates)

    longest = 0

    current = 0

    previous = None

    for study_date in sorted_dates:

        if (
            previous is not None
            and study_date ==
            previous + timedelta(days=1)
        ):

            current += 1

        else:

            current = 1

        longest = max(longest, current)

        previous = study_date

    return longest


# GENERATE STUDY ACTIVITY ANALYTICS

def generate_study_activity(sessions):

    today = get_current_date()

    weekly_start = today - timedelta(days=6)

    daily_minutes = defaultdict(int)

    subject_minutes = defaultdict(int)

    subject_names = {}

    session_types = defaultdict(int)

    study_dates = set()

    total_minutes = 0

    total_sessions = 0

    for session in sessions:

        study_date = date.fromisoformat(
            session["study_date"]
        )

        if study_date > today:
            continue

        minutes = session["duration_minutes"]

        subject_id = session["subject_id"]

        total_sessions += 1

        total_minutes += minutes

        daily_minutes[study_date] += minutes

        subject_minutes[subject_id] += minutes

        subject_names[subject_id] = (
            session["subject_name"]
        )

        session_types[
            session["session_type"]
        ] += minutes

        study_dates.add(study_date)

    # LAST SEVEN DAYS

    weekly_activity = []

    weekly_minutes = 0

    for offset in range(7):

        current_date = (
            weekly_start
            + timedelta(days=offset)
        )

        minutes = daily_minutes[current_date]

        weekly_minutes += minutes

        weekly_activity.append({

            "date": current_date.isoformat(),

            "day": current_date.strftime("%a"),

            "duration_minutes": minutes,

            "study_hours": round(
                minutes / 60, 2
            )

        })

    # SUBJECT-WISE STUDY TIME

    subject_activity = []

    for subject_id, minutes in subject_minutes.items():

        subject_activity.append({

            "subject_id": subject_id,

            "subject_name":
                subject_names[subject_id],

            "duration_minutes": minutes,

            "study_hours": round(
                minutes / 60, 2
            )

        })

    subject_activity.sort(

        key=lambda item:
            item["duration_minutes"],

        reverse=True

    )

    return {

        "status": "success",

        "generated_on": today.isoformat(),

        "overview": {

            "today_study_hours": round(
                daily_minutes[today] / 60,
                2
            ),

            "weekly_study_hours": round(
                weekly_minutes / 60,
                2
            ),

            "total_study_hours": round(
                total_minutes / 60,
                2
            ),

            "total_sessions": total_sessions,

            "total_study_days": len(
                study_dates
            ),

            "current_streak":
                calculate_current_streak(
                    study_dates,
                    today
                ),

            "longest_streak":
                calculate_longest_streak(
                    study_dates
                ),

            "average_daily_study_hours": round(

                weekly_minutes / (7 * 60),

                2

            )

        },

        "weekly_activity": weekly_activity,

        "subject_activity": subject_activity,

        "session_type_minutes": dict(
            session_types
        )

    }
