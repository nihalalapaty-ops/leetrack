
from typing import Annotated

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status,
)

from fastapi.exceptions import RequestValidationError
from fastapi.routing import APIRoute

from app.dependencies import (
    get_auth_service,
    get_current_user,
)

from app.core.rate_limiter import (
    limit_login,
    limit_registration,
)

from app.models import User

from app.schemas.auth import (
    UserRegister,
    UserResponse,
    UserLogin,
    TokenResponse,
)

from app.services.auth_service import (
    AuthService,
    DuplicateUserError,
    InvalidCredentialsError,
)


class AuthRoute(APIRoute):

    def get_route_handler(self):

        original_handler = super().get_route_handler()

        async def custom_handler(request):

            try:

                return await original_handler(request)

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
    dependencies=[
        Depends(limit_registration),
    ],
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


@router.post(
    "/login",
    response_model=TokenResponse,
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(limit_login),
    ],
)
def login(
    request: UserLogin,
    service: Annotated[
        AuthService,
        Depends(get_auth_service),
    ],
) -> TokenResponse:

    try:

        return service.login(request)

    except InvalidCredentialsError as exc:

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password",
            headers={
                "WWW-Authenticate": "Bearer",
            },
        ) from exc


@router.get(
    "/me",
    response_model=UserResponse,
)
def get_profile(
    current_user: Annotated[
        User,
        Depends(get_current_user),
    ],
) -> UserResponse:

    return UserResponse.model_validate(
        current_user
    )
