
from dataclasses import dataclass
from typing import Iterable, Mapping

from app.schemas.progress import ProblemStatus


NEUTRAL_WEAKNESS = 0.5


def normalize_topics(
    topics: Iterable[str],
) -> tuple[str, ...]:

    if isinstance(topics, str):
        raise ValueError(
            "topics must be a collection of strings"
        )

    normalized = set()

    for topic in topics:

        if not isinstance(topic, str):
            raise ValueError(
                "Each topic must be a string"
            )

        cleaned = " ".join(
            topic.strip().lower().split()
        )

        if cleaned:
            normalized.add(cleaned)

    return tuple(sorted(normalized))


@dataclass(frozen=True, slots=True)
class ProblemPractice:

    problem_id: int
    topics: tuple[str, ...]
    status: ProblemStatus

    def __post_init__(self):

        if (
            type(self.problem_id) is not int
            or self.problem_id <= 0
        ):
            raise ValueError(
                "problem_id must be a positive integer"
            )

        normalized_topics = normalize_topics(
            self.topics
        )

        normalized_status = ProblemStatus(
            self.status
        )

        object.__setattr__(
            self,
            "topics",
            normalized_topics,
        )

        object.__setattr__(
            self,
            "status",
            normalized_status,
        )


@dataclass(frozen=True, slots=True)
class TopicWeakness:

    topic: str
    practiced: int
    solved: int
    weakness: float

    @property
    def unsolved(self) -> int:

        return self.practiced - self.solved

    @property
    def success_rate(self) -> float | None:

        if self.practiced == 0:
            return None

        return round(
            self.solved / self.practiced,
            10,
        )

    @property
    def weakness_percentage(self) -> float:

        return round(
            self.weakness * 100,
            2,
        )


class WeaknessAnalyzer:

    @staticmethod
    def calculate_weakness(
        practiced: int,
        solved: int,
    ) -> float:

        if (
            type(practiced) is not int
            or type(solved) is not int
        ):
            raise ValueError(
                "Practice counts must be integers"
            )

        if practiced < 0 or solved < 0:
            raise ValueError(
                "Practice counts cannot be negative"
            )

        if solved > practiced:
            raise ValueError(
                "Solved count cannot exceed practiced count"
            )

        weakness = (
            1.0
            - (solved + 1)
            / (practiced + 2)
        )

        return round(weakness, 10)

    @classmethod
    def analyze(
        cls,
        practices: Iterable[ProblemPractice],
        *,
        known_topics: Iterable[str] = (),
    ) -> dict[str, TopicWeakness]:

        counts = {
            topic: [0, 0]
            for topic in normalize_topics(
                known_topics
            )
        }

        seen_problem_ids = set()

        for practice in practices:

            if practice.problem_id in seen_problem_ids:
                raise ValueError(
                    "Duplicate practice problem ID: "
                    f"{practice.problem_id}"
                )

            seen_problem_ids.add(
                practice.problem_id
            )

            for topic in practice.topics:

                counts.setdefault(
                    topic,
                    [0, 0],
                )

                if (
                    practice.status
                    == ProblemStatus.PENDING
                ):
                    continue

                counts[topic][0] += 1

                if (
                    practice.status
                    == ProblemStatus.SOLVED
                ):
                    counts[topic][1] += 1

        profile = {}

        for topic in sorted(counts):

            practiced, solved = counts[topic]

            profile[topic] = TopicWeakness(
                topic=topic,
                practiced=practiced,
                solved=solved,
                weakness=cls.calculate_weakness(
                    practiced,
                    solved,
                ),
            )

        return profile

    @staticmethod
    def get_topic_weakness(
        topic: str,
        profile: Mapping[str, TopicWeakness],
    ) -> float:

        normalized = normalize_topics(
            [topic]
        )

        if not normalized:
            return NEUTRAL_WEAKNESS

        result = profile.get(
            normalized[0]
        )

        if result is None:
            return NEUTRAL_WEAKNESS

        return result.weakness

    @classmethod
    def get_problem_weakness(
        cls,
        topics: Iterable[str],
        profile: Mapping[str, TopicWeakness],
    ) -> float:

        normalized = normalize_topics(
            topics
        )

        if not normalized:
            return NEUTRAL_WEAKNESS

        total = sum(
            cls.get_topic_weakness(
                topic,
                profile,
            )
            for topic in normalized
        )

        return round(
            total / len(normalized),
            10,
        )

    @staticmethod
    def rank_topics(
        profile: Mapping[str, TopicWeakness],
    ) -> list[TopicWeakness]:

        return sorted(
            profile.values(),
            key=lambda item: (
                -item.weakness,
                item.topic,
            ),
        )
