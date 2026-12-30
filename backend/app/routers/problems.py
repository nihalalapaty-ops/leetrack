
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query

from app.dependencies import get_problem_service
from app.schemas.preferences import Difficulty
from app.schemas.problem import (
    ProblemListResponse,
    ProblemResponse,
    SortBy,
    SortOrder,
)
from app.services.problem_service import ProblemService


router = APIRouter(
    prefix="/problems",
    tags=["Problems"],
)


@router.get("", response_model=ProblemListResponse)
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
    page: Annotated[int, Query(ge=1)] = 1,
    limit: Annotated[int, Query(ge=1, le=100)] = 10,
    sort_by: SortBy = SortBy.ID,
    order: SortOrder = SortOrder.ASC,
) -> ProblemListResponse:

    return service.get_paginated_problems(
        difficulty=difficulty,
        topic=topic,
        search=search,
        page=page,
        limit=limit,
        sort_by=sort_by,
        order=order,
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
