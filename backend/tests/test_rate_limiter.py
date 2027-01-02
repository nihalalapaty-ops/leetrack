
from concurrent.futures import ThreadPoolExecutor

import pytest

from fastapi.testclient import TestClient

from app.main import app

from app.core.rate_limiter import (
    RateLimiter,
    login_rate_limiter,
    register_rate_limiter,
)


LOGIN = "/api/v1/auth/login"

REGISTER = "/api/v1/auth/register"


class FakeClock:

    def __init__(self):

        self.now = 0.0

    def __call__(self):

        return self.now

    def advance(self, seconds):

        self.now += seconds


@pytest.fixture
def clock():

    return FakeClock()


@pytest.fixture
def limiter(clock):

    return RateLimiter(
        limit=5,
        window_seconds=60,
        clock=clock,
    )


@pytest.fixture
def client():

    with TestClient(app) as test_client:

        yield test_client


def login_payload():

    return {
        "username": "unknown_user",
        "password": "DemoPassword123!",
    }


def register_payload(index=0):

    return {
        "username": f"rate_user_{index}",
        "email": f"rate{index}@example.com",
        "password": "DemoPassword123!",
    }


def test_first_request_allowed(limiter):

    assert limiter.check("client-a") == (
        True, 0
    )


def test_requests_within_limit(limiter):

    for _ in range(5):

        assert limiter.check("client-a")[0]


def test_request_above_limit(limiter):

    for _ in range(5):

        limiter.check("client-a")

    assert limiter.check("client-a") == (
        False, 60
    )


def test_retry_after(limiter, clock):

    for _ in range(5):

        limiter.check("client-a")

    clock.advance(20)

    assert limiter.check("client-a") == (
        False, 40
    )


def test_window_expiration(limiter, clock):

    for _ in range(5):

        limiter.check("client-a")

    clock.advance(60)

    assert limiter.check("client-a") == (
        True, 0
    )


def test_client_isolation(limiter):

    for _ in range(5):

        limiter.check("client-a")

    assert limiter.check("client-a")[0] is False

    assert limiter.check("client-b")[0] is True


def test_limiter_reset(limiter):

    for _ in range(5):

        limiter.check("client-a")

    limiter.reset()

    assert limiter.check("client-a")[0]


def test_concurrent_requests(limiter):

    with ThreadPoolExecutor(
        max_workers=10
    ) as executor:

        results = list(
            executor.map(
                limiter.check,
                ["client-a"] * 20,
            )
        )

    allowed = sum(
        result[0] for result in results
    )

    assert allowed == 5


def test_login_rate_limit(client):

    for _ in range(login_rate_limiter.limit):

        response = client.post(
            LOGIN,
            json=login_payload(),
        )

        assert response.status_code == 401

    response = client.post(
        LOGIN,
        json=login_payload(),
    )

    assert response.status_code == 429


def test_login_retry_after_header(client):

    for _ in range(login_rate_limiter.limit):

        client.post(
            LOGIN,
            json=login_payload(),
        )

    response = client.post(
        LOGIN,
        json=login_payload(),
    )

    assert response.status_code == 429

    assert int(
        response.headers["Retry-After"]
    ) > 0


def test_registration_rate_limit(client):

    for index in range(
        register_rate_limiter.limit
    ):

        response = client.post(
            REGISTER,
            json=register_payload(index),
        )

        assert response.status_code == 201

    response = client.post(
        REGISTER,
        json=register_payload(999),
    )

    assert response.status_code == 429


def test_registration_retry_after(client):

    for index in range(
        register_rate_limiter.limit
    ):

        client.post(
            REGISTER,
            json=register_payload(index),
        )

    response = client.post(
        REGISTER,
        json=register_payload(999),
    )

    assert response.status_code == 429

    assert int(
        response.headers["Retry-After"]
    ) > 0


def test_independent_endpoint_limits(client):

    for _ in range(login_rate_limiter.limit):

        client.post(
            LOGIN,
            json=login_payload(),
        )

    response = client.post(
        REGISTER,
        json=register_payload(),
    )

    assert response.status_code == 201


def test_public_endpoint_unaffected(client):

    for _ in range(login_rate_limiter.limit + 1):

        client.post(
            LOGIN,
            json=login_payload(),
        )

    response = client.get(
        "/api/v1/problems"
    )

    assert response.status_code == 200
