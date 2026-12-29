
from datetime import datetime, timezone

from bson import ObjectId

from database.connection import get_database


db = get_database()

documents = db["study_documents"]


def create_document_indexes():

    documents.create_index([

        ("user_id", 1),

        ("student_id", 1),

        ("created_at", -1)

    ])


def serialize_document(document):

    if document is None:
        return None

    document["_id"] = str(document["_id"])

    return document


def save_document(document_data):

    document = dict(document_data)

    document["created_at"] = datetime.now(
        timezone.utc
    )

    result = documents.insert_one(document)

    return {

        "document_id": str(result.inserted_id),

        "title": document["title"],

        "subject_id": document.get("subject_id"),

        "total_chunks": document["total_chunks"],

        "created_at": document["created_at"]

    }


def get_documents(student_id, user_id):

    records = documents.find(

        {
            "student_id": student_id,
            "user_id": user_id
        },

        {
            "chunks": 0
        }

    ).sort("created_at", -1).limit(100)

    return [

        serialize_document(document)

        for document in records

    ]


def get_document(
    student_id,
    user_id,
    document_id
):

    if not ObjectId.is_valid(document_id):

        raise ValueError("Invalid document ID")

    document = documents.find_one({

        "_id": ObjectId(document_id),

        "student_id": student_id,

        "user_id": user_id

    })

    return serialize_document(document)


def get_search_documents(
    student_id,
    user_id,
    embedding_model,
    subject_id=None,
    document_id=None
):

    query = {

        "student_id": student_id,

        "user_id": user_id,

        "embedding_model": embedding_model

    }

    if subject_id is not None:

        query["subject_id"] = subject_id

    if document_id is not None:

        if not ObjectId.is_valid(document_id):

            raise ValueError("Invalid document ID")

        query["_id"] = ObjectId(document_id)

    return documents.find(query).sort(
        "created_at", -1
    ).limit(100)


def delete_document(
    student_id,
    user_id,
    document_id
):

    if not ObjectId.is_valid(document_id):

        raise ValueError("Invalid document ID")

    result = documents.delete_one({

        "_id": ObjectId(document_id),

        "student_id": student_id,

        "user_id": user_id

    })

    return result.deleted_count > 0
