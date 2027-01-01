
from fastapi import (
    APIRouter,
    HTTPException,
    Depends,
    status
)
from fastapi import Request
from core.rate_limiter import limiter
from fastapi.security import OAuth2PasswordRequestForm

from pydantic import EmailStr, TypeAdapter, ValidationError

from pymongo.errors import DuplicateKeyError

from schemas.auth import (
    UserRegister,
    TokenResponse
)

from core.security import (
    hash_password,
    verify_password,
    create_access_token,
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES
)

from core.dependencies import get_current_user

from database.user_repository import (
    create_user,
    get_user_by_email
)


router = APIRouter(

    prefix="/auth",

    tags=["Authentication"]

)


# Dummy hash reduces timing differences
# between existing and nonexistent accounts.

DUMMY_HASH = hash_password(
    "dummy-password-not-for-login"
)


# ==========================================
# REGISTER USER
# ==========================================


# ==========================================
# REGISTER USER
# ==========================================

@router.post("/register", status_code=201)
@limiter.limit("3/minute")
def register(request: Request, payload: UserRegister):

    full_name = payload.full_name.strip()

    if not full_name:

        raise HTTPException(
            status_code=400,
            detail="Full name cannot be empty"
        )

    password_hash = hash_password(
        payload.password
    )

    try:

        user = create_user(
            full_name=full_name,
            email=str(payload.email),
            password_hash=password_hash
        )

    except DuplicateKeyError as e:

        raise HTTPException(
            status_code=409,
            detail="Email is already registered"
        ) from e

    return {
        "status": "success",
        "message": "Account created successfully",
        "user": user
    }



# ==========================================
# LOGIN USER
# ==========================================

@router.post("/login", response_model=TokenResponse)
@limiter.limit("5/minute")
def login(
    request: Request,
    form_data: OAuth2PasswordRequestForm = Depends()
):

    invalid_credentials = HTTPException(

        status_code=status.HTTP_401_UNAUTHORIZED,

        detail="Invalid email or password",

        headers={
            "WWW-Authenticate": "Bearer"
        }

    )

    if not 1 <= len(form_data.password) <= 128:

        raise invalid_credentials

    try:

        email = TypeAdapter(EmailStr).validate_python(
            form_data.username
        )

    except ValidationError as e:

        raise invalid_credentials from e

    user = get_user_by_email(str(email))

    stored_hash = (

        user["password_hash"]

        if user is not None

        else DUMMY_HASH

    )

    password_valid = verify_password(

        form_data.password,

        stored_hash

    )

    if user is None or not password_valid:

        raise invalid_credentials

    if not user.get("is_active", False):

        raise invalid_credentials

    access_token = create_access_token(

        str(user["_id"])

    )

    return {

        "access_token": access_token,

        "token_type": "bearer",

        "expires_in":
            JWT_ACCESS_TOKEN_EXPIRE_MINUTES * 60

    }


# ==========================================
# GET CURRENT USER
# ==========================================

@router.get("/me")
def get_my_account(

    current_user: dict = Depends(get_current_user)

):

    return {

        "status": "success",

        "user": current_user

    }
