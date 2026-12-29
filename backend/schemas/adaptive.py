
from datetime import date
from typing import Optional

from pydantic import Field, ConfigDict

from schemas.timetable_request import (
    DatabaseTimetableRequest
)


class AdaptiveTimetableRequest(
    DatabaseTimetableRequest
):

    model_config = ConfigDict(
        extra="forbid",
        allow_inf_nan=False
    )

    previous_timetable_id: Optional[str] = None

    adapt_to_performance: bool = True

    include_today: bool = False

    lookback_days: int = Field(
        default=7,
        ge=1,
        le=30
    )
