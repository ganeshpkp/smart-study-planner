
from pydantic import BaseModel, Field, ConfigDict
from typing import Optional


class DocumentCreate(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid"
    )

    title: str = Field(
        min_length=1,
        max_length=200
    )

    subject_id: Optional[str] = None

    text: str = Field(
        min_length=20,
        max_length=50000
    )


class ChatRequest(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid"
    )

    question: str = Field(
        min_length=2,
        max_length=2000
    )

    subject_id: Optional[str] = None

    document_id: Optional[str] = None

    top_k: int = Field(
        default=5,
        ge=1,
        le=10
    )
