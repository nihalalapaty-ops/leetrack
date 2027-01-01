
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import User


class UserRepository:

    def __init__(self, db: Session):

        self.db = db

    def get_by_id(
        self,
        user_id: int,
    ) -> User | None:

        return self.db.get(
            User,
            user_id,
        )

    def get_by_username(
        self,
        username: str,
    ) -> User | None:

        statement = select(User).where(
            User.username == username
        )

        return self.db.scalars(
            statement
        ).one_or_none()

    def get_by_email(
        self,
        email: str,
    ) -> User | None:

        statement = select(User).where(
            User.email == email
        )

        return self.db.scalars(
            statement
        ).one_or_none()

    def create(
        self,
        username: str,
        email: str,
        password_hash: str,
    ) -> User:

        user = User(
            username=username,
            email=email,
            password_hash=password_hash,
        )

        try:

            self.db.add(user)
            self.db.flush()
            self.db.commit()

        except Exception:

            self.db.rollback()
            raise

        return user
