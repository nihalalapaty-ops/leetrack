
import pytest

from fastapi.testclient import TestClient

from app.main import app


AUTH = "/api/v1/auth"
PROGRESS = "/api/v1/progress"
SESSIONS = "/api/v1/sessions"
RECOMMENDATIONS = "/api/v1/recommendations/daily"

PASSWORD = "DemoPassword123!"


@pytest.fixture
def client():

    with TestClient(app) as test_client:

        yield test_client


def register_and_login(client, username):

    response = client.post(
        f"{AUTH}/register",
        json={
            "username": username,
            "email": f"{username}@example.com",
            "password": PASSWORD,
        },
    )

    assert response.status_code == 201

    user = response.json()

    response = client.post(
        f"{AUTH}/login",
        json={
            "username": username,
            "password": PASSWORD,
        },
    )

    assert response.status_code == 200

    token = response.json()["access_token"]

    headers = {
        "Authorization": f"Bearer {token}",
    }

    return user, headers


def recommendation_payload():

    return {
        "skill_level": "intermediate",
        "preferred_difficulty": "easy",
        "daily_goal": 3,
        "practice_minutes": 60,
    }


def test_complete_authenticated_workflow(client):

    user, headers = register_and_login(
        client,
        "workflow_user",
    )

    response = client.get(
        f"{AUTH}/me",
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json() == user

    response = client.post(
        RECOMMENDATIONS,
        json=recommendation_payload(),
        headers=headers,
    )

    assert response.status_code == 200

    recommendations = response.json()[
        "recommendations"
    ]

    assert len(recommendations) > 0

    problem_id = recommendations[0]["problem"]["id"]

    response = client.post(
        SESSIONS,
        json={
            "problem_id": problem_id,
            "duration_minutes": 25,
            "solved": True,
        },
        headers=headers,
    )

    assert response.status_code == 201

    response = client.get(
        f"{PROGRESS}/{problem_id}",
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["status"] == "solved"

    response = client.get(
        f"{SESSIONS}/summary",
        headers=headers,
    )

    assert response.status_code == 200

    summary = response.json()

    assert summary["total_sessions"] == 1
    assert summary["total_minutes"] == 25
    assert summary["solved_sessions"] == 1

    response = client.post(
        RECOMMENDATIONS,
        json=recommendation_payload(),
        headers=headers,
    )

    assert response.status_code == 200

    recommended_ids = [
        item["problem"]["id"]
        for item in response.json()["recommendations"]
    ]

    assert problem_id not in recommended_ids


def test_new_account_starts_without_progress(client):

    _, headers = register_and_login(
        client,
        "new_account",
    )

    response = client.get(
        f"{PROGRESS}/summary",
        headers=headers,
    )

    assert response.status_code == 200

    summary = response.json()

    assert summary["solved"] == 0
    assert summary["attempted"] == 0

    assert (
        summary["pending"]
        == summary["total_problems"]
    )

    response = client.get(
        SESSIONS,
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json() == []


def test_relogin_preserves_progress(client):

    _, headers = register_and_login(
        client,
        "returning_user",
    )

    response = client.put(
        f"{PROGRESS}/1",
        json={
            "status": "solved",
            "notes": "Completed using a hash map.",
        },
        headers=headers,
    )

    assert response.status_code == 200

    response = client.post(
        f"{AUTH}/login",
        json={
            "username": "returning_user",
            "password": PASSWORD,
        },
    )

    assert response.status_code == 200

    new_token = response.json()["access_token"]

    response = client.get(
        f"{PROGRESS}/1",
        headers={
            "Authorization": f"Bearer {new_token}",
        },
    )

    assert response.status_code == 200

    assert response.json()["status"] == "solved"

    assert response.json()["notes"] == (
        "Completed using a hash map."
    )


def test_registered_accounts_have_independent_data(client):

    user_a, headers_a = register_and_login(
        client,
        "integration_user_a",
    )

    user_b, headers_b = register_and_login(
        client,
        "integration_user_b",
    )

    assert user_a["id"] != user_b["id"]

    response = client.post(
        SESSIONS,
        json={
            "problem_id": 1,
            "duration_minutes": 30,
            "solved": True,
        },
        headers=headers_a,
    )

    assert response.status_code == 201

    response = client.get(
        f"{PROGRESS}/1",
        headers=headers_b,
    )

    assert response.status_code == 200
    assert response.json()["status"] == "pending"

    response = client.get(
        SESSIONS,
        headers=headers_b,
    )

    assert response.status_code == 200
    assert response.json() == []

    response = client.get(
        f"{SESSIONS}/summary",
        headers=headers_a,
    )

    assert response.status_code == 200
    assert response.json()["total_minutes"] == 30


def test_failed_login_does_not_authorize_access(client):

    register_and_login(
        client,
        "protected_user",
    )

    response = client.post(
        f"{AUTH}/login",
        json={
            "username": "protected_user",
            "password": "incorrect-password",
        },
    )

    assert response.status_code == 401

    assert "access_token" not in response.json()

    response = client.get(
        f"{AUTH}/me",
    )

    assert response.status_code == 401

    response = client.get(
        SESSIONS,
    )

    assert response.status_code == 401


def test_authenticated_workflow_security_headers(client):

    _, headers = register_and_login(
        client,
        "security_workflow_user",
    )

    for path in [
        f"{AUTH}/me",
        f"{PROGRESS}/summary",
        SESSIONS,
        f"{SESSIONS}/summary",
    ]:

        response = client.get(
            path,
            headers=headers,
        )

        assert response.status_code == 200

        assert response.headers[
            "Cache-Control"
        ] == "no-store"

        assert response.headers[
            "X-Content-Type-Options"
        ] == "nosniff"

        assert response.headers[
            "X-Frame-Options"
        ] == "DENY"
