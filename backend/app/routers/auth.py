
from typing import Annotated

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status,
)

from fastapi.exceptions import RequestValidationError

from fastapi.routing import APIRoute

from app.dependencies import get_auth_service

from app.schemas.auth import (
    UserRegister,
    UserResponse,
)

from app.services.auth_service import (
    AuthService,
    DuplicateUserError,
)


class AuthRoute(APIRoute):

    def get_route_handler(self):

        original_handler = (
            super().get_route_handler()
        )

        async def custom_handler(request):

            try:

                return await original_handler(
                    request
                )

            except RequestValidationError as exc:

                errors = [
                    {
                        "loc": error["loc"],
                        "msg": error["msg"],
                        "type": error["type"],
                    }
                    for error in exc.errors()
                ]

                raise HTTPException(
                    status_code=422,
                    detail=errors,
                ) from exc

        return custom_handler


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"],
    route_class=AuthRoute,
)


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
)
def register(
    request: UserRegister,
    service: Annotated[
        AuthService,
        Depends(get_auth_service),
    ],
) -> UserResponse:

    try:

        return service.register(request)

    except DuplicateUserError as exc:

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc
