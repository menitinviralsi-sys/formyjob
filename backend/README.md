# FormyJob Backend

This backend was previously identified as TUNTAS. The project now uses FormyJob as its product
display name while preserving historical technical decisions and compatibility identifiers.

The backend is implemented in `app/` using FastAPI, SQLAlchemy 2.x, Pydantic, and Alembic.
Implemented API areas include authentication/session management, workspace and membership
administration, account registration and invitations, and Matter, Task, and FollowUp lifecycles.
The migration history includes the PostgreSQL schema, authorization constraints, OTP security,
and the four-level organization hierarchy. Current status and phase evidence are tracked in
`../docs/IMPLEMENTATION_STATUS.md` and `../docs/reports/`.

PostgreSQL integration tests require the isolated PostgreSQL 19 test target on localhost port
5433. When `TUNTAS_TEST_DATABASE_URL` is unset, those tests are intentionally skipped; a unit-only
PASS does not establish migration or PostgreSQL integration correctness.

## Prerequisites

- Windows Python 3.11 or newer
- PostgreSQL for readiness and integration testing
- No PostgreSQL credentials are stored in source code

## Windows setup

```powershell
Set-Location .\backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[test]"
Copy-Item .env.example .env
```

Set `DATABASE_URL` in `.env` to a PostgreSQL psycopg 3 URL:

```text
postgresql+psycopg://USER:PASSWORD@HOST:5432/DATABASE
```

Do not commit `.env`.

PostgreSQL connection attempts use a 2-second psycopg connect timeout for bounded readiness checks. Pool size, overflow, and pool timeout remain environment-configurable.

## Run

