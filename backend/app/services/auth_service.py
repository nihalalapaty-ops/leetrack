
from sqlalchemy.exc import IntegrityError

from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
    DUMMY_PASSWORD_HASH,
)

from app.repositories.user_repository import UserRepository

from app.schemas.auth import (
    UserRegister,
    UserResponse,
    UserLogin,
    TokenResponse,
)


RESERVED_USERNAMES = {
    "leetrack_local",
}


class DuplicateUserError(Exception):
    pass


class InvalidCredentialsError(Exception):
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

        if request.username in RESERVED_USERNAMES:
            raise DuplicateUserError(
                "Username is reserved"
            )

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

    def login(
        self,
        request: UserLogin,
    ) -> TokenResponse:

        user = self.repository.get_by_username(
            request.username
        )

        if (
            user is None
            or not user.password_hash
            or request.username in RESERVED_USERNAMES
        ):

            verify_password(
                request.password,
                DUMMY_PASSWORD_HASH,
            )

            raise InvalidCredentialsError(
                "Invalid username or password"
            )

        password_valid = verify_password(
            request.password,
            user.password_hash,
        )

        if not password_valid:

            raise InvalidCredentialsError(
                "Invalid username or password"
            )

        access_token = create_access_token(
            user.id
        )

        return TokenResponse(
            access_token=access_token,
            token_type="bearer",
        )
