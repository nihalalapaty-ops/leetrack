
from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import (
    HTTPBearer,
    HTTPAuthorizationCredentials,
)

from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models import User

from app.core.security import (
    decode_access_token,
    TokenValidationError,
)

from app.repositories.problem_repository import ProblemRepository
from app.repositories.progress_repository import ProgressRepository
from app.repositories.session_repository import SessionRepository
from app.repositories.user_repository import UserRepository

from app.services.problem_service import ProblemService
from app.services.progress_service import ProgressService
from app.services.session_service import SessionService
from app.services.auth_service import AuthService
from app.services.recommendation_service import RecommendationService


bearer_scheme = HTTPBearer(
    auto_error=False,
    scheme_name="BearerAuth",
    bearerFormat="JWT",
)


def authentication_error() -> HTTPException:

    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={
            "WWW-Authenticate": "Bearer",
        },
    )


def get_user_repository(
    db: Annotated[Session, Depends(get_db)],
) -> UserRepository:

    return UserRepository(db)


def get_auth_service(
    repository: Annotated[
        UserRepository,
        Depends(get_user_repository),
    ],
) -> AuthService:

    return AuthService(repository)


def get_current_user(
    credentials: Annotated[
        HTTPAuthorizationCredentials | None,
        Depends(bearer_scheme),
    ],
    repository: Annotated[
        UserRepository,
        Depends(get_user_repository),
    ],
) -> User:

    if credentials is None:
        raise authentication_error()

    if credentials.scheme.lower() != "bearer":
        raise authentication_error()

    try:
        user_id = decode_access_token(
            credentials.credentials
        )

    except TokenValidationError as exc:
        raise authentication_error() from exc

    user = repository.get_by_id(user_id)

    if (
        user is None
        or not user.password_hash
        or user.username == "leetrack_local"
    ):
        raise authentication_error()

    return user


def get_problem_service(
    db: Annotated[Session, Depends(get_db)],
) -> ProblemService:

    return ProblemService(
        ProblemRepository(db)
    )


def get_progress_repository(
    db: Annotated[Session, Depends(get_db)],
) -> ProgressRepository:

    return ProgressRepository(db)


def get_session_repository(
    db: Annotated[Session, Depends(get_db)],
) -> SessionRepository:

    return SessionRepository(db)


def get_progress_service(
    problems: Annotated[
        ProblemService,
        Depends(get_problem_service),
    ],
    repository: Annotated[
        ProgressRepository,
        Depends(get_progress_repository),
    ],
    current_user: Annotated[
        User,
        Depends(get_current_user),
    ],
) -> ProgressService:

    return ProgressService(
        problem_service=problems,
        repository=repository,
        user_id=current_user.id,
    )


def get_session_service(
    progress: Annotated[
        ProgressService,
        Depends(get_progress_service),
    ],
    repository: Annotated[
        SessionRepository,
        Depends(get_session_repository),
    ],
) -> SessionService:

    return SessionService(
        progress_service=progress,
        repository=repository,
    )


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
