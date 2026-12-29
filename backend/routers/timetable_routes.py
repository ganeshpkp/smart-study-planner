
from fastapi import APIRouter, HTTPException, Depends

from core.dependencies import require_student_owner

from schemas.timetable_request import (
    DatabaseTimetableRequest
)

from services.database_planner import (
    generate_plan_from_database
)

from database.student_repository import get_student

from database.timetable_repository import (

    save_timetable,

    get_student_timetables,

    get_timetable,

    delete_timetable

)


router = APIRouter(

    prefix="/students/{student_id}/timetables",

    tags=["Timetable Management"],

    dependencies=[
        Depends(require_student_owner)
    ]

)


def ensure_student_exists(student_id):

    try:

        student = get_student(student_id)

    except ValueError as e:

        raise HTTPException(
            status_code=400,
            detail=str(e)
        ) from e

    if student is None:

        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )


# GENERATE AND SAVE TIMETABLE

@router.post("/generate", status_code=201)
def generate_timetable(
    student_id: str,
    request: DatabaseTimetableRequest
):

    try:

        result = generate_plan_from_database(

            student_id,

            request

        )

    except ValueError as e:

        raise HTTPException(

            status_code=400,

            detail=str(e)

        ) from e

    if result is None:

        raise HTTPException(

            status_code=404,

            detail="Student not found"

        )

    saved = save_timetable(

        student_id,

        result

    )

    return {

        "status": "success",

        "message": "Timetable generated and saved successfully",

        "timetable": saved

    }


# GET ALL SAVED TIMETABLES

@router.get("")
def list_timetables(student_id: str):

    ensure_student_exists(student_id)

    result = get_student_timetables(student_id)

    return {

        "status": "success",

        "total": len(result),

        "timetables": result

    }


# GET INDIVIDUAL TIMETABLE

@router.get("/{timetable_id}")
def retrieve_timetable(
    student_id: str,
    timetable_id: str
):

    ensure_student_exists(student_id)

    try:

        result = get_timetable(

            student_id,

            timetable_id

        )

    except ValueError as e:

        raise HTTPException(
            status_code=400,
            detail=str(e)
        ) from e

    if result is None:

        raise HTTPException(

            status_code=404,

            detail="Timetable not found"

        )

    return {

        "status": "success",

        "timetable": result

    }


# DELETE SAVED TIMETABLE

@router.delete("/{timetable_id}")
def remove_timetable(
    student_id: str,
    timetable_id: str
):

    ensure_student_exists(student_id)

    try:

        result = delete_timetable(

            student_id,

            timetable_id

        )

    except ValueError as e:

        raise HTTPException(
            status_code=400,
            detail=str(e)
        ) from e

    if not result:

        raise HTTPException(

            status_code=404,

            detail="Timetable not found"

        )

    return {

        "status": "success",

        "message": "Timetable deleted successfully"

    }
