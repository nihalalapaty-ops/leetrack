
from math import ceil
from urllib.parse import urlparse

from app.repositories.problem_repository import ProblemRepository
from app.schemas.preferences import Difficulty
from app.schemas.problem import (
    ProblemResponse,
    ProblemListResponse,
    SortBy,
    SortOrder,
)


class ProblemService:

    def __init__(self, repository: ProblemRepository):
        self.repository = repository

    def _to_response(self, problem) -> ProblemResponse:
        path = urlparse(str(problem.url)).path

        parts = [
            part
            for part in path.split("/")
            if part
        ]

        if "problems" in parts:
            index = parts.index("problems")

            if index + 1 < len(parts):
                slug = parts[index + 1]
            else:
                slug = problem.title.lower().replace(" ", "-")
        else:
            slug = problem.title.lower().replace(" ", "-")

        topics = [
            topic.strip().lower()
            for topic in problem.topic.split(",")
            if topic.strip()
        ]

        return ProblemResponse(
            id=problem.id,
            title=problem.title,
            slug=slug,
            difficulty=problem.difficulty,
            topics=topics,
            url=problem.url,
        )

    def get_problems(
        self,
        difficulty: Difficulty | None = None,
        topic: str | None = None,
        search: str | None = None,
    ) -> list[ProblemResponse]:

        results = [
            self._to_response(problem)
            for problem in self.repository.list_all()
        ]

        if difficulty is not None:
            results = [
                problem
                for problem in results
                if problem.difficulty == difficulty
            ]

        if topic is not None:
            topic = topic.strip().lower()

            results = [
                problem
                for problem in results
                if topic in problem.topics
            ]

        if search is not None:
            search = search.strip().lower()

            results = [
                problem
                for problem in results
                if search in problem.title.lower()
            ]

        return results

    def get_paginated_problems(
        self,
        difficulty: Difficulty | None = None,
        topic: str | None = None,
        search: str | None = None,
        page: int = 1,
        limit: int = 10,
        sort_by: SortBy = SortBy.ID,
        order: SortOrder = SortOrder.ASC,
    ) -> ProblemListResponse:

        results = self.get_problems(
            difficulty=difficulty,
            topic=topic,
            search=search,
        )

        difficulty_rank = {
            Difficulty.EASY: 1,
            Difficulty.MEDIUM: 2,
            Difficulty.HARD: 3,
        }

        if sort_by == SortBy.TITLE:
            results.sort(
                key=lambda problem: problem.title.lower(),
                reverse=order == SortOrder.DESC,
            )

        elif sort_by == SortBy.DIFFICULTY:
            results.sort(
                key=lambda problem: difficulty_rank[
                    problem.difficulty
                ],
                reverse=order == SortOrder.DESC,
            )

        else:
            results.sort(
                key=lambda problem: problem.id,
                reverse=order == SortOrder.DESC,
            )

        total = len(results)

        start = (page - 1) * limit
        end = start + limit

        return ProblemListResponse(
            total=total,
            page=page,
            limit=limit,
            total_pages=ceil(total / limit),
            problems=results[start:end],
        )

    def get_problem_by_id(
        self,
        problem_id: int,
    ) -> ProblemResponse | None:

        problem = self.repository.get_by_id(problem_id)

        if problem is None:
            return None

        return self._to_response(problem)
