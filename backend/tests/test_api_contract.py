
import pytest

from fastapi.testclient import TestClient

from app.main import app


PUBLIC_OPERATIONS = {
    ("get", "/"),
    ("get", "/health"),
    ("get", "/api/v1/health"),
    ("post", "/api/v1/preferences/validate"),
    ("get", "/api/v1/problems"),
    ("get", "/api/v1/problems/{problem_id}"),
    ("get", "/api/v1/analytics/problems"),
    ("post", "/api/v1/auth/register"),
    ("post", "/api/v1/auth/login"),
}


PROTECTED_OPERATIONS = {
    ("post", "/api/v1/recommendations/daily"),
    ("get", "/api/v1/progress/summary"),
    ("get", "/api/v1/progress/{problem_id}"),
    ("put", "/api/v1/progress/{problem_id}"),
    ("get", "/api/v1/sessions"),
    ("post", "/api/v1/sessions"),
    ("get", "/api/v1/sessions/summary"),
    ("get", "/api/v1/auth/me"),
}


HTTP_METHODS = {
    "get",
    "post",
    "put",
    "patch",
    "delete",
}


@pytest.fixture
def schema():

    return app.openapi()


@pytest.fixture
def client():

    with TestClient(app) as test_client:

        yield test_client


def test_expected_api_operations(schema):

    actual_operations = {
        (method, path)
        for path, operations in schema["paths"].items()
        for method in operations
        if method in HTTP_METHODS
    }

    expected_operations = (
        PUBLIC_OPERATIONS | PROTECTED_OPERATIONS
    )

    assert actual_operations == expected_operations


def test_public_operation_contract(schema):

    for method, path in PUBLIC_OPERATIONS:

        operation = schema["paths"][path][method]

        assert not operation.get("security")


def test_protected_operation_contract(schema):

    for method, path in PROTECTED_OPERATIONS:

        operation = schema["paths"][path][method]

        assert operation.get("security") == [
            {"BearerAuth": []},
        ]


def test_bearer_security_scheme_contract(schema):

    scheme = schema["components"][
        "securitySchemes"
    ]["BearerAuth"]

    assert scheme["type"] == "http"
    assert scheme["scheme"] == "bearer"
    assert scheme["bearerFormat"] == "JWT"


def test_authentication_response_contract(client):

    response = client.post(
        "/api/v1/auth/register",
        json={
            "username": "contract_user",
            "email": "contract@example.com",
            "password": "DemoPassword123!",
        },
    )

    assert response.status_code == 201

    user = response.json()

    assert set(user.keys()) == {
        "id",
        "username",
        "email",
    }

    response = client.post(
        "/api/v1/auth/login",
        json={
            "username": "contract_user",
            "password": "DemoPassword123!",
        },
    )

    assert response.status_code == 200

    token_data = response.json()

    assert set(token_data.keys()) == {
        "access_token",
        "token_type",
    }

    assert token_data["token_type"] == "bearer"

    response = client.get(
        "/api/v1/auth/me",
        headers={
            "Authorization": (
                f"Bearer {token_data['access_token']}"
            ),
        },
    )

    assert response.status_code == 200
    assert response.json() == user


def test_protected_operations_require_authentication(client):

    requests = [
        ("GET", "/api/v1/auth/me", None),
        ("GET", "/api/v1/progress/summary", None),
        ("GET", "/api/v1/progress/1", None),
        (
            "PUT",
            "/api/v1/progress/1",
            {
                "status": "solved",
                "notes": "",
            },
        ),
        ("GET", "/api/v1/sessions", None),
        (
            "POST",
            "/api/v1/sessions",
            {
                "problem_id": 1,
                "duration_minutes": 20,
                "solved": True,
            },
        ),
        ("GET", "/api/v1/sessions/summary", None),
        (
            "POST",
            "/api/v1/recommendations/daily",
            {
                "skill_level": "intermediate",
                "preferred_difficulty": "easy",
                "daily_goal": 3,
                "practice_minutes": 60,
            },
        ),
    ]

    for method, path, payload in requests:

        kwargs = {}

        if payload is not None:

            kwargs["json"] = payload

        response = client.request(
            method,
            path,
            **kwargs,
        )

        assert response.status_code == 401, (
            f"{method} {path}"
        )

        assert response.headers[
            "WWW-Authenticate"
        ] == "Bearer"
