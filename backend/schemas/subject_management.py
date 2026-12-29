
from datetime import date
from typing import Optional

from pydantic import BaseModel, Field, ConfigDict

from schemas.subject import Module


class SubjectUpdate(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True,
        allow_inf_nan=False,
        extra="forbid"
    )

    subject_name: Optional[str] = Field(
        default=None, min_length=1
    )

    subject_code: Optional[str] = None

    attendance: Optional[float] = Field(
        default=None, ge=0, le=100
    )

    previous_marks: Optional[float] = Field(
        default=None, ge=0, le=100
    )

    study_hours: Optional[float] = Field(
        default=None, ge=0, le=168
    )

    difficulty: Optional[int] = Field(
        default=None, ge=1, le=5
    )

    exam_date: Optional[date] = None


class SyllabusUpdate(BaseModel):

    syllabus_text: Optional[str] = None

    modules: list[Module] = Field(
        min_length=1
    )


class TopicCompletionUpdate(BaseModel):

    model_config = ConfigDict(
        allow_inf_nan=False
    )

    completion: float = Field(
        ge=0, le=100
    )
