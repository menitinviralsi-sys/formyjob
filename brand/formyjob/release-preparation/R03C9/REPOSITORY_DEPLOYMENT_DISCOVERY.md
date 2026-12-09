# Repository Deployment Discovery

## Backend

- Root: `backend/`
- ASGI entry point: `app.main:app`
- Framework: FastAPI
- Python: >=3.11
- Dependency installation: `pip install .` or editable install `pip install -e ".[test]"`
- Start command: `python -m uvicorn app.main:app --host 0.0.0.0 --port $PORT --no-proxy-headers`
- Liveness: `GET /api/v1/health/live`
- Readiness: `GET /api/v1/health/ready`
- API prefix: `/api/v1`
- PostgreSQL: SQLAlchemy psycopg 3
- Migrations: Alembic under `backend/alembic/versions/`

## Frontend

No deployable web frontend exists in this application repository. The canonical Android project is
under `android/` and uses Java/XML. The separate public landing-page repository is not combined
with this repository.

## Runtime requirements

- PostgreSQL/Supabase session pooler with `sslmode=verify-full`
- Supabase CA certificate mounted as a Render secret file
- Dynamic Render `PORT`
- Resend or SMTP email configuration
- No durable local storage is required by the deployed backend

## Existing workers

No application background worker or scheduled job was found in the backend. GitHub Actions workflows
prepare database backup and restore testing only; they are not Render application workers.
