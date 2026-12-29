
from datetime import date, datetime
from zoneinfo import ZoneInfo

from model.predict import predict_risk


# ==========================================
# CURRENT DATE
# ==========================================

def get_current_date():

    return datetime.now(
        ZoneInfo("Asia/Kolkata")
    ).date()


# ==========================================
# CALCULATE TOPIC STATISTICS
# ==========================================

def calculate_topic_statistics(topics):

    total_topics = len(topics)

    completed_topics = 0
    in_progress_topics = 0
    not_started_topics = 0

    total_completion = 0
    remaining_hours = 0
    missing_estimates = 0

    for topic in topics:

        completion = float(
            topic.get("completion", 0)
        )

        estimated_hours = topic.get(
            "estimated_hours"
        )

        total_completion += completion

        if completion >= 100:

            completed_topics += 1

        elif completion > 0:

            in_progress_topics += 1

        else:

            not_started_topics += 1

        if completion < 100:

            if estimated_hours is not None:

                remaining_hours += (
                    float(estimated_hours)
                    * (1 - completion / 100)
                )

            else:

                missing_estimates += 1

    completion_percentage = (

        round(
            total_completion / total_topics,
            2
        )

        if total_topics > 0

        else None

    )

    return {

        "total_topics": total_topics,

        "completed_topics": completed_topics,

        "in_progress_topics": in_progress_topics,

        "not_started_topics": not_started_topics,

        "pending_topics":
            total_topics - completed_topics,

        "completion_percentage":
            completion_percentage,

        "remaining_study_hours":
            round(remaining_hours, 2),

        "topics_without_time_estimate":
            missing_estimates

    }


# ==========================================
# CALCULATE EXAM COUNTDOWN
# ==========================================

def calculate_exam_countdown(exam_date):

    if not exam_date:

        return None

    if isinstance(exam_date, datetime):

        exam_date = exam_date.date()

    elif isinstance(exam_date, str):

        exam_date = date.fromisoformat(
            exam_date
        )

    return (
        exam_date - get_current_date()
    ).days


# ==========================================
# MODULE ANALYTICS
# ==========================================

def analyze_module(module):

    topics = module.get("topics", [])

    statistics = calculate_topic_statistics(
        topics
    )

    return {

        "module_id": module.get("module_id"),

        "module_name": module.get("module_name"),

        **statistics

    }


# ==========================================
# ACADEMIC RISK PREDICTION
# ==========================================

def analyze_academic_risk(
    subject,
    completion,
    days_to_exam
):

    attendance = subject.get("attendance")

    previous_marks = subject.get(
        "previous_marks"
    )

    study_hours = subject.get("study_hours")

    difficulty = subject.get("difficulty")

    required_values = [

        attendance,

        previous_marks,

        study_hours,

        difficulty,

        completion,

        days_to_exam

    ]

    if any(
        value is None
        for value in required_values
    ):

        return "Unknown"

    if days_to_exam < 0:

        return "Unknown"

    if not 0 <= study_hours <= 24:

        return "Unknown"

    risk = predict_risk(

        attendance=attendance,

        previous_marks=previous_marks,

        syllabus_completion=completion,

        study_hours=study_hours,

        days_to_exam=days_to_exam,

        difficulty=difficulty

    )

    risk = str(risk)

    if risk not in ["Low", "Medium", "High"]:

        return "Unknown"

    return risk


# ==========================================
# SUBJECT ANALYTICS
# ==========================================

def analyze_subject(subject):

    modules = subject.get("modules", [])

    all_topics = []

    module_analytics = []

    for module in modules:

        topics = module.get("topics", [])

        all_topics.extend(topics)

        module_analytics.append(
            analyze_module(module)
        )

    statistics = calculate_topic_statistics(
        all_topics
    )

    days_to_exam = calculate_exam_countdown(

        subject.get("exam_date")

    )

    risk_level = analyze_academic_risk(

        subject,

        statistics["completion_percentage"],

        days_to_exam

    )

    return {

        "subject_id": subject.get("subject_id"),

        "subject_name":
            subject.get("subject_name"),

        "attendance": subject.get("attendance"),

        "previous_marks":
            subject.get("previous_marks"),

        "exam_date": subject.get("exam_date"),

        "days_to_exam": days_to_exam,

        "risk_level": risk_level,

        "total_modules": len(modules),

        **statistics,

        "modules": module_analytics

    }


