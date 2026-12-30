
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException

from app.dependencies import get_progress_service
from app.schemas.progress import (
    ProgressUpdate,
    ProgressResponse,
    ProgressSummary,
)
from app.services.progress_service import ProgressService


router = APIRouter(
    prefix="/progress",
    tags=["Progress"],
)


@router.get(
    "/summary",
    response_model=ProgressSummary,
)
def get_summary(
    service: Annotated[
        ProgressService,
        Depends(get_progress_service),
    ],
):
    return service.get_summary()


@router.get(
    "/{problem_id}",
    response_model=ProgressResponse,
)
def get_progress(
    problem_id: int,
    service: Annotated[
        ProgressService,
        Depends(get_progress_service),
    ],
):
    result = service.get_progress(problem_id)

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Problem not found",
        )

    return result


@router.put(
    "/{problem_id}",
    response_model=ProgressResponse,
)
def update_progress(
    problem_id: int,
    request: ProgressUpdate,
    service: Annotated[
        ProgressService,
        Depends(get_progress_service),
    ],
):
    result = service.update_progress(
        problem_id,
        request,
    )

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Problem not found",
        )

    return result
