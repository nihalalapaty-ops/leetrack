
from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)

URL = "/api/v1/preferences/validate"


def valid_payload():
    return {
        "skill_level": "intermediate",
        "preferred_difficulty": "medium",
        "daily_goal": 1,
        "practice_minutes": 30,
    }


def test_valid_preferences():
    response = client.post(
        URL,
        json=valid_payload(),
    )

    assert response.status_code == 200, response.json()
    assert response.json()["success"] is True
    assert response.json()["preferences"] == valid_payload()


def test_invalid_skill_level():
    payload = valid_payload()
    payload["skill_level"] = "expert"

    response = client.post(URL, json=payload)

    assert response.status_code == 422


def test_invalid_difficulty():
    payload = valid_payload()
    payload["preferred_difficulty"] = "extreme"

    response = client.post(URL, json=payload)

    assert response.status_code == 422


def test_invalid_daily_goal():
    payload = valid_payload()
    payload["daily_goal"] = -1

    response = client.post(URL, json=payload)

    assert response.status_code == 422


def test_invalid_practice_minutes():
    payload = valid_payload()
    payload["practice_minutes"] = 500

    response = client.post(URL, json=payload)

    assert response.status_code == 422


def test_missing_required_fields():
    response = client.post(URL, json={})

    assert response.status_code == 422


def test_default_preferences():
    response = client.post(
        URL,
        json={
            "skill_level": "beginner",
            "preferred_difficulty": "easy",
        },
    )

    assert response.status_code == 200, response.json()

    preferences = response.json()["preferences"]

    assert preferences["daily_goal"] == 1
    assert preferences["practice_minutes"] == 30
