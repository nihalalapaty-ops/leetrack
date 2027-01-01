
from datetime import datetime, timedelta, timezone

import jwt
import pytest

from app.config import settings

from app.core.security import (
    create_access_token,
    decode_access_token,
    TokenValidationError,
)


def decode_payload(token):

    return jwt.decode(
        token,
        settings.JWT_SECRET_KEY.get_secret_value(),
        algorithms=[
            settings.JWT_ALGORITHM
        ],
    )


def make_payload():

    now = datetime.now(timezone.utc)

    return {
        "sub": "1",
        "iat": now,
        "exp": now + timedelta(minutes=30),
        "type": "access",
    }


def encode_payload(payload):

    return jwt.encode(
        payload,
        settings.JWT_SECRET_KEY.get_secret_value(),
        algorithm=settings.JWT_ALGORITHM,
    )


def test_create_access_token():

    token = create_access_token(1)

    assert isinstance(token, str)

    assert len(token.split(".")) == 3


def test_decode_access_token():

    token = create_access_token(1)

    assert decode_access_token(token) == 1


def test_token_subject():

    token = create_access_token(25)

    payload = decode_payload(token)

    assert payload["sub"] == "25"


def test_token_expiration():

    token = create_access_token(1)

    payload = decode_payload(token)

    expected_seconds = (
        settings.ACCESS_TOKEN_EXPIRE_MINUTES
        * 60
    )

    assert (
        payload["exp"] - payload["iat"]
        == expected_seconds
    )


def test_expired_token():

    token = create_access_token(
        user_id=1,
        expires_delta=timedelta(minutes=-1),
    )

    with pytest.raises(TokenValidationError):

        decode_access_token(token)


def test_invalid_signature():

    token = jwt.encode(
        make_payload(),
        "different-test-signing-key-123456789",
        algorithm="HS256",
    )

    with pytest.raises(TokenValidationError):

        decode_access_token(token)


def test_malformed_token():

    with pytest.raises(TokenValidationError):

        decode_access_token(
            "invalid.jwt.token"
        )


def test_missing_required_claim():

    payload = make_payload()

    del payload["exp"]

    token = encode_payload(payload)

    with pytest.raises(TokenValidationError):

        decode_access_token(token)


def test_invalid_token_type():

    payload = make_payload()

    payload["type"] = "refresh"

    token = encode_payload(payload)

    with pytest.raises(TokenValidationError):

        decode_access_token(token)


def test_invalid_token_subject():

    payload = make_payload()

    payload["sub"] = "invalid-user"

    token = encode_payload(payload)

    with pytest.raises(TokenValidationError):

        decode_access_token(token)
