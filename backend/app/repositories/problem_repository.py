
from sqlalchemy import select, func, or_
from sqlalchemy.orm import Session

from app.models import Problem


class ProblemRepository:

    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, problem_id: int):
        return self.db.get(Problem, problem_id)

    def list_all(self):
        query = select(Problem).order_by(Problem.id)
        return list(self.db.scalars(query).all())

    def get_all(
        self,
        difficulty: str | None = None,
        topic: str | None = None,
        search: str | None = None,
        page: int = 1,
        page_size: int = 10,
    ):
        if page < 1 or page_size < 1:
            raise ValueError(
                "Page and page size must be positive"
            )

        filters = []

        if difficulty:
            filters.append(
                Problem.difficulty == difficulty
            )

        if topic:
            filters.append(
                func.lower(Problem.topic) == topic.lower()
            )

        if search:
            pattern = f"%{search}%"

            filters.append(
                or_(
                    Problem.title.ilike(pattern),
                    Problem.topic.ilike(pattern),
                )
            )

        count_query = (
            select(func.count())
            .select_from(Problem)
            .where(*filters)
        )

        total = self.db.scalar(count_query) or 0

        offset = (page - 1) * page_size

        query = (
            select(Problem)
            .where(*filters)
            .order_by(Problem.id)
            .offset(offset)
            .limit(page_size)
        )

        problems = self.db.scalars(query).all()

        return problems, total
