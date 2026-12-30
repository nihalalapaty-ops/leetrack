
from sqlalchemy import CheckConstraint, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Problem(Base):

    __tablename__ = "problems"

    __table_args__ = (
        CheckConstraint(
            "difficulty IN ('easy', 'medium', 'hard')",
            name="ck_problem_difficulty",
        ),
    )

    id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=False,
    )

    title: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    difficulty: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        index=True,
    )

    topic: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        index=True,
    )

    url: Mapped[str] = mapped_column(
        String(500),
        nullable=False,
    )

    progress_records = relationship(
        "ProblemProgress",
        back_populates="problem",
    )

    practice_sessions = relationship(
        "PracticeSession",
        back_populates="problem",
    )