```powershell
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Health endpoints:

- `GET /api/v1/health/live`
- `GET /api/v1/health/ready`

## Tests

```powershell
python -m pytest tests/unit tests/integration -ra
```

PostgreSQL integration testing requires the isolated test database described below:

```powershell
$env:TUNTAS_TEST_DATABASE_URL="postgresql+psycopg://tuntas_test:TEST_PASSWORD@127.0.0.1:5433/TUNTAS_TEST"
python -m pytest tests/integration -ra
```

The model metadata integration tests require `TUNTAS_TEST_DATABASE_URL` and fail closed unless it identifies the isolated PostgreSQL 19 test database at `127.0.0.1:5433`. They use the migrated schema only in that test database. The connection integration test is skipped if its test URL is not set.

### Isolated Docker test database

The optional test-only PostgreSQL 19 container binds only to localhost port 5433. Its data directory is a 256 MiB in-memory `tmpfs`, so data is discarded when the container stops; no persistent Docker volume or host directory is used. Generate `backend/.env.test.local` with a random alphanumeric `POSTGRES_PASSWORD` (do not commit it), then run from `backend/`:

```powershell
if (-not (Test-Path .env.test.local)) {
  .\.venv\Scripts\python.exe -c "import pathlib,secrets,string; pathlib.Path('.env.test.local').write_text('POSTGRES_PASSWORD=' + ''.join(secrets.choice(string.ascii_letters + string.digits) for _ in range(48)) + '\n', encoding='utf-8')"
}
docker compose --env-file .env.test.local -f docker-compose.test.yml up -d --wait
$testEnv = Get-Content .env.test.local | ConvertFrom-StringData
$env:TUNTAS_TEST_DATABASE_URL = "postgresql+psycopg://tuntas_test:$($testEnv.POSTGRES_PASSWORD)@127.0.0.1:5433/TUNTAS_TEST"
python -m pytest tests/integration -ra
docker compose --env-file .env.test.local -f docker-compose.test.yml down
Remove-Variable testEnv
$env:TUNTAS_TEST_DATABASE_URL = $null
```

The secret assignment does not print the password. Stop and remove only this test container when finished. Do not use this test URL as the application `DATABASE_URL` outside the test process.

### Authentication bootstrap

The first SUPER_ADMIN is provisioned explicitly through environment variables and the management
command. No default credential is defined. Credentials are not printed.

```powershell
$env:TUNTAS_BOOTSTRAP_SUPER_ADMIN_EMAIL="<authorized-bootstrap-email>"
$env:TUNTAS_BOOTSTRAP_SUPER_ADMIN_PASSWORD="<secure-bootstrap-password>"
python -m app.management.bootstrap_super_admin
Remove-Item Env:TUNTAS_BOOTSTRAP_SUPER_ADMIN_PASSWORD
Remove-Item Env:TUNTAS_BOOTSTRAP_SUPER_ADMIN_EMAIL
```

`JWT_SECRET_KEY` must be configured outside source control before authentication or protected
workspace endpoints are used. The key, access-token TTL, refresh-token TTL, issuer, audience, and
login lockout settings are application environment configuration.

Remote staging should use `APP_ENV=staging`. Staging and production reject startup configuration
unless both `JWT_SECRET_KEY` and `OTP_VERIFIER_PEPPER` are at least 32 characters. Database SQL
echo is disabled in both environments. Keep these values in the hosting provider's secret store;
validation errors hide supplied values.

### Free staging configuration

`backend/.env.staging.example` is a placeholder-only template. Do not copy it into a committed
`.env` or replace the placeholders with real secrets in the repository. For the proposed Render
Free + Supabase Free setup:

- Set `EMAIL_PROVIDER=resend`, `RESEND_API_KEY`, and `EMAIL_FROM_ADDRESS` in Render's environment
  configuration. Store the API key as a secret and use a sender verified by Resend. The API passes
  the configured sender through unchanged. `cloudflare` and `smtp` remain optional provider choices;
  Resend does not require `CLOUDFLARE_API_TOKEN`.
- Use the Supabase shared **session** pooler for Render's IPv4 egress. Keep the database password
  only in Render's `DATABASE_URL` secret, include `sslmode=verify-full` and the Supabase CA
  certificate path, and enable database SSL enforcement in Supabase before connecting.
- Enable Supabase database network restrictions and allow only the current Render service's
  regional outbound CIDR ranges. Render Free ranges are shared with other services in that region:
  this is a public endpoint with an IP allowlist, not private networking or a service-specific
  network identity. Keep a strong, unique database password and test data only.
- Render's start command must bind to its dynamic port and public interface:
  `python -m uvicorn app.main:app --host 0.0.0.0 --port $PORT`. Use `/api/v1/health/ready`
  for the health check. Free services sleep after 15 minutes idle and have an ephemeral filesystem.
- Apply Alembic only after confirming the isolated Supabase project, enforced SSL, and network
  restrictions. Never use the Windows PostgreSQL service or production data for staging.

The application fails configuration validation in staging/production unless the PostgreSQL URL
uses `sslmode=verify-full` with an existing CA certificate, the deployment secrets are present,
and the selected email provider is fully configured. `create_email_sender` routes Resend through
its HTTPS API with a 10-second timeout, rejects redirects, and logs sanitized provider error
details without credentials, complete email addresses, or OTPs. Cloudflare remains available as an
alternative through its fixed HTTPS endpoint.
`REGISTRATION` and `INVITATION_ACCEPTANCE` OTP purposes are both supported; OTP lifetime,
attempt limits, cooldowns, purpose separation, and verification grants remain in the existing
registration service.

Supabase Free does not provide automatic backups. Use the documented encrypted export and restore
procedure in `../docs/reports/PHASE_02D_5A_14_FREE_CLOUD_DEPLOYMENT_REPORT.md`. The procedure
requires an owner-configured off-site object-storage destination and an encryption identity; it
has not been run.

## Alembic

Alembic revisions are maintained in `alembic/versions/`. Use `heads` and `history` to inspect
the migration graph. Applying or downgrading revisions must be done only against an explicitly
configured, approved database; integration tests must use the isolated `TUNTAS_TEST` target.

```powershell
python -m alembic -c alembic.ini heads
python -m alembic -c alembic.ini current
```

`Base.metadata.create_all` is limited to the isolated integration-test fixture when no migrated
schema is present.

## Phase 02D.4 registration and invitations

Public registration endpoints use an 8-digit 5-minute registration OTP by default:

- `POST /api/v1/registration/otp/request`
- `POST /api/v1/registration/otp/verify`
- `POST /api/v1/registration/account`

Invitation endpoints:

- `POST /api/v1/invitations`
- `GET /api/v1/invitations`
- `POST /api/v1/invitations/{invitation_id}/resend`
- `POST /api/v1/invitations/{invitation_id}/revoke`
- `POST /api/v1/invitations/{invitation_id}/accept`

New invitees request and verify an invitation-purpose OTP, then use the returned `grant_id` to list
and accept a matching invitation. Acceptance consumes the email-bound grant atomically with account
and membership creation; it does not re-submit the OTP. Existing accounts must accept with a
matching authenticated identity.

Organization hierarchy endpoints and invitation types:

- Owner creates Team Workspace through `POST /api/v1/workspaces`.
- OWNER invites `MANAGER`; MANAGER invites `SPV`; SPV invites `STAFF`.
- `organization_position` and `reports_to_user_id` are workspace membership fields.
- Existing memberships without reliable mapping remain `LEGACY` rather than guessed.

Configure `EMAIL_PROVIDER` and the matching Resend, Cloudflare, or SMTP variables listed in
`.env.example`.
If the selected provider is not configured, OTP and invitation sends fail closed with an
unavailable-email-service error. Automated tests use mock senders and must not display or log OTP
values.
