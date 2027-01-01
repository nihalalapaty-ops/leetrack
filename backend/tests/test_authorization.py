
from datetime import timedelta

import pytest

from fastapi.testclient import TestClient

from app.main import app
from app.core.security import create_access_token

from tests.auth_helpers import create_test_account


@pytest.fixture
def client():

    with TestClient(app) as test_client:

        yield test_client


PROTECTED_ENDPOINTS = [
    ("GET", "/api/v1/progress/1", None),
    ("PUT", "/api/v1/progress/1", {
        "status": "solved",
    }),
    ("GET", "/api/v1/progress/summary", None),
    ("GET", "/api/v1/sessions", None),
    ("GET", "/api/v1/sessions/summary", None),
    ("POST", "/api/v1/sessions", {
        "problem_id": 1,
        "duration_minutes": 20,
        "solved": True,
    }),
    ("POST", "/api/v1/recommendations/daily", {
        "skill_level": "intermediate",
        "preferred_difficulty": "easy",
        "daily_goal": 3,
        "practice_minutes": 60,
    }),
]


@pytest.mark.parametrize(
    "method,path,payload",
    PROTECTED_ENDPOINTS,
)
def test_missing_authentication(
    client,
    method,
    path,
    payload,
):

    response = client.request(
        method,
        path,
        json=payload,
    )

    assert response.status_code == 401

    assert (
        response.headers["WWW-Authenticate"]
        == "Bearer"
    )


def test_invalid_token(client):

    response = client.get(
        "/api/v1/progress/summary",
        headers={
            "Authorization": "Bearer invalid.jwt.token",
        },
    )

    assert response.status_code == 401


def test_expired_token(client, db):

    user = create_test_account(db)

    token = create_access_token(
        user.id,
        expires_delta=timedelta(minutes=-1),
    )

    response = client.get(
        "/api/v1/sessions",
        headers={
            "Authorization": f"Bearer {token}",
        },
    )

    assert response.status_code == 401


def test_reserved_username_registration(client):

    response = client.post(
        "/api/v1/auth/register",
        json={
            "username": "leetrack_local",
            "email": "reserved@example.com",
            "password": "DemoPassword123!",
        },
    )

    assert response.status_code == 409


def test_reserved_username_normalization(client):

    response = client.post(
        "/api/v1/auth/register",
        json={
            "username": "  LEETRACK_LOCAL  ",
            "email": "reserved@example.com",
            "password": "DemoPassword123!",
        },
    )

    assert response.status_code == 409


def test_legacy_account_token_rejected(
    client,
    test_user,
):

    token = create_access_token(test_user.id)

    response = client.get(
        "/api/v1/progress/summary",
        headers={
            "Authorization": f"Bearer {token}",
        },
    )

    assert response.status_code == 401


def test_problem_catalogue_remains_public(client):

    response = client.get("/api/v1/problems")

    assert response.status_code == 200


def test_analytics_remains_public(client):

    response = client.get(
        "/api/v1/analytics/problems"
    )

    assert response.status_code == 200


def test_preferences_remains_public(client):

    response = client.post(
        "/api/v1/preferences/validate",
        json={
            "skill_level": "intermediate",
            "preferred_difficulty": "easy",
            "daily_goal": 1,
            "practice_minutes": 30,
        },
    )

    assert response.status_code == 200
