
from typing import Literal

from pydantic import (
    BaseModel,
    Field,
    ConfigDict,
    model_validator
)


class StudentPreferences(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        allow_inf_nan=False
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
    ] = Field(default_factory=dict)

    session_minutes: int = Field(
        default=60,
        ge=15,
        le=180
    )

    break_minutes: int = Field(
        default=10,
        ge=0,
        le=60
    )

    revision_minutes: int = Field(
        default=30,
        ge=0,
        le=180
    )

    preferred_study_time: Literal[
        "morning",
        "afternoon",
        "evening",
        "night",
        "flexible"
    ] = "flexible"

    learning_style: Literal[
        "visual",
        "reading",
        "practice",
        "mixed"
    ] = "mixed"

    adaptive_scheduling: bool = True

    exam_reminders: bool = True

    daily_reminders: bool = True

    reminder_days: list[int] = Field(
        default_factory=lambda: [1, 3, 7],
        max_length=30
    )

    theme: Literal[
        "light",
        "dark",
        "system"
    ] = "system"

    @model_validator(mode="after")
    def validate_preferences(self):

        for day, hours in self.daily_availability.items():

            if not 0 <= hours <= 24:

                raise ValueError(
                    f"Invalid study hours for {day}"
                )

        if self.revision_minutes > self.session_minutes:

            raise ValueError(
                "Revision duration cannot exceed "
                "session duration"
            )

        for days in self.reminder_days:

            if not 0 <= days <= 365:

                raise ValueError(
                    "Reminder days must be between 0 and 365"
                )

        self.reminder_days = sorted(
            set(self.reminder_days)
        )

        return self
