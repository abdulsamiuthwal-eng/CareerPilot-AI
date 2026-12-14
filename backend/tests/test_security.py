from fastapi import HTTPException
import pytest

from app.core.security import (
    create_access_token,
    create_password_reset_token,
    create_refresh_token,
    create_verification_token,
    decode_token,
    generate_token,
    hash_password,
    is_common_password,
    validate_password_strength,
    verify_password,
)


def test_password_hashing_and_verification() -> None:
    raw = "StrongPass!2026"
    hashed = hash_password(raw)
    assert hashed != raw
    assert verify_password(raw, hashed) is True
    assert verify_password("WrongPass!2026", hashed) is False


@pytest.mark.parametrize(
    ("password", "expected_ok", "fragment"),
    [
        ("Short1!", False, "8 characters"),
        ("alllowercase1!", False, "uppercase"),
        ("ALLUPPERCASE1!", False, "lowercase"),
        ("NoDigitsHere!", False, "number"),
        ("NoSpecial123", False, "special character"),
        ("ValidPass123!", True, ""),
    ],
)
def test_validate_password_strength(password: str, expected_ok: bool, fragment: str) -> None:
    ok, msg = validate_password_strength(password)
    assert ok is expected_ok
    if fragment:
        assert fragment in msg


def test_is_common_password_case_insensitive() -> None:
    assert is_common_password("PASSWORD123") is True
    assert is_common_password("Admin123") is True
    assert is_common_password("Unique#Phrase99") is False


def test_generate_token_uniqueness_and_length() -> None:
    t1 = generate_token()
    t2 = generate_token()
    assert t1 != t2
    assert len(t1) >= 32


def test_access_and_refresh_token_roundtrip() -> None:
    access = create_access_token("user-42", extra_claims={"role": "admin"})
    payload = decode_token(access, expected_type="access")
    assert payload["sub"] == "user-42"
    assert payload["role"] == "admin"
    assert payload["type"] == "access"

    refresh, jti = create_refresh_token("user-42")
    refresh_payload = decode_token(refresh, expected_type="refresh")
    assert refresh_payload["sub"] == "user-42"
    assert refresh_payload["jti"] == jti


def test_decode_token_rejects_wrong_type_or_garbage() -> None:
    access = create_access_token("user-42")
    with pytest.raises(HTTPException) as wrong_type:
        decode_token(access, expected_type="refresh")
    assert wrong_type.value.status_code == 401

    with pytest.raises(HTTPException) as bad_token:
        decode_token("not.a.valid.jwt")
    assert bad_token.value.status_code == 401


def test_verification_and_reset_tokens() -> None:
    verify_tok = create_verification_token("sami@example.com")
    verify_payload = decode_token(verify_tok, expected_type="email_verification")
    assert verify_payload["sub"] == "sami@example.com"

    reset_tok = create_password_reset_token("user-99")
    reset_payload = decode_token(reset_tok, expected_type="password_reset")
    assert reset_payload["sub"] == "user-99"
