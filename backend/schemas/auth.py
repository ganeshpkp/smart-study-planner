
from pydantic import (
    BaseModel,
    Field,
    EmailStr,
    ConfigDict
)


class UserRegister(BaseModel):

    model_config = ConfigDict(
        extra="forbid"
    )

    full_name: str = Field(
        min_length=1,
        max_length=150
    )

    email: EmailStr

    password: str = Field(
        min_length=12,
        max_length=128
    )


class UserLogin(BaseModel):

    email: EmailStr

    password: str = Field(
        min_length=1,
        max_length=128
    )


class TokenResponse(BaseModel):

    access_token: str

    token_type: str = "bearer"

    expires_in: int
