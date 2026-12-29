
from pydantic import BaseModel, Field, ConfigDict
from typing import Optional

from schemas.subject import Subject


class StudentCreate(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True,
        allow_inf_nan=False
    )

    full_name: str = Field(
        min_length=1, max_length=150
    )

    college: str = Field(
        min_length=1, max_length=200
    )

    course: str = Field(
        min_length=1, max_length=100
    )

    branch: str = Field(
        min_length=1, max_length=100
    )

    semester: int = Field(
        ge=1, le=20
    )

    academic_year: Optional[str] = None

    weekly_available_hours: float = Field(
        default=0, ge=0, le=168
    )

    subjects: list[Subject] = Field(
        default_factory=list,
        max_length=50
    )
