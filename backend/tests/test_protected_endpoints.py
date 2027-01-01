
from datetime import timedelta

import pytest

from fastapi.testclient import TestClient

from app.main import app

from app.core.security import (
    create_access_token,
)


REGISTER_URL = "/api/v1/auth/register"

LOGIN_URL = "/api/v1/auth/login"

PROFILE_URL = "/api/v1/auth/me"

PASSWORD = "DemoPassword123!"


@pytest.fixture
def client():

    with TestClient(app) as test_client:

        yield test_client


def register_user(
    client,
    username="profile_user",
    email="profile@example.com",
):

    response = client.post(
        REGISTER_URL,
        json={
            "username": username,
            "email": email,
            "password": PASSWORD,
        },
    )

    assert response.status_code == 201

    return response.json()


def login_user(
    client,
    username="profile_user",
):

    response = client.post(
        LOGIN_URL,
        json={
            "username": username,
            "password": PASSWORD,
        },
    )

    assert response.status_code == 200

    return response.json()["access_token"]


def authorization_headers(token):

    return {
        "Authorization": f"Bearer {token}",
    }


@pytest.fixture
def authenticated_user(client):

    user = register_user(client)

    token = login_user(client)

    return user, token


def test_get_profile_success(
    client,
    authenticated_user,
):

    user, token = authenticated_user

    response = client.get(
        PROFILE_URL,
        headers=authorization_headers(token),
    )

    assert response.status_code == 200

    assert response.json() == user


def test_get_profile_without_token(client):

    response = client.get(
        PROFILE_URL
    )

    assert response.status_code == 401

    assert response.json()["detail"] == (
        "Could not validate credentials"
    )


def test_get_profile_malformed_token(client):

    response = client.get(
        PROFILE_URL,
        headers=authorization_headers(
            "invalid.jwt.token"
        ),
    )

    assert response.status_code == 401


def test_get_profile_wrong_scheme(
    client,
    authenticated_user,
):

    user, token = authenticated_user

    response = client.get(
        PROFILE_URL,
        headers={
            "Authorization": f"Basic {token}",
        },
    )

    assert response.status_code == 401


def test_profile_password_not_exposed(
    client,
    authenticated_user,
):

    user, token = authenticated_user

    response = client.get(
        PROFILE_URL,
        headers=authorization_headers(token),
    )

    assert response.status_code == 200

    data = response.json()

    assert set(data.keys()) == {
        "id",
        "username",
        "email",
    }

    assert PASSWORD not in response.text


def test_profile_correct_user_identity(client):

    first_user = register_user(
        client,
        username="first_user",
        email="first@example.com",
    )

    second_user = register_user(
        client,
        username="second_user",
        email="second@example.com",
    )

    first_token = login_user(
        client,
        username="first_user",
    )

    second_token = login_user(
        client,
        username="second_user",
    )

    first_response = client.get(
        PROFILE_URL,
        headers=authorization_headers(
            first_token
        ),
    )

    second_response = client.get(
        PROFILE_URL,
        headers=authorization_headers(
            second_token
        ),
    )

    assert first_response.status_code == 200

    assert second_response.status_code == 200

    assert first_response.json() == first_user

    assert second_response.json() == second_user

    assert (
        first_response.json()["id"]
        != second_response.json()["id"]
    )


def test_authentication_header(client):

    response = client.get(
        PROFILE_URL
    )

    assert response.status_code == 401

    assert (
        response.headers["WWW-Authenticate"]
        == "Bearer"
    )


def test_register_login_profile_workflow(client):

    user = register_user(client)

    token = login_user(client)

    response = client.get(
        PROFILE_URL,
        headers=authorization_headers(token),
    )

    assert response.status_code == 200

    assert response.json()["id"] == user["id"]

    assert (
        response.json()["username"]
        == user["username"]
    )

    assert (
        response.json()["email"]
        == user["email"]
    )


def test_get_profile_expired_token(
    client,
    authenticated_user,
):

    user, token = authenticated_user

    expired_token = create_access_token(
        user["id"],
        expires_delta=timedelta(minutes=-1),
    )

    response = client.get(
        PROFILE_URL,
        headers=authorization_headers(
            expired_token
        ),
    )

    assert response.status_code == 401


def test_profile_openapi_security(client):

    response = client.get(
        "/openapi.json"
    )

    assert response.status_code == 200

    schema = response.json()

    security_scheme = schema[
        "components"
    ]["securitySchemes"]["BearerAuth"]

    assert security_scheme["type"] == "http"

    assert security_scheme["scheme"] == "bearer"

    assert security_scheme["bearerFormat"] == "JWT"

    profile_operation = schema[
        "paths"
    ][PROFILE_URL]["get"]

    assert {
        "BearerAuth": [],
    } in profile_operation["security"]
