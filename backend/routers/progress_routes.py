
import logging

from datetime import date, timedelta

from typing import Optional

from fastapi import (
    APIRouter,
    Depends,
    HTTPException
)

from core.dependencies import (
    require_student_owner
)

from database.progress_repository import (
    get_latest_snapshot
)

from database.timetable_repository import (
    get_timetable
)

from database.study_session_repository import (
    get_activity_records
)

from services.analytics_service import (
    get_current_date
)

from services.progress_history_service import (
    capture_progress_snapshot,
    generate_progress_history
)

from services.performance_service import (
    generate_performance_analysis
)


logger = logging.getLogger(__name__)


router = APIRouter(

    prefix="/students/{student_id}/progress",

    tags=["Historical Progress"]

)


# VALIDATE DATE RANGE

def validate_date_range(start_date, end_date):

    today = get_current_date()

    if end_date is None:

        end_date = today

    if start_date is None:

        start_date = end_date - timedelta(days=6)

    if start_date > end_date:

        raise HTTPException(

            status_code=400,

            detail="Start date cannot exceed end date"

        )

    if end_date > today:

        raise HTTPException(

            status_code=400,

            detail="End date cannot be in the future"

        )

    if (end_date - start_date).days > 365:

        raise HTTPException(

            status_code=400,

            detail="Date range cannot exceed 366 days"

        )

    return start_date, end_date


# MANUALLY CAPTURE TODAY'S SNAPSHOT

@router.post("/snapshot")
def create_snapshot(

    student_id: str,

    student: dict = Depends(
        require_student_owner
    )

):

    try:

        snapshot = capture_progress_snapshot(
            student
        )

        return {

            "status": "success",

            "message":
                "Daily progress snapshot saved",

            "snapshot": snapshot

        }

    except Exception as e:

        logger.error(

            "Snapshot creation failed: %s",

            type(e).__name__

        )

        raise HTTPException(

            status_code=500,

            detail="Unable to save progress snapshot"

        ) from e


# GET LATEST SNAPSHOT

@router.get("/latest")
def retrieve_latest_snapshot(

    student_id: str,

    student: dict = Depends(
        require_student_owner
    )

):

    snapshot = get_latest_snapshot(

        str(student["_id"]),

        student["user_id"]

    )

    if snapshot is None:

        raise HTTPException(

            status_code=404,

            detail="No progress snapshots available"

        )

    return {

        "status": "success",

        "snapshot": snapshot

    }


# GET HISTORICAL PROGRESS

@router.get("/history")
def retrieve_progress_history(

    student_id: str,

    start_date: Optional[date] = None,

    end_date: Optional[date] = None,

    student: dict = Depends(
        require_student_owner
    )

):

    start_date, end_date = validate_date_range(

        start_date,

        end_date

    )

    return generate_progress_history(

        str(student["_id"]),

        student["user_id"],

        start_date,

        end_date

    )


# GET PLANNED VS ACTUAL PERFORMANCE

@router.get("/performance/{timetable_id}")
def retrieve_performance(

    student_id: str,

    timetable_id: str,

    start_date: Optional[date] = None,

    end_date: Optional[date] = None,

    student: dict = Depends(
        require_student_owner
    )

):

    start_date, end_date = validate_date_range(

        start_date,

        end_date

    )

    try:

        timetable = get_timetable(

            str(student["_id"]),

            timetable_id

        )

    except ValueError as e:

        raise HTTPException(

            status_code=400,

            detail=str(e)

        ) from e

    if timetable is None:

        raise HTTPException(

            status_code=404,

            detail="Timetable not found"

        )

    sessions = get_activity_records(

        str(student["_id"]),

        student["user_id"]

    )

    try:

        return generate_performance_analysis(

            timetable,

            sessions,

            start_date,

            end_date

        )

    except ValueError as e:

        raise HTTPException(

            status_code=400,

            detail=str(e)

        ) from e
