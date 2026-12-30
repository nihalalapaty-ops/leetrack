
from app.schemas.preferences import Difficulty, SkillLevel
from app.schemas.recommendation import (
    RecommendationRequest,
    RecommendationResponse,
    RecommendedProblem,
)
from app.services.problem_service import ProblemService
from app.services.progress_service import ProgressService

class RecommendationService:

    def __init__(
    self,
    problem_service: ProblemService,
    progress_service: ProgressService | None = None,
    ):
        self.problem_service = problem_service
        self.progress_service = progress_service

    def recommend(
        self,
        request: RecommendationRequest,
    ) -> RecommendationResponse:

        problems = self.problem_service.get_problems(
            difficulty=request.preferred_difficulty,
            topic=request.preferred_topic,
        )

        solved_ids = set(request.solved_problem_ids)

        if self.progress_service is not None:
            solved_ids.update(
                self.progress_service.get_solved_ids()
            )

        estimated_times = {
            Difficulty.EASY: 15,
            Difficulty.MEDIUM: 30,
            Difficulty.HARD: 45,
        }

        skill_multipliers = {
            SkillLevel.BEGINNER: 1.5,
            SkillLevel.INTERMEDIATE: 1.0,
            SkillLevel.ADVANCED: 0.8,
        }

        recommendations = []
        total_minutes = 0

        for problem in problems:

            if problem.id in solved_ids:
                continue

            estimated_minutes = round(
                estimated_times[problem.difficulty]
                * skill_multipliers[request.skill_level]
            )

            if (
                total_minutes + estimated_minutes
                > request.practice_minutes
            ):
                continue

            reason = (
                f"Matches your preferred "
                f"{problem.difficulty.value} difficulty"
            )

            if request.preferred_topic:
                reason += (
                    f" and {request.preferred_topic} topic"
                )

            recommendations.append(
                RecommendedProblem(
                    problem=problem,
                    reason=reason,
                    estimated_minutes=estimated_minutes,
                )
            )

            total_minutes += estimated_minutes

            if len(recommendations) >= request.daily_goal:
                break

        return RecommendationResponse(
            total_recommended=len(recommendations),
            estimated_total_minutes=total_minutes,
            recommendations=recommendations,
        )
