
from datetime import date, timedelta

from fastapi.testclient import TestClient

from sqlalchemy import create_engine, event, select
from sqlalchemy.orm import sessionmaker

from app.db.base import Base
from app.main import app

from app.models import (
    Problem,
    ProblemProgress,
    PracticeSession,
)

from app.repositories.problem_repository import (
    ProblemRepository,
)

from app.repositories.progress_repository import (
    ProgressRepository,
)

from app.repositories.session_repository import (
    SessionRepository,
)

from app.services.problem_service import ProblemService
from app.services.progress_service import ProgressService
from app.services.session_service import SessionService

from app.schemas.session import SessionCreate
from app.schemas.progress import ProblemStatus


def test_future_date_streak(
    session_repository,
    session_service,
    test_user,
):

    today = date.today()

    session_repository.create(
        test_user.id,
        SessionCreate(
            problem_id=1,
            duration_minutes=20,
            solved=True,
            practice_date=today,
        ),
    )

    future_session = SessionCreate(
        problem_id=1,
        duration_minutes=20,
        solved=True,
        practice_date=today + timedelta(days=1),
    )

    session_repository.create(
        test_user.id,
        future_session,
    )

    current, longest = (
        session_service.calculate_streaks()
    )

    assert current == 1
    assert longest == 1


def test_invalid_problem_no_side_effects(db):

    with TestClient(app) as client:

        response = client.post(
            "/api/v1/sessions",
            json={
                "problem_id": 999999,
                "duration_minutes": 20,
                "solved": True,
            },
        )

        assert response.status_code == 404

    sessions = db.scalars(
        select(PracticeSession)
    ).all()

    progress = db.scalars(
        select(ProblemProgress)
    ).all()

    assert len(sessions) == 0
    assert len(progress) == 0


def make_file_engine(database_path):

    engine = create_engine(
        f"sqlite:///{database_path}",
        connect_args={
            "check_same_thread": False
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

    return engine


def test_database_reopen_persistence(tmp_path):

    database_path = (
        tmp_path / "leetrack_persistence.db"
    )

    engine = make_file_engine(database_path)

    Base.metadata.create_all(bind=engine)

    SessionLocal = sessionmaker(
        bind=engine,
        autoflush=False,
        expire_on_commit=False,
    )

    try:

        with SessionLocal() as db:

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

            problem_service = ProblemService(
                ProblemRepository(db)
            )

            progress_repository = (
                ProgressRepository(db)
            )

            user = (
                progress_repository
                .get_or_create_default_user()
            )

            user_id = user.id

            progress_service = ProgressService(
                problem_service=problem_service,
                repository=progress_repository,
                user_id=user_id,
            )

            session_service = SessionService(
                progress_service=progress_service,
                repository=SessionRepository(db),
            )

            created = session_service.create_session(
                SessionCreate(
                    problem_id=1,
                    duration_minutes=35,
                    solved=True,
                    practice_date=date.today(),
                )
            )

            assert created is not None

            session_id = created.id

    finally:

        engine.dispose()

    assert database_path.exists()

    # Reopen the physical database using a new engine.

    reopened_engine = make_file_engine(
        database_path
    )

    ReopenedSession = sessionmaker(
        bind=reopened_engine,
        autoflush=False,
        expire_on_commit=False,
    )

    try:

        with ReopenedSession() as db:

            session_repository = SessionRepository(db)

            progress_repository = ProgressRepository(db)

            saved_session = (
                session_repository.get_by_id(
                    user_id,
                    session_id,
                )
            )

            assert saved_session is not None
            assert saved_session.problem_id == 1
            assert saved_session.duration_minutes == 35
            assert saved_session.solved is True

            saved_progress = (
                progress_repository.get_by_problem(
                    user_id,
                    1,
                )
            )

            assert saved_progress is not None

            assert (
                saved_progress.status
                == ProblemStatus.SOLVED.value
            )

            assert (
                session_repository.count_sessions(
                    user_id
                ) == 1
            )

            assert (
                session_repository.get_total_minutes(
                    user_id
                ) == 35
            )

    finally:

        reopened_engine.dispose()
