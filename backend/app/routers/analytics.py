
from collections import Counter
from typing import Annotated

from fastapi import APIRouter, Depends

from app.dependencies import get_problem_service
from app.schemas.analytics import (
    DifficultyStatistics,
    TopicStatistics,
    ProblemStatisticsResponse,
)
from app.services.problem_service import ProblemService


router = APIRouter(
    prefix="/analytics",
    tags=["Analytics"],
)


@router.get(
    "/problems",
    response_model=ProblemStatisticsResponse,
)
def get_problem_statistics(
    service: Annotated[
        ProblemService,
        Depends(get_problem_service),
    ],
) -> ProblemStatisticsResponse:

    problems = service.get_problems()

    difficulty_counts = Counter(
        problem.difficulty.value
        for problem in problems
    )

    topic_counts = Counter(
        topic
        for problem in problems
        for topic in problem.topics
    )

    topics = [
        TopicStatistics(
            topic=topic,
            count=count,
        )
        for topic, count in topic_counts.most_common()
    ]

    return ProblemStatisticsResponse(
        total_problems=len(problems),
        total_topics=len(topic_counts),
        difficulty=DifficultyStatistics(
            easy=difficulty_counts["easy"],
            medium=difficulty_counts["medium"],
            hard=difficulty_counts["hard"],
        ),
        topics=topics,
    )
