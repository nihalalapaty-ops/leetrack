
from datetime import datetime, timedelta, timezone

import jwt

from jwt.exceptions import InvalidTokenError

from pwdlib import PasswordHash

from app.config import settings


password_hasher = PasswordHash.recommended()

DUMMY_PASSWORD_HASH = password_hasher.hash(
    "unused-dummy-password"
)


class TokenValidationError(Exception):
    pass


def hash_password(password: str) -> str:

    return password_hasher.hash(password)


def verify_password(
    password: str,
    hashed_password: str,
) -> bool:

    return password_hasher.verify(
        password,
        hashed_password,
    )


def create_access_token(
    user_id: int,
    expires_delta: timedelta | None = None,
) -> str:

    now = datetime.now(timezone.utc)

    if expires_delta is None:

        expires_delta = timedelta(
            minutes=(
                settings.ACCESS_TOKEN_EXPIRE_MINUTES
            )
        )

    expiration = now + expires_delta

    payload = {
        "sub": str(user_id),
        "iat": now,
        "exp": expiration,
        "type": "access",
    }

    return jwt.encode(
        payload,
        settings.JWT_SECRET_KEY.get_secret_value(),
        algorithm=settings.JWT_ALGORITHM,
    )


def decode_access_token(token: str) -> int:

    try:

        payload = jwt.decode(
            token,
            settings.JWT_SECRET_KEY.get_secret_value(),
            algorithms=[
                settings.JWT_ALGORITHM
            ],
            options={
                "require": [
                    "sub",
                    "iat",
                    "exp",
                    "type",
                ],
            },
        )

        if payload["type"] != "access":

            raise TokenValidationError(
                "Invalid token type"
            )

        subject = payload["sub"]

        if not isinstance(subject, str):

            raise TokenValidationError(
                "Invalid token subject"
            )

        user_id = int(subject)

        if user_id <= 0:

            raise TokenValidationError(
                "Invalid user ID"
            )

        return user_id

    except (InvalidTokenError, ValueError) as exc:

        raise TokenValidationError(
            "Invalid or expired access token"
        ) from exc
