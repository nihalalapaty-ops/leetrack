
from datetime import date, timedelta

from app.schemas.progress import (
    ProblemStatus,
    ProgressUpdate,
)
from app.schemas.session import (
    SessionCreate,
    SessionResponse,
    SessionSummary,
)
from app.services.progress_service import ProgressService


class SessionService:

    def __init__(self, progress_service: ProgressService):
        self.progress_service = progress_service
        self.sessions: list[SessionResponse] = []

    def create_session(
        self,
        request: SessionCreate,
    ) -> SessionResponse | None:

        progress = self.progress_service.get_progress(
            request.problem_id
        )

        if progress is None:
            return None

        session = SessionResponse(
            id=len(self.sessions) + 1,
            **request.model_dump(),
        )

        self.sessions.append(session)

        if request.solved:
            status = ProblemStatus.SOLVED

        elif progress.status == ProblemStatus.SOLVED:
            status = ProblemStatus.SOLVED

        else:
            status = ProblemStatus.ATTEMPTED

        self.progress_service.update_progress(
            request.problem_id,
            ProgressUpdate(
                status=status,
                notes=progress.notes,
            ),
        )

        return session

    def get_sessions(self) -> list[SessionResponse]:
        return self.sessions.copy()

    def calculate_streaks(self) -> tuple[int, int]:

        today = date.today()

        days = {
            session.practice_date
            for session in self.sessions
            if session.practice_date <= today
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
            total_sessions=len(self.sessions),
            total_minutes=sum(
                session.duration_minutes
                for session in self.sessions
            ),
            solved_sessions=sum(
                session.solved
                for session in self.sessions
            ),
            current_streak=current,
            longest_streak=longest,
        )
