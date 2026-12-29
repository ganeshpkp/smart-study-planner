
from services.analytics_service import (
    calculate_topic_statistics,
    get_current_date
)

from database.progress_repository import (
    save_progress_snapshot,
    get_progress_history
)

from database.student_repository import (
    get_owned_student
)


# CREATE DAILY PROGRESS SNAPSHOT

def capture_progress_snapshot(student):

    all_topics = []
    subject_progress = []

    for subject in student.get("subjects", []):

        subject_topics = []

        for module in subject.get("modules", []):

            subject_topics.extend(
                module.get("topics", [])
            )

        all_topics.extend(subject_topics)

        statistics = calculate_topic_statistics(
            subject_topics
        )

        subject_progress.append({

            "subject_id": subject["subject_id"],

            "subject_name": subject["subject_name"],

            **statistics

        })

    overall = calculate_topic_statistics(
        all_topics
    )

    snapshot_data = {

        "student_id": str(student["_id"]),

        "user_id": student["user_id"],

        "snapshot_date":
            get_current_date().isoformat(),

        "total_subjects":
            len(student.get("subjects", [])),

        "overview": overall,

        "subject_progress": subject_progress

    }

    return save_progress_snapshot(
        snapshot_data
    )


# CAPTURE LATEST SAVED PROGRESS

def refresh_progress_snapshot(
    student_id,
    user_id
):

    student = get_owned_student(
        student_id,
        user_id
    )

    if student is None:

        raise ValueError(
            "Student profile not found"
        )

    return capture_progress_snapshot(
        student
    )


# GENERATE HISTORICAL ANALYTICS

def generate_progress_history(
    student_id,
    user_id,
    start_date,
    end_date
):

    snapshots = get_progress_history(

        student_id,

        user_id,

        start_date.isoformat(),

        end_date.isoformat()

    )

    history = []

    for snapshot in snapshots:

        overview = snapshot["overview"]

        history.append({

            "date": snapshot["snapshot_date"],

            "completion_percentage":
                overview["completion_percentage"],

            "total_topics":
                overview["total_topics"],

            "completed_topics":
                overview["completed_topics"],

            "pending_topics":
                overview["pending_topics"],

            "remaining_study_hours":
                overview["remaining_study_hours"],

            "subject_progress":
                snapshot["subject_progress"]

        })

    valid_history = [

        item for item in history

        if item["completion_percentage"] is not None

    ]

    improvement = None
    initial_completion = None
    latest_completion = None

    if valid_history:

        initial_completion = valid_history[0][
            "completion_percentage"
        ]

        latest_completion = valid_history[-1][
            "completion_percentage"
        ]

    if len(valid_history) >= 2:

        improvement = round(

            latest_completion - initial_completion,

            2

        )

    return {

        "status": "success",

        "start_date": start_date.isoformat(),

        "end_date": end_date.isoformat(),

        "total_snapshots": len(history),

        "overview": {

            "initial_completion":
                initial_completion,

            "latest_completion":
                latest_completion,

            "improvement_percentage_points":
                improvement

        },

        "history": history

    }
