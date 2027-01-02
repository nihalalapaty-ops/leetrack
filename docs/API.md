# LeeTrack API Reference

## Base URL

```text
http://127.0.0.1:8000
```

Versioned API prefix:

```text
/api/v1
```

## Authentication

LeeTrack uses JWT bearer authentication.

Protected requests require the following header:

```text
Authorization: Bearer YOUR_ACCESS_TOKEN
```

The default access token lifetime is 30 minutes.

## Public Endpoints

| Method | Endpoint                      | Description               |
| ------ | ----------------------------- | ------------------------- |
| GET    | /                             | Application information   |
| GET    | /health                       | Application health        |
| GET    | /api/v1/health                | Versioned health endpoint |
| POST   | /api/v1/preferences/validate  | Validate preferences      |
| GET    | /api/v1/problems              | Problem catalogue         |
| GET    | /api/v1/problems/{problem_id} | Problem details           |
| GET    | /api/v1/analytics/problems    | Catalogue analytics       |
| POST   | /api/v1/auth/register         | Register an account       |
| POST   | /api/v1/auth/login            | Authenticate an account   |

## Protected Endpoints

| Method | Endpoint                      | Description                |
| ------ | ----------------------------- | -------------------------- |
| GET    | /api/v1/auth/me               | Current user profile       |
| POST   | /api/v1/recommendations/daily | Daily recommendations      |
| GET    | /api/v1/progress/summary      | Personal progress summary  |
| GET    | /api/v1/progress/{problem_id} | Personal problem progress  |
| PUT    | /api/v1/progress/{problem_id} | Update problem progress    |
| GET    | /api/v1/sessions              | Personal practice sessions |
| POST   | /api/v1/sessions              | Record practice session    |
| GET    | /api/v1/sessions/summary      | Personal session analytics |

## Register an Account

POST `/api/v1/auth/register`

Example request:

```json
{
  "username": "example_user",
  "email": "example@example.com",
  "password": "ExamplePassword123!"
}
```

Expected status: `201 Created`

Example response:

```json
{
  "id": 2,
  "username": "example_user",
  "email": "example@example.com"
}
```

User IDs are assigned by the database.

Registration requires a password between 15 and
128 characters.

Passwords and password hashes are not included in
registration responses.

## Login

POST `/api/v1/auth/login`

Example request:

```json
{
  "username": "example_user",
  "password": "ExamplePassword123!"
}
```

Expected status: `200 OK`

Example response:

```json
{
  "access_token": "YOUR_ACCESS_TOKEN",
  "token_type": "bearer"
}
```

Invalid credentials return `401 Unauthorized`.

## Current User Profile

GET `/api/v1/auth/me`

Requires bearer authentication.

Returns the authenticated user's ID, username and email.

## Daily Recommendations

POST `/api/v1/recommendations/daily`

Requires bearer authentication.

Example request:

```json
{
  "skill_level": "intermediate",
  "preferred_difficulty": "easy",
  "daily_goal": 3,
  "practice_minutes": 60
}
```

Recommendations consider the supplied preferences
and the authenticated user's solved problem records.

## Update Problem Progress

PUT `/api/v1/progress/1`

Requires bearer authentication.

Example request:

```json
{
  "status": "attempted",
  "notes": "Review the hash map approach."
}
```

Supported progress statuses:

- pending
- attempted
- solved

## Record Practice Session

POST `/api/v1/sessions`

Requires bearer authentication.

Example request:

```json
{
  "problem_id": 1,
  "duration_minutes": 30,
  "solved": true
}
```

Expected status: `201 Created`

Recording a solved practice session updates the
corresponding problem progress.

An unsolved session does not downgrade an already
solved problem.

Existing progress notes are preserved.

## Session Analytics

GET `/api/v1/sessions/summary`

Requires bearer authentication.

Example response:

```json
{
  "total_sessions": 1,
  "total_minutes": 30,
  "solved_sessions": 1,
  "current_streak": 1,
  "longest_streak": 1
}
```

## HTTP Status Codes

| Status | Meaning                            |
| ------ | ---------------------------------- |
| 200    | Successful request                 |
| 201    | Resource created                   |
| 401    | Missing or invalid authentication  |
| 404    | Resource not found                 |
| 409    | Registration conflict              |
| 422    | Request validation failed          |
| 429    | Authentication rate limit exceeded |
| 500    | Unexpected server error            |

## Authentication Rate Limits

Default development configuration:

| Endpoint     | Limit      | Window      |
| ------------ | ---------- | ----------- |
| Login        | 5 requests | 60 seconds  |
| Registration | 5 requests | 300 seconds |

Rate-limited requests receive HTTP 429 and a
Retry-After response header.

The current limiter is process-local and IP-based.

## Interactive API Documentation

Swagger UI:

http://127.0.0.1:8000/docs

ReDoc:

http://127.0.0.1:8000/redoc

OpenAPI schema:

http://127.0.0.1:8000/openapi.json

The generated OpenAPI schema provides the complete
request and response model definitions.
