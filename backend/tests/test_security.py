
from app.core.security import (
    hash_password,
    verify_password,
)


PASSWORD = "DemoPassword123!"


def test_password_hashing():

    hashed = hash_password(PASSWORD)

    assert hashed != PASSWORD
    assert hashed.startswith("$argon2id$")


def test_correct_password():

    hashed = hash_password(PASSWORD)

    assert verify_password(
        PASSWORD,
        hashed,
    ) is True


def test_incorrect_password():

    hashed = hash_password(PASSWORD)

    assert verify_password(
        "incorrect-password",
        hashed,
    ) is False


def test_password_random_salt():

    first_hash = hash_password(PASSWORD)

    second_hash = hash_password(PASSWORD)

    assert first_hash != second_hash

    assert verify_password(
        PASSWORD,
        first_hash,
    )

    assert verify_password(
        PASSWORD,
        second_hash,
    )
