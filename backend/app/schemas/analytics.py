from pydantic import BaseModel

class DifficultyStatistics(BaseModel):
    easy: int
    medium: int
    hard: int


class TopicStatistics(BaseModel):
    topic: str
    count: int


class ProblemStatisticsResponse(BaseModel):
    total_problems: int
    total_topics: int
    difficulty: DifficultyStatistics
    topics: list[TopicStatistics]