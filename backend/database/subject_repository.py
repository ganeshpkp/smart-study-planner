
from datetime import datetime, timezone

from bson import ObjectId

from database.connection import get_database


db = get_database()

students = db["students"]


def validate_student_id(student_id):

    if not ObjectId.is_valid(student_id):

        raise ValueError("Invalid student ID")

    return ObjectId(student_id)


# ==========================================
# ADD SUBJECT
# ==========================================

def add_subject(student_id, subject_data):

    object_id = validate_student_id(student_id)

    result = students.update_one(

        {
            "_id": object_id,
            "subjects.subject_id": {
                "$ne": subject_data["subject_id"]
            }
        },

        {
            "$push": {
                "subjects": subject_data
            },

            "$set": {
                "updated_at": datetime.now(timezone.utc)
            }
        }
    )

    if result.matched_count == 0:

        if students.find_one({"_id": object_id}) is None:
            return None

        raise ValueError("Subject ID already exists")

    return subject_data


# ==========================================
# GET ALL SUBJECTS
# ==========================================

def get_subjects(student_id):

    object_id = validate_student_id(student_id)

    student = students.find_one(

        {"_id": object_id},

        {"subjects": 1}
    )

    if student is None:
        return None

    return student.get("subjects", [])


# ==========================================
# GET INDIVIDUAL SUBJECT
# ==========================================

def get_subject(student_id, subject_id):

    object_id = validate_student_id(student_id)

    student = students.find_one(

        {
            "_id": object_id,
            "subjects.subject_id": subject_id
        },

        {
            "subjects.$": 1
        }
    )

    if student is None:
        return None

    return student["subjects"][0]


# ==========================================
# UPDATE SUBJECT
# ==========================================

def update_subject(student_id, subject_id, updated_data):

    object_id = validate_student_id(student_id)

    update_fields = {}

    for key, value in updated_data.items():

        if key == "subject_id":
            continue

        update_fields[f"subjects.$.{key}"] = value

    update_fields["updated_at"] = datetime.now(
        timezone.utc
    )

    result = students.update_one(

        {
            "_id": object_id,
            "subjects.subject_id": subject_id
        },

        {
            "$set": update_fields
        }
    )

    if result.matched_count == 0:
        return None

    return get_subject(student_id, subject_id)


# ==========================================
# DELETE SUBJECT
# ==========================================

def delete_subject(student_id, subject_id):

    object_id = validate_student_id(student_id)

    result = students.update_one(

        {
            "_id": object_id,
            "subjects.subject_id": subject_id
        },

        {
            "$pull": {
                "subjects": {
                    "subject_id": subject_id
                }
            },

            "$set": {
                "updated_at": datetime.now(timezone.utc)
            }
        }
    )

    return result.matched_count > 0


# ==========================================
# SAVE REVIEWED SYLLABUS
# ==========================================

def save_syllabus(
    student_id,
    subject_id,
    syllabus_data
):

    return update_subject(

        student_id,

        subject_id,

        {
            "syllabus_text": syllabus_data["syllabus_text"],
            "modules": syllabus_data["modules"]
        }
    )


# ==========================================
# UPDATE TOPIC COMPLETION
# ==========================================

def update_topic_completion(
    student_id,
    subject_id,
    topic_id,
    completion
):

    object_id = validate_student_id(student_id)

    result = students.update_one(

        {
            "_id": object_id,

            "subjects": {
                "$elemMatch": {
                    "subject_id": subject_id,
                    "modules.topics.topic_id": topic_id
                }
            }
        },

        {
            "$set": {

                "subjects.$[subject].modules.$[].topics.$[topic].completion":
                    completion,

                "updated_at": datetime.now(timezone.utc)
            }
        },

        array_filters=[

            {
                "subject.subject_id": subject_id
            },

            {
                "topic.topic_id": topic_id
            }
        ]
    )

    if result.matched_count == 0:
        return None

    return {
        "subject_id": subject_id,
        "topic_id": topic_id,
        "completion": completion
    }
