
from model.predict import predict_risk

from services.timetable import (
    generate_daily_timetable
)


def generate_smart_timetable(request):

    all_topics = []

    subject_analysis = []

    if request.end_date < request.start_date:
        raise ValueError("Invalid timetable date range")

    # Process every user-defined subject

    for subject in request.subjects:

        days_to_exam = (
            subject.exam_date - request.start_date
        ).days

        if days_to_exam <= 0:
            raise ValueError(
                f"Exam date must be after start date: "
                f"{subject.subject_name}"
            )

        topics = [
            topic
            for module in subject.modules
            for topic in module.topics
        ]

        # Calculate workload-weighted syllabus completion

        total_estimated_hours = sum(
            topic.estimated_hours
            for topic in topics
        )

        syllabus_completion = sum(
            topic.completion * topic.estimated_hours
            for topic in topics
        ) / total_estimated_hours

        # Predict academic risk using ML

        risk_level = str(predict_risk(
            attendance=subject.attendance,
            previous_marks=subject.previous_marks,
            syllabus_completion=syllabus_completion,
            study_hours=subject.study_hours,
            days_to_exam=days_to_exam,
            difficulty=subject.difficulty
        ))

        if risk_level not in ["Low", "Medium", "High"]:
            raise RuntimeError("Invalid ML prediction")

        # Store subject analysis

        subject_analysis.append({

            "subject_name": subject.subject_name,

            "attendance": subject.attendance,

            "previous_marks": subject.previous_marks,

            "syllabus_completion": round(
                syllabus_completion, 2
            ),

            "days_to_exam": days_to_exam,

            "risk_level": risk_level,

            "total_topics": len(topics),

            "completed_topics": sum(
                topic.completion == 100
                for topic in topics
            ),

            "remaining_study_hours": round(
                sum(
                    topic.estimated_hours
                    * (1 - topic.completion / 100)
                    for topic in topics
                ),
                2
            )
        })

        # Convert syllabus into scheduler input

        for module in subject.modules:

            for topic in module.topics:

                all_topics.append({

                    "subject_name": subject.subject_name,

                    "module_name": module.module_name,

                    "topic_name": topic.topic_name,

                    "exam_date": subject.exam_date.isoformat(),

                    "completion": topic.completion,

                    "difficulty": topic.difficulty,

                    "estimated_hours": topic.estimated_hours,

                    "risk_level": risk_level

                })

    # Generate personalized timetable

    result = generate_daily_timetable(

        topics=all_topics,

        daily_availability=request.daily_availability,

        start_date=request.start_date,

        end_date=request.end_date,

        session_minutes=request.session_minutes,

        revision_minutes=request.revision_minutes

    )

    return {

        "status": "success",

        "message": "Smart timetable generated successfully",

        "experimental_ml": True,

        "total_subjects": len(request.subjects),

        "total_topics": len(all_topics),

        "subject_analysis": subject_analysis,

        **result

    }
