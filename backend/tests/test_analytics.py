
from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)

URL = "/api/v1/analytics/problems"


def test_problem_statistics():
    response = client.get(URL)

    assert response.status_code == 200

    data = response.json()

    assert data["total_problems"] == 10

    assert data["difficulty"] == {
        "easy": 5,
        "medium": 3,
        "hard": 2,
    }


def test_topic_statistics():
    response = client.get(URL)

    assert response.status_code == 200

    data = response.json()

    topics = {
        item["topic"]: item["count"]
        for item in data["topics"]
    }

    assert data["total_topics"] == 11
    assert topics["array"] == 6
    assert topics["string"] == 3
