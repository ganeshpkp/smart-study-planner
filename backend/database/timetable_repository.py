
from datetime import datetime, timezone

from bson import ObjectId

from database.connection import get_database


db = get_database()

timetables = db["timetables"]


def serialize_timetable(document):

    if document is None:
        return None

    document["_id"] = str(document["_id"])

    return document


# SAVE TIMETABLE

def save_timetable(student_id, timetable_data):

    document = {

        "student_id": student_id,

        "plan": timetable_data,

        "created_at": datetime.now(timezone.utc)

    }

    result = timetables.insert_one(document)

    document["_id"] = str(result.inserted_id)

    return document


# GET ALL TIMETABLES FOR A STUDENT

def get_student_timetables(student_id):

    records = timetables.find(

        {"student_id": student_id}

    ).sort("created_at", -1).limit(100)

    return [

        serialize_timetable(record)

        for record in records

    ]


# GET INDIVIDUAL TIMETABLE

def get_timetable(student_id, timetable_id):

    if not ObjectId.is_valid(timetable_id):

        raise ValueError("Invalid timetable ID")

    document = timetables.find_one({

        "_id": ObjectId(timetable_id),

        "student_id": student_id

    })

    return serialize_timetable(document)


# DELETE TIMETABLE

def delete_timetable(student_id, timetable_id):

    if not ObjectId.is_valid(timetable_id):

        raise ValueError("Invalid timetable ID")

    result = timetables.delete_one({

        "_id": ObjectId(timetable_id),

        "student_id": student_id

    })

    return result.deleted_count > 0
