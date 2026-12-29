
from datetime import date
from typing import Literal

from pydantic import BaseModel, Field, ConfigDict


class DatabaseTimetableRequest(BaseModel):

    model_config = ConfigDict(
        allow_inf_nan=False,
        extra="forbid"
    )

    daily_availability: dict[
        Literal[
            "monday",
            "tuesday",
            "wednesday",
            "thursday",
            "friday",
            "saturday",
            "sunday"
        ],
        float
    ]

    start_date: date

    end_date: date

    session_minutes: int = Field(
        default=60, ge=1, le=180
    )

    revision_minutes: int = Field(
        default=30, ge=0, le=180
    )
