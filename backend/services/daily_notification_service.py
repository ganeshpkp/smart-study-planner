
import os
import logging

from bson import ObjectId

from database.connection import get_database

from database.notification_repository import (
    create_notification_indexes,
    reserve_notification,
    complete_notification,
    notification_exists
)

from database.email_verification_repository import (
    get_email_preferences
)

from services.daily_plan_service import (
    generate_daily_study_plan
)

from services.missed_target_service import (
    get_notification_date
)

from services.email_template import (
    generate_email_template
)

from services.email_service import send_email


db = get_database()

logger = logging.getLogger(__name__)

NOTIFICATION_TYPE = "missed_study_target"


def is_daily_job_enabled():

    return os.getenv(
        "DAILY_EMAIL_JOB_ENABLED",
        "false"
    ).lower() == "true"


def process_student_notification(
    student_id,
    dry_run=True
):

    if not ObjectId.is_valid(student_id):

        raise ValueError("Invalid student ID.")

    student = db["students"].find_one({
        "_id": ObjectId(student_id)
    })

    if not student:

        return {
            "status": "skipped",
            "reason": "Student not found."
        }

    user_id = student.get("user_id")

    if not user_id or not ObjectId.is_valid(user_id):

        return {
            "status": "skipped",
            "reason": "No linked user account."
        }

    user = db["users"].find_one({
        "_id": ObjectId(user_id),
        "is_active": True
    })

    if not user:

        return {
            "status": "skipped",
            "reason": "Inactive or missing user."
        }

    preferences = get_email_preferences(
        user_id
    )

    if not preferences["email_verified"]:

        return {
            "status": "skipped",
            "reason": "Email is not verified."
        }

    if not preferences[
        "email_notifications_enabled"
    ]:

        return {
            "status": "skipped",
            "reason": "Student has not opted in."
        }

    today = get_notification_date().isoformat()

    if notification_exists(
        student_id=student_id,
        user_id=user_id,
        notification_date=today,
        notification_type=NOTIFICATION_TYPE
    ):

        return {
            "status": "duplicate",
            "reason": "Daily notification already exists."
        }

    plan = generate_daily_study_plan(
        student_id
    )

    if not plan["missed_target"]:

        return {
            "status": "skipped",
            "reason": "No missed study targets."
        }

    if plan["date"] != today:

        return {
            "status": "skipped",
            "reason": "Notification date changed."
        }

    email = generate_email_template(plan)

    if dry_run:

        return {
            "status": "would_send",
            "student_id": str(student_id),
            "notification_date": today,
            "overview": plan["overview"]
        }

    if not is_daily_job_enabled():

        return {
            "status": "disabled",
            "reason": "Daily email job is disabled."
        }

    if os.getenv(
        "EMAIL_NOTIFICATIONS_ENABLED",
        "false"
    ).lower() != "true":

        return {
            "status": "disabled",
            "reason": "Email sending is disabled."
        }

    # Recheck consent and verification immediately
    # before reserving and sending the notification.

    current_user = db["users"].find_one({
        "_id": ObjectId(user_id),
        "is_active": True,
        "email": user["email"],
        "verified_email": user["email"],
        "email_verified_at": {
            "$type": "date"
        },
        "email_notifications_enabled": True
    })

    if not current_user:

        return {
            "status": "skipped",
            "reason": "Email preferences changed."
        }

    reservation = reserve_notification(
        student_id=student_id,
        user_id=user_id,
        notification_date=today,
        notification_type=NOTIFICATION_TYPE,
        subject=email["subject"]
    )

    if not reservation["reserved"]:

        return {
            "status": "duplicate",
            "reason": "Notification already reserved."
        }

    notification_id = reservation[
        "notification_id"
    ]

    try:

        email_result = send_email(
            recipient_email=current_user["email"],
            recipient_name=current_user.get(
                "full_name", "Student"
            ),
            subject=email["subject"],
            html_content=email["html_content"],
            text_content=email["text_content"]
        )

    except Exception as error:

        logger.error(
            "Email request error: %s",
            type(error).__name__
        )

        email_result = {
            "status": "unknown",
            "message": "Email request could not be confirmed."
        }

    updated = complete_notification(
        notification_id=notification_id,
        student_id=student_id,
        user_id=user_id,
        email_result=email_result
    )

    return {
        "status": email_result.get(
            "status", "unknown"
        ),
        "notification_id": notification_id,
        "history_updated": updated
    }


def run_daily_notifications(dry_run=True):

    if not dry_run and not is_daily_job_enabled():

        return {
            "status": "disabled",
            "message": "Daily email job is disabled."
        }

    if not dry_run:
        create_notification_indexes()

    summary = {
        "status": "success",
        "date": get_notification_date().isoformat(),
        "dry_run": dry_run,
        "total_students": 0,
        "would_send": 0,
        "accepted": 0,
        "skipped": 0,
        "duplicate": 0,
        "failed": 0,
        "unknown": 0,
        "disabled": 0,
        "errors": 0
    }

    students = db["students"].find(
        {
            "user_id": {
                "$type": "string"
            }
        },
        {
            "_id": 1
        }
    ).batch_size(100)

    for student in students:

        summary["total_students"] += 1

        try:

            result = process_student_notification(
                student_id=str(student["_id"]),
                dry_run=dry_run
            )

            status = result.get(
                "status", "unknown"
            )

            if status in summary:

                summary[status] += 1

            else:

                summary["unknown"] += 1

        except Exception as error:

            summary["errors"] += 1

            logger.error(
                "Student notification error: %s",
                type(error).__name__
            )

    if summary["errors"]:
        summary["status"] = "completed_with_errors"

    return summary
