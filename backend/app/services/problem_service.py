
from app.data.problems import PROBLEMS
from app.schemas.preferences import Difficulty
from app.schemas.problem import ProblemResponse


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

    def get_problem_by_id(
        self,
        problem_id: int,
    ) -> ProblemResponse | None:

        for problem in self.problems:
            if problem.id == problem_id:
                return problem

        return None
