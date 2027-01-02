
import pytest

from app.intelligence.weakness import (
    NEUTRAL_WEAKNESS,
    ProblemPractice,
    WeaknessAnalyzer,
    normalize_topics,
)

from app.intelligence.scoring import (
    ScoringEngine,
    ScoringFactors,
)

from app.schemas.progress import ProblemStatus


def make_practice(
    problem_id,
    topics,
    status,
):

    return ProblemPractice(
        problem_id=problem_id,
        topics=tuple(topics),
        status=status,
    )


def test_weakness_formula():

    result = WeaknessAnalyzer.calculate_weakness(
        practiced=10,
        solved=2,
    )

    assert result == pytest.approx(0.75)


def test_all_solved_weakness():

    result = WeaknessAnalyzer.calculate_weakness(
        practiced=10,
        solved=10,
    )

    assert result == pytest.approx(
        1 / 12
    )


def test_all_unsolved_weakness():

    result = WeaknessAnalyzer.calculate_weakness(
        practiced=10,
        solved=0,
    )

    assert result == pytest.approx(
        11 / 12
    )


def test_smoothing_small_sample():

    result = WeaknessAnalyzer.calculate_weakness(
        practiced=1,
        solved=0,
    )

    assert result == pytest.approx(
        2 / 3
    )

    assert 0 < result < 1


def test_cold_start_weakness():

    assert WeaknessAnalyzer.calculate_weakness(
        practiced=0,
        solved=0,
    ) == NEUTRAL_WEAKNESS

    profile = WeaknessAnalyzer.analyze(
        [],
        known_topics=["array", "stack"],
    )

    assert profile["array"].practiced == 0
    assert profile["array"].solved == 0
    assert profile["array"].weakness == 0.5
    assert profile["array"].success_rate is None
    assert profile["stack"].weakness == 0.5


def test_unknown_and_empty_topics():

    profile = {}

    assert WeaknessAnalyzer.get_topic_weakness(
        "unknown",
        profile,
    ) == 0.5

    assert WeaknessAnalyzer.get_problem_weakness(
        [],
        profile,
    ) == 0.5

    assert WeaknessAnalyzer.get_problem_weakness(
        ["unknown"],
        profile,
    ) == 0.5


def test_topic_normalization():

    result = normalize_topics(
        [
            " Array ",
            "ARRAY",
            "Hash   Table",
            "hash table",
            "",
            "   ",
        ]
    )

    assert result == (
        "array",
        "hash table",
    )


def test_normalized_topic_lookup():

    profile = WeaknessAnalyzer.analyze(
        [
            make_practice(
                1,
                ["Array"],
                ProblemStatus.ATTEMPTED,
            ),
        ]
    )

    result = WeaknessAnalyzer.get_topic_weakness(
        " ARRAY ",
        profile,
    )

    assert result == pytest.approx(
        2 / 3
    )


def test_pending_problems_not_counted():

    profile = WeaknessAnalyzer.analyze(
        [
            make_practice(
                1,
                ["array"],
                ProblemStatus.PENDING,
            ),
        ]
    )

    assert profile["array"].practiced == 0
    assert profile["array"].solved == 0
    assert profile["array"].weakness == 0.5


def test_multiple_topic_aggregation():

    profile = WeaknessAnalyzer.analyze(
        [
            make_practice(
                1,
                ["array", "hash table"],
                ProblemStatus.SOLVED,
            ),
            make_practice(
                2,
                ["array"],
                ProblemStatus.ATTEMPTED,
            ),
        ]
    )

    assert profile["array"].practiced == 2
    assert profile["array"].solved == 1
    assert profile["array"].unsolved == 1
    assert profile["array"].weakness == 0.5
    assert profile["array"].success_rate == 0.5

    assert profile["hash table"].practiced == 1
    assert profile["hash table"].solved == 1

    assert profile["hash table"].weakness == (
        pytest.approx(1 / 3)
    )


def test_duplicate_topics_counted_once():

    profile = WeaknessAnalyzer.analyze(
        [
            make_practice(
                1,
                ["array", "Array", " ARRAY "],
                ProblemStatus.SOLVED,
            ),
        ]
    )

    assert profile["array"].practiced == 1
    assert profile["array"].solved == 1


def test_problem_weakness_and_scoring():

    profile = WeaknessAnalyzer.analyze(
        [
            make_practice(
                1,
                ["array"],
                ProblemStatus.SOLVED,
            ),
            make_practice(
                2,
                ["stack"],
                ProblemStatus.ATTEMPTED,
            ),
        ]
    )

    weakness = (
        WeaknessAnalyzer.get_problem_weakness(
            ["array", "stack", "ARRAY"],
            profile,
        )
    )

    assert weakness == pytest.approx(0.5)

    result = ScoringEngine.calculate_score(
        ScoringFactors(
            weakness=weakness,
            revision=0.0,
            difficulty=0.0,
            continuity=0.0,
        )
    )

    assert result.total_score == pytest.approx(
        0.175
    )


def test_rank_topics_deterministically():

    profile = WeaknessAnalyzer.analyze(
        [
            make_practice(
                1,
                ["stack"],
                ProblemStatus.ATTEMPTED,
            ),
            make_practice(
                2,
                ["array"],
                ProblemStatus.ATTEMPTED,
            ),
            make_practice(
                3,
                ["tree"],
                ProblemStatus.SOLVED,
            ),
        ]
    )

    ranked = WeaknessAnalyzer.rank_topics(
        profile
    )

    assert [
        item.topic
        for item in ranked
    ] == [
        "array",
        "stack",
        "tree",
    ]

    reversed_profile = dict(
        reversed(list(profile.items()))
    )

    assert ranked == WeaknessAnalyzer.rank_topics(
        reversed_profile
    )


def test_invalid_practice_counts():

    invalid_counts = [
        (-1, 0),
        (1, -1),
        (1, 2),
        (1.5, 1),
        (True, 0),
        (1, False),
    ]

    for practiced, solved in invalid_counts:

        with pytest.raises(ValueError):

            WeaknessAnalyzer.calculate_weakness(
                practiced,
                solved,
            )


def test_invalid_and_duplicate_practice_records():

    with pytest.raises(ValueError):

        make_practice(
            0,
            ["array"],
            ProblemStatus.SOLVED,
        )

    with pytest.raises(ValueError):

        make_practice(
            1,
            ["array"],
            "invalid",
        )

    with pytest.raises(ValueError):

        normalize_topics(
            ["array", 123]
        )

    with pytest.raises(ValueError):

        normalize_topics("array")

    practice = make_practice(
        1,
        ["array"],
        ProblemStatus.SOLVED,
    )

    with pytest.raises(ValueError):

        WeaknessAnalyzer.analyze(
            [practice, practice]
        )
