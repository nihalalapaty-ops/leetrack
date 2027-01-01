
from datetime import timezone

from app.models import ProblemProgress

from app.schemas.progress import (
    ProblemStatus,
    ProgressUpdate,
    ProgressResponse,
    ProgressSummary,
)

from app.repositories.progress_repository import (
    ProgressRepository,
)

from app.services.problem_service import ProblemService


class ProgressService:

    def __init__(
        self,
        problem_service: ProblemService,
        repository: ProgressRepository,
        user_id: int,
    ):
        self.problem_service = problem_service
        self.repository = repository
        self.user_id = user_id

    def _to_response(
        self,
        record: ProblemProgress,
    ) -> ProgressResponse:

        updated_at = record.updated_at

        if (
            updated_at is not None
            and updated_at.tzinfo is None
        ):
            updated_at = updated_at.replace(
                tzinfo=timezone.utc
            )

        return ProgressResponse(
            problem_id=record.problem_id,
            status=ProblemStatus(record.status),
            notes=record.notes,
            updated_at=updated_at,
        )

    def update_progress(
        self,
        problem_id: int,
        request: ProgressUpdate,
        *,
        commit: bool = True,
    ) -> ProgressResponse | None:

        problem = self.problem_service.get_problem_by_id(
            problem_id
        )

        if problem is None:
            return None

        record = self.repository.upsert(
            user_id=self.user_id,
            problem_id=problem_id,
            status=request.status,
            notes=request.notes,
            commit=commit,
        )

        return self._to_response(record)

    def get_progress(
        self,
        problem_id: int,
    ) -> ProgressResponse | None:

        problem = self.problem_service.get_problem_by_id(
            problem_id
        )

        if problem is None:
            return None

        record = self.repository.get_by_problem(
            user_id=self.user_id,
            problem_id=problem_id,
        )

        if record is None:
            return ProgressResponse(
                problem_id=problem_id,
                status=ProblemStatus.PENDING,
            )

        return self._to_response(record)

    def get_solved_ids(self) -> list[int]:

        return self.repository.get_solved_ids(
            self.user_id
        )

    def get_summary(self) -> ProgressSummary:

        total = len(
            self.problem_service.get_problems()
        )

        solved = self.repository.count_by_status(
            self.user_id,
            ProblemStatus.SOLVED,
        )

        attempted = self.repository.count_by_status(
            self.user_id,
            ProblemStatus.ATTEMPTED,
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
