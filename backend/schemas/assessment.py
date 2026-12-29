
from typing import Literal, Optional

from pydantic import BaseModel, Field, ConfigDict


class NotesRequest(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True
    )

    topic: str = Field(
        min_length=2,
        max_length=500
    )

    subject_id: Optional[str] = None

    document_id: Optional[str] = None

    notes_type: Literal[
        "summary",
        "detailed",
        "revision",
        "exam"
    ] = "detailed"


class QuizRequest(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True
    )

    topic: str = Field(
        min_length=2,
        max_length=500
    )

    subject_id: Optional[str] = None

    document_id: Optional[str] = None

    number_of_questions: int = Field(
        default=5,
        ge=1,
        le=20
    )

    difficulty: Literal[
        "easy",
        "medium",
        "hard"
    ] = "medium"


class QuizQuestion(BaseModel):

    question: str = Field(
        min_length=1,
        max_length=2000
    )

    options: list[str] = Field(
        min_length=4,
        max_length=4
    )

    correct_option: int = Field(
        ge=0,
        le=3
    )

    explanation: str = Field(
        min_length=1
    )

    topic: str = Field(
        min_length=1
    )


class GeneratedQuiz(BaseModel):

    questions: list[QuizQuestion] = Field(
        min_length=1,
        max_length=20
    )


class QuizSubmission(BaseModel):

    model_config = ConfigDict(
        extra="forbid"
    )

    answers: list[
        Optional[Literal[0, 1, 2, 3]]
    ] = Field(
        min_length=1,
        max_length=20
    )
