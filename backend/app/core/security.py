
from datetime import datetime, timedelta, timezone

import jwt

from jwt.exceptions import InvalidTokenError

from pwdlib import PasswordHash
from pwdlib.exceptions import UnknownHashError

from argon2.exceptions import (
    InvalidHashError,
    VerificationError,
)

from app.config import settings


password_hasher = PasswordHash.recommended()

DUMMY_PASSWORD_HASH = password_hasher.hash(
    "unused-dummy-password"
)

MAX_USER_ID = 2**63 - 1


class TokenValidationError(Exception):
    pass


def hash_password(password: str) -> str:

    return password_hasher.hash(password)


def verify_password(
    password: str,
    hashed_password: str,
) -> bool:

    if not isinstance(hashed_password, str):
        return False

    if not hashed_password:
        return False

    try:

        return password_hasher.verify(
            password,
            hashed_password,
        )

    except (
        UnknownHashError,
        InvalidHashError,
        VerificationError,
        ValueError,
        TypeError,
    ):

        return False


def create_access_token(
    user_id: int,
    expires_delta: timedelta | None = None,
) -> str:

    if (
        type(user_id) is not int
        or user_id <= 0
        or user_id > MAX_USER_ID
    ):
        raise ValueError("Invalid user ID")

    now = datetime.now(timezone.utc)

    if expires_delta is None:

        expires_delta = timedelta(
            minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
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

        if (
            not isinstance(subject, str)
            or not subject.isascii()
            or not subject.isdecimal()
            or len(subject) > 19
        ):

            raise TokenValidationError(
                "Invalid token subject"
            )

        user_id = int(subject)

        if (
            user_id <= 0
            or user_id > MAX_USER_ID
            or str(user_id) != subject
        ):

            raise TokenValidationError(
                "Invalid user ID"
            )

        issued_at = payload["iat"]

        expiration = payload["exp"]

        if (
            type(issued_at) is not int
            or type(expiration) is not int
        ):

            raise TokenValidationError(
                "Invalid timestamp claims"
            )

        if (
            issued_at < 0
            or expiration <= issued_at
        ):

            raise TokenValidationError(
                "Invalid token lifetime"
            )

        return user_id

    except (
        InvalidTokenError,
        ValueError,
        TypeError,
        OverflowError,
    ) as exc:

        raise TokenValidationError(
            "Invalid or expired access token"
        ) from exc
