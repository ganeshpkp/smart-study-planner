
from html import escape

from services.email_service import send_email

from database.email_verification_repository import (
    create_verification_token,
    verify_email_token,
    get_email_preferences
)


def request_email_verification(user_id):

    result = create_verification_token(
        user_id
    )

    if result["status"] != "created":
        return result

    token = result["token"]

    name = escape(
        result["full_name"]
    )

    expiry = result["expires_in_minutes"]

    html_content = f"""
    <!DOCTYPE html>
    <html>
    <body style="
        background:#f1f5f9;
        font-family:Arial,sans-serif;
        padding:25px;
        color:#1e293b;
    ">

        <div style="
            max-width:600px;
            margin:auto;
            background:white;
            border-radius:12px;
            overflow:hidden;
        ">

            <div style="
                background:#4f46e5;
                color:white;
                padding:25px;
            ">
                <h1>StudyFlow AI</h1>
                <p>Email verification</p>
            </div>

            <div style="padding:25px;">

                <h2>Hello, {name}!</h2>

                <p>
                    Verify your email address to
                    receive personalized study
                    notifications.
                </p>

                <p>
                    Copy the verification token
                    below and paste it into your
                    StudyFlow AI settings.
                </p>

                <div style="
                    background:#eef2ff;
                    color:#4f46e5;
                    padding:20px;
                    border-radius:8px;
                    font-size:16px;
                    font-weight:bold;
                    overflow-wrap:anywhere;
                    word-break:break-all;
                ">
                    {escape(token)}
                </div>

                <p>
                    This token expires in
                    {expiry} minutes.
                </p>

                <p>
                    If you did not request this
                    verification, ignore this email.
                </p>

                <p>
                    Never share this token
                    with anyone.
                </p>

                <p>
                    Regards,<br>
                    StudyFlow AI
                </p>

            </div>

        </div>

    </body>
    </html>
    """

    text_content = (
        "StudyFlow AI Email Verification\n\n"
        f"Hello {result['full_name']},\n\n"
        f"Verification token: {token}\n\n"
        f"Expires in {expiry} minutes.\n"
        "Paste the token into your account settings.\n"
        "Do not share this token."
    )

    email_result = send_email(
        recipient_email=result["email"],
        recipient_name=result["full_name"],
        subject="StudyFlow AI - Verify your email",
        html_content=html_content,
        text_content=text_content
    )

    # Never return the verification token
    # or raw provider response to the API.

    return {
        "status": email_result.get(
            "status", "unknown"
        ),
        "message": (
            "Verification email accepted."
            if email_result.get("status")
            == "accepted"
            else "Email delivery could not be confirmed."
        ),
        "expires_in_minutes": expiry
    }


def confirm_email_verification(user_id, token):

    verified = verify_email_token(
        user_id,
        token.strip()
    )

    if not verified:

        raise ValueError(
            "Invalid, expired or already used "
            "verification token."
        )

    return {
        "status": "success",
        "message": "Email verified successfully.",
        "preferences": get_email_preferences(
            user_id
        )
    }
