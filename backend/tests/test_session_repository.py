
from datetime import date

import pytest

from sqlalchemy.orm import Session

from app.models import User

from app.repositories.session_repository import (
    SessionRepository,
)

from app.schemas.session import SessionCreate
from app.schemas.progress import ProblemStatus


def make_request(
    problem_id=1,
    duration=20,
    solved=True,
):

    return SessionCreate(
        problem_id=problem_id,
        duration_minutes=duration,
        solved=solved,
        practice_date=date.today(),
    )


def test_create_session(
    session_repository,
    test_user,
):

    record = session_repository.create(
        test_user.id,
        make_request(),
    )

    assert record.id is not None
    assert record.user_id == test_user.id
    assert record.problem_id == 1
    assert record.duration_minutes == 20
    assert record.solved is True


def test_get_session(
    session_repository,
    test_user,
):

    created = session_repository.create(
        test_user.id,
        make_request(),
    )

    record = session_repository.get_by_id(
        test_user.id,
        created.id,
    )

    assert record is not None
    assert record.id == created.id


def test_missing_session(
    session_repository,
    test_user,
):

    record = session_repository.get_by_id(
        test_user.id,
        999999,
    )

    assert record is None


def test_list_sessions(
    session_repository,
    test_user,
):

    session_repository.create(
        test_user.id,
        make_request(problem_id=1),
    )

    session_repository.create(
        test_user.id,
        make_request(problem_id=20),
    )

    records = session_repository.get_all(
        test_user.id
    )

    assert len(records) == 2

    assert {
        record.problem_id
        for record in records
    } == {1, 20}


def test_session_auto_increment(
    session_repository,
    test_user,
):

    first = session_repository.create(
        test_user.id,
        make_request(),
    )

    second = session_repository.create(
        test_user.id,
        make_request(),
    )

    assert first.id != second.id
    assert second.id > first.id


def test_total_minutes(
    session_repository,
    test_user,
):

    assert session_repository.get_total_minutes(
        test_user.id
    ) == 0

    session_repository.create(
        test_user.id,
        make_request(duration=20),
    )

    session_repository.create(
        test_user.id,
        make_request(duration=40),
    )

    assert session_repository.get_total_minutes(
        test_user.id
    ) == 60


def test_count_solved_sessions(
    session_repository,
    test_user,
):

    session_repository.create(
        test_user.id,
        make_request(solved=True),
    )

    session_repository.create(
        test_user.id,
        make_request(solved=False),
    )

    assert session_repository.count_sessions(
        test_user.id
    ) == 2

    assert session_repository.count_solved_sessions(
        test_user.id
    ) == 1


def test_user_isolation(
    db,
    session_repository,
    test_user,
):

    second_user = User(
        username="session_user",
        email="session_user@example.invalid",
    )

    db.add(second_user)
    db.commit()
    db.refresh(second_user)

    first = session_repository.create(
        test_user.id,
        make_request(duration=20),
    )

    session_repository.create(
        second_user.id,
        make_request(duration=40),
    )

    assert session_repository.count_sessions(
        test_user.id
    ) == 1

    assert session_repository.count_sessions(
        second_user.id
    ) == 1

    assert session_repository.get_by_id(
        second_user.id,
        first.id,
    ) is None

    assert session_repository.get_total_minutes(
        test_user.id
    ) == 20

    assert session_repository.get_total_minutes(
        second_user.id
    ) == 40


def test_session_persistence(
    db,
    session_repository,
    test_user,
):

    user_id = test_user.id

    record = session_repository.create(
        user_id,
        make_request(duration=35),
    )

    session_id = record.id
    engine = db.get_bind()

    db.close()

    with Session(bind=engine) as new_session:

        repository = SessionRepository(
            new_session
        )

        saved = repository.get_by_id(
            user_id,
            session_id,
        )

        assert saved is not None
        assert saved.duration_minutes == 35
        assert saved.solved is True


def test_session_transaction_rollback(
    session_service,
    session_repository,
    progress_service,
    test_user,
    monkeypatch,
):

    original_update = (
        progress_service.update_progress
    )

    def failing_update(*args, **kwargs):

        original_update(*args, **kwargs)

        raise RuntimeError(
            "Simulated progress update failure"
        )

    monkeypatch.setattr(
        progress_service,
        "update_progress",
        failing_update,
    )

    with pytest.raises(
        RuntimeError,
        match="Simulated progress update failure",
    ):

        session_service.create_session(
            make_request()
        )

    assert session_repository.count_sessions(
        test_user.id
    ) == 0

    progress = progress_service.get_progress(1)

    assert progress.status == ProblemStatus.PENDING

    assert progress_service.repository.get_by_problem(
        test_user.id,
        1,
    ) is None
