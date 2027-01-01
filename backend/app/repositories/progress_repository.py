
from datetime import datetime, timezone

from sqlalchemy import select, func
from sqlalchemy.dialects.sqlite import insert
from sqlalchemy.orm import Session

from app.models import ProblemProgress, User
from app.schemas.progress import ProblemStatus


class ProgressRepository:

    def __init__(self, db: Session):
        self.db = db

    def get_or_create_default_user(self) -> User:

        statement = (
            insert(User)
            .values(
                username="leetrack_local",
                email="leetrack_local@example.invalid",
            )
            .on_conflict_do_nothing(
                index_elements=["username"]
            )
        )

        self.db.execute(statement)
        self.db.commit()

        return self.db.execute(
            select(User).where(
                User.username == "leetrack_local"
            )
        ).scalar_one()

    def get_by_problem(
        self,
        user_id: int,
        problem_id: int,
    ) -> ProblemProgress | None:

        statement = select(ProblemProgress).where(
            ProblemProgress.user_id == user_id,
            ProblemProgress.problem_id == problem_id,
        )

        return self.db.execute(
            statement
        ).scalar_one_or_none()

    def get_all(
        self,
        user_id: int,
    ) -> list[ProblemProgress]:

        statement = (
            select(ProblemProgress)
            .where(
                ProblemProgress.user_id == user_id
            )
            .order_by(ProblemProgress.problem_id)
        )

        return list(
            self.db.scalars(statement).all()
        )

    def upsert(
        self,
        user_id: int,
        problem_id: int,
        status: ProblemStatus,
        notes: str = "",
        *,
        commit: bool = True,
    ) -> ProblemProgress:

        status = ProblemStatus(status).value
        updated_at = datetime.now(timezone.utc)

        statement = insert(ProblemProgress).values(
            user_id=user_id,
            problem_id=problem_id,
            status=status,
            notes=notes,
            updated_at=updated_at,
        )

        statement = statement.on_conflict_do_update(
            index_elements=[
                "user_id",
                "problem_id",
            ],
            set_={
                "status": status,
                "notes": notes,
                "updated_at": updated_at,
            },
        )

        self.db.execute(statement)

        if commit:
            self.db.commit()
        else:
            self.db.flush()

        self.db.expire_all()

        return self.get_by_problem(
            user_id,
            problem_id,
        )

    def count_by_status(
        self,
        user_id: int,
        status: ProblemStatus,
    ) -> int:

        statement = (
            select(func.count(ProblemProgress.id))
            .where(
                ProblemProgress.user_id == user_id,
                ProblemProgress.status == status.value,
            )
        )

        return self.db.execute(
            statement
        ).scalar_one()

    def get_solved_ids(
        self,
        user_id: int,
    ) -> list[int]:

        statement = (
            select(ProblemProgress.problem_id)
            .where(
                ProblemProgress.user_id == user_id,
                ProblemProgress.status
                == ProblemStatus.SOLVED.value,
            )
            .order_by(ProblemProgress.problem_id)
        )

        return list(
            self.db.scalars(statement).all()
        )
