
from datetime import date

from database.student_repository import get_student

from schemas.smart_timetable import (
    SmartTimetableRequest
)

from services.smart_planner import (
    generate_smart_timetable
)


def generate_plan_from_database(student_id, request):

    student = get_student(student_id)

    if student is None:
        return None

    saved_subjects = student.get("subjects", [])

    if not saved_subjects:

        raise ValueError(
            "Add at least one subject before generating a timetable"
        )

    subjects = []

    errors = []

    skipped_subjects = []

    required_fields = [

        "attendance",

        "previous_marks",

        "study_hours",

        "difficulty",

        "exam_date"

    ]

    for subject in saved_subjects:

        subject_name = subject["subject_name"]

        # Skip subjects whose exams have already arrived

        if subject.get("exam_date"):

            exam_date = date.fromisoformat(
                subject["exam_date"]
            )

            if exam_date <= request.start_date:

                skipped_subjects.append(subject_name)

                continue

        # Check missing academic information

        missing_fields = [

            field

            for field in required_fields

            if subject.get(field) is None

        ]

        if missing_fields:

            errors.append(

                f"{subject_name}: Missing "
                + ", ".join(missing_fields)

            )

            continue

        # Study hours are interpreted as daily hours

        if not 0 <= subject["study_hours"] <= 24:

            errors.append(
                f"{subject_name}: Study hours must be "
                "between 0 and 24 hours per day"
            )

            continue

        modules = subject.get("modules", [])

        if not modules:

            errors.append(
                f"{subject_name}: Syllabus is missing"
            )

            continue

        subject_valid = True

        for module in modules:

            topics = module.get("topics", [])

            if not topics:

                errors.append(

                    f"{subject_name}: "
                    f"{module['module_name']} has no topics"

                )

                subject_valid = False

            for topic in topics:

                if topic.get("difficulty") is None:

                    errors.append(

                        f"{topic['topic_name']}: "
                        "Difficulty is missing"

                    )

                    subject_valid = False

                if topic.get("estimated_hours") is None:

                    errors.append(

                        f"{topic['topic_name']}: "
                        "Estimated hours are missing"

                    )

                    subject_valid = False

        if subject_valid:

            subjects.append(subject)

    # Do not silently ignore incomplete academic data

    if errors:

        raise ValueError("\n".join(errors))

    if not subjects:

        raise ValueError(
            "No eligible subjects found for the selected dates"
        )

    # Reuse the existing smart timetable schema

    timetable_request = SmartTimetableRequest(

        subjects=subjects,

        daily_availability=request.daily_availability,

        start_date=request.start_date,

        end_date=request.end_date,

        session_minutes=request.session_minutes,

        revision_minutes=request.revision_minutes

    )

    result = generate_smart_timetable(
        timetable_request
    )

    result["student_id"] = student_id

    result["skipped_subjects"] = skipped_subjects

    return result
