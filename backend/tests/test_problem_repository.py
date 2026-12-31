
import pytest

from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.db.base import Base
from app.db.seed_db import seed_problems
from app.repositories.problem_repository import ProblemRepository


@pytest.fixture
def repository():
    engine = create_engine("sqlite:///:memory:")

    Base.metadata.create_all(engine)

    try:
        with Session(engine) as db:
            seed_problems(db)

            yield ProblemRepository(db)

    finally:
        engine.dispose()


def test_repository_get_problem_by_id(repository):
    problem = repository.get_by_id(1)

    assert problem is not None
    assert problem.title == "Two Sum"


def test_repository_missing_problem(repository):
    problem = repository.get_by_id(999999)

    assert problem is None


def test_repository_get_all(repository):
    problems, total = repository.get_all(
        page_size=20
    )

    assert total == 15
    assert len(problems) == 15


def test_repository_filter_easy(repository):
    problems, total = repository.get_all(
        difficulty="easy"
    )

    assert total == 6

    assert all(
        p.difficulty == "easy"
        for p in problems
    )


def test_repository_filter_medium(repository):
    problems, total = repository.get_all(
        difficulty="medium"
    )

    assert total == 6


def test_repository_filter_hard(repository):
    problems, total = repository.get_all(
        difficulty="hard"
    )

    assert total == 3


def test_repository_filter_topic(repository):
    problems, total = repository.get_all(
        topic="Array"
    )

    assert total == 2

    assert all(
        p.topic == "Array"
        for p in problems
    )


def test_repository_search(repository):
    problems, total = repository.get_all(
        search="SUM"
    )

    assert total == 2

    assert {p.title for p in problems} == {
        "Two Sum",
        "3Sum",
    }


def test_repository_pagination(repository):
    first_page, total = repository.get_all(
        page=1,
        page_size=5,
    )

    second_page, _ = repository.get_all(
        page=2,
        page_size=5,
    )

    assert total == 15
    assert len(first_page) == 5
    assert len(second_page) == 5

    first_ids = {p.id for p in first_page}
    second_ids = {p.id for p in second_page}

    assert first_ids.isdisjoint(second_ids)


def test_repository_empty_results(repository):
    problems, total = repository.get_all(
        search="nonexistent_problem_xyz"
    )

    assert total == 0
    assert problems == []
