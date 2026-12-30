
from typing import Annotated

from fastapi import Depends

from app.services.problem_service import ProblemService
from app.services.recommendation_service import (
    RecommendationService,
)


def get_problem_service() -> ProblemService:
    return ProblemService()


def get_recommendation_service(
    problem_service: Annotated[
        ProblemService,
        Depends(get_problem_service),
    ],
) -> RecommendationService:

    return RecommendationService(problem_service)
