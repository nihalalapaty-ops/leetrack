
from math import ceil

from app.data.problems import PROBLEMS
from app.schemas.preferences import Difficulty
from app.schemas.problem import (
    ProblemResponse,
    ProblemListResponse,
    SortBy,
    SortOrder,
)


class ProblemService:

    def __init__(self):
        self.problems = [
            ProblemResponse(**problem)
            for problem in PROBLEMS
        ]

    def get_problems(
        self,
        difficulty: Difficulty | None = None,
        topic: str | None = None,
        search: str | None = None,
    ) -> list[ProblemResponse]:

        results = self.problems.copy()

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

        for problem in self.problems:
            if problem.id == problem_id:
                return problem

        return None
