
import os
import jwt

from pathlib import Path
from uuid import uuid4

from datetime import (
    datetime,
    timedelta,
    timezone
)

from dotenv import load_dotenv

from pwdlib import PasswordHash


# Load environment variables

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")


JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY")

JWT_ALGORITHM = os.getenv(
    "JWT_ALGORITHM",
    "HS256"
)

JWT_ACCESS_TOKEN_EXPIRE_MINUTES = int(
    os.getenv(
        "JWT_ACCESS_TOKEN_EXPIRE_MINUTES",
        "60"
    )
)


if not JWT_SECRET_KEY or len(JWT_SECRET_KEY) < 64:

    raise ValueError(
        "Missing or invalid JWT secret key"
    )


if JWT_ALGORITHM != "HS256":

    raise ValueError("Unsupported JWT algorithm")


if JWT_ACCESS_TOKEN_EXPIRE_MINUTES <= 0:

    raise ValueError("Invalid token expiration")


# Initialize password hashing

password_hasher = PasswordHash.recommended()


# ==========================================
# HASH PASSWORD
# ==========================================

def hash_password(password: str) -> str:

    return password_hasher.hash(password)


# ==========================================
# VERIFY PASSWORD
# ==========================================

def verify_password(
    plain_password: str,
    hashed_password: str
) -> bool:

    return password_hasher.verify(
        plain_password,
        hashed_password
    )


# ==========================================
# CREATE JWT ACCESS TOKEN
# ==========================================

def create_access_token(user_id: str) -> str:

    now = datetime.now(timezone.utc)

    expire = now + timedelta(
        minutes=JWT_ACCESS_TOKEN_EXPIRE_MINUTES
    )

    payload = {

        "sub": str(user_id),

        "iat": now,

        "exp": expire,

        "jti": str(uuid4()),

        "type": "access"

    }

    token = jwt.encode(

        payload,

        JWT_SECRET_KEY,

        algorithm=JWT_ALGORITHM

    )

    return token


# ==========================================
# DECODE AND VALIDATE JWT TOKEN
# ==========================================

def decode_access_token(token: str):

    try:

        payload = jwt.decode(

            token,

            JWT_SECRET_KEY,

            algorithms=[JWT_ALGORITHM],

            options={
                "require": [
                    "sub",
                    "iat",
                    "exp",
                    "jti",
                    "type"
                ]
            }

        )

        if payload.get("type") != "access":

            raise ValueError("Invalid token type")

        if not payload.get("sub"):

            raise ValueError("Invalid token subject")

        return payload

    except jwt.ExpiredSignatureError as e:

        raise ValueError(
            "Access token has expired"
        ) from e

    except jwt.InvalidTokenError as e:

        raise ValueError(
            "Invalid access token"
        ) from e

if __name__ == "__main__":

    from getpass import getpass

    try:

        password = getpass(
            "Enter a test password: "
        )

        if len(password) < 12:

            raise ValueError(
                "Use at least 12 characters"
            )

        hashed = hash_password(password)

        print("\nPassword hashed successfully!")

        verified = verify_password(
            password,
            hashed
        )

        print(
            "Correct password verification:",
            verified
        )

        wrong_password = verify_password(
            password + "wrong",
            hashed
        )

        print(
            "Incorrect password verification:",
            wrong_password
        )

        user_id = input(
            "\nEnter a fictional test user ID: "
        ).strip()

        if not user_id:

            raise ValueError("User ID cannot be empty")

        token = create_access_token(user_id)

        print("\nJWT token generated successfully!")

        decoded = decode_access_token(token)

        print("Decoded user ID:", decoded["sub"])

        print(
            "Token type:",
            decoded["type"]
        )

        print(
            "Token expiration:",
            datetime.fromtimestamp(
                decoded["exp"],
                tz=timezone.utc
            )
        )

        print("\nAuthentication foundation is working!")

    except Exception as e:

        print("\nError:", type(e).__name__)

        print(str(e))
