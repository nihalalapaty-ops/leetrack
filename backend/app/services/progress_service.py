
from datetime import datetime, timezone

from app.schemas.progress import (
    ProblemStatus,
    ProgressUpdate,
    ProgressResponse,
    ProgressSummary,
)
from app.services.problem_service import ProblemService


class ProgressService:

    def __init__(self, problem_service: ProblemService):
        self.problem_service = problem_service
        self.records: dict[int, ProgressResponse] = {}

    def update_progress(
        self,
        problem_id: int,
        request: ProgressUpdate,
    ) -> ProgressResponse | None:

        problem = self.problem_service.get_problem_by_id(
            problem_id
        )

        if problem is None:
            return None

        record = ProgressResponse(
            problem_id=problem_id,
            status=request.status,
            notes=request.notes,
            updated_at=datetime.now(timezone.utc),
        )

        self.records[problem_id] = record

        return record

    def get_progress(
        self,
        problem_id: int,
    ) -> ProgressResponse | None:

        problem = self.problem_service.get_problem_by_id(
            problem_id
        )

        if problem is None:
            return None

        return self.records.get(
            problem_id,
            ProgressResponse(
                problem_id=problem_id,
                status=ProblemStatus.PENDING,
            ),
        )

    def get_solved_ids(self) -> list[int]:

        return [
            problem_id
            for problem_id, record in self.records.items()
            if record.status == ProblemStatus.SOLVED
        ]

    def get_summary(self) -> ProgressSummary:

        total = len(self.problem_service.get_problems())

        solved = sum(
            record.status == ProblemStatus.SOLVED
            for record in self.records.values()
        )

        attempted = sum(
            record.status == ProblemStatus.ATTEMPTED
            for record in self.records.values()
        )

        pending = total - solved - attempted

        percentage = (
            round(solved / total * 100, 2)
            if total > 0
            else 0.0
        )

        return ProgressSummary(
            total_problems=total,
            solved=solved,
            attempted=attempted,
            pending=pending,
            completion_percentage=percentage,
        )
