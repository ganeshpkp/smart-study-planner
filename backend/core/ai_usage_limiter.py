
import os

from datetime import datetime, timezone
from fastapi import HTTPException
from pymongo.errors import DuplicateKeyError

from database.connection import get_database


def check_ai_usage():

    enabled = os.getenv(
        "AI_ENABLED", "false"
    ).lower() == "true"

    if not enabled:
        raise HTTPException(
            status_code=503,
            detail="AI services are temporarily disabled."
        )

    daily_limit = int(
        os.getenv("AI_DAILY_GLOBAL_LIMIT", "30")
    )

    if daily_limit <= 0:
        raise HTTPException(
            status_code=429,
            detail="Daily AI limit reached."
        )

    today = datetime.now(
        timezone.utc
    ).strftime("%Y-%m-%d")

    collection = get_database()["ai_usage"]

    try:
        result = collection.update_one(
            {
                "_id": today,
                "count": {"$lt": daily_limit}
            },
            {
                "$inc": {"count": 1}
            },
            upsert=True
        )

    except DuplicateKeyError:
        raise HTTPException(
            status_code=429,
            detail="Daily AI limit reached. Try again tomorrow."
        )

    if (
        result.modified_count == 0
        and result.upserted_id is None
    ):
        raise HTTPException(
            status_code=429,
            detail="Daily AI limit reached."
        )
