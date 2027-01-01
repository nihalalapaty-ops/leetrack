
from datetime import date, timedelta

import pytest

from fastapi.testclient import TestClient

from sqlalchemy import select

from app.main import app

from app.models import (
    ProblemProgress,
    PracticeSession,
)

from app.schemas.progress import ProblemStatus

from tests.auth_helpers import (
    create_test_account,
    authorization_headers,
)


PROGRESS = "/api/v1/progress"
SESSIONS = "/api/v1/sessions"
RECOMMENDATIONS = "/api/v1/recommendations/daily"


@pytest.fixture
def client():

    with TestClient(app) as test_client:

        yield test_client


@pytest.fixture
def users(db):

    return (
        create_test_account(db, "user_a"),
        create_test_account(db, "user_b"),
    )


@pytest.fixture
def headers(users):

    user_a, user_b = users

    return (
        authorization_headers(user_a),
        authorization_headers(user_b),
    )


def update_progress(
    client,
    headers,
    status="solved",
    notes="",
    problem_id=1,
):

    response = client.put(
        f"{PROGRESS}/{problem_id}",
        headers=headers,
        json={
            "status": status,
            "notes": notes,
        },
    )

    assert response.status_code == 200

    return response.json()


def get_progress(client, headers, problem_id=1):

    response = client.get(
        f"{PROGRESS}/{problem_id}",
        headers=headers,
    )

    assert response.status_code == 200

    return response.json()


def create_session(
    client,
    headers,
    duration=20,
    solved=True,
    problem_id=1,
    practice_date=None,
):

    response = client.post(
        SESSIONS,
        headers=headers,
        json={
            "problem_id": problem_id,
            "duration_minutes": duration,
            "solved": solved,
            "practice_date": (
                practice_date or date.today()
            ).isoformat(),
        },
    )

    assert response.status_code == 201

    return response.json()


def get_sessions(client, headers):

    response = client.get(
        SESSIONS,
        headers=headers,
    )

    assert response.status_code == 200

    return response.json()


def get_summary(client, headers, url):

    response = client.get(
        f"{url}/summary",
        headers=headers,
    )

    assert response.status_code == 200

    return response.json()


def get_recommendation_ids(client, headers):

    response = client.post(
        RECOMMENDATIONS,
        headers=headers,
        json={
            "skill_level": "intermediate",
            "preferred_difficulty": "easy",
            "daily_goal": 3,
            "practice_minutes": 60,
        },
    )

    assert response.status_code == 200

    return [
        item["problem"]["id"]
        for item in response.json()["recommendations"]
    ]


def test_progress_isolation(client, headers):

    a, b = headers

    update_progress(client, a)

    assert get_progress(client, a)["status"] == "solved"
    assert get_progress(client, b)["status"] == "pending"


def test_same_problem_independent_status(client, headers):

    a, b = headers

    update_progress(client, a, status="solved")
    update_progress(client, b, status="attempted")

    assert get_progress(client, a)["status"] == "solved"
    assert get_progress(client, b)["status"] == "attempted"


def test_progress_notes_isolation(client, headers):

    a, b = headers

    update_progress(client, a, notes="User A notes")
    update_progress(client, b, notes="User B notes")

    assert get_progress(client, a)["notes"] == "User A notes"
    assert get_progress(client, b)["notes"] == "User B notes"


def test_progress_summary_isolation(client, headers):

    a, b = headers

    update_progress(client, a)

    summary_a = get_summary(client, a, PROGRESS)
    summary_b = get_summary(client, b, PROGRESS)

    assert summary_a["solved"] == 1
    assert summary_b["solved"] == 0


def test_session_list_isolation(client, headers):

    a, b = headers

    session = create_session(client, a)

    assert get_sessions(client, a) == [session]
    assert get_sessions(client, b) == []


def test_session_minutes_isolation(client, headers):

    a, b = headers

    create_session(client, a, duration=20)
    create_session(client, b, duration=40)

    summary_a = get_summary(client, a, SESSIONS)
    summary_b = get_summary(client, b, SESSIONS)

    assert summary_a["total_minutes"] == 20
    assert summary_b["total_minutes"] == 40


def test_session_solved_count_isolation(client, headers):

    a, b = headers

    create_session(client, a, solved=True)
    create_session(client, b, solved=False)

    assert get_summary(
        client, a, SESSIONS
    )["solved_sessions"] == 1

    assert get_summary(
        client, b, SESSIONS
    )["solved_sessions"] == 0


def test_streak_isolation(client, headers):

    a, b = headers

    today = date.today()

    create_session(
        client,
        a,
        practice_date=today,
    )

    create_session(
        client,
        a,
        practice_date=today - timedelta(days=1),
    )

    create_session(
        client,
        b,
        practice_date=today,
    )

    assert get_summary(
        client, a, SESSIONS
    )["current_streak"] == 2

    assert get_summary(
        client, b, SESSIONS
    )["current_streak"] == 1


def test_session_progress_isolation(client, headers):

    a, b = headers

    create_session(client, a)

    assert get_progress(client, a)["status"] == "solved"
    assert get_progress(client, b)["status"] == "pending"


def test_recommendation_isolation(client, headers):

    a, b = headers

    initial_ids = get_recommendation_ids(client, a)

    assert initial_ids

    problem_id = initial_ids[0]

    update_progress(
        client,
        a,
        problem_id=problem_id,
    )

    assert problem_id not in get_recommendation_ids(client, a)
    assert problem_id in get_recommendation_ids(client, b)


def test_database_progress_ownership(
    client,
    headers,
    users,
    db,
):

    a, b = headers
    user_a, user_b = users

    update_progress(client, a)
    update_progress(client, b, status="attempted")

    records = db.scalars(
        select(ProblemProgress)
    ).all()

    assert len(records) == 2

    assert {record.user_id for record in records} == {
        user_a.id,
        user_b.id,
    }


def test_database_session_ownership(
    client,
    headers,
    users,
    db,
):

    a, b = headers
    user_a, user_b = users

    create_session(client, a)
    create_session(client, b)

    records = db.scalars(
        select(PracticeSession)
    ).all()

    assert len(records) == 2

    assert {record.user_id for record in records} == {
        user_a.id,
        user_b.id,
    }


def test_legacy_progress_preserved(
    client,
    headers,
    test_user,
    progress_repository,
):

    a, b = headers

    progress_repository.upsert(
        user_id=test_user.id,
        problem_id=1,
        status=ProblemStatus.SOLVED,
        notes="Legacy notes",
    )

    assert get_progress(client, a)["status"] == "pending"
    assert get_progress(client, b)["status"] == "pending"

    update_progress(client, a, status="attempted")

    legacy_record = progress_repository.get_by_problem(
        test_user.id,
        1,
    )

    assert legacy_record.status == "solved"
    assert legacy_record.notes == "Legacy notes"


def test_client_cannot_choose_session_owner(
    client,
    headers,
    users,
    db,
):

    a, b = headers
    user_a, user_b = users

    response = client.post(
        SESSIONS,
        headers=a,
        json={
            "problem_id": 1,
            "duration_minutes": 20,
            "solved": True,
            "user_id": user_b.id,
        },
    )

    # Either reject the extra field or ignore it.
    assert response.status_code in (201, 422)

    records = db.scalars(
        select(PracticeSession)
    ).all()

    assert all(
        record.user_id == user_a.id
        for record in records
    )

    if response.status_code == 201:
        assert len(records) == 1
    else:
        assert len(records) == 0

    assert get_sessions(client, b) == []
