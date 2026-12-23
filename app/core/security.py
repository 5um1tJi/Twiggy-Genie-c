
import base64
import hashlib
import hmac
import json
import os
import secrets
import time
from pathlib import Path
from dotenv import load_dotenv

# --------------------------------------------------
# Configuration
# --------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")
TOKEN_SECRET = os.getenv("TWIGGY_SECRET_KEY")

if not TOKEN_SECRET:
    raise RuntimeError(
        "TWIGGY_SECRET_KEY environment variable is missing."
    )

TOKEN_SECRET = TOKEN_SECRET.encode("utf-8")

TOKEN_LIFETIME_SECONDS = 60 * 60 * 24  # 24 hours


# --------------------------------------------------
# Password hashing
# --------------------------------------------------

def hash_password(password: str) -> str:
    """Hash a password using PBKDF2-HMAC-SHA256."""

    if not password:
        raise ValueError("Password cannot be empty.")

    salt = secrets.token_bytes(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        600_000,
    )

    return (
        base64.urlsafe_b64encode(salt).decode("utf-8")
        + "."
        + base64.urlsafe_b64encode(password_hash).decode("utf-8")
    )


def verify_password(password: str, stored_hash: str) -> bool:
    """Verify a password against its stored hash."""

    try:
        salt_text, hash_text = stored_hash.split(".")

        salt = base64.urlsafe_b64decode(salt_text)
        expected_hash = base64.urlsafe_b64decode(hash_text)

        actual_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt,
            600_000,
        )

        return hmac.compare_digest(actual_hash, expected_hash)

    except (ValueError, TypeError):
        return False


# --------------------------------------------------
# Bearer token generation
# --------------------------------------------------

def create_access_token(user_id: str) -> str:
    """Create a signed token for a user."""

    payload = {
        "sub": user_id,
        "exp": int(time.time()) + TOKEN_LIFETIME_SECONDS,
    }

    payload_bytes = json.dumps(
        payload,
        separators=(",", ":"),
    ).encode("utf-8")

    encoded_payload = base64.urlsafe_b64encode(
        payload_bytes
    ).rstrip(b"=").decode("utf-8")

    signature = hmac.new(
        TOKEN_SECRET,
        encoded_payload.encode("utf-8"),
        hashlib.sha256,
    ).digest()

    encoded_signature = base64.urlsafe_b64encode(
        signature
    ).rstrip(b"=").decode("utf-8")

    return f"{encoded_payload}.{encoded_signature}"


# --------------------------------------------------
# Bearer token verification
# --------------------------------------------------

def verify_access_token(token: str) -> str | None:
    """
    Verify a signed token.

    Returns the user ID if valid.
    Returns None if invalid or expired.
    """

    try:
        encoded_payload, encoded_signature = token.split(".")

        expected_signature = hmac.new(
            TOKEN_SECRET,
            encoded_payload.encode("utf-8"),
            hashlib.sha256,
        ).digest()

        actual_signature = base64.urlsafe_b64decode(
            encoded_signature + "=" * (-len(encoded_signature) % 4)
        )

        if not hmac.compare_digest(
            expected_signature,
            actual_signature,
        ):
            return None

        payload_bytes = base64.urlsafe_b64decode(
            encoded_payload + "=" * (-len(encoded_payload) % 4)
        )

        payload = json.loads(payload_bytes)

        if payload["exp"] <= int(time.time()):
            return None

        return payload["sub"]

    except (ValueError, KeyError, TypeError, json.JSONDecodeError):
        return None
