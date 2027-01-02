
from dataclasses import dataclass
from math import isfinite
from typing import Iterable


WEAKNESS_WEIGHT = 0.35
REVISION_WEIGHT = 0.25
DIFFICULTY_WEIGHT = 0.20
CONTINUITY_WEIGHT = 0.20


@dataclass(frozen=True, slots=True)
class ScoringFactors:

    weakness: float
    revision: float
    difficulty: float
    continuity: float

    def __post_init__(self):

        factors = {
            "weakness": self.weakness,
            "revision": self.revision,
            "difficulty": self.difficulty,
            "continuity": self.continuity,
        }

        for name, value in factors.items():

            if (
                isinstance(value, bool)
                or not isinstance(value, (int, float))
            ):
                raise ValueError(
                    f"{name} must be a number"
                )

            if not 0.0 <= value <= 1.0:
                raise ValueError(
                    f"{name} must be between 0 and 1"
                )

            if not isfinite(value):
                raise ValueError(
                    f"{name} must be finite"
                )


@dataclass(frozen=True, slots=True)
class ScoreBreakdown:

    weakness_contribution: float
    revision_contribution: float
    difficulty_contribution: float
    continuity_contribution: float
    total_score: float

    @property
    def percentage(self) -> float:

        return round(self.total_score * 100, 2)


@dataclass(frozen=True, slots=True)
class ScoredProblem:

    problem_id: int
    factors: ScoringFactors
    breakdown: ScoreBreakdown

    @property
    def score(self) -> float:

        return self.breakdown.total_score


class ScoringEngine:

    @staticmethod
    def calculate_score(
        factors: ScoringFactors,
    ) -> ScoreBreakdown:

        weakness = (
            factors.weakness * WEAKNESS_WEIGHT
        )

        revision = (
            factors.revision * REVISION_WEIGHT
        )

        difficulty = (
            factors.difficulty * DIFFICULTY_WEIGHT
        )

        continuity = (
            factors.continuity * CONTINUITY_WEIGHT
        )

        total = (
            weakness
            + revision
            + difficulty
            + continuity
        )

        return ScoreBreakdown(
            weakness_contribution=round(weakness, 10),
            revision_contribution=round(revision, 10),
            difficulty_contribution=round(difficulty, 10),
            continuity_contribution=round(continuity, 10),
            total_score=round(total, 10),
        )

    @classmethod
    def score_problem(
        cls,
        problem_id: int,
        factors: ScoringFactors,
    ) -> ScoredProblem:

        if type(problem_id) is not int or problem_id <= 0:
            raise ValueError(
                "problem_id must be a positive integer"
            )

        breakdown = cls.calculate_score(factors)

        return ScoredProblem(
            problem_id=problem_id,
            factors=factors,
            breakdown=breakdown,
        )

    @staticmethod
    def rank_problems(
        problems: Iterable[ScoredProblem],
    ) -> list[ScoredProblem]:

        return sorted(
            problems,
            key=lambda problem: (
                -problem.score,
                problem.problem_id,
            ),
        )
