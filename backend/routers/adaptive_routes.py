
import logging

from fastapi import (
    APIRouter,
    Depends,
    HTTPException
)

from pydantic import ValidationError

from core.dependencies import (
    require_student_owner
)

from schemas.adaptive import (
    AdaptiveTimetableRequest
)

from services.adaptive_service import (
    generate_adaptive_timetable
)


logger = logging.getLogger(__name__)


router = APIRouter(

    prefix="/students/{student_id}/adaptive",

    tags=["Adaptive Study Planning"]

)


# ==========================================
# GENERATE ADAPTIVE TIMETABLE
# ==========================================

@router.post("/generate", status_code=201)
def generate_adaptive_plan(

    student_id: str,

    request: AdaptiveTimetableRequest,

    student: dict = Depends(
        require_student_owner
    )

):

    try:

        return generate_adaptive_timetable(

            str(student["_id"]),

            student["user_id"],

            request

        )

    except ValidationError as e:

        raise HTTPException(

            status_code=400,

            detail="Invalid timetable configuration"

        ) from e

    except ValueError as e:

        raise HTTPException(

            status_code=400,

            detail=str(e)

        ) from e

    except Exception as e:

        logger.error(

            "Adaptive planning failed: %s",

            type(e).__name__

        )

        raise HTTPException(

            status_code=500,

            detail="Unable to generate adaptive timetable"

        ) from e
