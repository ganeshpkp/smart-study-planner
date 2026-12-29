
import os
from pathlib import Path

import requests
from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parents[1]

load_dotenv(BASE_DIR / ".env")

BREVO_API_URL = "https://api.brevo.com/v3/smtp/email"


def send_email(
    recipient_email: str,
    recipient_name: str,
    subject: str,
    html_content: str,
    text_content: str = "",
) -> dict:

    enabled = os.getenv(
        "EMAIL_NOTIFICATIONS_ENABLED", "false"
    ).lower() == "true"

    if not enabled:
        return {
            "status": "disabled",
            "message": "Email notifications are disabled."
        }

    api_key = os.getenv("BREVO_API_KEY")
    sender_name = os.getenv(
        "EMAIL_SENDER_NAME", "StudyFlow AI"
    )
    sender_email = os.getenv("EMAIL_SENDER_ADDRESS")

    if not api_key:
        raise RuntimeError("BREVO_API_KEY is missing.")

    if not sender_email:
        raise RuntimeError("EMAIL_SENDER_ADDRESS is missing.")

    if not recipient_email or "@" not in recipient_email:
        raise ValueError("Invalid recipient email.")

    headers = {
        "accept": "application/json",
        "api-key": api_key,
        "content-type": "application/json"
    }

    payload = {
        "sender": {
            "name": sender_name,
            "email": sender_email
        },
        "to": [
            {
                "email": recipient_email,
                "name": recipient_name
            }
        ],
        "subject": subject,
        "htmlContent": html_content
    }

    if text_content:
        payload["textContent"] = text_content

    try:
        response = requests.post(
            BREVO_API_URL,
            headers=headers,
            json=payload,
            timeout=30
        )

    except requests.Timeout:
        return {
            "status": "unknown",
            "message": "Email request timed out. Delivery is uncertain."
        }

    except requests.RequestException:
        return {
            "status": "failed",
            "message": "Unable to connect to the email service."
        }

    if response.status_code == 201:
        try:
            result = response.json()
        except ValueError:
            result = {}

        return {
            "status": "accepted",
            "message": "Email accepted by Brevo.",
            "message_id": result.get("messageId")
        }

    return {
    "status": (
        "unknown"
        if response.status_code >= 500
        else "failed"
    ),
    "status_code": response.status_code,
    "message": "Email provider returned an error.",
    "error_details": response.text
}
