# LeeTrack

### Solve. Track. Improve. Repeat.

LeeTrack is a coding practice companion designed to help
developers build consistent problem-solving habits, track
their progress, and receive personalized daily coding
recommendations.

## Features

- Coding problem catalogue
- Difficulty and topic-based filtering
- Problem search, sorting and pagination
- Personalized daily recommendations
- Problem progress tracking
- Practice session recording
- Practice duration analytics
- Current and longest streak calculation
- Persistent SQLite storage
- Atomic database transactions
- REST API documentation
- Automated testing

## Technology Stack

| Component         | Technology     |
| ----------------- | -------------- |
| Language          | Python         |
| Backend           | FastAPI        |
| Database          | SQLite         |
| ORM               | SQLAlchemy     |
| Migrations        | Alembic        |
| Validation        | Pydantic       |
| Testing           | Pytest         |
| API Documentation | Swagger UI     |
| Version Control   | Git and GitHub |

## Backend Architecture

```text
API Routers
    |
Dependency Injection
    |
Service Layer
    |
Repository Layer
    |
SQLAlchemy ORM
    |
SQLite Database
```

## Project Structure

```text
leetrack/
├── backend/
│   ├── app/
│   │   ├── data/
│   │   ├── db/
│   │   ├── models/
│   │   ├── repositories/
│   │   ├── routers/
│   │   ├── schemas/
│   │   ├── services/
│   │   ├── dependencies.py
│   │   └── main.py
│   ├── data/
│   └── tests/
├── .gitignore
└── README.md
```

## Getting Started

### Create a virtual environment

```bash
cd backend
python3 -m venv .venv
```

### Activate the environment on macOS or Linux

```bash
source .venv/bin/activate
```

### Install dependencies

```bash
python -m pip install -r requirements.txt
```

### Apply database migrations

```bash
python -m alembic upgrade head
```

Populate the problem catalogue using the project's
database seeding procedure before requesting recommendations.

### Start the backend

```bash
python -m uvicorn app.main:app --reload
```

## API Documentation

Swagger UI:

http://127.0.0.1:8000/docs

ReDoc:

http://127.0.0.1:8000/redoc

## Main API Endpoints

| Method | Endpoint                      | Description               |
| ------ | ----------------------------- | ------------------------- |
| GET    | /                             | API information           |
| GET    | /health                       | Health check              |
| GET    | /api/v1/problems              | List coding problems      |
| GET    | /api/v1/problems/{id}         | Retrieve a problem        |
| POST   | /api/v1/recommendations/daily | Daily recommendations     |
| GET    | /api/v1/progress/{id}         | Retrieve problem progress |
| PUT    | /api/v1/progress/{id}         | Update problem progress   |
| GET    | /api/v1/progress/summary      | Progress analytics        |
| POST   | /api/v1/sessions              | Record a practice session |
| GET    | /api/v1/sessions              | List practice sessions    |
| GET    | /api/v1/sessions/summary      | Session analytics         |

## Database

LeeTrack uses SQLite with SQLAlchemy ORM.

The database contains four primary tables:

- users
- problems
- problem_progress
- practice_sessions

Database migrations are managed using Alembic.

Practice session creation and progress updates are
performed within a shared database transaction.

## Automated Testing

Run the complete test suite:

```bash
python -m pytest -v
```

The test suite covers:

- API endpoints
- Request validation
- Problem filtering
- Recommendation logic
- Repository operations
- Progress tracking
- Session analytics
- Streak calculation
- Transaction rollback
- Database persistence
- Integration workflows

## Development Roadmap

### Week 1 - Backend Foundation

- FastAPI project setup
- Problem catalogue
- Recommendation engine
- Progress tracking
- Practice sessions
- Automated testing

### Week 2 - Persistent Storage

- SQLite integration
- SQLAlchemy models
- Alembic migrations
- Database-backed problem catalogue
- Persistent progress tracking
- Persistent practice sessions
- Atomic transactions
- Database integration testing

### Upcoming Development

- Authentication and user management
- Advanced analytics
- AI-powered coding assistance
- Frontend integration
- Deployment

## Project Status

Actively under development.

The current backend uses a local development user.
Production authentication and authorization have not
yet been implemented.

---

**LeeTrack - Solve. Track. Improve. Repeat.**
