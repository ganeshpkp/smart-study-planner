
from datetime import datetime, timezone

from bson import ObjectId

from pymongo import ASCENDING, DESCENDING
from pymongo.errors import DuplicateKeyError

from database.connection import get_database


db = get_database()

notifications = db["notification_history"]


def create_notification_indexes():

    notifications.create_index(
        [
            ("user_id", ASCENDING),
            ("student_id", ASCENDING),
            ("notification_date", ASCENDING),
            ("notification_type", ASCENDING)
        ],
        unique=True,
        name="unique_daily_notification"
    )

    notifications.create_index(
        [
            ("user_id", ASCENDING),
            ("student_id", ASCENDING),
            ("created_at", DESCENDING)
        ],
        name="notification_history_lookup"
    )


def serialize_notification(document):

    if document is None:
        return None

    result = dict(document)

    result["_id"] = str(result["_id"])

    return result


def reserve_notification(
    student_id,
    user_id,
    notification_date,
    notification_type="missed_study_target",
    subject=""
):

    now = datetime.now(timezone.utc)

    document = {
        "student_id": str(student_id),
        "user_id": str(user_id),
        "notification_date": str(notification_date),
        "notification_type": notification_type,
        "subject": subject,
        "status": "processing",
        "provider": "brevo",
        "provider_message_id": None,
        "created_at": now,
        "updated_at": now,
        "accepted_at": None,
        "error_message": None
    }

    try:

        result = notifications.insert_one(
            document
        )

        return {
            "reserved": True,
            "notification_id": str(
                result.inserted_id
            ),
            "message": (
                "Notification reserved successfully."
            )
        }

    except DuplicateKeyError:

        return {
            "reserved": False,
            "notification_id": None,
            "message": (
                "Notification already reserved "
                "for this student and date."
            )
        }


def complete_notification(
    notification_id,
    student_id,
    user_id,
    email_result
):

    if not ObjectId.is_valid(notification_id):

        raise ValueError(
            "Invalid notification ID."
        )

    status = email_result.get(
        "status", "unknown"
    )

    allowed_statuses = {
        "accepted",
        "failed",
        "unknown",
        "disabled"
    }

    if status not in allowed_statuses:

        status = "unknown"

    now = datetime.now(timezone.utc)

    updates = {
        "status": status,
        "updated_at": now,
        "provider_message_id": email_result.get(
            "message_id"
        ),
        "provider_status_code": email_result.get(
            "status_code"
        ),
        "error_message": (
            None
            if status == "accepted"
            else str(
                email_result.get(
                    "message",
                    "Email delivery result unknown."
                )
            )[:500]
        )
    }

    if status == "accepted":

        updates["accepted_at"] = now

    result = notifications.update_one(
        {
            "_id": ObjectId(notification_id),
            "student_id": str(student_id),
            "user_id": str(user_id),
            "status": "processing"
        },
        {
            "$set": updates
        }
    )

    return result.modified_count == 1


def get_notification_history(
    student_id,
    user_id,
    limit=30
):

    limit = max(
        1,
        min(int(limit), 100)
    )

    records = notifications.find(
        {
            "student_id": str(student_id),
            "user_id": str(user_id)
        }
    ).sort(
        "created_at",
        DESCENDING
    ).limit(limit)

    return [
        serialize_notification(item)
        for item in records
    ]


def get_notification(
    notification_id,
    student_id,
    user_id
):

    if not ObjectId.is_valid(notification_id):

        raise ValueError(
            "Invalid notification ID."
        )

    document = notifications.find_one({
        "_id": ObjectId(notification_id),
        "student_id": str(student_id),
        "user_id": str(user_id)
    })

    return serialize_notification(document)


def notification_exists(
    student_id,
    user_id,
    notification_date,
    notification_type="missed_study_target"
):

    document = notifications.find_one(
        {
            "student_id": str(student_id),
            "user_id": str(user_id),
            "notification_date": str(
                notification_date
            ),
            "notification_type": notification_type
        },
        {
            "_id": 1
        }
    )

    return document is not None
