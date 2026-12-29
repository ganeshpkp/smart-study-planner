
from datetime import date, timedelta

from collections import defaultdict

from services.analytics_service import (
    get_current_date
)


# CALCULATE PERFORMANCE METRICS

def calculate_performance(planned, actual):

    return {

        "planned_minutes": planned,

        "actual_minutes": actual,

        "planned_hours": round(
            planned / 60, 2
        ),

        "actual_hours": round(
            actual / 60, 2
        ),

        "adherence_percentage": (

            round(actual / planned * 100, 2)

            if planned > 0

            else None

        ),

        "backlog_hours": round(

            max(0, planned - actual) / 60,

            2

        ),

        "extra_study_hours": round(

            max(0, actual - planned) / 60,

            2

        )

    }


# GENERATE PERFORMANCE RECOMMENDATIONS

def generate_performance_recommendations(
    overview
):

    recommendations = []

    adherence = overview[
        "adherence_percentage"
    ]

    if adherence is None:

        recommendations.append(

            "No planned study time is available "
            "for the selected period."

        )

    elif adherence < 50:

        recommendations.append(

            "Recorded study time is less than half "
            "of the planned duration. Consider "
            "creating a more realistic timetable."

        )

    elif adherence < 80:

        recommendations.append(

            "Try to improve consistency and "
            "allocate time for missed study work."

        )

    elif adherence < 100:

        recommendations.append(

            "You are close to your planned study "
            "duration. Focus on remaining work."

        )

    else:

        recommendations.append(

            "You have met or exceeded your planned "
            "study duration. Check topic completion "
            "and maintain adequate rest."

        )

    if overview["backlog_hours"] > 0:

        recommendations.append(

            "Review the remaining planned study "
            "time before generating a new timetable."

        )

    return recommendations


# GENERATE PLANNED VS ACTUAL ANALYSIS

def generate_performance_analysis(

    timetable,

    sessions,

    start_date,

    end_date

):

    if end_date < start_date:

        raise ValueError("Invalid date range")

    if (end_date - start_date).days > 365:

        raise ValueError(
            "Date range cannot exceed 366 days"
        )

    today = get_current_date()

    if end_date > today:

        raise ValueError(
            "Performance analysis cannot include future dates"
        )

    plan = timetable["plan"]

    planned_days = plan.get("timetable")

    if not isinstance(planned_days, list):

        raise ValueError(
            "Saved timetable has an unsupported format"
        )

    planned_daily = defaultdict(int)

    actual_daily = defaultdict(int)

    planned_subjects = defaultdict(int)

    actual_subjects = defaultdict(int)

    # PROCESS PLANNED STUDY TIME

    for day in planned_days:

        if "date" not in day:

            raise ValueError(
                "Timetable does not contain calendar dates"
            )

        day_date = date.fromisoformat(
            day["date"]
        )

        if not start_date <= day_date <= end_date:

            continue

        for session in day.get("sessions", []):

            minutes = int(
                session["duration_minutes"]
            )

            subject = session["subject_name"]

            planned_daily[day_date] += minutes

            planned_subjects[subject] += minutes

    # PROCESS ACTUAL STUDY TIME

    for session in sessions:

        study_date = date.fromisoformat(
            session["study_date"]
        )

        if not start_date <= study_date <= end_date:

            continue

        minutes = session["duration_minutes"]

        subject = session["subject_name"]

        actual_daily[study_date] += minutes

        actual_subjects[subject] += minutes

    # DAILY PERFORMANCE

    daily_performance = []

    current_date = start_date

    while current_date <= end_date:

        daily_performance.append({

            "date": current_date.isoformat(),

            "day": current_date.strftime("%a"),

            **calculate_performance(

                planned_daily[current_date],

                actual_daily[current_date]

            )

        })

        current_date += timedelta(days=1)

    # SUBJECT-WISE PERFORMANCE

    subject_names = sorted(

        set(planned_subjects)

        | set(actual_subjects)

    )

    subject_performance = []

    for subject in subject_names:

        subject_performance.append({

            "subject_name": subject,

            **calculate_performance(

                planned_subjects[subject],

                actual_subjects[subject]

            )

        })

    # OVERALL PERFORMANCE

    overview = calculate_performance(

        sum(planned_daily.values()),

        sum(actual_daily.values())

    )

    return {

        "status": "success",

        "timetable_id": timetable["_id"],

        "start_date": start_date.isoformat(),

        "end_date": end_date.isoformat(),

        "overview": overview,

        "daily_performance": daily_performance,

        "subject_performance":
            subject_performance,

        "recommendations":

            generate_performance_recommendations(
                overview
            )

    }
