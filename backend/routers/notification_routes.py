
import logging

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query
)

from core.dependencies import (
    get_current_user,
    require_student_owner
)

from schemas.notification import (
    EmailVerificationRequest,
    EmailPreferencesUpdate
)

from database.email_verification_repository import (
    get_email_preferences,
    update_email_preferences
)

from database.notification_repository import (
    get_notification_history
)

from services.email_verification_service import (
    request_email_verification,
    confirm_email_verification
)

from services.daily_plan_service import (
    generate_daily_study_plan
)


logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/notifications",
    tags=["Email Notifications"]
)


@router.get("/preferences")
def read_preferences(
    current_user: dict = Depends(
        get_current_user
    )
):

    return {
        "status": "success",
        "preferences": get_email_preferences(
            current_user["_id"]
        )
    }


@router.put("/preferences")
def save_preferences(
    request: EmailPreferencesUpdate,
    current_user: dict = Depends(
        get_current_user
    )
):

    try:

        preferences = update_email_preferences(
            user_id=current_user["_id"],
            enabled=request.email_notifications_enabled
        )

        return {
            "status": "success",
            "message": "Email preferences updated.",
            "preferences": preferences
        }

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


@router.post("/verify/request")
def request_verification(
    current_user: dict = Depends(
        get_current_user
    )
):

    try:

        result = request_email_verification(
            current_user["_id"]
        )

    except Exception as error:

        logger.error(
            "Verification request failed: %s",
            type(error).__name__
        )

        raise HTTPException(
            status_code=502,
            detail="Unable to request verification email."
        )

    if result["status"] == "cooldown":

        raise HTTPException(
            status_code=429,
            detail=result["message"]
        )

    if result["status"] == "already_verified":

        return {
            "status": "success",
            "message": "Email is already verified."
        }

    if result["status"] != "accepted":

        raise HTTPException(
            status_code=502,
            detail=(
                "Verification email delivery "
                "could not be confirmed."
            )
        )

    return result


@router.post("/verify/confirm")
def confirm_verification(
    request: EmailVerificationRequest,
    current_user: dict = Depends(
        get_current_user
    )
):

    try:

        return confirm_email_verification(
            user_id=current_user["_id"],
            token=request.token
        )

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


@router.get("/{student_id}/history")
def read_notification_history(
    student_id: str,
    limit: int = Query(
        default=30,
        ge=1,
        le=100
    ),
    current_user: dict = Depends(
        get_current_user
    ),
    student: dict = Depends(
        require_student_owner
    )
):

    records = get_notification_history(
        student_id=student_id,
        user_id=current_user["_id"],
        limit=limit
    )

    return {
        "status": "success",
        "total_notifications": len(records),
        "notifications": records
    }


@router.get("/{student_id}/daily-plan")
def read_daily_plan(
    student_id: str,
    student: dict = Depends(
        require_student_owner
    )
):

    try:

        return generate_daily_study_plan(
            student_id
        )

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )
