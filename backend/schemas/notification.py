
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StrictBool
)


class EmailVerificationRequest(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True
    )

    token: str = Field(
        min_length=20,
        max_length=200
    )


class EmailPreferencesUpdate(BaseModel):

    model_config = ConfigDict(
        extra="forbid"
    )

    email_notifications_enabled: StrictBool
