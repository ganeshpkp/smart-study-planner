import logging

from services.progress_history_service import (
    refresh_progress_snapshot
)

logger = logging.getLogger(__name__)
from fastapi import APIRouter, HTTPException, Depends

from core.dependencies import require_student_owner

from schemas.subject import Subject

from schemas.subject_management import (
    SubjectUpdate,
    SyllabusUpdate,
    TopicCompletionUpdate
)

from database.subject_repository import (
    add_subject,
    get_subjects,
    get_subject,
    update_subject,
    delete_subject,
    save_syllabus,
    update_topic_completion
)


router = APIRouter(

    prefix="/students/{student_id}/subjects",

    tags=["Subject Management"],

    dependencies=[
        Depends(require_student_owner)
    ]

)


# ==========================================
# ADD SUBJECT
# ==========================================

@router.post("", status_code=201)
def create_subject(
    student_id: str,
    request: Subject
):

    try:

        result = add_subject(

            student_id,

            request.model_dump(mode="json")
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

    return {
        "status": "success",
        "message": "Subject added successfully",
        "subject": result
    }


# ==========================================
# GET ALL SUBJECTS
# ==========================================

@router.get("")
def list_subjects(student_id: str):

    try:

        result = get_subjects(student_id)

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

    return {
        "status": "success",
        "total_subjects": len(result),
        "subjects": result
    }


# ==========================================
# GET INDIVIDUAL SUBJECT
# ==========================================

@router.get("/{subject_id}")
def retrieve_subject(
    student_id: str,
    subject_id: str
):

    try:

        result = get_subject(
            student_id,
            subject_id
        )

    except ValueError as e:

        raise HTTPException(
            status_code=400,
            detail=str(e)
        ) from e

    if result is None:

        raise HTTPException(
            status_code=404,
            detail="Student or subject not found"
        )

    return {
        "status": "success",
        "subject": result
    }


# ==========================================
# UPDATE SUBJECT
# ==========================================

@router.put("/{subject_id}")
def modify_subject(
    student_id: str,
    subject_id: str,
    request: SubjectUpdate
):

    updated_data = request.model_dump(
        mode="json",
        exclude_unset=True
    )

    if not updated_data:

        raise HTTPException(
            status_code=400,
            detail="No fields provided for update"
        )

    if (
        "subject_name" in updated_data
        and updated_data["subject_name"] is None
    ):

        raise HTTPException(
            status_code=400,
            detail="Subject name cannot be null"
        )

    try:

        result = update_subject(

            student_id,

            subject_id,

            updated_data
        )

    except ValueError as e:

        raise HTTPException(
            status_code=400,
            detail=str(e)
        ) from e

    if result is None:

        raise HTTPException(
            status_code=404,
            detail="Student or subject not found"
        )

    return {
        "status": "success",
        "message": "Subject updated successfully",
        "subject": result
    }


# ==========================================
# DELETE SUBJECT
# ==========================================

@router.delete("/{subject_id}")
def remove_subject(
    student_id: str,
    subject_id: str
):

    try:

        result = delete_subject(
            student_id,
            subject_id
        )

    except ValueError as e:

        raise HTTPException(
            status_code=400,
            detail=str(e)
        ) from e

    if not result:

        raise HTTPException(
            status_code=404,
            detail="Student or subject not found"
        )

    return {
        "status": "success",
        "message": "Subject deleted successfully"
    }


# ==========================================
# SAVE SYLLABUS
# ==========================================

@router.put("/{subject_id}/syllabus")
def store_syllabus(
    student_id: str,
    subject_id: str,
    request: SyllabusUpdate
):

    try:

        result = save_syllabus(

            student_id,

            subject_id,

            request.model_dump(mode="json")
        )

    except ValueError as e:

        raise HTTPException(
            status_code=400,
            detail=str(e)
        ) from e

    if result is None:

        raise HTTPException(
            status_code=404,
            detail="Student or subject not found"
        )

    return {
        "status": "success",
        "message": "Syllabus saved successfully",
        "subject": result
    }


# ==========================================
# UPDATE TOPIC COMPLETION
# ==========================================


@router.patch(
    "/{subject_id}/topics/{topic_id}/completion"
)
def modify_topic_completion(

    student_id: str,

    subject_id: str,

    topic_id: str,

    request: TopicCompletionUpdate,

    student: dict = Depends(
        require_student_owner
    )

):

    try:

        result = update_topic_completion(

            student_id,

            subject_id,

            topic_id,

            request.completion

        )

    except ValueError as e:

        raise HTTPException(

            status_code=400,

            detail=str(e)

        ) from e

    if result is None:

        raise HTTPException(

            status_code=404,

            detail="Student, subject or topic not found"

        )

    snapshot_saved = False

    try:

        refresh_progress_snapshot(

            str(student["_id"]),

            student["user_id"]

        )

        snapshot_saved = True

    except Exception as e:

        logger.error(

            "Progress snapshot failed: %s",

            type(e).__name__

        )

    return {

        "status": "success",

        "message":
            "Topic completion updated successfully",

        "topic": result,

        "progress_snapshot_saved":
            snapshot_saved

    }
