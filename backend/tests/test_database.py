
import pytest

from sqlalchemy import create_engine, event, inspect
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.db.base import Base
from app.models import (
    User,
    Problem,
    ProblemProgress,
    PracticeSession,
)


@pytest.fixture
def db():
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    @event.listens_for(engine, "connect")
    def enable_foreign_keys(connection, record):
        cursor = connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    Base.metadata.create_all(engine)

    try:
        with Session(engine) as session:
            yield session
    finally:
        engine.dispose()


def create_user(db):
    user = User(
        username="test_user",
        email="test@example.com",
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    return user


def create_problem(db):
    problem = Problem(
        id=1,
        title="Two Sum",
        difficulty="easy",
        topic="Array",
        url="https://leetcode.com/problems/two-sum/",
    )

    db.add(problem)
    db.commit()
    db.refresh(problem)

    return problem


def test_database_tables_created(db):
    tables = inspect(db.get_bind()).get_table_names()

    assert set(tables) == {
        "users",
        "problems",
        "problem_progress",
        "practice_sessions",
    }


def test_create_user(db):
    user = create_user(db)

    assert user.id is not None
    assert user.username == "test_user"


def test_duplicate_username(db):
    create_user(db)

    db.add(
        User(
            username="test_user",
            email="another@example.com",
        )
    )

    with pytest.raises(IntegrityError):
        db.commit()

    db.rollback()


def test_duplicate_email(db):
    create_user(db)

    db.add(
        User(
            username="another_user",
            email="test@example.com",
        )
    )

    with pytest.raises(IntegrityError):
        db.commit()

    db.rollback()


def test_create_problem(db):
    problem = create_problem(db)

    assert problem.id == 1
    assert problem.title == "Two Sum"
    assert problem.difficulty == "easy"


def test_create_progress(db):
    user = create_user(db)
    problem = create_problem(db)

    progress = ProblemProgress(
        user_id=user.id,
        problem_id=problem.id,
        status="solved",
    )

    db.add(progress)
    db.commit()
    db.refresh(progress)

    assert progress.status == "solved"
    assert progress.id is not None


def test_duplicate_progress(db):
    user = create_user(db)
    problem = create_problem(db)

    db.add(
        ProblemProgress(
            user_id=user.id,
            problem_id=problem.id,
        )
    )

    db.commit()

    db.add(
        ProblemProgress(
            user_id=user.id,
            problem_id=problem.id,
        )
    )

    with pytest.raises(IntegrityError):
        db.commit()

    db.rollback()


def test_create_practice_session(db):
    user = create_user(db)
    problem = create_problem(db)

    session = PracticeSession(
        user_id=user.id,
        problem_id=problem.id,
        duration_minutes=25,
        solved=True,
    )

    db.add(session)
    db.commit()
    db.refresh(session)

    assert session.id is not None
    assert session.duration_minutes == 25
    assert session.solved is True


def test_model_relationships(db):
    user = create_user(db)
    problem = create_problem(db)

    progress = ProblemProgress(
        user_id=user.id,
        problem_id=problem.id,
        status="attempted",
    )

    db.add(progress)
    db.commit()

    assert progress.user.username == "test_user"
    assert progress.problem.title == "Two Sum"
    assert len(user.progress_records) == 1


def test_invalid_foreign_key(db):
    problem = create_problem(db)

    db.add(
        ProblemProgress(
            user_id=999999,
            problem_id=problem.id,
        )
    )

    with pytest.raises(IntegrityError):
        db.commit()

    db.rollback()
