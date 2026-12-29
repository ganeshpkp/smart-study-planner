
from datetime import datetime, timezone

from database.connection import get_database


db = get_database()

progress_snapshots = db["progress_snapshots"]


# CREATE DATABASE INDEXES

def create_progress_indexes():

    progress_snapshots.create_index(
        [
            ("user_id", 1),
            ("student_id", 1),
            ("snapshot_date", 1)
        ],
        unique=True
    )


# SERIALIZE SNAPSHOT

def serialize_snapshot(snapshot):

    if snapshot is None:
        return None

    snapshot["_id"] = str(snapshot["_id"])

    return snapshot


# CREATE OR UPDATE DAILY SNAPSHOT

def save_progress_snapshot(snapshot_data):

    document = dict(snapshot_data)

    document.pop("_id", None)
    document.pop("created_at", None)

    now = datetime.now(timezone.utc)

    document["updated_at"] = now

    query = {
        "student_id": document["student_id"],
        "user_id": document["user_id"],
        "snapshot_date": document["snapshot_date"]
    }

    progress_snapshots.update_one(
        query,
        {
            "$set": document,
            "$setOnInsert": {
                "created_at": now
            }
        },
        upsert=True
    )

    snapshot = progress_snapshots.find_one(query)

    return serialize_snapshot(snapshot)


# RETRIEVE PROGRESS HISTORY

def get_progress_history(
    student_id,
    user_id,
    start_date,
    end_date
):

    records = progress_snapshots.find(
        {
            "student_id": student_id,
            "user_id": user_id,
            "snapshot_date": {
                "$gte": start_date,
                "$lte": end_date
            }
        }
    ).sort("snapshot_date", 1)

    return [
        serialize_snapshot(record)
        for record in records
    ]


# GET LATEST SNAPSHOT

def get_latest_snapshot(student_id, user_id):

    snapshot = progress_snapshots.find_one(
        {
            "student_id": student_id,
            "user_id": user_id
        },
        sort=[("snapshot_date", -1)]
    )

    return serialize_snapshot(snapshot)


# DELETE STUDENT PROGRESS HISTORY

def delete_progress_history(student_id, user_id):

    result = progress_snapshots.delete_many(
        {
            "student_id": student_id,
            "user_id": user_id
        }
    )

    return result.deleted_count