# ==========================================
# GENERATE STUDY RECOMMENDATIONS
# ==========================================

def generate_recommendations(
    subject_analytics
):

    recommendations = []

    for subject in subject_analytics:

        name = subject["subject_name"]

        completion = subject[
            "completion_percentage"
        ]

        days = subject["days_to_exam"]

        risk = subject["risk_level"]

        if (
            days is not None
            and days < 0
        ):

            continue

        if (
            days is not None
            and 0 <= days <= 7
            and subject["pending_topics"] > 0
        ):

            recommendations.append({

                "subject": name,

                "priority": "High",

                "message": (
                    f"{name} has an exam in "
                    f"{days} day(s). "
                    "Prioritize remaining topics."
                )

            })

        if risk == "High":

            recommendations.append({

                "subject": name,

                "priority": "High",

                "message": (
                    f"Review your preparation for {name}. "
                    "The experimental ML model indicates "
                    "potential academic risk."
                )

            })

        if (
            completion is not None
            and completion < 50
        ):

            recommendations.append({

                "subject": name,

                "priority": "Medium",

                "message": (
                    f"Less than 50% of the "
                    f"{name} syllabus is complete."
                )

            })

        if completion == 100:

            recommendations.append({

                "subject": name,

                "priority": "Low",

                "message": (
                    f"{name} syllabus is complete. "
                    "Focus on revision and practice."
                )

            })

        if subject["topics_without_time_estimate"] > 0:

            recommendations.append({

                "subject": name,

                "priority": "Medium",

                "message": (
                    "Add missing topic time estimates "
                    f"for {name}."
                )

            })

        if risk == "Unknown":

            recommendations.append({

                "subject": name,

                "priority": "Medium",

                "message": (
                    f"Risk analysis is unavailable for {name}. "
                    "Check academic inputs and exam date."
                )

            })

    priority_order = {

        "High": 0,

        "Medium": 1,

        "Low": 2

    }

    recommendations.sort(

        key=lambda item:
            priority_order[item["priority"]]

    )

    return recommendations


# ==========================================
# COMPLETE STUDENT DASHBOARD ANALYTICS
# ==========================================

def generate_student_analytics(student):

    subjects = student.get("subjects", [])

    all_topics = []

    subject_analytics = []

    upcoming_exams = []

    risk_distribution = {

        "Low": 0,

        "Medium": 0,

        "High": 0,

        "Unknown": 0

    }

    total_modules = 0

    for subject in subjects:

        analysis = analyze_subject(subject)

        subject_analytics.append(analysis)

        risk_distribution[
            analysis["risk_level"]
        ] += 1

        modules = subject.get("modules", [])

        total_modules += len(modules)

        for module in modules:

            all_topics.extend(
                module.get("topics", [])
            )

        days = analysis["days_to_exam"]

        if days is not None and days >= 0:

            upcoming_exams.append({

                "subject_id":
                    analysis["subject_id"],

                "subject_name":
                    analysis["subject_name"],

                "exam_date":
                    analysis["exam_date"],

                "days_remaining": days

            })

    upcoming_exams.sort(

        key=lambda exam:
            exam["days_remaining"]

    )

    overall_statistics = (
        calculate_topic_statistics(all_topics)
    )

    recommendations = generate_recommendations(
        subject_analytics
    )

    return {

        "status": "success",

        "student_id": student.get("_id"),

        "student_name": student.get("full_name"),

        "generated_on":
            get_current_date().isoformat(),

        "experimental_ml": True,

        "overview": {

            "total_subjects": len(subjects),

            "total_modules": total_modules,

            **overall_statistics,

            "upcoming_exam_count":
                len(upcoming_exams),

            "high_risk_subjects":
                risk_distribution["High"]

        },

        "risk_distribution": risk_distribution,

        "subject_analytics": subject_analytics,

        "upcoming_exams": upcoming_exams,

        "recommendations": recommendations

    }
