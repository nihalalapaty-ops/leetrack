
import pytest

from fastapi.testclient import TestClient

from app.main import app
from tests.auth_helpers import authenticate_client


URL = "/api/v1/recommendations/daily"


@pytest.fixture
def client(db):

    with TestClient(app) as test_client:

        authenticate_client(test_client, db)

        yield test_client


def valid_payload():

    return {
        "skill_level": "intermediate",
        "preferred_difficulty": "easy",
        "daily_goal": 3,
        "practice_minutes": 60,
        "solved_problem_ids": [],
        "preferred_topic": None,
    }


def test_daily_recommendations(client):

    response = client.post(
        URL,
        json=valid_payload(),
    )

    assert response.status_code == 200, response.json()

    data = response.json()

    assert data["total_recommended"] == 3
    assert data["estimated_total_minutes"] == 45


def test_exclude_solved_problems(client):

    payload = valid_payload()
    payload["solved_problem_ids"] = [1, 20]

    response = client.post(URL, json=payload)

    assert response.status_code == 200

    ids = [
        item["problem"]["id"]
        for item in response.json()["recommendations"]
    ]

    assert len(ids) == 3
    assert 1 not in ids
    assert 20 not in ids


def test_recommendation_time_budget(client):

    payload = valid_payload()
    payload["practice_minutes"] = 20

    response = client.post(URL, json=payload)

    assert response.status_code == 200

    data = response.json()

    assert data["total_recommended"] == 1
    assert data["estimated_total_minutes"] == 15


def test_recommendation_topic(client):

    payload = valid_payload()
    payload["preferred_topic"] = "array"

    response = client.post(URL, json=payload)

    assert response.status_code == 200

    recommendations = response.json()["recommendations"]

    assert len(recommendations) == 3

    assert all(
        "array" in item["problem"]["topics"]
        for item in recommendations
    )


def test_no_matching_recommendations(client):

    payload = valid_payload()
    payload["preferred_topic"] = "nonexistent"

    response = client.post(URL, json=payload)

    assert response.status_code == 200

    data = response.json()

    assert data["total_recommended"] == 0
    assert data["estimated_total_minutes"] == 0
    assert data["recommendations"] == []
