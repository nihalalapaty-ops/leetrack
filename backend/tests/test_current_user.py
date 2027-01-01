
from datetime import datetime, timedelta, timezone

import jwt
import pytest

from fastapi import HTTPException

from fastapi.security import (
    HTTPAuthorizationCredentials,
)

from app.config import settings

from app.core.security import (
    create_access_token,
    hash_password,
)

from app.dependencies import get_current_user

from app.repositories.user_repository import (
    UserRepository,
)


@pytest.fixture
def repository(db):

    return UserRepository(db)


@pytest.fixture
def registered_user(repository):

    return repository.create(
        username="current_user",
        email="current@example.com",
        password_hash=hash_password(
            "DemoPassword123!"
        ),
    )


def credentials(token, scheme="Bearer"):

    return HTTPAuthorizationCredentials(
        scheme=scheme,
        credentials=token,
    )


def assert_unauthorized(error):

    assert error.value.status_code == 401

    assert error.value.detail == (
        "Could not validate credentials"
    )

    assert error.value.headers == {
        "WWW-Authenticate": "Bearer",
    }


def test_current_user_valid_token(
    repository,
    registered_user,
):

    token = create_access_token(
        registered_user.id
    )

    user = get_current_user(
        credentials(token),
        repository,
    )

    assert user.id == registered_user.id

    assert user.username == "current_user"


def test_current_user_missing_token(
    repository,
):

    with pytest.raises(HTTPException) as error:

        get_current_user(
            None,
            repository,
        )

    assert_unauthorized(error)


def test_current_user_invalid_token(
    repository,
):

    with pytest.raises(HTTPException) as error:

        get_current_user(
            credentials("invalid.jwt.token"),
            repository,
        )

    assert_unauthorized(error)


def test_current_user_expired_token(
    repository,
    registered_user,
):

    token = create_access_token(
        registered_user.id,
        expires_delta=timedelta(minutes=-1),
    )

    with pytest.raises(HTTPException) as error:

        get_current_user(
            credentials(token),
            repository,
        )

    assert_unauthorized(error)


def test_current_user_invalid_signature(
    repository,
    registered_user,
):

    now = datetime.now(timezone.utc)

    token = jwt.encode(
        {
            "sub": str(registered_user.id),
            "iat": now,
            "exp": now + timedelta(minutes=30),
            "type": "access",
        },
        "different-test-signing-key-123456789",
        algorithm="HS256",
    )

    with pytest.raises(HTTPException) as error:

        get_current_user(
            credentials(token),
            repository,
        )

    assert_unauthorized(error)


def test_current_user_unknown_user(
    repository,
):

    token = create_access_token(999999)

    with pytest.raises(HTTPException) as error:

        get_current_user(
            credentials(token),
            repository,
        )

    assert_unauthorized(error)


def test_current_user_legacy_account(
    repository,
    test_user,
):

    token = create_access_token(
        test_user.id
    )

    with pytest.raises(HTTPException) as error:

        get_current_user(
            credentials(token),
            repository,
        )

    assert_unauthorized(error)


def test_current_user_wrong_token_type(
    repository,
    registered_user,
):

    now = datetime.now(timezone.utc)

    token = jwt.encode(
        {
            "sub": str(registered_user.id),
            "iat": now,
            "exp": now + timedelta(minutes=30),
            "type": "refresh",
        },
        settings.JWT_SECRET_KEY.get_secret_value(),
        algorithm=settings.JWT_ALGORITHM,
    )

    with pytest.raises(HTTPException) as error:

        get_current_user(
            credentials(token),
            repository,
        )

    assert_unauthorized(error)


def test_current_user_wrong_scheme(
    repository,
    registered_user,
):

    token = create_access_token(
        registered_user.id
    )

    with pytest.raises(HTTPException) as error:

        get_current_user(
            credentials(token, scheme="Basic"),
            repository,
        )

    assert_unauthorized(error)


def test_current_user_case_insensitive_scheme(
    repository,
    registered_user,
):

    token = create_access_token(
        registered_user.id
    )

    user = get_current_user(
        credentials(token, scheme="bearer"),
        repository,
    )

    assert user.id == registered_user.id
