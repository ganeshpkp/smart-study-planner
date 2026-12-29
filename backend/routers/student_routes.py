
from fastapi import APIRouter, HTTPException, Depends

from pymongo.errors import DuplicateKeyError

from schemas.student_db import StudentCreate

from core.dependencies import (
    get_current_user,
    require_student_owner
)

from database.student_repository import (
    create_student,
    get_student_by_user_id,
    update_student,
    delete_student
)


router = APIRouter(

    prefix="/students",

    tags=["Student Management"]

)


# ==========================================
# CREATE PERSONAL STUDENT PROFILE
# ==========================================

@router.post("", status_code=201)
def create_student_profile(

    request: StudentCreate,

    current_user: dict = Depends(get_current_user)

):

    existing = get_student_by_user_id(
        current_user["_id"]
    )

    if existing is not None:

        raise HTTPException(

            status_code=409,

            detail="Student profile already exists"

        )

    student_data = request.model_dump(
        mode="json"
    )

    student_data["user_id"] = current_user["_id"]

    try:

        result = create_student(student_data)

    except DuplicateKeyError as e:

        raise HTTPException(

            status_code=409,

            detail="Student profile already exists"

        ) from e

    return {

        "status": "success",

        "message": "Student profile created successfully",

        "student": result

    }


# ==========================================
# GET MY STUDENT PROFILE
# ==========================================

@router.get("/me")
def get_my_student_profile(

    current_user: dict = Depends(get_current_user)

):

    student = get_student_by_user_id(
        current_user["_id"]
    )

    if student is None:

        raise HTTPException(

            status_code=404,

            detail="Student profile not created yet"

        )

    return {

        "status": "success",

        "student": student

    }


# ==========================================
# GET OWN STUDENT PROFILE BY ID
# ==========================================

@router.get("/{student_id}")
def retrieve_student(

    student_id: str,

    student: dict = Depends(require_student_owner)

):

    return {

        "status": "success",

        "student": student

    }


# ==========================================
# UPDATE OWN STUDENT PROFILE
# ==========================================

@router.put("/{student_id}")
def modify_student(

    student_id: str,

    request: StudentCreate,

    student: dict = Depends(require_student_owner)

):

    updated_data = request.model_dump(

        mode="json",

        exclude={"subjects"}

    )

    result = update_student(

        student_id,

        updated_data

    )

    if result is None:

        raise HTTPException(

            status_code=404,

            detail="Student profile not found"

        )

    return {

        "status": "success",

        "message": "Student profile updated successfully",

        "student": result

    }


# ==========================================
# DELETE OWN STUDENT PROFILE
# ==========================================

@router.delete("/{student_id}")
def remove_student(

    student_id: str,

    student: dict = Depends(require_student_owner)

):

    result = delete_student(student_id)

    if not result:

        raise HTTPException(

            status_code=404,

            detail="Student profile not found"

        )

    return {

        "status": "success",

        "message": "Student profile deleted successfully"

    }
