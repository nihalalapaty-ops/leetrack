
import pytest

from app.intelligence.weakness import (
    normalize_topics,
)

from app.schemas.progress import (
    ProblemStatus,
    ProgressUpdate,
)

from app.services.progress_service import (
    ProgressService,
)

from app.services.weakness_service import (
    WeaknessService,
)

from tests.auth_helpers import (
    create_test_account,
)


@pytest.fixture
def weakness_service(progress_service):

    return WeaknessService(
        progress_service
    )


def test_new_user_has_neutral_profile(
    weakness_service,
    problem_service,
):

    profile = weakness_service.get_topic_profile()

    expected_topics = normalize_topics(
        topic
        for problem in problem_service.get_problems()
        for topic in problem.topics
    )

    assert profile

    assert set(profile) == set(
        expected_topics
    )

    assert all(
        item.practiced == 0
        and item.solved == 0
        and item.weakness == 0.5
        for item in profile.values()
    )


def test_profile_uses_persisted_progress(
    weakness_service,
    progress_service,
    problem_service,
):

    problem = problem_service.get_problem_by_id(
        1
    )

    assert problem is not None

    progress_service.update_progress(
        1,
        ProgressUpdate(
            status=ProblemStatus.ATTEMPTED,
            notes="Practicing this problem",
        ),
    )

    profile = weakness_service.get_topic_profile()

    for topic in normalize_topics(
        problem.topics
    ):

        assert profile[topic].practiced == 1
        assert profile[topic].solved == 0

        assert profile[topic].weakness == (
            pytest.approx(2 / 3)
        )

    progress_service.update_progress(
        1,
        ProgressUpdate(
            status=ProblemStatus.SOLVED,
            notes="Solved successfully",
        ),
    )

    updated = weakness_service.get_topic_profile()

    for topic in normalize_topics(
        problem.topics
    ):

        assert updated[topic].practiced == 1
        assert updated[topic].solved == 1

        assert updated[topic].weakness == (
            pytest.approx(1 / 3)
        )


def test_problem_weakness_and_missing_problem(
    weakness_service,
    progress_service,
    problem_service,
):

    progress_service.update_progress(
        1,
        ProgressUpdate(
            status=ProblemStatus.ATTEMPTED,
        ),
    )

    profile = weakness_service.get_topic_profile()

    assert weakness_service.get_problem_weakness(
        1,
        profile=profile,
    ) == pytest.approx(2 / 3)

    assert weakness_service.get_problem_weakness(
        1,
    ) == pytest.approx(2 / 3)

    missing_id = max(
        problem.id
        for problem in problem_service.get_problems()
    ) + 1

    assert weakness_service.get_problem_weakness(
        missing_id
    ) is None

    ranked = weakness_service.get_ranked_topics()

    assert ranked[0].weakness == pytest.approx(
        2 / 3
    )


def test_weakness_profile_isolated_between_users(
    db,
    problem_service,
    progress_repository,
):

    user_a = create_test_account(
        db,
        username="weakness_user_a",
    )

    user_b = create_test_account(
        db,
        username="weakness_user_b",
    )

    progress_a = ProgressService(
        problem_service=problem_service,
        repository=progress_repository,
        user_id=user_a.id,
    )

    progress_b = ProgressService(
        problem_service=problem_service,
        repository=progress_repository,
        user_id=user_b.id,
    )

    progress_a.update_progress(
        1,
        ProgressUpdate(
            status=ProblemStatus.ATTEMPTED,
        ),
    )

    progress_b.update_progress(
        1,
        ProgressUpdate(
            status=ProblemStatus.SOLVED,
        ),
    )

    service_a = WeaknessService(
        progress_a
    )

    service_b = WeaknessService(
        progress_b
    )

    assert service_a.get_problem_weakness(
        1
    ) == pytest.approx(2 / 3)

    assert service_b.get_problem_weakness(
        1
    ) == pytest.approx(1 / 3)


def test_other_users_history_does_not_affect_new_user(
    db,
    problem_service,
    progress_repository,
):

    existing_user = create_test_account(
        db,
        username="weakness_existing",
    )

    new_user = create_test_account(
        db,
        username="weakness_new",
    )

    existing_progress = ProgressService(
        problem_service=problem_service,
        repository=progress_repository,
        user_id=existing_user.id,
    )

    new_progress = ProgressService(
        problem_service=problem_service,
        repository=progress_repository,
        user_id=new_user.id,
    )

    existing_progress.update_progress(
        1,
        ProgressUpdate(
            status=ProblemStatus.SOLVED,
        ),
    )

    new_service = WeaknessService(
        new_progress
    )

    profile = new_service.get_topic_profile()

    assert all(
        item.practiced == 0
        and item.solved == 0
        and item.weakness == 0.5
        for item in profile.values()
    )

    assert new_service.get_problem_weakness(
        1
    ) == 0.5
