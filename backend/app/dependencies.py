
from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.db.session import get_db

from app.repositories.problem_repository import (
    ProblemRepository,
)

from app.repositories.progress_repository import (
    ProgressRepository,
)

from app.services.problem_service import ProblemService
from app.services.progress_service import ProgressService
from app.services.session_service import SessionService
from app.services.recommendation_service import (
    RecommendationService,
)


def get_problem_service(
    db: Annotated[Session, Depends(get_db)],
) -> ProblemService:

    repository = ProblemRepository(db)

    return ProblemService(repository)


def get_progress_repository(
    db: Annotated[Session, Depends(get_db)],
) -> ProgressRepository:

    return ProgressRepository(db)


def get_progress_service(
    problems: Annotated[
        ProblemService,
        Depends(get_problem_service),
    ],
    repository: Annotated[
        ProgressRepository,
        Depends(get_progress_repository),
    ],
) -> ProgressService:

    user = repository.get_or_create_default_user()

    return ProgressService(
        problem_service=problems,
        repository=repository,
        user_id=user.id,
    )


def get_session_service(
    progress: Annotated[
        ProgressService,
        Depends(get_progress_service),
    ],
) -> SessionService:

    return SessionService(progress)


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

    return RecommendationService(
        problems,
        progress,
    )
