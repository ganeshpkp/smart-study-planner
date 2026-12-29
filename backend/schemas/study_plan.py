
from pydantic import BaseModel, Field
from datetime import date
from .student import StudentProfile
from .subject import Subject


class DailyAvailability(BaseModel):

    monday: float = Field(ge=0, le=24)

    tuesday: float = Field(ge=0, le=24)

    wednesday: float = Field(ge=0, le=24)

    thursday: float = Field(ge=0, le=24)

    friday: float = Field(ge=0, le=24)

    saturday: float = Field(ge=0, le=24)

    sunday: float = Field(ge=0, le=24)


class StudyPreferences(BaseModel):

    daily_availability: DailyAvailability

    session_duration: int = Field(
        default=60, ge=15, le=180
    )

    break_duration: int = Field(
        default=10, ge=0, le=60
    )

    start_date: date = Field(
        default_factory=date.today
    )


class DynamicStudyPlanRequest(BaseModel):

    student: StudentProfile

    subjects: list[Subject] = Field(
        min_length=1
    )

    preferences: StudyPreferences
