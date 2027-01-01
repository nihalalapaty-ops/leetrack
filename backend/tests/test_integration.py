
from datetime import date, timedelta

import pytest

from fastapi.testclient import TestClient

from app.main import app
from tests.auth_helpers import authenticate_client


SESSIONS_URL = "/api/v1/sessions"
PROGRESS_URL = "/api/v1/progress"
RECOMMENDATIONS_URL = "/api/v1/recommendations/daily"


@pytest.fixture
def client(db):

    with TestClient(app) as test_client:

        authenticate_client(test_client, db)

        yield test_client


def session_payload(
    problem_id=1,
    duration=20,
    solved=True,
    practice_date=None,
):

    return {
        "problem_id": problem_id,
        "duration_minutes": duration,
        "solved": solved,
        "practice_date": (
            practice_date or date.today()
        ).isoformat(),
    }


def recommendation_payload():

    return {
        "skill_level": "intermediate",
        "preferred_difficulty": "easy",
        "daily_goal": 3,
        "practice_minutes": 60,
    }


def test_complete_practice_workflow(client):

    response = client.post(
        SESSIONS_URL,
        json=session_payload(),
    )

    assert response.status_code == 201

    session = response.json()

    assert session["problem_id"] == 1
    assert session["duration_minutes"] == 20
    assert session["solved"] is True

    response = client.get(SESSIONS_URL)

    assert response.status_code == 200
    assert len(response.json()) == 1

    response = client.get(f"{PROGRESS_URL}/1")

    assert response.status_code == 200
    assert response.json()["status"] == "solved"

    response = client.get(f"{PROGRESS_URL}/summary")

    assert response.status_code == 200
    assert response.json()["solved"] == 1

    response = client.get(f"{SESSIONS_URL}/summary")

    assert response.status_code == 200

    summary = response.json()

    assert summary["total_sessions"] == 1
    assert summary["total_minutes"] == 20
    assert summary["solved_sessions"] == 1
    assert summary["current_streak"] == 1


def test_solved_problem_excluded(client):

    response = client.post(
        RECOMMENDATIONS_URL,
        json=recommendation_payload(),
    )

    assert response.status_code == 200

    recommendations = response.json()["recommendations"]

    assert len(recommendations) > 0

    problem_id = recommendations[0]["problem"]["id"]

    response = client.post(
        SESSIONS_URL,
        json=session_payload(problem_id=problem_id),
    )

    assert response.status_code == 201

    response = client.post(
        RECOMMENDATIONS_URL,
        json=recommendation_payload(),
    )

    assert response.status_code == 200

    ids = [
        item["problem"]["id"]
        for item in response.json()["recommendations"]
    ]

    assert problem_id not in ids


def test_unsolved_session_updates_progress(client):

    response = client.post(
        SESSIONS_URL,
        json=session_payload(solved=False),
    )

    assert response.status_code == 201

    response = client.get(f"{PROGRESS_URL}/1")

    assert response.status_code == 200
    assert response.json()["status"] == "attempted"


def test_solved_status_preserved(client):

    response = client.post(
        SESSIONS_URL,
        json=session_payload(solved=True),
    )

    assert response.status_code == 201

    response = client.post(
        SESSIONS_URL,
        json=session_payload(solved=False),
    )

    assert response.status_code == 201

    response = client.get(f"{PROGRESS_URL}/1")

    assert response.status_code == 200
    assert response.json()["status"] == "solved"


def test_progress_notes_preserved(client):

    notes = "Review the hash map approach."

    response = client.put(
        f"{PROGRESS_URL}/1",
        json={
            "status": "attempted",
            "notes": notes,
        },
    )

    assert response.status_code == 200

    response = client.post(
        SESSIONS_URL,
        json=session_payload(solved=True),
    )

    assert response.status_code == 201

    response = client.get(f"{PROGRESS_URL}/1")

    assert response.status_code == 200
    assert response.json()["status"] == "solved"
    assert response.json()["notes"] == notes


def test_empty_session_summary(client):

    response = client.get(f"{SESSIONS_URL}/summary")

    assert response.status_code == 200

    assert response.json() == {
        "total_sessions": 0,
        "total_minutes": 0,
        "solved_sessions": 0,
        "current_streak": 0,
        "longest_streak": 0,
    }


def test_duplicate_day_streak(client):

    today = date.today()

    for practice_date in [
        today,
        today,
        today - timedelta(days=1),
        today - timedelta(days=1),
    ]:

        response = client.post(
            SESSIONS_URL,
            json=session_payload(
                practice_date=practice_date
            ),
        )

        assert response.status_code == 201

    response = client.get(f"{SESSIONS_URL}/summary")

    assert response.status_code == 200

    summary = response.json()

    assert summary["total_sessions"] == 4
    assert summary["total_minutes"] == 80
    assert summary["current_streak"] == 2
    assert summary["longest_streak"] == 2
