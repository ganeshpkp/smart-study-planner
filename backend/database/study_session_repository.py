
from datetime import datetime, timezone

from bson import ObjectId

from database.connection import get_database


db = get_database()

study_sessions = db["study_sessions"]


# CREATE DATABASE INDEXES

def create_study_session_indexes():

    study_sessions.create_index([
        ("user_id", 1),
        ("student_id", 1),
        ("study_date", -1)
    ])


# SERIALIZE SESSION

def serialize_session(session):

    if session is None:
        return None

    session["_id"] = str(session["_id"])

    return session


# CREATE STUDY SESSION

def create_study_session(session_data):

    document = dict(session_data)

    document["created_at"] = datetime.now(
        timezone.utc
    )

    result = study_sessions.insert_one(
        document
    )

    document["_id"] = result.inserted_id

    return serialize_session(document)


# GET STUDY SESSIONS

def get_study_sessions(
    student_id,
    user_id,
    limit=100,
    skip=0
):

    records = study_sessions.find({

        "student_id": student_id,

        "user_id": user_id

    }).sort([
        ("study_date", -1),
        ("created_at", -1)
    ]).skip(skip).limit(limit)

    return [
        serialize_session(record)
        for record in records
    ]


# GET ONE STUDY SESSION

def get_study_session(
    student_id,
    user_id,
    session_id
):

    if not ObjectId.is_valid(session_id):

        raise ValueError(
            "Invalid study session ID"
        )

    session = study_sessions.find_one({

        "_id": ObjectId(session_id),

        "student_id": student_id,

        "user_id": user_id

    })

    return serialize_session(session)


# GET SESSIONS FOR ANALYTICS

def get_activity_records(
    student_id,
    user_id
):

    return study_sessions.find(

        {
            "student_id": student_id,
            "user_id": user_id
        },

        {
            "_id": 0,
            "study_date": 1,
            "duration_minutes": 1,
            "subject_id": 1,
            "subject_name": 1,
            "session_type": 1
        }

    )


# DELETE STUDY SESSION

def delete_study_session(
    student_id,
    user_id,
    session_id
):

    if not ObjectId.is_valid(session_id):

        raise ValueError(
            "Invalid study session ID"
        )

    result = study_sessions.delete_one({

        "_id": ObjectId(session_id),

        "student_id": student_id,

        "user_id": user_id

    })

    return result.deleted_count > 0
