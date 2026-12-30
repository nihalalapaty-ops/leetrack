
from datetime import date

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Date,
    ForeignKey,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class PracticeSession(Base):

    __tablename__ = "practice_sessions"

    __table_args__ = (
        CheckConstraint(
            "duration_minutes BETWEEN 1 AND 1440",
            name="ck_session_duration",
        ),
    )

    id: Mapped[int] = mapped_column(
        primary_key=True
    )

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        nullable=False,
        index=True,
    )

    problem_id: Mapped[int] = mapped_column(
        ForeignKey("problems.id"),
        nullable=False,
    )

    duration_minutes: Mapped[int] = mapped_column(
        nullable=False
    )

    solved: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
    )

    practice_date: Mapped[date] = mapped_column(
        Date,
        default=date.today,
        index=True,
    )

    user = relationship(
        "User",
        back_populates="practice_sessions",
    )

    problem = relationship(
        "Problem",
        back_populates="practice_sessions",
    )
