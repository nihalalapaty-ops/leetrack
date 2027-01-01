
from datetime import date, timedelta

from app.models import PracticeSession

from app.schemas.progress import (
    ProblemStatus,
    ProgressUpdate,
)

from app.schemas.session import (
    SessionCreate,
    SessionResponse,
    SessionSummary,
)

from app.repositories.session_repository import (
    SessionRepository,
)

from app.services.progress_service import ProgressService


class SessionService:

    def __init__(
        self,
        progress_service: ProgressService,
        repository: SessionRepository,
    ):
        self.progress_service = progress_service
        self.repository = repository
        self.user_id = progress_service.user_id

        if (
            self.repository.db
            is not self.progress_service.repository.db
        ):
            raise ValueError(
                "Session and progress repositories "
                "must share the same database session"
            )

    def _to_response(
        self,
        record: PracticeSession,
    ) -> SessionResponse:

        return SessionResponse(
            id=record.id,
            problem_id=record.problem_id,
            duration_minutes=record.duration_minutes,
            solved=record.solved,
            practice_date=record.practice_date,
        )

    def create_session(
        self,
        request: SessionCreate,
    ) -> SessionResponse | None:

        db = self.repository.db

        try:
            progress = self.progress_service.get_progress(
                request.problem_id
            )

            if progress is None:
                return None

            record = self.repository.create(
                user_id=self.user_id,
                request=request,
                commit=False,
            )

            if request.solved:
                status = ProblemStatus.SOLVED

            elif progress.status == ProblemStatus.SOLVED:
                status = ProblemStatus.SOLVED

            else:
                status = ProblemStatus.ATTEMPTED

            updated = self.progress_service.update_progress(
                request.problem_id,
                ProgressUpdate(
                    status=status,
                    notes=progress.notes,
                ),
                commit=False,
            )

            if updated is None:
                raise RuntimeError(
                    "Unable to update problem progress"
                )

            response = self._to_response(record)

            db.commit()

            return response

        except Exception:
            db.rollback()
            raise

    def get_sessions(self) -> list[SessionResponse]:

        records = self.repository.get_all(
            self.user_id
        )

        return [
            self._to_response(record)
            for record in records
        ]

    def calculate_streaks(self) -> tuple[int, int]:

        today = date.today()

        days = {
            day
            for day in self.repository.get_practice_dates(
                self.user_id
            )
            if day <= today
        }

        if not days:
            return 0, 0

        longest = 0
        running = 0
        previous = None

        for day in sorted(days):

            if (
                previous is not None
                and day == previous + timedelta(days=1)
            ):
                running += 1

            else:
                running = 1

            longest = max(longest, running)
            previous = day

        current = 0
        day = today

        if day not in days:
            day -= timedelta(days=1)

        while day in days:
            current += 1
            day -= timedelta(days=1)

        return current, longest

    def get_summary(self) -> SessionSummary:

        current, longest = self.calculate_streaks()

        return SessionSummary(
            total_sessions=self.repository.count_sessions(
                self.user_id
            ),
            total_minutes=self.repository.get_total_minutes(
                self.user_id
            ),
            solved_sessions=self.repository.count_solved_sessions(
                self.user_id
            ),
            current_streak=current,
            longest_streak=longest,
        )
