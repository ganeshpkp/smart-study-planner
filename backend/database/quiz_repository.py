
from datetime import datetime, timezone

from bson import ObjectId

from database.connection import get_database


db = get_database()

quizzes = db["quizzes"]

attempts = db["quiz_attempts"]


def create_quiz_indexes():

    quizzes.create_index([
        ("user_id", 1),
        ("student_id", 1),
        ("created_at", -1)
    ])

    attempts.create_index([
        ("user_id", 1),
        ("student_id", 1),
        ("created_at", -1)
    ])


def serialize(document):

    if document is None:
        return None

    document["_id"] = str(document["_id"])

    return document


def save_quiz(data):

    document = dict(data)

    document["created_at"] = datetime.now(
        timezone.utc
    )

    quizzes.insert_one(document)

    return serialize(document)


def get_quiz(
    student_id,
    user_id,
    quiz_id
):

    if not ObjectId.is_valid(quiz_id):

        raise ValueError("Invalid quiz ID")

    return serialize(

        quizzes.find_one({

            "_id": ObjectId(quiz_id),

            "student_id": student_id,

            "user_id": user_id

        })

    )


def get_quizzes(student_id, user_id):

    records = quizzes.find(

        {
            "student_id": student_id,
            "user_id": user_id
        },

        {
            "questions": 0
        }

    ).sort("created_at", -1).limit(100)

    return [

        serialize(record)

        for record in records

    ]


def save_attempt(data):

    document = dict(data)

    document["created_at"] = datetime.now(
        timezone.utc
    )

    attempts.insert_one(document)

    return serialize(document)


def get_attempts(student_id, user_id):

    records = attempts.find({

        "student_id": student_id,

        "user_id": user_id

    }).sort("created_at", -1).limit(100)

    return [

        serialize(record)

        for record in records

    ]
