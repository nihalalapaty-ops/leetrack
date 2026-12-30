
from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException

from app.dependencies import get_session_service
from app.schemas.session import (
    SessionCreate,
    SessionResponse,
    SessionSummary,
)
from app.services.session_service import SessionService


router = APIRouter(
    prefix="/sessions",
    tags=["Sessions"],
)


@router.post(
    "",
    response_model=SessionResponse,
    status_code=201,
)
def create_session(
    request: SessionCreate,
    service: Annotated[
        SessionService,
        Depends(get_session_service),
    ],
):
    if request.practice_date > date.today():
        raise HTTPException(
            status_code=422,
            detail="Practice date cannot be in the future",
        )

    result = service.create_session(request)

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Problem not found",
        )

    return result


@router.get(
    "",
    response_model=list[SessionResponse],
)
def get_sessions(
    service: Annotated[
        SessionService,
        Depends(get_session_service),
    ],
):
    return service.get_sessions()


@router.get(
    "/summary",
    response_model=SessionSummary,
)
def get_summary(
    service: Annotated[
        SessionService,
        Depends(get_session_service),
    ],
):
    return service.get_summary()
