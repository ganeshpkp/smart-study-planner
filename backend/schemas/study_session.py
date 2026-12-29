
from datetime import date
from typing import Optional, Literal

from pydantic import BaseModel, Field, ConfigDict


class StudySessionCreate(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True
    )

    subject_id: str = Field(
        min_length=1,
        max_length=100
    )

    topic_id: Optional[str] = Field(
        default=None,
        min_length=1,
        max_length=100
    )

    study_date: date

    duration_minutes: int = Field(
        ge=1,
        le=1440
    )

    session_type: Literal[
        "study",
        "revision",
        "practice",
        "mock_test"
    ] = "study"

    notes: Optional[str] = Field(
        default=None,
        max_length=2000
    )
