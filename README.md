# TUNTAS

**Every Matter. Followed Through.**

TUNTAS is a case and matter management platform for individuals and teams. It covers matters from
creation through execution, follow-up, evidence, review, approval, completion, and activity history.

This repository contains the canonical Android client and FastAPI backend. Every account has a
private Personal Workspace and may also belong to Team Workspaces. Team access is authorized by the
backend through the OWNER → MANAGER → SPV → STAFF hierarchy.

> **Current status:** Phase 02D.5 (offline synchronization) is **in progress / blocked**. The
> Android and backend foundations, authentication, workspace administration, Matter, Task,
> FollowUp, and synchronization source are implemented with the limitations recorded in
> [`docs/IMPLEMENTATION_STATUS.md`](docs/IMPLEMENTATION_STATUS.md). Cloud staging is **not
> deployed**; see [`docs/deployment/DEPLOYMENT_READINESS.md`](docs/deployment/DEPLOYMENT_READINESS.md).

## Architecture

| Area | Technology |
|---|---|
| Android | Java, XML layouts, Material Components, MVVM, LiveData, Room, Retrofit/OkHttp, WorkManager |
| Backend | Python 3.11+, FastAPI, SQLAlchemy 2.x, Pydantic 2, Alembic |
| Database | PostgreSQL, UUID keys, UTC timestamps, foreign keys, revisions, migrations |
| API | REST under `/api/v1` |
| Email | SMTP or Cloudflare Email Sending REST API, selected through environment configuration |
| Android configuration | Build-time `TUNTAS_API_BASE_URL`; release builds require HTTPS |

Room is the Android UI-facing local source of truth. PostgreSQL is authoritative for identity,
authorization, shared data, and synchronization. Offline mutations are stored in the Room outbox and
replayed by WorkManager through authenticated API calls.

## Repository layout

- `android/` — canonical Java/XML application; `android/app/` is the application module
- `backend/` — FastAPI application, tests, Alembic migrations, and environment templates
- `docs/` — architecture, API, database, security, deployment, roadmap, status, and phase reports
- `scripts/` — physical-device and synchronization harness utilities
- `database/` — database workspace reference
- `.github/` — repository automation guidance
- `AGENTS.md` — permanent development rules

The legacy root `app/` Kotlin/Compose project is a local workspace artifact and is not part of this
application source package. The public landing page is published separately and is not combined
with this repository.

## Prerequisites

- Android: JDK 24 was used for verification; Android SDK with compile/target SDK 37; Gradle wrapper
  9.6.0 is included. Minimum Android SDK is 24.
- Backend: Python 3.11 or newer; PostgreSQL for readiness and integration checks; Docker only for
  the optional isolated PostgreSQL test container.
- No database credential, JWT key, OTP pepper, API key, or signing secret is stored in this
  repository.

## Android build

Build from the canonical project directory:

```powershell
cd android
.\gradlew.bat testDebugUnitTest --rerun-tasks --no-daemon --console=plain
.\gradlew.bat assembleDebug --no-daemon --console=plain
```

The debug API endpoint is supplied at build time and is not committed:

```powershell
.\gradlew.bat assembleDebug --no-daemon --console=plain `
  -PTUNTAS_API_BASE_URL=https://<api-host>/api/v1/
```

For local emulator development, the API URL may point to the host loopback address. A physical
device needs a reachable LAN or HTTPS endpoint. Do not put database credentials or tokens in
`local.properties`, source code, Room, logs, or `BuildConfig`.

The release API URL uses `TUNTAS_PRODUCTION_API_BASE_URL` and must start with `https://`. A staging
debug build additionally requires `-PtuntasStagingBuild=true` and an HTTPS hostname that is not an
IP literal, localhost, or local-only name. See [`android/README.md`](android/README.md).

## Backend setup

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[test]"
Copy-Item .env.example .env
```

Set `DATABASE_URL` in the ignored `backend/.env` to a PostgreSQL psycopg 3 URL. Never commit that
file. Start the API from `backend/`:

```powershell
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Health endpoints:

- `GET /api/v1/health/live`
- `GET /api/v1/health/ready`

### Environment variable names

The complete reference is [`docs/deployment/ENVIRONMENT_VARIABLES.md`](docs/deployment/ENVIRONMENT_VARIABLES.md).
The application reads these names:

