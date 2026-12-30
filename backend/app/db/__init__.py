
from app.db.base import Base
from app.db.session import engine, DATABASE_PATH

import app.models


def init_db():
    Base.metadata.create_all(bind=engine)


if __name__ == "__main__":
    init_db()

    print("Database initialized successfully.")
    print(f"Database location: {DATABASE_PATH}")
