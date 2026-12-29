from database.student_repository import get_owned_student
from fastapi import Depends, HTTPException, status

from fastapi.security import OAuth2PasswordBearer

from core.security import decode_access_token

from database.user_repository import get_public_user


oauth2_scheme = OAuth2PasswordBearer(

    tokenUrl="auth/login"

)


def get_current_user(
    token: str = Depends(oauth2_scheme)
):

    credentials_exception = HTTPException(

        status_code=status.HTTP_401_UNAUTHORIZED,

        detail="Invalid or expired access token",

        headers={
            "WWW-Authenticate": "Bearer"
        }

    )

    try:

        payload = decode_access_token(token)

        user_id = payload.get("sub")

        if not user_id:

            raise credentials_exception

    except ValueError as e:

        raise credentials_exception from e

    user = get_public_user(user_id)

    if user is None:

        raise credentials_exception

    if not user.get("is_active", False):

        raise HTTPException(

            status_code=403,

            detail="User account is inactive"

        )

    return user

# ==========================================
# VERIFY STUDENT PROFILE OWNERSHIP
# ==========================================

def require_student_owner(

    student_id: str,

    current_user: dict = Depends(get_current_user)

):

    try:

        student = get_owned_student(

            student_id,

            current_user["_id"]

        )

    except ValueError as e:

        raise HTTPException(

            status_code=400,

            detail="Invalid student ID"

        ) from e

    if student is None:

        raise HTTPException(

            status_code=404,

            detail="Student profile not found"

        )

    return student
