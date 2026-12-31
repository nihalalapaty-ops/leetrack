
import pytest

from sqlalchemy import create_engine, select, func
from sqlalchemy.orm import Session

from app.db.base import Base
from app.models import Problem
from app.db.seed_db import seed_problems
from app.seeds.problems import PROBLEMS


@pytest.fixture
def db():
    engine = create_engine("sqlite:///:memory:")

    Base.metadata.create_all(engine)

    try:
        with Session(engine) as session:
            yield session
    finally:
        engine.dispose()


def count_problems(db):
    return db.scalar(
        select(func.count()).select_from(Problem)
    )


def test_seed_inserts_problems(db):
    inserted = seed_problems(db)

    assert inserted == 15


def test_seed_problem_count(db):
    seed_problems(db)

    assert count_problems(db) == 15


def test_seed_is_idempotent(db):
    seed_problems(db)

    inserted = seed_problems(db)

    assert inserted == 0
    assert count_problems(db) == 15


def test_seed_easy_problems(db):
    seed_problems(db)

    count = db.scalar(
        select(func.count())
        .select_from(Problem)
        .where(Problem.difficulty == "easy")
    )

    assert count == 6


def test_seed_medium_problems(db):
    seed_problems(db)

    count = db.scalar(
        select(func.count())
        .select_from(Problem)
        .where(Problem.difficulty == "medium")
    )

    assert count == 6


def test_seed_hard_problems(db):
    seed_problems(db)

    count = db.scalar(
        select(func.count())
        .select_from(Problem)
        .where(Problem.difficulty == "hard")
    )

    assert count == 3


def test_seed_problem_details(db):
    seed_problems(db)

    problem = db.get(Problem, 1)

    assert problem.title == "Two Sum"
    assert problem.difficulty == "easy"
    assert problem.topic == "Array"


def test_seed_problem_urls(db):
    seed_problems(db)

    problems = db.scalars(
        select(Problem)
    ).all()

    assert all(
        problem.url.startswith(
            "https://leetcode.com/problems/"
        )
        for problem in problems
    )


def test_seed_unique_problem_ids():
    ids = [problem[0] for problem in PROBLEMS]

    assert len(ids) == len(set(ids))


def test_seed_preserves_existing_problem(db):
    existing = Problem(
        id=1,
        title="Custom Two Sum",
        difficulty="easy",
        topic="Array",
        url="https://leetcode.com/problems/two-sum/",
    )

    db.add(existing)
    db.commit()

    inserted = seed_problems(db)

    assert inserted == 14
    assert count_problems(db) == 15

    assert db.get(Problem, 1).title == "Custom Two Sum"
