
from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query
)

from core.dependencies import (
    require_student_owner
)

from schemas.study_session import (
    StudySessionCreate
)

from database.study_session_repository import (
    create_study_session,
    get_study_sessions,
    get_study_session,
    get_activity_records,
    delete_study_session
)

from services.analytics_service import (
    get_current_date
)

from services.study_activity_service import (
    generate_study_activity
)


router = APIRouter(

    prefix="/students/{student_id}/study-sessions",

    tags=["Study Session Tracking"]

)


# LOG STUDY SESSION

@router.post("", status_code=201)
def log_study_session(

    student_id: str,

    request: StudySessionCreate,

    student: dict = Depends(
        require_student_owner
    )

):

    if request.study_date > get_current_date():

        raise HTTPException(

            status_code=400,

            detail="Study date cannot be in the future"

        )

    selected_subject = None

    for subject in student.get("subjects", []):

        if subject["subject_id"] == request.subject_id:

            selected_subject = subject

            break

    if selected_subject is None:

        raise HTTPException(

            status_code=404,

            detail="Subject not found"

        )

    selected_topic = None

    if request.topic_id is not None:

        for module in selected_subject.get(
            "modules", []
        ):

            for topic in module.get("topics", []):

                if topic["topic_id"] == request.topic_id:

                    selected_topic = topic

                    break

            if selected_topic is not None:
                break

        if selected_topic is None:

            raise HTTPException(

                status_code=404,

                detail="Topic not found in selected subject"

            )

    session_data = request.model_dump(
        mode="json"
    )

    session_data.update({

        "student_id": student_id,

        "user_id": student["user_id"],

        "subject_name":
            selected_subject["subject_name"],

        "topic_name": (

            selected_topic["topic_name"]

            if selected_topic is not None

            else None

        )

    })

    result = create_study_session(
        session_data
    )

    return {

        "status": "success",

        "message": "Study session logged successfully",

        "session": result

    }


# GET STUDY SESSION HISTORY

@router.get("")
def list_study_sessions(

    student_id: str,

    limit: int = Query(
        default=100,
        ge=1,
        le=100
    ),

    skip: int = Query(
        default=0,
        ge=0
    ),

    student: dict = Depends(
        require_student_owner
    )

):

    sessions = get_study_sessions(

        student_id,

        student["user_id"],

        limit,

        skip

    )

    return {

        "status": "success",

        "count": len(sessions),

        "sessions": sessions

    }


# STUDY ACTIVITY ANALYTICS

@router.get("/activity")
def get_study_activity(

    student_id: str,

    student: dict = Depends(
        require_student_owner
    )

):

    sessions = get_activity_records(

        student_id,

        student["user_id"]

    )

    return generate_study_activity(
        sessions
    )


# GET INDIVIDUAL SESSION

@router.get("/{session_id}")
def retrieve_study_session(

    student_id: str,

    session_id: str,

    student: dict = Depends(
        require_student_owner
    )

):

    try:

        session = get_study_session(

            student_id,

            student["user_id"],

            session_id

        )

    except ValueError as e:

        raise HTTPException(

            status_code=400,

            detail=str(e)

        ) from e

    if session is None:

        raise HTTPException(

            status_code=404,

            detail="Study session not found"

        )

    return {

        "status": "success",

        "session": session

    }


# DELETE STUDY SESSION

@router.delete("/{session_id}")
def remove_study_session(

    student_id: str,

    session_id: str,

    student: dict = Depends(
        require_student_owner
    )

):

    try:

        deleted = delete_study_session(

            student_id,

            student["user_id"],

            session_id

        )

    except ValueError as e:

        raise HTTPException(

            status_code=400,

            detail=str(e)

        ) from e

    if not deleted:

        raise HTTPException(

            status_code=404,

            detail="Study session not found"

        )

    return {

        "status": "success",

        "message": "Study session deleted successfully"

    }
