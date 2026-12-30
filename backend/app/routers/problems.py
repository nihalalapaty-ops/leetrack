
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query

from app.dependencies import get_problem_service
from app.schemas.preferences import Difficulty
from app.schemas.problem import (
    ProblemListResponse,
    ProblemResponse,
)
from app.services.problem_service import ProblemService


router = APIRouter(
    prefix="/problems",
    tags=["Problems"],
)


@router.get(
    "",
    response_model=ProblemListResponse,
)
def list_problems(
    service: Annotated[
        ProblemService,
        Depends(get_problem_service),
    ],
    difficulty: Difficulty | None = None,
    topic: str | None = None,
    search: Annotated[
        str | None,
        Query(min_length=1, max_length=100),
    ] = None,
) -> ProblemListResponse:

    problems = service.get_problems(
        difficulty=difficulty,
        topic=topic,
        search=search,
    )

    return ProblemListResponse(
        total=len(problems),
        problems=problems,
    )


@router.get(
    "/{problem_id}",
    response_model=ProblemResponse,
)
def get_problem(
    problem_id: int,
    service: Annotated[
        ProblemService,
        Depends(get_problem_service),
    ],
) -> ProblemResponse:

    problem = service.get_problem_by_id(problem_id)

    if problem is None:
        raise HTTPException(
            status_code=404,
            detail="Problem not found",
        )

    return problem