`APP_NAME`, `APP_ENV`, `APP_HOST`, `APP_PORT`, `DATABASE_URL`, `DATABASE_ECHO`,
`DATABASE_POOL_SIZE`, `DATABASE_MAX_OVERFLOW`, `DATABASE_POOL_TIMEOUT`, `JWT_SECRET_KEY`,
`JWT_ISSUER`, `JWT_AUDIENCE`, `ACCESS_TOKEN_TTL_MINUTES`, `REFRESH_TOKEN_TTL_DAYS`,
`LOGIN_MAX_ATTEMPTS`, `LOGIN_ATTEMPT_WINDOW_MINUTES`, `LOGIN_LOCKOUT_MINUTES`,
`REGISTRATION_OTP_DIGITS`, `REGISTRATION_OTP_EXPIRATION_SECONDS`,
`REGISTRATION_OTP_MAX_ATTEMPTS`, `REGISTRATION_OTP_RESEND_COOLDOWN_SECONDS`,
`INVITATION_EXPIRATION_SECONDS`, `OTP_VERIFIER_PEPPER`, `TRUSTED_PROXY_IPS`, `EMAIL_PROVIDER`,
`EMAIL_FROM_ADDRESS`, `CLOUDFLARE_API_TOKEN`, `SMTP_HOST`, `SMTP_PORT`, `SMTP_USERNAME`,
`SMTP_PASSWORD`, `SMTP_FROM_EMAIL`, and `SMTP_USE_TLS`.

The explicit super-admin bootstrap command reads `TUNTAS_BOOTSTRAP_SUPER_ADMIN_EMAIL` and
`TUNTAS_BOOTSTRAP_SUPER_ADMIN_PASSWORD` from the process environment. It has no default account and
prints no credential. Provisioning must occur outside source control and only with owner approval.

`.env.example` and `.env.staging.example` contain placeholders only. Never commit a populated `.env`,
`.env.test.local`, `local.properties`, a keystore, a private certificate, a database dump, or an
unencrypted backup.

## Database and migrations

Alembic revisions are under `backend/alembic/versions/`. The source graph has one head:
`c3e4f5a6b7c8`.

Inspect the graph without a database connection:

```powershell
cd backend
.\.venv\Scripts\python.exe -m alembic -c alembic.ini heads
.\.venv\Scripts\python.exe -m alembic -c alembic.ini history
```

Apply migrations only to an explicitly approved database, after backup and connection gates are
satisfied:

```powershell
.\.venv\Scripts\python.exe -m alembic -c alembic.ini current
.\.venv\Scripts\python.exe -m alembic -c alembic.ini upgrade head
```

Alembic runs do not occur automatically at application startup. Do not use a production or shared
database for integration tests, and do not run remote migrations without explicit approval.

## Testing

Backend unit tests require no database:

```powershell
cd backend
.\.venv\Scripts\python.exe -m compileall -q app tests
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m pytest tests/unit -ra
```

PostgreSQL integration tests require the isolated test target on `127.0.0.1:5433` through
`TUNTAS_TEST_DATABASE_URL`; when it is absent, those tests fail closed or skip as documented in
[`backend/README.md`](backend/README.md). The optional `backend/docker-compose.test.yml` uses a
localhost-only, in-memory test database and a gitignored local password file.

Android JVM tests:

```powershell
cd android
.\gradlew.bat testDebugUnitTest --rerun-tasks --no-daemon --console=plain
```

Connected-device tests require an explicitly selected, owner-approved test device. They are not part
of an ordinary repository upload check.

## Deployment overview

The proposed backend staging configuration uses Render with:

- Root directory: `backend`
- Build command: `pip install .`
- Start command: `python -m uvicorn app.main:app --host 0.0.0.0 --port $PORT`
- Health check path: `/api/v1/health/ready`
- `APP_ENV=staging`
- Python 3.11 or newer
- PostgreSQL TLS with `sslmode=verify-full` and an available CA file
- Small pool settings such as `DATABASE_POOL_SIZE=2`, `DATABASE_MAX_OVERFLOW=0`, and
  `DATABASE_POOL_TIMEOUT=15`, subject to the actual provider plan

Supabase/PostgreSQL, Render, Cloudflare email delivery, trusted-proxy behavior, remote migration,
and backup/restore have **not** been verified or provisioned by this repository preparation.
Deployment remains **NO-GO** until the gates in
[`docs/deployment/DEPLOYMENT_READINESS.md`](docs/deployment/DEPLOYMENT_READINESS.md) are resolved.
The authoritative procedure is
[`docs/deployment/DEPLOYMENT_RUNBOOK.md`](docs/deployment/DEPLOYMENT_RUNBOOK.md). For safe import
into the existing private GitHub repository, use
[`docs/deployment/GITHUB_DESKTOP_IMPORT.md`](docs/deployment/GITHUB_DESKTOP_IMPORT.md).

## Documentation

- [Product specification](docs/PRODUCT_SPECIFICATION.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Database design](docs/DATABASE_DESIGN.md)
- [API contract](docs/API_CONTRACT.md)
- [UI/UX guidelines](docs/UI_UX_GUIDELINES.md)
- [Development roadmap](docs/DEVELOPMENT_ROADMAP.md)
- [Implementation status](docs/IMPLEMENTATION_STATUS.md)
- [Security guidelines](docs/SECURITY_GUIDELINES.md)
- [Synchronization strategy](docs/SYNC_STRATEGY.md)
- [Deployment readiness](docs/deployment/DEPLOYMENT_READINESS.md)
- [Decision log](docs/DECISION_LOG.md)

Read these documents before changing code. Permanent rules are in [`AGENTS.md`](AGENTS.md) and
[`.github/copilot-instructions.md`](.github/copilot-instructions.md).
