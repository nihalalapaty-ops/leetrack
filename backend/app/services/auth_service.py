
from sqlalchemy.exc import IntegrityError

from app.core.security import hash_password

from app.repositories.user_repository import (
    UserRepository,
)

from app.schemas.auth import (
    UserRegister,
    UserResponse,
)


class DuplicateUserError(Exception):
    pass


class AuthService:

    def __init__(
        self,
        repository: UserRepository,
    ):

        self.repository = repository

    def register(
        self,
        request: UserRegister,
    ) -> UserResponse:

        existing_username = (
            self.repository.get_by_username(
                request.username
            )
        )

        if existing_username is not None:

            raise DuplicateUserError(
                "Username already exists"
            )

        existing_email = (
            self.repository.get_by_email(
                request.email
            )
        )

        if existing_email is not None:

            raise DuplicateUserError(
                "Email already exists"
            )

        hashed_password = hash_password(
            request.password
        )

        try:

            user = self.repository.create(
                username=request.username,
                email=request.email,
                password_hash=hashed_password,
            )

        except IntegrityError as exc:

            if (
                self.repository.get_by_username(
                    request.username
                ) is not None
            ):

                raise DuplicateUserError(
                    "Username already exists"
                ) from exc

            if (
                self.repository.get_by_email(
                    request.email
                ) is not None
            ):

                raise DuplicateUserError(
                    "Email already exists"
                ) from exc

            raise

        return UserResponse.model_validate(user)
