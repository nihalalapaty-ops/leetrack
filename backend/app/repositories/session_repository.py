
from datetime import date

from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.models import PracticeSession
from app.schemas.session import SessionCreate


class SessionRepository:

    def __init__(self, db: Session):
        self.db = db

    def create(
        self,
        user_id: int,
        request: SessionCreate,
        *,
        commit: bool = True,
    ) -> PracticeSession:

        record = PracticeSession(
            user_id=user_id,
            problem_id=request.problem_id,
            duration_minutes=request.duration_minutes,
            solved=request.solved,
            practice_date=request.practice_date,
        )

        self.db.add(record)
        self.db.flush()

        if commit:
            self.db.commit()
            self.db.refresh(record)

        return record

    def get_by_id(
        self,
        user_id: int,
        session_id: int,
    ) -> PracticeSession | None:

        statement = select(PracticeSession).where(
            PracticeSession.user_id == user_id,
            PracticeSession.id == session_id,
        )

        return self.db.scalars(
            statement
        ).one_or_none()

    def get_all(
        self,
        user_id: int,
    ) -> list[PracticeSession]:

        statement = (
            select(PracticeSession)
            .where(
                PracticeSession.user_id == user_id
            )
            .order_by(PracticeSession.id)
        )

        return list(
            self.db.scalars(statement).all()
        )

    def get_practice_dates(
        self,
        user_id: int,
    ) -> list[date]:

        statement = (
            select(PracticeSession.practice_date)
            .where(
                PracticeSession.user_id == user_id
            )
            .distinct()
            .order_by(PracticeSession.practice_date)
        )

        return list(
            self.db.scalars(statement).all()
        )

    def get_total_minutes(
        self,
        user_id: int,
    ) -> int:

        statement = select(
            func.coalesce(
                func.sum(
                    PracticeSession.duration_minutes
                ),
                0,
            )
        ).where(
            PracticeSession.user_id == user_id
        )

        return self.db.execute(
            statement
        ).scalar_one()

    def count_sessions(
        self,
        user_id: int,
    ) -> int:

        statement = select(
            func.count(PracticeSession.id)
        ).where(
            PracticeSession.user_id == user_id
        )

        return self.db.execute(
            statement
        ).scalar_one()

    def count_solved_sessions(
        self,
        user_id: int,
    ) -> int:

        statement = select(
            func.count(PracticeSession.id)
        ).where(
            PracticeSession.user_id == user_id,
            PracticeSession.solved.is_(True),
        )

        return self.db.execute(
            statement
        ).scalar_one()
