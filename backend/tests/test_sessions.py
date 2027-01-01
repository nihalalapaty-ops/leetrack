
from datetime import date, timedelta

import pytest

from fastapi.testclient import TestClient

from app.main import app
from tests.auth_helpers import authenticate_client


URL = "/api/v1/sessions"


@pytest.fixture
def client(db):

    with TestClient(app) as test_client:

        authenticate_client(test_client, db)

        yield test_client


def payload():

    return {
        "problem_id": 1,
        "duration_minutes": 20,
        "solved": True,
    }


def test_create_session(client):

    response = client.post(
        URL,
        json=payload(),
    )

    assert response.status_code == 201
    assert response.json()["id"] == 1


def test_list_sessions(client):

    client.post(URL, json=payload())

    response = client.get(URL)

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_invalid_duration(client):

    data = payload()
    data["duration_minutes"] = 0

    response = client.post(URL, json=data)

    assert response.status_code == 422


def test_unknown_session_problem(client):

    data = payload()
    data["problem_id"] = 999999

    response = client.post(URL, json=data)

    assert response.status_code == 404


def test_session_updates_progress(client):

    client.post(URL, json=payload())

    response = client.get(
        "/api/v1/progress/1"
    )

    assert response.status_code == 200
    assert response.json()["status"] == "solved"


def test_session_summary(client):

    client.post(URL, json=payload())
    client.post(URL, json=payload())

    response = client.get(f"{URL}/summary")
    data = response.json()

    assert response.status_code == 200
    assert data["total_sessions"] == 2
    assert data["total_minutes"] == 40
    assert data["solved_sessions"] == 2
    assert data["current_streak"] == 1


def test_streak_calculation(client):

    today = date.today()

    for offset in [0, 1, 2, 5, 6]:

        data = payload()

        data["practice_date"] = (
            today - timedelta(days=offset)
        ).isoformat()

        response = client.post(
            URL,
            json=data,
        )

        assert response.status_code == 201

    response = client.get(f"{URL}/summary")
    data = response.json()

    assert data["current_streak"] == 3
    assert data["longest_streak"] == 3
