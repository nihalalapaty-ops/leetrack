
from contextlib import contextmanager

import pytest

from fastapi.testclient import TestClient

from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker

from app.db.base import Base
from app.db.session import get_db
from app.main import app

from app.models import Problem

from app.repositories.user_repository import (
    UserRepository,
)

from app.core.security import verify_password


AUTH = "/api/v1/auth"
PROGRESS = "/api/v1/progress"
SESSIONS = "/api/v1/sessions"

PASSWORD = "DemoPassword123!"


@contextmanager
def database_client(database_path):

    engine = create_engine(
        f"sqlite:///{database_path}",
        connect_args={
            "check_same_thread": False,
        },
    )

    @event.listens_for(engine, "connect")
    def enable_foreign_keys(
        dbapi_connection,
        connection_record,
    ):

        cursor = dbapi_connection.cursor()

        cursor.execute("PRAGMA foreign_keys=ON")

        cursor.close()

    SessionLocal = sessionmaker(
        bind=engine,
        autoflush=False,
        expire_on_commit=False,
    )

    previous_overrides = (
        app.dependency_overrides.copy()
    )

    def override_get_db():

        with SessionLocal() as db:

            yield db

    try:

        Base.metadata.create_all(bind=engine)

        with SessionLocal() as db:

            if db.get(Problem, 1) is None:

                db.add(
                    Problem(
                        id=1,
                        title="Two Sum",
                        difficulty="easy",
                        topic="array,hash table",
                        url=(
                            "https://leetcode.com/"
                            "problems/two-sum/"
                        ),
                    )
                )

                db.commit()

        app.dependency_overrides[get_db] = (
            override_get_db
        )

        with TestClient(app) as client:

            yield client, SessionLocal

    finally:

        app.dependency_overrides.clear()

        app.dependency_overrides.update(
            previous_overrides
        )

        engine.dispose()


@pytest.fixture
def database_path(tmp_path):

    return tmp_path / "authenticated_persistence.db"


def register(client, username):

    response = client.post(
        f"{AUTH}/register",
        json={
            "username": username,
            "email": f"{username}@example.com",
            "password": PASSWORD,
        },
    )

    assert response.status_code == 201

    return response.json()


def login(client, username):

    response = client.post(
        f"{AUTH}/login",
        json={
            "username": username,
            "password": PASSWORD,
        },
    )

    assert response.status_code == 200

    return {
        "Authorization": (
            f"Bearer {response.json()['access_token']}"
        ),
    }


def test_registered_user_survives_reopening(database_path):

    with database_client(database_path) as (client, _):

        original_user = register(
            client,
            "persistent_user",
        )

    assert database_path.exists()

    with database_client(database_path) as (client, _):

        headers = login(
            client,
            "persistent_user",
        )

        response = client.get(
            f"{AUTH}/me",
            headers=headers,
        )

        assert response.status_code == 200

        assert response.json() == original_user


def test_password_hash_survives_reopening(database_path):

    with database_client(database_path) as (client, _):

        original_user = register(
            client,
            "persistent_password_user",
        )

    with database_client(database_path) as (_, SessionLocal):

        with SessionLocal() as db:

            repository = UserRepository(db)

            user = repository.get_by_id(
                original_user["id"]
            )

            assert user is not None

            assert user.password_hash is not None

            assert user.password_hash != PASSWORD

            assert user.password_hash.startswith(
                "$argon2id$"
            )

            assert verify_password(
                PASSWORD,
                user.password_hash,
            )


def test_authenticated_practice_survives_reopening(
    database_path,
):

    with database_client(database_path) as (client, _):

        register(client, "persistent_practice_user")

        headers = login(
            client,
            "persistent_practice_user",
        )

        response = client.put(
            f"{PROGRESS}/1",
            json={
                "status": "attempted",
                "notes": "Review time complexity.",
            },
            headers=headers,
        )

        assert response.status_code == 200

        response = client.post(
            SESSIONS,
            json={
                "problem_id": 1,
                "duration_minutes": 40,
                "solved": True,
            },
            headers=headers,
        )

        assert response.status_code == 201

        session_id = response.json()["id"]

    with database_client(database_path) as (client, _):

        headers = login(
            client,
            "persistent_practice_user",
        )

        response = client.get(
            SESSIONS,
            headers=headers,
        )

        assert response.status_code == 200

        sessions = response.json()

        assert len(sessions) == 1
        assert sessions[0]["id"] == session_id
        assert sessions[0]["duration_minutes"] == 40

        response = client.get(
            f"{PROGRESS}/1",
            headers=headers,
        )

        assert response.status_code == 200

        assert response.json()["status"] == "solved"

        assert response.json()["notes"] == (
            "Review time complexity."
        )

        response = client.get(
            f"{SESSIONS}/summary",
            headers=headers,
        )

        assert response.status_code == 200

        assert response.json()["total_minutes"] == 40


def test_user_isolation_survives_reopening(database_path):

    with database_client(database_path) as (client, _):

        register(client, "persistent_owner_a")
        register(client, "persistent_owner_b")

        headers_a = login(
            client,
            "persistent_owner_a",
        )

        response = client.post(
            SESSIONS,
            json={
                "problem_id": 1,
                "duration_minutes": 35,
                "solved": True,
            },
            headers=headers_a,
        )

        assert response.status_code == 201

    with database_client(database_path) as (client, _):

        headers_a = login(
            client,
            "persistent_owner_a",
        )

        headers_b = login(
            client,
            "persistent_owner_b",
        )

        response = client.get(
            SESSIONS,
            headers=headers_a,
        )

        assert response.status_code == 200
        assert len(response.json()) == 1

        response = client.get(
            SESSIONS,
            headers=headers_b,
        )

        assert response.status_code == 200
        assert response.json() == []

        response = client.get(
            f"{PROGRESS}/1",
            headers=headers_b,
        )

        assert response.status_code == 200
        assert response.json()["status"] == "pending"
