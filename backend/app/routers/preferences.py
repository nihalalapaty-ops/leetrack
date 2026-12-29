
from fastapi import APIRouter

from app.schemas.preferences import (
    PreferencesRequest,
    PreferencesResponse,
)

router = APIRouter(
    prefix="/preferences",
    tags=["Preferences"],
)


@router.post(
    "/validate",
    response_model=PreferencesResponse,
)
def validate_preferences(
    preferences: PreferencesRequest,
) -> PreferencesResponse:

    return PreferencesResponse(
        success=True,
        message="Preferences validated successfully",
        preferences=preferences,
    )
