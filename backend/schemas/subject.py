
from pydantic import BaseModel, Field
from typing import Optional
from datetime import date
from uuid import uuid4


# Individual syllabus topic
class Topic(BaseModel):

    topic_id: str = Field(
        default_factory=lambda: str(uuid4())
    )

    topic_name: str = Field(min_length=1)
    subtopics: list[str] = Field(default_factory=list)

    difficulty: Optional[int] = Field(
        default=None, ge=1, le=5
    )

    completion: float = Field(
        default=0, ge=0, le=100
    )

    estimated_hours: Optional[float] = Field(
        default=None, gt=0
    )


# Syllabus module
class Module(BaseModel):

    module_id: str = Field(
        default_factory=lambda: str(uuid4())
    )

    module_name: str = Field(min_length=1)

    topics: list[Topic] = Field(
        default_factory=list
    )


# Complete subject information
class Subject(BaseModel):

    subject_id: str = Field(
        default_factory=lambda: str(uuid4())
    )

    subject_name: str = Field(min_length=1)

    subject_code: Optional[str] = None

    syllabus_text: Optional[str] = None

    modules: list[Module] = Field(
        default_factory=list
    )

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
