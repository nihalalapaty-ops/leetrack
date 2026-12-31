
import pytest

from fastapi.testclient import TestClient

from app.main import app
from app.dependencies import (
    get_progress_service,
    get_recommendation_service,
)
from app.services.progress_service import ProgressService
from app.services.recommendation_service import (
    RecommendationService,
)


URL = "/api/v1/progress"


@pytest.fixture
def client(problem_service):
    problems = problem_service
    progress = ProgressService(problems)

    previous_overrides = (
        app.dependency_overrides.copy()
    )

    app.dependency_overrides[get_progress_service] = (
        lambda: progress
    )

    app.dependency_overrides[get_recommendation_service] = (
        lambda: RecommendationService(problems, progress)
    )

    try:
        with TestClient(app) as test_client:
            yield test_client

    finally:
        app.dependency_overrides.clear()

        app.dependency_overrides.update(
            previous_overrides
        )


def test_default_progress(client):
    response = client.get(f"{URL}/1")

    assert response.status_code == 200
    assert response.json()["status"] == "pending"


def test_update_progress(client):
    response = client.put(
        f"{URL}/1",
        json={"status": "solved"},
    )

    assert response.status_code == 200
    assert response.json()["status"] == "solved"


def test_progress_persists(client):
    client.put(
        f"{URL}/1",
        json={"status": "attempted"},
    )

    response = client.get(f"{URL}/1")

    assert response.json()["status"] == "attempted"


def test_invalid_status(client):
    response = client.put(
        f"{URL}/1",
        json={"status": "invalid"},
    )

    assert response.status_code == 422


def test_unknown_problem(client):
    response = client.get(f"{URL}/999999")

    assert response.status_code == 404


def test_progress_summary(client):
    client.put(
        f"{URL}/1",
        json={"status": "solved"},
    )

    client.put(
        f"{URL}/20",
        json={"status": "attempted"},
    )

    response = client.get(f"{URL}/summary")
    data = response.json()

    assert response.status_code == 200
    assert data["solved"] == 1
    assert data["attempted"] == 1
    assert data["pending"] == 8
    assert data["completion_percentage"] == 10.0


def test_recommendation_excludes_tracked_problem(client):
    client.put(
        f"{URL}/1",
        json={"status": "solved"},
    )

    response = client.post(
        "/api/v1/recommendations/daily",
        json={
            "skill_level": "intermediate",
            "preferred_difficulty": "easy",
            "daily_goal": 3,
            "practice_minutes": 60,
        },
    )

    assert response.status_code == 200

    ids = [
        item["problem"]["id"]
        for item in response.json()["recommendations"]
    ]

    assert len(ids) == 3
    assert 1 not in ids
