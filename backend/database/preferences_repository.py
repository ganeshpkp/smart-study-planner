
from datetime import datetime, timezone

from bson import ObjectId

from database.connection import get_database

from schemas.preferences import StudentPreferences


db = get_database()

students = db["students"]


# GET STUDENT PREFERENCES

def get_preferences(student_id, user_id):

    if not ObjectId.is_valid(student_id):

        raise ValueError("Invalid student ID")

    student = students.find_one(

        {
            "_id": ObjectId(student_id),
            "user_id": user_id
        },

        {
            "preferences": 1
        }

    )

    if student is None:
        return None

    preferences = StudentPreferences.model_validate(

        student.get("preferences", {})

    )

    return preferences.model_dump(mode="json")


# SAVE STUDENT PREFERENCES

def save_preferences(
    student_id,
    user_id,
    preferences
):

    if not ObjectId.is_valid(student_id):

        raise ValueError("Invalid student ID")

    result = students.update_one(

        {
            "_id": ObjectId(student_id),
            "user_id": user_id
        },

        {
            "$set": {

                "preferences": preferences,

                "updated_at": datetime.now(
                    timezone.utc
                )

            }
        }

    )

    if result.matched_count == 0:

        return None

    return get_preferences(
        student_id,
        user_id
    )


# RESET STUDENT PREFERENCES

def reset_preferences(student_id, user_id):

    defaults = StudentPreferences().model_dump(
        mode="json"
    )

    return save_preferences(

        student_id,

        user_id,

        defaults

    )
