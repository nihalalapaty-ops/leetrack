# LeeTrack Security Documentation

## Security Overview

LeeTrack implements authentication, authorization,
password hashing, user-scoped database access,
authentication rate limiting and HTTP security headers.

The current implementation is intended for local
development and is not a production security certification.

## Password Storage

User passwords are hashed using Argon2id through pwdlib.

Plaintext passwords are not stored in the users table.

Password hashes are excluded from public API responses.

Malformed or unsupported password hashes are rejected
during password verification.

## JWT Authentication

LeeTrack uses signed JWT access tokens.

Current configuration:

- Algorithm: HS256
- Default access token lifetime: 30 minutes
- Subject: authenticated user ID
- Required claims: sub, iat, exp and type

Token verification checks:

- Signature validity
- Allowed signing algorithm
- Required claims
- Expiration
- Timestamp claim types
- Access token type
- Valid user ID range
- Current account availability

JWT payloads are signed but are not encrypted.

Sensitive information must not be stored in token claims.

## Secret Management

The JWT signing secret is configured through the
local environment.

The application rejects missing, short and recognized
placeholder secrets.

Use a cryptographically generated random secret.

Never commit:

- .env files containing credentials
- JWT signing secrets
- Active access tokens
- Real passwords
- Private database files

The .env.example file contains configuration examples
and placeholders only.

Changing the signing secret invalidates tokens signed
with the previous secret.

## Authorization

Personal API endpoints require authentication.

The authenticated user identity is resolved through
FastAPI dependency injection.

Repositories scope personal progress and practice
session queries to the authenticated user ID.

Clients cannot select another user's identity through
personal endpoint request payloads.

The legacy local development account is not available
for normal authentication.

## Authentication Rate Limiting

Default limits:

- Login: 5 requests per 60 seconds
- Registration: 5 requests per 300 seconds

The implementation uses:

- Sliding request windows
- Monotonic time
- Thread synchronization
- Bounded client-key storage
- HTTP 429 responses
- Retry-After headers

The current limiter uses the client host and operates
within a single application process.

Limit counters reset when the application restarts.

Malformed requests rejected before dependency execution
may not be counted by the limiter.

## HTTP Security Headers

The application adds:

| Header                 | Value       |
| ---------------------- | ----------- |
| X-Content-Type-Options | nosniff     |
| X-Frame-Options        | DENY        |
| Referrer-Policy        | no-referrer |

Authentication and personal-data responses also receive:

```text
Cache-Control: no-store
```

These headers reduce specific browser and caching risks.

They do not replace HTTPS or comprehensive application
security controls.

## Validation and Error Handling

Authentication request models reject unexpected fields.

Authentication validation responses omit raw input
values and validation context.

Unexpected server errors return a generic response.

Application-level exception logging avoids recording
raw exception messages and tracebacks.

Validation error locations may still contain
client-supplied field names. Server and library logs
require additional review before production deployment.

## Database Security

SQLite foreign key enforcement is enabled.

Personal data is associated with a user ID.

Database constraints help preserve record integrity.

Practice session creation and progress updates use
a shared transaction.

Database files and backups must be protected from
unauthorized filesystem access.

## Automated Security Testing

The automated test suite verifies:

- Password hashing
- Invalid password handling
- Malformed stored password hashes
- JWT signature and expiration validation
- Invalid JWT claims
- Protected endpoints
- Multi-user data isolation
- Authentication rate limits
- Security headers
- Sensitive response caching controls
- Authentication response contracts
- Authenticated persistence

## Known Limitations

The current backend does not yet provide:

- Distributed rate limiting
- Account-specific authentication throttling
- Refresh token rotation
- Server-side access token revocation
- Password reset workflows
- Email verification
- Multi-factor authentication
- Production monitoring and alerting

The current local development server is not intended
for direct public internet exposure.

## Production Readiness

Before public deployment, review and implement:

- HTTPS and secure transport configuration
- Shared rate-limiting infrastructure
- Trusted reverse proxy configuration
- Production CORS configuration
- Request size limits
- Comprehensive logging redaction
- Secure secret storage and rotation
- Database backup and recovery procedures
- Dependency vulnerability monitoring
- Security testing and deployment review

## Reporting Security Issues

Do not include passwords, signing secrets, active tokens
or private database records in public issue reports.

Use sanitized examples when reporting security problems.
