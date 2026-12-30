
from typing import Annotated

from fastapi import Depends

from app.services.problem_service import ProblemService
from app.services.recommendation_service import (
    RecommendationService,
)
from app.services.progress_service import ProgressService
from app.services.session_service import SessionService


problem_service = ProblemService()
progress_service = ProgressService(problem_service)
session_service = SessionService(progress_service)


def get_problem_service() -> ProblemService:
    return problem_service


def get_progress_service() -> ProgressService:
    return progress_service


def get_session_service() -> SessionService:
    return session_service


def get_recommendation_service(
    problems: Annotated[
        ProblemService,
        Depends(get_problem_service),
    ],
    progress: Annotated[
        ProgressService,
        Depends(get_progress_service),
    ],
) -> RecommendationService:

    return RecommendationService(problems, progress)
