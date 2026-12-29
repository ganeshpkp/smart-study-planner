
import hashlib
import hmac
import os
import secrets

from datetime import datetime, timedelta, timezone

from bson import ObjectId
from database.connection import get_database


db = get_database()
users = db["users"]


def hash_token(token):

    return hashlib.sha256(
        token.encode("utf-8")
    ).hexdigest()


def get_email_preferences(user_id):

    user = users.find_one(
        {"_id": ObjectId(user_id)},
        {
            "email": 1,
            "is_active": 1,
            "verified_email": 1,
            "email_verified_at": 1,
            "email_notifications_enabled": 1
        }
    )

    if not user:
        raise ValueError("User not found.")

    verified = (
        bool(user.get("email_verified_at"))
        and user.get("verified_email")
        == user.get("email")
    )

    return {
        "email": user.get("email"),
        "email_verified": verified,
        "email_verified_at": (
            user.get("email_verified_at")
            if verified else None
        ),
        "email_notifications_enabled": (
            verified
            and bool(
                user.get(
                    "email_notifications_enabled",
                    False
                )
            )
        )
    }


def create_verification_token(user_id):

    now = datetime.now(timezone.utc)

    expiry_minutes = int(
        os.getenv(
            "EMAIL_VERIFICATION_EXPIRE_MINUTES",
            "15"
        )
    )

    cooldown_seconds = int(
        os.getenv(
            "EMAIL_VERIFICATION_COOLDOWN_SECONDS",
            "60"
        )
    )

    if expiry_minutes <= 0 or cooldown_seconds <= 0:
        raise RuntimeError(
            "Invalid verification configuration."
        )

    user = users.find_one({
        "_id": ObjectId(user_id),
        "is_active": True
    })

    if not user:
        raise ValueError("Active user not found.")

    if (
        user.get("verified_email") == user.get("email")
        and user.get("email_verified_at")
    ):
        return {
            "status": "already_verified"
        }

    token = secrets.token_urlsafe(32)

    expires_at = now + timedelta(
        minutes=expiry_minutes
    )

    result = users.update_one(
        {
            "_id": ObjectId(user_id),
            "is_active": True,
            "email": user["email"],
            "$or": [
                {
                    "email_verification_requested_at": {
                        "$exists": False
                    }
                },
                {
                    "email_verification_requested_at": {
                        "$lte": now - timedelta(
                            seconds=cooldown_seconds
                        )
                    }
                }
            ]
        },
        {
            "$set": {
                "email_verification_token_hash":
                    hash_token(token),

                "email_verification_expires_at":
                    expires_at,

                "email_verification_requested_at":
                    now,

                "email_verification_target":
                    user["email"]
            }
        }
    )

    if result.modified_count != 1:

        return {
            "status": "cooldown",
            "message": (
                "Please wait before requesting "
                "another verification email."
            )
        }

    return {
        "status": "created",
        "token": token,
        "email": user["email"],
        "full_name": user.get(
            "full_name", "Student"
        ),
        "expires_in_minutes": expiry_minutes
    }


def verify_email_token(user_id, token):

    now = datetime.now(timezone.utc)

    user = users.find_one({
        "_id": ObjectId(user_id),
        "is_active": True
    })

    if not user:
        return False

    stored_hash = user.get(
        "email_verification_token_hash"
    )

    if not stored_hash:
        return False

    provided_hash = hash_token(token)

    if not hmac.compare_digest(
        stored_hash,
        provided_hash
    ):
        return False

    result = users.update_one(
        {
            "_id": ObjectId(user_id),
            "is_active": True,
            "email": user["email"],

            "email_verification_target":
                user["email"],

            "email_verification_token_hash":
                provided_hash,

            "email_verification_expires_at": {
                "$gt": now
            }
        },
        {
            "$set": {
                "verified_email": user["email"],
                "email_verified_at": now,
                "email_notifications_enabled": False,
                "updated_at": now
            },

            "$unset": {
                "email_verification_token_hash": "",
                "email_verification_expires_at": "",
                "email_verification_target": ""
            }
        }
    )

    return result.modified_count == 1


def update_email_preferences(user_id, enabled):

    now = datetime.now(timezone.utc)

    query = {
        "_id": ObjectId(user_id),
        "is_active": True
    }

    if enabled:

        query["email_verified_at"] = {
            "$type": "date"
        }

        query["$expr"] = {
            "$eq": [
                "$email",
                "$verified_email"
            ]
        }

    result = users.update_one(
        query,
        {
            "$set": {
                "email_notifications_enabled":
                    bool(enabled),

                "email_consent_updated_at": now,
                "updated_at": now
            }
        }
    )

    if result.matched_count != 1:

        raise ValueError(
            "Verify your email before enabling "
            "email notifications."
        )

    return get_email_preferences(user_id)
