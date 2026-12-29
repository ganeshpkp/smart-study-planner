
from datetime import datetime, timezone

from bson import ObjectId
from pymongo import ASCENDING

from database.connection import get_database


db = get_database()

users = db["users"]


# CREATE UNIQUE EMAIL INDEX

def create_user_indexes():

    users.create_index(
        [("email", ASCENDING)],
        unique=True
    )


# NORMALIZE EMAIL

def normalize_email(email: str):

    return email.strip().lower()


# CREATE USER

def create_user(
    full_name: str,
    email: str,
    password_hash: str
):

    document = {

        "full_name": full_name.strip(),

        "email": normalize_email(email),

        "password_hash": password_hash,

        "role": "student",

        "is_active": True,

        "created_at": datetime.now(timezone.utc),

        "updated_at": datetime.now(timezone.utc)

    }

    result = users.insert_one(document)

    return get_public_user(
        str(result.inserted_id)
    )


# FIND USER BY EMAIL

def get_user_by_email(email: str):

    return users.find_one({

        "email": normalize_email(email)

    })


# GET USER BY ID

def get_user_by_id(user_id: str):

    if not ObjectId.is_valid(user_id):
        return None

    return users.find_one({

        "_id": ObjectId(user_id)

    })


# GET PUBLIC USER INFORMATION

def get_public_user(user_id: str):

    if not ObjectId.is_valid(user_id):
        return None

    user = users.find_one(

        {"_id": ObjectId(user_id)},

        {
            "full_name": 1,
            "email": 1,
            "role": 1,
            "is_active": 1,
            "created_at": 1,
            "updated_at": 1
        }
    )

    if user is None:
        return None

    user["_id"] = str(user["_id"])

    return user


# INITIALIZE DATABASE INDEXES

if __name__ == "__main__":

    create_user_indexes()

    print("User indexes created successfully!")
