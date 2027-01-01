
import pytest

from fastapi.testclient import TestClient

from app.main import app

from app.core.security import (
    decode_access_token,
)


REGISTER_URL = "/api/v1/auth/register"

LOGIN_URL = "/api/v1/auth/login"

USERNAME = "login_user"

PASSWORD = "DemoPassword123!"


@pytest.fixture
def client():

    with TestClient(app) as test_client:

        yield test_client


@pytest.fixture
def registered_user(client):

    response = client.post(
        REGISTER_URL,
        json={
            "username": USERNAME,
            "email": "login@example.com",
            "password": PASSWORD,
        },
    )

    assert response.status_code == 201

    return response.json()


def login_payload():

    return {
        "username": USERNAME,
        "password": PASSWORD,
    }


def test_login_success(
    client,
    registered_user,
):

    response = client.post(
        LOGIN_URL,
        json=login_payload(),
    )

    assert response.status_code == 200

    data = response.json()

    assert "access_token" in data

    assert data["token_type"] == "bearer"


def test_login_wrong_password(
    client,
    registered_user,
):

    data = login_payload()

    data["password"] = "wrong-password"

    response = client.post(
        LOGIN_URL,
        json=data,
    )

    assert response.status_code == 401

    assert response.json()["detail"] == (
        "Invalid username or password"
    )


def test_login_unknown_user(client):

    response = client.post(
        LOGIN_URL,
        json={
            "username": "unknown_user",
            "password": PASSWORD,
        },
    )

    assert response.status_code == 401

    assert response.json()["detail"] == (
        "Invalid username or password"
    )


def test_login_legacy_user(
    client,
    test_user,
):

    response = client.post(
        LOGIN_URL,
        json={
            "username": test_user.username,
            "password": PASSWORD,
        },
    )

    assert response.status_code == 401


def test_login_missing_password(client):

    response = client.post(
        LOGIN_URL,
        json={
            "username": USERNAME,
        },
    )

    assert response.status_code == 422


def test_login_username_normalization(
    client,
    registered_user,
):

    data = login_payload()

    data["username"] = "  LOGIN_USER  "

    response = client.post(
        LOGIN_URL,
        json=data,
    )

    assert response.status_code == 200


def test_login_no_password_exposure(
    client,
    registered_user,
):

    response = client.post(
        LOGIN_URL,
        json=login_payload(),
    )

    assert response.status_code == 200

    data = response.json()

    assert set(data.keys()) == {
        "access_token",
        "token_type",
    }

    assert PASSWORD not in response.text


def test_register_and_login_workflow(
    client,
    registered_user,
):

    response = client.post(
        LOGIN_URL,
        json=login_payload(),
    )

    assert response.status_code == 200

    token = response.json()["access_token"]

    user_id = decode_access_token(token)

    assert user_id == registered_user["id"]


def test_login_validation_redacts_password(
    client,
):

    invalid_password = "x" * 129

    response = client.post(
        LOGIN_URL,
        json={
            "username": USERNAME,
            "password": invalid_password,
        },
    )

    assert response.status_code == 422

    assert invalid_password not in response.text

    errors = response.json()["detail"]

    assert all(
        "input" not in error
        for error in errors
    )


def test_login_authentication_header(client):

    response = client.post(
        LOGIN_URL,
        json=login_payload(),
    )

    assert response.status_code == 401

    assert (
        response.headers["WWW-Authenticate"]
        == "Bearer"
    )
