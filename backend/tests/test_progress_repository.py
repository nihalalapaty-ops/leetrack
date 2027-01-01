
from sqlalchemy.orm import Session

from app.models import User

from app.repositories.progress_repository import (
    ProgressRepository,
)

from app.schemas.progress import ProblemStatus


def test_create_progress(
    progress_repository,
    test_user,
):

    record = progress_repository.upsert(
        user_id=test_user.id,
        problem_id=1,
        status=ProblemStatus.SOLVED,
        notes="Solved using hashmap",
    )

    assert record.id is not None
    assert record.problem_id == 1
    assert record.user_id == test_user.id
    assert record.status == "solved"
    assert record.notes == "Solved using hashmap"


def test_get_progress(
    progress_repository,
    test_user,
):

    progress_repository.upsert(
        test_user.id,
        1,
        ProblemStatus.ATTEMPTED,
    )

    record = progress_repository.get_by_problem(
        test_user.id,
        1,
    )

    assert record is not None
    assert record.status == "attempted"


def test_missing_progress(
    progress_repository,
    test_user,
):

    record = progress_repository.get_by_problem(
        test_user.id,
        1,
    )

    assert record is None


def test_update_progress(
    progress_repository,
    test_user,
):

    progress_repository.upsert(
        test_user.id,
        1,
        ProblemStatus.ATTEMPTED,
        "First attempt",
    )

    record = progress_repository.upsert(
        test_user.id,
        1,
        ProblemStatus.SOLVED,
        "Successfully solved",
    )

    assert record.status == "solved"
    assert record.notes == "Successfully solved"


def test_no_duplicate_progress(
    progress_repository,
    test_user,
):

    first = progress_repository.upsert(
        test_user.id,
        1,
        ProblemStatus.ATTEMPTED,
    )

    first_id = first.id

    second = progress_repository.upsert(
        test_user.id,
        1,
        ProblemStatus.SOLVED,
    )

    records = progress_repository.get_all(
        test_user.id
    )

    assert first_id == second.id
    assert len(records) == 1


def test_list_user_progress(
    progress_repository,
    test_user,
):

    progress_repository.upsert(
        test_user.id,
        1,
        ProblemStatus.SOLVED,
    )

    progress_repository.upsert(
        test_user.id,
        20,
        ProblemStatus.ATTEMPTED,
    )

    records = progress_repository.get_all(
        test_user.id
    )

    assert len(records) == 2

    assert {
        record.problem_id
        for record in records
    } == {1, 20}


def test_count_solved(
    progress_repository,
    test_user,
):

    progress_repository.upsert(
        test_user.id,
        1,
        ProblemStatus.SOLVED,
    )

    progress_repository.upsert(
        test_user.id,
        20,
        ProblemStatus.SOLVED,
    )

    count = progress_repository.count_by_status(
        test_user.id,
        ProblemStatus.SOLVED,
    )

    assert count == 2

    assert progress_repository.get_solved_ids(
        test_user.id
    ) == [1, 20]


def test_count_attempted(
    progress_repository,
    test_user,
):

    progress_repository.upsert(
        test_user.id,
        1,
        ProblemStatus.ATTEMPTED,
    )

    progress_repository.upsert(
        test_user.id,
        20,
        ProblemStatus.SOLVED,
    )

    count = progress_repository.count_by_status(
        test_user.id,
        ProblemStatus.ATTEMPTED,
    )

    assert count == 1


def test_user_isolation(
    db,
    progress_repository,
    test_user,
):

    second_user = User(
        username="second_user",
        email="second@example.invalid",
    )

    db.add(second_user)
    db.commit()
    db.refresh(second_user)

    progress_repository.upsert(
        test_user.id,
        1,
        ProblemStatus.SOLVED,
    )

    progress_repository.upsert(
        second_user.id,
        1,
        ProblemStatus.ATTEMPTED,
    )

    first_record = (
        progress_repository.get_by_problem(
            test_user.id,
            1,
        )
    )

    second_record = (
        progress_repository.get_by_problem(
            second_user.id,
            1,
        )
    )

    assert first_record.status == "solved"
    assert second_record.status == "attempted"

    assert len(
        progress_repository.get_all(test_user.id)
    ) == 1

    assert len(
        progress_repository.get_all(second_user.id)
    ) == 1


def test_progress_persistence(
    db,
    progress_repository,
    test_user,
):

    user_id = test_user.id

    progress_repository.upsert(
        user_id,
        1,
        ProblemStatus.SOLVED,
        "Persistent progress",
    )

    engine = db.get_bind()

    db.close()

    with Session(bind=engine) as new_session:

        new_repository = ProgressRepository(
            new_session
        )

        record = new_repository.get_by_problem(
            user_id,
            1,
        )

        assert record is not None
        assert record.status == "solved"
        assert record.notes == "Persistent progress"
