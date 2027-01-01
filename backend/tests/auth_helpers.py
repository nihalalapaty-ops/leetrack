
from app.core.security import create_access_token
from app.repositories.user_repository import UserRepository


TEST_PASSWORD = "DemoPassword123!"


def create_test_account(
    db,
    username="practice_test_user",
):

    from app.core.security import hash_password

    repository = UserRepository(db)

    return repository.create(
        username=username,
        email=f"{username}@example.com",
        password_hash=hash_password(TEST_PASSWORD),
    )


def authorization_headers(user):

    token = create_access_token(user.id)

    return {
        "Authorization": f"Bearer {token}",
    }


def authenticate_client(
    client,
    db,
    username="practice_test_user",
):

    user = create_test_account(
        db,
        username=username,
    )

    client.headers.update(
        authorization_headers(user)
    )

    return user
