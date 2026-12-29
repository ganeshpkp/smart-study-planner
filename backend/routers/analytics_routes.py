
import logging

from fastapi import (
    APIRouter,
    Depends,
    HTTPException
)

from core.dependencies import (
    require_student_owner
)

from services.analytics_service import (
    generate_student_analytics
)


logger = logging.getLogger(__name__)


router = APIRouter(

    prefix="/students/{student_id}/analytics",

    tags=["Progress Analytics"]

)


# ==========================================
# COMPLETE DASHBOARD ANALYTICS
# ==========================================

@router.get("")
def get_student_analytics(

    student_id: str,

    student: dict = Depends(
        require_student_owner
    )

):

    try:

        return generate_student_analytics(
            student
        )

    except Exception as e:

        logger.error(

            "Analytics generation failed: %s",

            type(e).__name__

        )

        raise HTTPException(

            status_code=500,

            detail="Unable to generate analytics"

        ) from e


# ==========================================
# OVERALL PROGRESS SUMMARY
# ==========================================

@router.get("/overview")
def get_progress_overview(

    student_id: str,

    student: dict = Depends(
        require_student_owner
    )

):

    result = get_student_analytics(
        student_id,
        student
    )

    return {

        "status": "success",

        "experimental_ml": True,

        "overview": result["overview"],

        "risk_distribution":
            result["risk_distribution"]

    }


# ==========================================
# SUBJECT-WISE PROGRESS
# ==========================================

@router.get("/subjects")
def get_subject_progress(

    student_id: str,

    student: dict = Depends(
        require_student_owner
    )

):

    result = get_student_analytics(
        student_id,
        student
    )

    return {

        "status": "success",

        "experimental_ml": True,

        "subjects":
            result["subject_analytics"]

    }


# ==========================================
# UPCOMING EXAMS
# ==========================================

@router.get("/exams")
def get_upcoming_exams(

    student_id: str,

    student: dict = Depends(
        require_student_owner
    )

):

    result = get_student_analytics(
        student_id,
        student
    )

    return {

        "status": "success",

        "upcoming_exams":
            result["upcoming_exams"]

    }


# ==========================================
# STUDY RECOMMENDATIONS
# ==========================================

@router.get("/recommendations")
def get_recommendations(

    student_id: str,

    student: dict = Depends(
        require_student_owner
    )

):

    result = get_student_analytics(
        student_id,
        student
    )

    return {

        "status": "success",

        "experimental_ml": True,

        "recommendations":
            result["recommendations"]

    }
