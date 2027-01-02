
from datetime import datetime, timedelta, timezone

import jwt
import pytest

from fastapi.testclient import TestClient

from pydantic import ValidationError

from app.main import app

from app.config import Settings, settings

from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
    decode_access_token,
    TokenValidationError,
)

from app.repositories.user_repository import (
    UserRepository,
)


PASSWORD = "DemoPassword123!"


@pytest.fixture
def client():

    with TestClient(app) as test_client:

        yield test_client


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


def test_empty_password_hash():

    assert verify_password(
        PASSWORD, ""
    ) is False


def test_malformed_password_hash():

    assert verify_password(
        PASSWORD,
        "invalid-hash",
    ) is False


def test_malformed_argon2_hash():

    assert verify_password(
        PASSWORD,
        "$argon2id$invalid",
    ) is False


def test_missing_password_hash():

    assert verify_password(
        PASSWORD,
        None,
    ) is False


def test_valid_password_hash():

    hashed = hash_password(PASSWORD)

    assert verify_password(
        PASSWORD,
        hashed,
    ) is True


def test_zero_token_subject():

    payload = make_payload()

    payload["sub"] = "0"

    with pytest.raises(TokenValidationError):

        decode_access_token(
            encode_payload(payload)
        )


def test_negative_token_subject():

    payload = make_payload()

    payload["sub"] = "-1"

    with pytest.raises(TokenValidationError):

        decode_access_token(
            encode_payload(payload)
        )


def test_oversized_token_subject():

    payload = make_payload()

    payload["sub"] = str(2**63)

    with pytest.raises(TokenValidationError):

        decode_access_token(
            encode_payload(payload)
        )


def test_noncanonical_token_subject():

    payload = make_payload()

    payload["sub"] = "001"

    with pytest.raises(TokenValidationError):

        decode_access_token(
            encode_payload(payload)
        )


def test_invalid_expiration_type():

    payload = make_payload()

    payload["exp"] = []

    with pytest.raises(TokenValidationError):

        decode_access_token(
            encode_payload(payload)
        )


def test_invalid_issued_at_type():

    payload = make_payload()

    payload["iat"] = {}

    with pytest.raises(TokenValidationError):

        decode_access_token(
            encode_payload(payload)
        )


def test_invalid_token_creation():

    with pytest.raises(ValueError):

        create_access_token(0)


def test_placeholder_secret_rejected():

    with pytest.raises(ValidationError):

        Settings(
            JWT_SECRET_KEY=(
                "replace-with-your-generated-secret"
            )
        )


def test_repeated_character_secret_rejected():

    with pytest.raises(ValidationError):

        Settings(
            JWT_SECRET_KEY="a" * 64
        )


def test_short_secret_rejected():

    with pytest.raises(ValidationError):

        Settings(
            JWT_SECRET_KEY="short-secret"
        )


def test_login_extra_field_rejected(client):

    response = client.post(
        "/api/v1/auth/login",
        json={
            "username": "demo_user",
            "password": PASSWORD,
            "is_admin": True,
        },
    )

    assert response.status_code == 422


def test_registration_extra_field_rejected(client):

    response = client.post(
        "/api/v1/auth/register",
        json={
            "username": "demo_user",
            "email": "demo@example.com",
            "password": PASSWORD,
            "is_admin": True,
        },
    )

    assert response.status_code == 422


def test_validation_password_redaction(client):

    invalid_password = "sensitive-test-value" * 10

    response = client.post(
        "/api/v1/auth/register",
        json={
            "username": "demo_user",
            "email": "demo@example.com",
            "password": invalid_password,
        },
    )

    assert response.status_code == 422

    assert invalid_password not in response.text

    assert all(
        "input" not in error
        for error in response.json()["detail"]
    )


def test_malformed_stored_hash_login(client, db):

    repository = UserRepository(db)

    repository.create(
        username="broken_hash_user",
        email="broken@example.com",
        password_hash="malformed-hash",
    )

    response = client.post(
        "/api/v1/auth/login",
        json={
            "username": "broken_hash_user",
            "password": PASSWORD,
        },
    )

    assert response.status_code == 401

    assert response.json()["detail"] == (
        "Invalid username or password"
    )

    assert "malformed-hash" not in response.text


def test_oversized_subject_api_response(client):

    payload = make_payload()

    payload["sub"] = str(2**63)

    token = encode_payload(payload)

    response = client.get(
        "/api/v1/auth/me",
        headers={
            "Authorization": f"Bearer {token}",
        },
    )

    assert response.status_code == 401
