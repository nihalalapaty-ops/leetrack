
import pytest

from fastapi.testclient import TestClient

from app.main import app

from app.core.security import verify_password

from app.repositories.user_repository import (
    UserRepository,
)


URL = "/api/v1/auth/register"


@pytest.fixture
def client():

    with TestClient(app) as test_client:

        yield test_client


def payload():

    return {
        "username": "demo_user",
        "email": "demo@example.com",
        "password": "DemoPassword123!",
    }


def test_register_user(client):

    response = client.post(
        URL,
        json=payload(),
    )

    assert response.status_code == 201

    data = response.json()

    assert data["id"] > 0
    assert data["username"] == "demo_user"
    assert data["email"] == "demo@example.com"


def test_duplicate_username(client):

    response = client.post(
        URL,
        json=payload(),
    )

    assert response.status_code == 201

    data = payload()
    data["email"] = "another@example.com"

    response = client.post(
        URL,
        json=data,
    )

    assert response.status_code == 409


def test_duplicate_email(client):

    response = client.post(
        URL,
        json=payload(),
    )

    assert response.status_code == 201

    data = payload()
    data["username"] = "another_user"

    response = client.post(
        URL,
        json=data,
    )

    assert response.status_code == 409


def test_invalid_email(client):

    data = payload()
    data["email"] = "invalid-email"

    response = client.post(
        URL,
        json=data,
    )

    assert response.status_code == 422


def test_short_password(client):

    data = payload()
    data["password"] = "abc123"

    response = client.post(
        URL,
        json=data,
    )

    assert response.status_code == 422

    errors = response.json()["detail"]

    assert any(
        error["loc"][-1] == "password"
        and error["type"] == "string_too_short"
        for error in errors
    )

    assert "abc123" not in response.text

    assert all(
        "input" not in error
        for error in errors
    )


def test_invalid_username(client):

    data = payload()
    data["username"] = "invalid user!"

    response = client.post(
        URL,
        json=data,
    )

    assert response.status_code == 422


def test_password_not_exposed(client):

    response = client.post(
        URL,
        json=payload(),
    )

    assert response.status_code == 201

    data = response.json()

    assert "password" not in data
    assert "password_hash" not in data

    assert set(data.keys()) == {
        "id",
        "username",
        "email",
    }


def test_password_stored_as_hash(
    client,
    db,
):

    data = payload()

    response = client.post(
        URL,
        json=data,
    )

    assert response.status_code == 201

    repository = UserRepository(db)

    user = repository.get_by_username(
        data["username"]
    )

    assert user is not None

    assert user.password_hash is not None

    assert user.password_hash != data["password"]

    assert verify_password(
        data["password"],
        user.password_hash,
    )


def test_username_normalization(client):

    data = payload()
    data["username"] = "  Demo_User  "

    response = client.post(
        URL,
        json=data,
    )

    assert response.status_code == 201

    assert (
        response.json()["username"]
        == "demo_user"
    )

    data["email"] = "another@example.com"

    response = client.post(
        URL,
        json=data,
    )

    assert response.status_code == 409


def test_existing_local_user_preserved(
    client,
    test_user,
    db,
):

    local_user_id = test_user.id

    response = client.post(
        URL,
        json=payload(),
    )

    assert response.status_code == 201

    repository = UserRepository(db)

    local_user = repository.get_by_id(
        local_user_id
    )

    assert local_user is not None

    assert (
        local_user.username
        == "leetrack_local"
    )

    assert local_user.password_hash is None

    assert (
        response.json()["id"]
        != local_user_id
    )
