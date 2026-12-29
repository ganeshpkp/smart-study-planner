
from datetime import timedelta, date

from collections import defaultdict

from database.student_repository import (
    get_owned_student
)

from database.timetable_repository import (
    get_timetable,
    save_timetable
)

from database.study_session_repository import (
    get_activity_records
)

from schemas.timetable_request import (
    DatabaseTimetableRequest
)

from services.database_planner import (
    generate_plan_from_database
)

from services.analytics_service import (
    get_current_date
)


# ==========================================
# ANALYZE PREVIOUS STUDY PERFORMANCE
# ==========================================

def analyze_previous_performance(
    timetable,
    sessions,
    start_date,
    end_date
):

    planned_minutes = defaultdict(int)

    actual_minutes = defaultdict(int)

    planned_by_subject = defaultdict(int)

    actual_by_subject = defaultdict(int)

    # Previous timetable

    if timetable is not None:

        plan = timetable.get("plan", {})

        for day in plan.get("timetable", []):

            day_date = date.fromisoformat(
                day["date"]
            )

            if not start_date <= day_date <= end_date:
                continue

            for session in day.get("sessions", []):

                minutes = session["duration_minutes"]

                subject = session["subject_name"]

                planned_minutes[day_date] += minutes

                planned_by_subject[subject] += minutes

    # Actual study sessions

    for session in sessions:

        study_date = date.fromisoformat(
            session["study_date"]
        )

        if not start_date <= study_date <= end_date:
            continue

        minutes = session["duration_minutes"]

        subject = session["subject_name"]

        actual_minutes[study_date] += minutes

        actual_by_subject[subject] += minutes

    total_planned = sum(
        planned_minutes.values()
    )

    total_actual = sum(
        actual_minutes.values()
    )

    # Count actual time on planned study days only

    actual_on_planned_days = sum(

        actual_minutes[day]

        for day in planned_minutes

    )

    adherence = (

        actual_on_planned_days / total_planned * 100

        if total_planned > 0

        else None

    )

    missed_minutes = sum(

        max(
            0,
            minutes - actual_minutes[day]
        )

        for day, minutes in planned_minutes.items()

    )

    subject_analysis = []

    for subject in sorted(

        set(planned_by_subject)

        | set(actual_by_subject)

    ):

        planned = planned_by_subject[subject]

        actual = actual_by_subject[subject]

        subject_analysis.append({

            "subject_name": subject,

            "planned_hours": round(
                planned / 60, 2
            ),

            "actual_hours": round(
                actual / 60, 2
            ),

            "missed_hours": round(
                max(0, planned - actual) / 60,
                2
            ),

            "adherence_percentage": (

                round(actual / planned * 100, 2)

                if planned > 0

                else None

            )

        })

    return {

        "planned_hours": round(
            total_planned / 60, 2
        ),

        "actual_hours": round(
            total_actual / 60, 2
        ),

        "missed_hours": round(
            missed_minutes / 60, 2
        ),

        "adherence_percentage": (

            round(adherence, 2)

            if adherence is not None

            else None

        ),

        "study_days": len(actual_minutes),

        "planned_days": len(planned_minutes),

        "subject_performance": subject_analysis

    }


# ==========================================
# ADJUST DAILY STUDY AVAILABILITY
# ==========================================

def adapt_daily_availability(
    daily_availability,
    performance,
    adapt_to_performance
):

    adherence = performance[
        "adherence_percentage"
    ]

    adjustment_factor = 1.0

    reason = "Original availability retained"

    # Avoid adapting from insufficient history

    if not adapt_to_performance:

        reason = "Performance adaptation disabled"

    elif adherence is None:

        reason = "No previous planned study time"

    elif performance["planned_days"] < 3:

        reason = "Insufficient study history"

    elif adherence < 40:

        adjustment_factor = 0.75

        reason = (
            "Reduced planned workload by 25% "
            "to improve consistency"
        )

    elif adherence < 70:

        adjustment_factor = 0.90

        reason = (
            "Reduced planned workload by 10% "
            "to create a more achievable schedule"
        )

    elif adherence >= 100:

        reason = (
            "Student met the planned study duration. "
            "Original availability retained."
        )

    adjusted_availability = {}

    for day, hours in daily_availability.items():

        if not 0 <= hours <= 24:

            raise ValueError(
                f"Invalid availability for {day}"
            )

        adjusted_availability[day] = round(

            hours * adjustment_factor,

            2

        )

    return {

        "adjustment_factor": adjustment_factor,

        "reason": reason,

        "original_availability":
            daily_availability,

        "adjusted_availability":
            adjusted_availability

    }


