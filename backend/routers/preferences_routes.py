
from fastapi import (
    APIRouter,
    Depends,
    HTTPException
)

from core.dependencies import (
    require_student_owner
)

from schemas.preferences import (
    StudentPreferences
)

from database.preferences_repository import (
    get_preferences,
    save_preferences,
    reset_preferences
)

from services.reminder_service import (
    generate_student_reminders
)


router = APIRouter(

    prefix="/students/{student_id}",

    tags=["Preferences and Reminders"]

)


# GET PREFERENCES

@router.get("/preferences")
def retrieve_preferences(

    student_id: str,

    student: dict = Depends(
        require_student_owner
    )

):

    preferences = get_preferences(

        str(student["_id"]),

        student["user_id"]

    )

    if preferences is None:

        raise HTTPException(

            status_code=404,

            detail="Student not found"

        )

    return {

        "status": "success",

        "preferences": preferences

    }


# UPDATE PREFERENCES

@router.put("/preferences")
def update_preferences(

    student_id: str,

    request: StudentPreferences,

    student: dict = Depends(
        require_student_owner
    )

):

    preferences = save_preferences(

        str(student["_id"]),

        student["user_id"],

        request.model_dump(mode="json")

    )

    if preferences is None:

        raise HTTPException(

            status_code=404,

            detail="Student not found"

        )

    return {

        "status": "success",

        "message": "Preferences saved successfully",

        "preferences": preferences

    }


# RESET PREFERENCES

@router.post("/preferences/reset")
def restore_preferences(

    student_id: str,

    student: dict = Depends(
        require_student_owner
    )

):

    preferences = reset_preferences(

        str(student["_id"]),

        student["user_id"]

    )

    if preferences is None:

        raise HTTPException(

            status_code=404,

            detail="Student not found"

        )

    return {

        "status": "success",

        "message": "Preferences reset successfully",

        "preferences": preferences

    }


# GET STUDENT REMINDERS

@router.get("/reminders")
def retrieve_reminders(

    student_id: str,

    student: dict = Depends(
        require_student_owner
    )

):

    preferences = get_preferences(

        str(student["_id"]),

        student["user_id"]

    )

    if preferences is None:

        raise HTTPException(

            status_code=404,

            detail="Student not found"

        )

    return generate_student_reminders(

        student,

        preferences

    )
