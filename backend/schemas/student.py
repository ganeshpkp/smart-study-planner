
from pydantic import BaseModel, Field
from typing import Optional


class StudentProfile(BaseModel):

    full_name: str = Field(min_length=1)

    college: Optional[str] = None

    course: Optional[str] = None

    branch: Optional[str] = None

    semester: Optional[str] = None

    academic_year: Optional[str] = None
