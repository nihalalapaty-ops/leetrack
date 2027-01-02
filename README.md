# LeeTrack

### Solve. Track. Improve. Repeat.

LeeTrack is a coding practice companion designed to help
developers build consistent problem-solving habits, track
their progress, and receive personalized daily coding
recommendations.

The project is being developed toward an AI-powered
daily LeetCode companion.

## Features

### Coding Practice

- Coding problem catalogue
- Difficulty and topic-based filtering
- Problem search, sorting and pagination
- Personalized daily recommendations
- Solved problem exclusion
- Problem progress tracking
- Practice notes
- Practice session recording

### Analytics

- Problem completion statistics
- Practice duration analytics
- Solved session statistics
- Current and longest streak calculation

### Authentication and Security

- User registration
- Argon2id password hashing
- JWT-based authentication
- Authenticated user profiles
- Protected personal endpoints
- Multi-user data isolation
- Authentication rate limiting
- Strict JWT claim validation
- HTTP security headers
- Sensitive response cache protection
- Authentication validation error redaction

### Database and Reliability

- Persistent SQLite storage
- SQLAlchemy ORM
- Alembic database migrations
- Atomic database transactions
- Database integrity verification
- Automated unit and integration testing
- API contract testing

## Technology Stack

| Component         | Technology           |
| ----------------- | -------------------- |
| Language          | Python               |
| Backend           | FastAPI              |
| Database          | SQLite               |
| ORM               | SQLAlchemy           |
| Migrations        | Alembic              |
| Validation        | Pydantic             |
| Configuration     | Pydantic Settings    |
| Authentication    | PyJWT                |
| Password Hashing  | pwdlib and Argon2id  |
| Testing           | Pytest               |
| API Documentation | Swagger UI and ReDoc |
| Version Control   | Git and GitHub       |

## Backend Architecture

```text
Client / Swagger UI
        |
FastAPI Application
        |
Security Middleware
        |
API Routers
        |
Authentication and Dependency Injection
        |
Service Layer
        |
Repository Layer
        |
SQLAlchemy ORM
        |
SQLite Database
```

Public endpoints provide catalogue and application
information.

Protected endpoints resolve the authenticated user
before accessing personal practice records.

## Project Structure

```text
leetrack/
├── backend/
│   ├── alembic/
│   │   └── versions/
│   ├── app/
│   │   ├── core/
│   │   ├── data/
│   │   ├── db/
│   │   ├── models/
│   │   ├── repositories/
│   │   ├── routers/
│   │   ├── schemas/
│   │   ├── services/
│   │   ├── config.py
│   │   ├── dependencies.py
│   │   ├── exceptions.py
│   │   └── main.py
│   ├── data/
│   ├── tests/
│   ├── .env.example
│   ├── alembic.ini
│   └── requirements.txt
├── docs/
│   ├── API.md
│   └── SECURITY.md
├── .gitignore
└── README.md
```

## Getting Started

### 1. Create a virtual environment

From the repository root:

```bash
cd backend
python3 -m venv .venv
```

### 2. Activate the virtual environment

macOS or Linux:

```bash
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure the environment

Create a local environment file:

```bash
cp .env.example .env
```

For a new installation, generate and configure a random
JWT signing secret:

```bash
python - <<'PY'
from pathlib import Path
from secrets import token_hex

path = Path(".env")
lines = path.read_text().splitlines()

lines = [
    f"JWT_SECRET_KEY={token_hex(32)}"
    if line.startswith("JWT_SECRET_KEY=")
    else line
    for line in lines
]

path.write_text("\n".join(lines) + "\n")
print("JWT signing secret configured.")
PY
```

Do not commit the `.env` file or share the signing secret.

Do not regenerate an existing signing secret unless
you intend to invalidate existing access tokens.

### 5. Apply database migrations

```bash
python -m alembic upgrade head
```

### 6. Seed the problem catalogue

```bash
python -m app.db.seed_db
```

### 7. Start the backend

```bash
python -m uvicorn app.main:app --reload
```

The development server is available at:

http://127.0.0.1:8000

## API Documentation

- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc
- OpenAPI: http://127.0.0.1:8000/openapi.json

Additional documentation:

- [API Reference](docs/API.md)
- [Security Documentation](docs/SECURITY.md)

## Authentication Workflow

1. Register an account using `/api/v1/auth/register`.
2. Login using `/api/v1/auth/login`.
3. Receive a JWT access token.
4. Include the token in the Authorization header.
5. Access authenticated personal endpoints.

Authorization header:

```text
Authorization: Bearer YOUR_ACCESS_TOKEN
```

Swagger UI also provides an Authorize button for
authenticated requests.

## API Endpoints

| Method | Endpoint                      | Access    |
| ------ | ----------------------------- | --------- |
| GET    | /                             | Public    |
| GET    | /health                       | Public    |
| GET    | /api/v1/health                | Public    |
| POST   | /api/v1/preferences/validate  | Public    |
| GET    | /api/v1/problems              | Public    |
| GET    | /api/v1/problems/{problem_id} | Public    |
| GET    | /api/v1/analytics/problems    | Public    |
| POST   | /api/v1/auth/register         | Public    |
| POST   | /api/v1/auth/login            | Public    |
| GET    | /api/v1/auth/me               | Protected |
| POST   | /api/v1/recommendations/daily | Protected |
| GET    | /api/v1/progress/summary      | Protected |
| GET    | /api/v1/progress/{problem_id} | Protected |
| PUT    | /api/v1/progress/{problem_id} | Protected |
| GET    | /api/v1/sessions              | Protected |
| POST   | /api/v1/sessions              | Protected |
| GET    | /api/v1/sessions/summary      | Protected |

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

Personal progress and practice sessions are scoped
to the authenticated user's identity.

## Automated Testing

Run the complete test suite:

```bash
cd backend
source .venv/bin/activate
python -m pytest -v --tb=short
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
- Password hashing
- User registration and login
- JWT validation
- Authentication and authorization
- Multi-user isolation
- Rate limiting
- Security headers
- Authenticated integration workflows
- Authenticated database persistence
- API contracts

Tests use isolated databases rather than modifying
the application's development database.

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

### Week 3 - Authentication and Security

- User registration
- Secure password hashing
- JWT authentication
- Authenticated user profiles
- Protected personal endpoints
- Multi-user isolation
- Authentication rate limiting
- Security hardening
- Authenticated integration testing
- API and security documentation

### Upcoming Development

- Advanced analytics
- AI-powered coding assistance
- Frontend integration
- Deployment

## Project Status

Actively under development.

The backend supports registered users, authenticated
practice workflows, persistent storage and isolated
personal data.

The current security implementation is intended for
local development and requires additional review and
infrastructure before production deployment.

AI-powered coding assistance and frontend integration
are planned features.

---

**LeeTrack - Solve. Track. Improve. Repeat.**
