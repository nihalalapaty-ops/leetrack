
import pytest

from fastapi.testclient import TestClient

from app.main import app

from tests.auth_helpers import (
    authenticate_client,
)


@pytest.fixture
def client():

    with TestClient(app) as test_client:

        yield test_client


def test_content_type_header(client):

    response = client.get("/")

    assert response.headers[
        "X-Content-Type-Options"
    ] == "nosniff"


def test_frame_options_header(client):

    response = client.get("/health")

    assert response.headers[
        "X-Frame-Options"
    ] == "DENY"


def test_referrer_policy(client):

    response = client.get("/")

    assert response.headers[
        "Referrer-Policy"
    ] == "no-referrer"


def test_authentication_no_store(client):

    response = client.post(
        "/api/v1/auth/login",
        json={
            "username": "unknown_user",
            "password": "DemoPassword123!",
        },
    )

    assert response.status_code == 401

    assert response.headers[
        "Cache-Control"
    ] == "no-store"


def test_personal_data_no_store(client, db):

    authenticate_client(client, db)

    response = client.get(
        "/api/v1/progress/summary"
    )

    assert response.status_code == 200

    assert response.headers[
        "Cache-Control"
    ] == "no-store"


def test_swagger_remains_available(client):

    response = client.get("/docs")

    assert response.status_code == 200


def test_error_response_headers(client):

    response = client.get(
        "/api/v1/nonexistent"
    )

    assert response.status_code == 404

    assert response.headers[
        "X-Content-Type-Options"
    ] == "nosniff"
