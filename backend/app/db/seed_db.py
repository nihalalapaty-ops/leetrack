
from sqlalchemy.orm import Session

from app.db.session import SessionLocal
from app.models import Problem
from app.seeds.problems import PROBLEMS


def seed_problems(db: Session) -> int:
    inserted = 0

    try:
        for problem_id, title, difficulty, topic, slug in PROBLEMS:

            existing = db.get(Problem, problem_id)

            if existing is not None:
                continue

            problem = Problem(
                id=problem_id,
                title=title,
                difficulty=difficulty,
                topic=topic,
                url=f"https://leetcode.com/problems/{slug}/",
            )

            db.add(problem)
            inserted += 1

        db.commit()

    except Exception:
        db.rollback()
        raise

    return inserted


if __name__ == "__main__":
    with SessionLocal() as db:
        count = seed_problems(db)

        print(f"Inserted {count} new problems.")
        print("Database seeding completed.")
