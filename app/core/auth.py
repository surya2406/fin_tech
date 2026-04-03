"""In-memory token helpers with user-bound security."""

import hmac
import hashlib
import json
from base64 import urlsafe_b64encode, urlsafe_b64decode
from secrets import token_urlsafe

# Secret key for signing tokens (in production, use environment variable)
_SECRET_KEY = token_urlsafe(32)


def issue_access_token(user_id: int) -> str:
    """Create a signed bearer token bound to a specific user.
    
    Token format: payload.signature
    This prevents token forgery and ensures tokens are user-specific.
    """
    payload = {"user_id": user_id}
    payload_json = json.dumps(payload)
    payload_b64 = urlsafe_b64encode(payload_json.encode()).decode()
    
    signature = hmac.new(
        _SECRET_KEY.encode(),
        payload_b64.encode(),
        hashlib.sha256
    ).digest()
    signature_b64 = urlsafe_b64encode(signature).decode()
    
    token = f"{payload_b64}.{signature_b64}"
    return token


def resolve_user_id_from_token(token: str) -> int | None:
    """Verify and extract user_id from a signed bearer token.
    
    Returns user_id only if:
    1. Token has valid format (payload.signature)
    2. Signature is valid (hasn't been tampered with)
    
    The HMAC-SHA256 signature prevents token forgery and ensures
    tokens are cryptographically bound to their user and cannot be
    modified or counterfeited without the secret key.
    """
    if not token:
        return None

    try:
        parts = token.split(".")
        if len(parts) != 2:
            return None

        payload_b64, signature_b64 = parts

        # Verify signature
        expected_signature = hmac.new(
            _SECRET_KEY.encode(),
            payload_b64.encode(),
            hashlib.sha256
        ).digest()
        expected_signature_b64 = urlsafe_b64encode(expected_signature).decode()

        if not hmac.compare_digest(signature_b64, expected_signature_b64):
            return None

        # Extract user_id
        payload_json = urlsafe_b64decode(payload_b64).decode()
        payload = json.loads(payload_json)
        return payload.get("user_id")
    except (ValueError, UnicodeDecodeError, json.JSONDecodeError):
        return None
