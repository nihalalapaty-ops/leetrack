from app.services.problem_service import ProblemService

def get_problem_service() -> ProblemService:
    return ProblemService()
