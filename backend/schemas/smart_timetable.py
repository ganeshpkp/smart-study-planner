
from datetime import date
from pydantic import BaseModel, Field, ConfigDict
from typing import Literal


class TimetableTopic(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True,
        allow_inf_nan=False
    )

    topic_name: str = Field(min_length=1)

    completion: float = Field(
        default=0, ge=0, le=100
    )

    difficulty: int = Field(ge=1, le=5)

    estimated_hours: float = Field(
        gt=0, le=500
    )


class TimetableModule(BaseModel):

    module_name: str = Field(min_length=1)

    topics: list[TimetableTopic] = Field(
        min_length=1
    )


class TimetableSubject(BaseModel):

    model_config = ConfigDict(
        allow_inf_nan=False
    )

    subject_name: str = Field(min_length=1)

    attendance: float = Field(ge=0, le=100)

    previous_marks: float = Field(ge=0, le=100)

    study_hours: float = Field(ge=0, le=24)

    difficulty: int = Field(ge=1, le=5)

    exam_date: date

    modules: list[TimetableModule] = Field(
        min_length=1
    )


class SmartTimetableRequest(BaseModel):

    model_config = ConfigDict(
        allow_inf_nan=False
    )

    subjects: list[TimetableSubject] = Field(
        min_length=1, max_length=50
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
