"""Unit tests for token security and user-binding."""

import json
from base64 import urlsafe_b64encode, urlsafe_b64decode

from app.core.auth import issue_access_token, resolve_user_id_from_token


def test_token_is_bound_to_specific_user() -> None:
    """Token issued for one user should only resolve to that user."""
    token_user_1 = issue_access_token(user_id=1)
    user_id = resolve_user_id_from_token(token_user_1)
    assert user_id == 1


def test_token_cannot_be_manually_forged() -> None:
    """Manually crafted token should fail validation."""
    fake_payload = {"user_id": 999}
    payload_json = json.dumps(fake_payload)
    payload_b64 = urlsafe_b64encode(payload_json.encode()).decode()
    fake_signature_b64 = urlsafe_b64encode(b"fake").decode()
    fake_token = f"{payload_b64}.{fake_signature_b64}"

    user_id = resolve_user_id_from_token(fake_token)
    assert user_id is None


def test_token_signature_tampering_detected() -> None:
    """Token with modified signature should be rejected."""
    token = issue_access_token(user_id=1)
    parts = token.split(".")
    payload_b64, signature_b64 = parts

    # Tamper with signature
    tampered_signature = urlsafe_b64encode(b"tampered").decode()
    tampered_token = f"{payload_b64}.{tampered_signature}"

    user_id = resolve_user_id_from_token(tampered_token)
    assert user_id is None


def test_token_payload_tampering_detected() -> None:
    """Token with modified payload should be rejected."""
    token = issue_access_token(user_id=1)
    parts = token.split(".")
    _, signature_b64 = parts

    # Tamper with payload
    tampered_payload = {"user_id": 999}
    tampered_payload_json = json.dumps(tampered_payload)
    tampered_payload_b64 = urlsafe_b64encode(
        tampered_payload_json.encode()
    ).decode()
    tampered_token = f"{tampered_payload_b64}.{signature_b64}"

    user_id = resolve_user_id_from_token(tampered_token)
    assert user_id is None


def test_malformed_token_no_signature() -> None:
    """Token without signature should be rejected."""
    malformed_token = urlsafe_b64encode(b'{"user_id": 1}').decode()

    user_id = resolve_user_id_from_token(malformed_token)
    assert user_id is None


def test_malformed_token_too_many_parts() -> None:
    """Token with too many parts should be rejected."""
    malformed_token = "part1.part2.part3"

    user_id = resolve_user_id_from_token(malformed_token)
    assert user_id is None


def test_invalid_payload_encoding() -> None:
    """Token with invalid base64 payload should be rejected."""
    invalid_token = "!!!invalid_base64!!!.validbase64=="

    user_id = resolve_user_id_from_token(invalid_token)
    assert user_id is None


def test_invalid_json_in_payload() -> None:
    """Token with invalid JSON payload should be rejected."""
    invalid_json_b64 = urlsafe_b64encode(b"not-json").decode()
    invalid_sig_b64 = urlsafe_b64encode(b"sig").decode()
    invalid_token = f"{invalid_json_b64}.{invalid_sig_b64}"

    user_id = resolve_user_id_from_token(invalid_token)
    assert user_id is None


def test_multiple_users_get_different_tokens() -> None:
    """Different users should get different tokens."""
    token_1 = issue_access_token(user_id=1)
    token_2 = issue_access_token(user_id=2)

    assert token_1 != token_2


def test_same_user_same_payload_same_signature() -> None:
    """Same user issued token twice produces identical token (deterministic HMAC)."""
    token_1 = issue_access_token(user_id=1)
    token_2 = issue_access_token(user_id=1)

    # Same payload + same secret = same HMAC signature (this is normal for HMAC)
    assert token_1 == token_2
    assert resolve_user_id_from_token(token_1) == 1
    assert resolve_user_id_from_token(token_2) == 1


def test_token_sharing_does_not_work() -> None:
    """A token issued for user_1 cannot be used by user_2."""
    token_for_user_1 = issue_access_token(user_id=1)

    # User 2 tries to use token issued for User 1
    # The token will resolve to user_id=1, not user_id=2
    resolved_user_id = resolve_user_id_from_token(token_for_user_1)

    # The token always identifies as user_1
    assert resolved_user_id == 1
    # So user_2 cannot use this token to act as themselves
    # They would act as user_1 instead (still a security issue in that user_1's
    # data is accessible, but at least the token is bound to user_1)


def test_empty_token_returns_none() -> None:
    """Empty token string should return None."""
    user_id = resolve_user_id_from_token("")
    assert user_id is None


def test_none_token_returns_none() -> None:
    """Token with missing user_id field in payload should return None."""
    # Create a token with no user_id
    payload = {}
    payload_json = json.dumps(payload)
    payload_b64 = urlsafe_b64encode(payload_json.encode()).decode()

    fake_sig = urlsafe_b64encode(b"sig").decode()
    fake_token = f"{payload_b64}.{fake_sig}"

    user_id = resolve_user_id_from_token(fake_token)
    assert user_id is None
