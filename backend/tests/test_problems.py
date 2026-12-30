
from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)

URL = "/api/v1/problems"


def test_list_problems():
    response = client.get(URL)

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 10
    assert len(data["problems"]) == 10


def test_filter_easy_problems():
    response = client.get(
        URL,
        params={"difficulty": "easy"},
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 5

    assert all(
        problem["difficulty"] == "easy"
        for problem in data["problems"]
    )


def test_filter_medium_problems():
    response = client.get(
        URL,
        params={"difficulty": "medium"},
    )

    assert response.status_code == 200
    assert response.json()["total"] == 3


def test_filter_hard_problems():
    response = client.get(
        URL,
        params={"difficulty": "hard"},
    )

    assert response.status_code == 200
    assert response.json()["total"] == 2


def test_filter_by_topic():
    response = client.get(
        URL,
        params={"topic": "array"},
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 6

    assert all(
        "array" in problem["topics"]
        for problem in data["problems"]
    )


def test_search_problems():
    response = client.get(
        URL,
        params={"search": "BINARY"},
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 1
    assert data["problems"][0]["title"] == "Binary Search"


def test_combined_filters():
    response = client.get(
        URL,
        params={
            "difficulty": "easy",
            "topic": "array",
            "search": "binary",
        },
    )

    assert response.status_code == 200
    assert response.json()["total"] == 1


def test_get_problem_by_id():
    response = client.get(f"{URL}/1")

    assert response.status_code == 200
    assert response.json()["title"] == "Two Sum"


def test_problem_not_found():
    response = client.get(f"{URL}/9999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Problem not found"


def test_invalid_difficulty():
    response = client.get(
        URL,
        params={"difficulty": "expert"},
    )

    assert response.status_code == 422


def test_empty_search_results():
    response = client.get(
        URL,
        params={"search": "nonexistent-problem"},
    )

    assert response.status_code == 200
    assert response.json()["total"] == 0
    assert response.json()["problems"] == []


def test_pagination():
    response = client.get(
        URL,
        params={"page": 2, "limit": 3},
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 10
    assert data["page"] == 2
    assert data["limit"] == 3
    assert data["total_pages"] == 4
    assert len(data["problems"]) == 3


def test_invalid_page():
    response = client.get(
        URL,
        params={"page": 0},
    )

    assert response.status_code == 422


def test_invalid_limit():
    response = client.get(
        URL,
        params={"limit": 101},
    )

    assert response.status_code == 422


def test_sort_by_title():
    response = client.get(
        URL,
        params={
            "sort_by": "title",
            "order": "asc",
        },
    )

    assert response.status_code == 200

    titles = [
        problem["title"]
        for problem in response.json()["problems"]
    ]

    assert titles == sorted(titles, key=str.lower)


def test_sort_by_difficulty():
    response = client.get(
        URL,
        params={
            "sort_by": "difficulty",
            "order": "desc",
        },
    )

    assert response.status_code == 200

    ranks = {
        "easy": 1,
        "medium": 2,
        "hard": 3,
    }

    values = [
        ranks[problem["difficulty"]]
        for problem in response.json()["problems"]
    ]

    assert values == sorted(values, reverse=True)
