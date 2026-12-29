
from pydantic import BaseModel, Field, ConfigDict


class SyllabusRequest(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True
    )

    subject_name: str = Field(
        min_length=1,
        max_length=200
    )

    syllabus_text: str = Field(
        min_length=10,
        max_length=50000
    )
