
import pytest

from app.intelligence.scoring import (
    WEAKNESS_WEIGHT,
    REVISION_WEIGHT,
    DIFFICULTY_WEIGHT,
    CONTINUITY_WEIGHT,
    ScoringFactors,
    ScoringEngine,
)


def make_factors(
    weakness=0.8,
    revision=0.6,
    difficulty=0.9,
    continuity=0.7,
):

    return ScoringFactors(
        weakness=weakness,
        revision=revision,
        difficulty=difficulty,
        continuity=continuity,
    )


def test_weights_sum_to_one():

    total = (
        WEAKNESS_WEIGHT
        + REVISION_WEIGHT
        + DIFFICULTY_WEIGHT
        + CONTINUITY_WEIGHT
    )

    assert total == pytest.approx(1.0)


def test_weighted_score_calculation():

    result = ScoringEngine.calculate_score(
        make_factors()
    )

    assert result.total_score == pytest.approx(0.75)


def test_weakness_only_score():

    factors = make_factors(
        weakness=1.0,
        revision=0.0,
        difficulty=0.0,
        continuity=0.0,
    )

    result = ScoringEngine.calculate_score(factors)

    assert result.total_score == pytest.approx(0.35)


def test_revision_only_score():

    factors = make_factors(
        weakness=0.0,
        revision=1.0,
        difficulty=0.0,
        continuity=0.0,
    )

    result = ScoringEngine.calculate_score(factors)

    assert result.total_score == pytest.approx(0.25)


def test_negative_factor_rejected():

    with pytest.raises(ValueError):

        make_factors(weakness=-0.1)


def test_factor_above_one_rejected():

    with pytest.raises(ValueError):

        make_factors(revision=1.1)


def test_non_numeric_factor_rejected():

    for value in ["0.5", None, True]:

        with pytest.raises(ValueError):

            make_factors(difficulty=value)


def test_non_finite_factor_rejected():

    for value in [
        float("nan"),
        float("inf"),
        float("-inf"),
    ]:

        with pytest.raises(ValueError):

            make_factors(continuity=value)


def test_minimum_score():

    factors = make_factors(
        weakness=0.0,
        revision=0.0,
        difficulty=0.0,
        continuity=0.0,
    )

    result = ScoringEngine.calculate_score(factors)

    assert result.total_score == 0.0
    assert result.percentage == 0.0


def test_maximum_score():

    factors = make_factors(
        weakness=1.0,
        revision=1.0,
        difficulty=1.0,
        continuity=1.0,
    )

    result = ScoringEngine.calculate_score(factors)

    assert result.total_score == 1.0
    assert result.percentage == 100.0


def test_rank_problems_by_score():

    low = ScoringEngine.score_problem(
        1,
        make_factors(weakness=0.2),
    )

    high = ScoringEngine.score_problem(
        2,
        make_factors(weakness=0.9),
    )

    medium = ScoringEngine.score_problem(
        3,
        make_factors(weakness=0.5),
    )

    ranked = ScoringEngine.rank_problems(
        [low, high, medium]
    )

    assert [
        problem.problem_id
        for problem in ranked
    ] == [2, 3, 1]


def test_equal_scores_use_problem_id():

    factors = make_factors()

    problems = [
        ScoringEngine.score_problem(30, factors),
        ScoringEngine.score_problem(10, factors),
        ScoringEngine.score_problem(20, factors),
    ]

    ranked = ScoringEngine.rank_problems(problems)

    assert [
        problem.problem_id
        for problem in ranked
    ] == [10, 20, 30]


def test_ranking_is_deterministic():

    problems = [
        ScoringEngine.score_problem(
            1,
            make_factors(weakness=0.4),
        ),
        ScoringEngine.score_problem(
            2,
            make_factors(weakness=0.9),
        ),
        ScoringEngine.score_problem(
            3,
            make_factors(weakness=0.4),
        ),
    ]

    first = ScoringEngine.rank_problems(problems)

    second = ScoringEngine.rank_problems(
        reversed(problems)
    )

    assert first == second


def test_individual_score_contributions():

    result = ScoringEngine.calculate_score(
        make_factors()
    )

    assert result.weakness_contribution == pytest.approx(
        0.28
    )

    assert result.revision_contribution == pytest.approx(
        0.15
    )

    assert result.difficulty_contribution == pytest.approx(
        0.18
    )

    assert result.continuity_contribution == pytest.approx(
        0.14
    )

    contributions = (
        result.weakness_contribution
        + result.revision_contribution
        + result.difficulty_contribution
        + result.continuity_contribution
    )

    assert contributions == pytest.approx(
        result.total_score
    )


def test_percentage_conversion():

    result = ScoringEngine.calculate_score(
        make_factors()
    )

    assert result.percentage == pytest.approx(75.0)


def test_empty_problem_ranking():

    assert ScoringEngine.rank_problems([]) == []


def test_invalid_problem_id_rejected():

    for problem_id in [0, -1, True, "1", 1.5]:

        with pytest.raises(ValueError):

            ScoringEngine.score_problem(
                problem_id,
                make_factors(),
            )


def test_ranking_does_not_modify_input():

    problems = [
        ScoringEngine.score_problem(
            1,
            make_factors(weakness=0.1),
        ),
        ScoringEngine.score_problem(
            2,
            make_factors(weakness=0.9),
        ),
    ]

    original = problems.copy()

    ranked = ScoringEngine.rank_problems(problems)

    assert problems == original

    assert ranked is not problems

    assert ranked[0].problem_id == 2