# ==========================================
# GENERATE ADAPTIVE RECOMMENDATIONS
# ==========================================

def generate_adaptive_recommendations(
    performance,
    adjustment,
    timetable
):

    recommendations = []

    adherence = performance[
        "adherence_percentage"
    ]

    if adherence is not None:

        if adherence < 50:

            recommendations.append({

                "priority": "High",

                "message": (
                    "Recorded study time is significantly "
                    "below the previous plan. Focus on "
                    "consistent and achievable sessions."
                )

            })

        elif adherence < 80:

            recommendations.append({

                "priority": "Medium",

                "message": (
                    "Improve consistency and prioritize "
                    "topics with approaching exams."
                )

            })

        else:

            recommendations.append({

                "priority": "Low",

                "message": (
                    "Maintain your study consistency "
                    "and review topic completion."
                )

            })

    if performance["missed_hours"] > 0:

        recommendations.append({

            "priority": "High",

            "message": (
                f"You recorded "
                f"{performance['missed_hours']} fewer "
                "study hours than planned on scheduled "
                "days. The new timetable uses your "
                "latest remaining syllabus workload."
            )

        })

    for subject in performance[
        "subject_performance"
    ]:

        if subject["missed_hours"] >= 2:

            recommendations.append({

                "priority": "Medium",

                "subject":
                    subject["subject_name"],

                "message": (
                    "Review preparation for "
                    f"{subject['subject_name']} "
                    "because recorded study time "
                    "was below the previous plan."
                )

            })

    if timetable.get("unscheduled_topics"):

        recommendations.append({

            "priority": "High",

            "message": (
                "Some topics could not fit into the "
                "new timetable. Review available study "
                "time, deadlines and topic estimates."
            )

        })

    if adjustment["adjustment_factor"] < 1:

        recommendations.append({

            "priority": "Medium",

            "message": adjustment["reason"]

        })

    return recommendations


# ==========================================
# GENERATE ADAPTIVE TIMETABLE
# ==========================================

def generate_adaptive_timetable(
    student_id,
    user_id,
    request
):

    student = get_owned_student(
        student_id,
        user_id
    )

    if student is None:

        raise ValueError(
            "Student profile not found"
        )

    student_id = str(student["_id"])

    today = get_current_date()

    previous_timetable = None

    # Retrieve selected previous timetable

    if request.previous_timetable_id:

        previous_timetable = get_timetable(

            student_id,

            request.previous_timetable_id

        )

        if previous_timetable is None:

            raise ValueError(
                "Previous timetable not found"
            )

    # Analyze completed calendar days

    analysis_end = today - timedelta(days=1)

    analysis_start = (

        analysis_end

        - timedelta(
            days=request.lookback_days - 1
        )

    )

    sessions = get_activity_records(

        student_id,

        user_id

    )

    performance = analyze_previous_performance(

        previous_timetable,

        sessions,

        analysis_start,

        analysis_end

    )

    # Adjust availability

    adjustment = adapt_daily_availability(

        request.daily_availability,

        performance,

        request.adapt_to_performance

    )

    # Never regenerate schedules in the past

    earliest_start = (

        today

        if request.include_today

        else today + timedelta(days=1)

    )

    start_date = max(

        request.start_date,

        earliest_start

    )

    end_date = request.end_date

    if end_date < start_date:

        raise ValueError(
            "End date must be on or after "
            "the adjusted start date"
        )

    # Reuse existing database timetable engine

    planner_request = DatabaseTimetableRequest(

        daily_availability=adjustment[
            "adjusted_availability"
        ],

        start_date=start_date,

        end_date=end_date,

        session_minutes=request.session_minutes,

        revision_minutes=request.revision_minutes

    )

    new_timetable = generate_plan_from_database(

        student_id,

        planner_request

    )

    if new_timetable is None:

        raise ValueError(
            "Unable to generate timetable"
        )

    recommendations = (
        generate_adaptive_recommendations(

            performance,

            adjustment,

            new_timetable

        )
    )

    # Add adaptive metadata

    new_timetable["adaptive"] = True

    new_timetable["previous_timetable_id"] = (
        request.previous_timetable_id
    )

    new_timetable["adaptation"] = {

        "analysis_start":
            analysis_start.isoformat(),

        "analysis_end":
            analysis_end.isoformat(),

        "performance": performance,

        "availability_adjustment":
            adjustment,

        "recommendations":
            recommendations

    }

    # Save as a new timetable

    saved_timetable = save_timetable(

        student_id,

        new_timetable

    )

    return {

        "status": "success",

        "message": (
            "Adaptive timetable generated successfully"
        ),

        "timetable": saved_timetable

    }
