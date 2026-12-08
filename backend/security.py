import os
import secrets

from dotenv import load_dotenv
from fastapi import Header, HTTPException

load_dotenv()

INTERNAL_API_KEY = os.getenv("INTERNAL_API_KEY")

if not INTERNAL_API_KEY:
    raise RuntimeError("INTERNAL_API_KEY is missing")


def verify_api_key(
    x_api_key: str = Header(default="")
):
    if not secrets.compare_digest(
        x_api_key.encode("utf-8"),
        INTERNAL_API_KEY.encode("utf-8")
    ):
        raise HTTPException(
            status_code=401,
            detail="Unauthorized API access"
        )
import hashlib
import hmac


def sign_session(session_id: str) -> str:
    return hmac.new(
        INTERNAL_API_KEY.encode("utf-8"),
        session_id.encode("utf-8"),
        hashlib.sha256
    ).hexdigest()


def verify_session(session_id: str, signature: str):
    expected_signature = sign_session(session_id)

    if not hmac.compare_digest(
        expected_signature.encode("utf-8"),
        signature.encode("utf-8")
    ):
        raise HTTPException(
            status_code=403,
            detail="Invalid customer session"
        )
def require_customer_session(
    x_session_id: str = Header(default=""),
    x_session_signature: str = Header(default="")
):
    if not x_session_id or not x_session_signature:
        raise HTTPException(
            status_code=403,
            detail="Customer session required"
        )

    verify_session(
        x_session_id,
        x_session_signature
    )

    return x_session_id


def validate_session_owner(requested_session, verified_session):
    if requested_session != verified_session:
        raise HTTPException(
            status_code=403,
            detail="Access denied"
        )