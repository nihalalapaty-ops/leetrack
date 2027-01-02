
import pytest

from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.models import Problem
from app.db.session import get_db
from app.main import app

from app.core.rate_limiter import (
    login_rate_limiter,
    register_rate_limiter,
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

from app.data.problems import PROBLEMS


@pytest.fixture(autouse=True)
def reset_rate_limiters():

    login_rate_limiter.reset()

    register_rate_limiter.reset()

    try:

        yield

    finally:

        login_rate_limiter.reset()

        register_rate_limiter.reset()


@pytest.fixture
def db():

    engine = create_engine(
        "sqlite://",
        connect_args={
            "check_same_thread": False,
        },
        poolclass=StaticPool,
    )

    @event.listens_for(engine, "connect")
    def enable_foreign_keys(
        dbapi_connection,
        connection_record,
    ):

        cursor = dbapi_connection.cursor()

        cursor.execute("PRAGMA foreign_keys=ON")

        cursor.close()

    Problem.metadata.create_all(bind=engine)

    TestingSessionLocal = sessionmaker(
        bind=engine,
        autoflush=False,
        expire_on_commit=False,
    )

    session = TestingSessionLocal()

    try:

        for problem in PROBLEMS:

            if hasattr(problem, "model_dump"):

                data = problem.model_dump(
                    mode="json"
                )

            else:

                data = dict(problem)

            difficulty = data["difficulty"]

            if hasattr(difficulty, "value"):

                difficulty = difficulty.value

            topics = data.get("topics", [])

            topic = data.get("topic")

            if topic is None:

                topic = ",".join(topics)

            session.add(
                Problem(
                    id=data["id"],
                    title=data["title"],
                    difficulty=difficulty,
                    topic=topic,
                    url=str(data["url"]),
                )
            )

        session.commit()

        yield session

    finally:

        session.close()

        engine.dispose()


@pytest.fixture
def problem_service(db):

    return ProblemService(
        ProblemRepository(db)
    )


@pytest.fixture
def progress_repository(db):

    return ProgressRepository(db)


@pytest.fixture
def session_repository(db):

    return SessionRepository(db)


@pytest.fixture
def test_user(progress_repository):

    return (
        progress_repository
        .get_or_create_default_user()
    )


@pytest.fixture
def progress_service(
    problem_service,
    progress_repository,
    test_user,
):

    return ProgressService(
        problem_service=problem_service,
        repository=progress_repository,
        user_id=test_user.id,
    )


@pytest.fixture
def session_service(
    progress_service,
    session_repository,
):

    return SessionService(
        progress_service=progress_service,
        repository=session_repository,
    )


@pytest.fixture(autouse=True)
def override_database(db):

    previous_overrides = (
        app.dependency_overrides.copy()
    )

    def override_get_db():

        yield db

    app.dependency_overrides[get_db] = (
        override_get_db
    )

    try:

        yield

    finally:

        app.dependency_overrides.clear()

        app.dependency_overrides.update(
            previous_overrides
        )
