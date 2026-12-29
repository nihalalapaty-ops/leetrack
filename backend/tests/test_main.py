from fastapi.testclient import TestClient

from app.config import settings
from app.main import app


client = TestClient(app)


def test_root_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["project"] == "LeeTrack"
    assert response.json()["version"] == settings.APP_VERSION


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"
    assert response.json()["service"] == "leetrack-backend"


def test_api_documentation():
    response = client.get("/docs")

    assert response.status_code == 200


def test_invalid_endpoint():
    response = client.get("/invalid-route")

    assert response.status_code == 404


def test_cors_allowed_origin():
    response = client.get(
        "/health",
        headers={"Origin": "http://localhost:5173"},
    )

    assert response.status_code == 200
    assert (
        response.headers["access-control-allow-origin"]
        == "http://localhost:5173"
    )


def test_versioned_health_endpoint():
    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"
