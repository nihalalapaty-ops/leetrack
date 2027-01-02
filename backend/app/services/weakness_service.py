
from typing import Mapping

from app.intelligence.weakness import (
    ProblemPractice,
    TopicWeakness,
    WeaknessAnalyzer,
)

from app.schemas.progress import ProblemStatus

from app.services.progress_service import (
    ProgressService,
)


class WeaknessService:

    def __init__(
        self,
        progress_service: ProgressService,
    ):

        self.progress_service = progress_service

        self.problem_service = (
            progress_service.problem_service
        )

        self.repository = (
            progress_service.repository
        )

        self.user_id = progress_service.user_id

    def get_topic_profile(
        self,
    ) -> dict[str, TopicWeakness]:

        problems = (
            self.problem_service.get_problems()
        )

        problems_by_id = {
            problem.id: problem
            for problem in problems
        }

        known_topics = [
            topic
            for problem in problems
            for topic in problem.topics
        ]

        records = self.repository.get_all(
            self.user_id
        )

        practices = []

        for record in records:

            problem = problems_by_id.get(
                record.problem_id
            )

            if problem is None:
                continue

            practices.append(
                ProblemPractice(
                    problem_id=problem.id,
                    topics=tuple(problem.topics),
                    status=ProblemStatus(
                        record.status
                    ),
                )
            )

        return WeaknessAnalyzer.analyze(
            practices,
            known_topics=known_topics,
        )

    def get_ranked_topics(
        self,
    ) -> list[TopicWeakness]:

        profile = self.get_topic_profile()

        return WeaknessAnalyzer.rank_topics(
            profile
        )

    def get_problem_weakness(
        self,
        problem_id: int,
        *,
        profile: Mapping[
            str,
            TopicWeakness,
        ] | None = None,
    ) -> float | None:

        problem = (
            self.problem_service
            .get_problem_by_id(problem_id)
        )

        if problem is None:
            return None

        if profile is None:
            profile = self.get_topic_profile()

        return WeaknessAnalyzer.get_problem_weakness(
            problem.topics,
            profile,
        )
