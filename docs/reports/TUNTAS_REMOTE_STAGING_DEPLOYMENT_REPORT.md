# TUNTAS Remote Staging Deployment Report

**Date:** 2026-12-03  
**Status:** **BLOCKED — NEON FREE CANNOT PROVIDE REQUIRED DATABASE NETWORK ISOLATION**

## What was inspected

- Repository phase status, architecture, API, database, security, synchronization, role, and
  decision documentation.
- Backend configuration, SQLAlchemy engine/pooling, health endpoints, Alembic configuration,
  environment template, and test-only Compose setup.
- Android debug/release API endpoint configuration.
- Local service/listener and configuration presence, without reading or printing secret values.

## Verified local state

| Check | Result |
|---|---|
| `backend\.env` | Absent |
| Process `DATABASE_URL`, test URL, JWT, OTP pepper, and SMTP settings | All absent |
| PostgreSQL Windows service | Running |
| Local PostgreSQL listener | Port 5432; no DB authentication/query attempted |
| Isolated test database | Port 5433 not listening; test URL absent |
| FastAPI | No port-8000 listener |
| Docker | Installed |
| Cloud-provider CLI | No Render, Fly, Railway, AWS, Azure, GCP, or tunnel CLI found |
| Deployment files | No production Dockerfile/Compose/Blueprint/CI deployment workflow found; `backend\docker-compose.test.yml` is only a localhost-bound, tmpfs test database |
| Source migration head | `c3e4f5a6b7c8` (`alembic heads`); this does not verify a database is at that revision |

No cloud account was accessed. No infrastructure, paid resource, domain, database, test account,
or migration was created.

## Implemented deployment-readiness change

The backend now accepts `APP_ENV=staging`. Both staging and production fail configuration
validation when `JWT_SECRET_KEY` or `OTP_VERIFIER_PEPPER` is absent or shorter than 32 characters.
Pydantic error text hides supplied input values, and SQL statement echo is disabled in both
environments. See [the bug-fix report](./TUNTAS_BUG_FIX_REPORT.md).

Android configuration already accepts a build-time debug URL through the `TUNTAS_API_BASE_URL`
Gradle property, environment variable, or `local.properties`. Release uses the separate
`TUNTAS_PRODUCTION_API_BASE_URL` and rejects non-HTTPS values. No source URL is hardcoded for this
staging request. No remote endpoint exists, so no remote-configured APK was built.

## Owner-approved free-tier selection — not provisioned

The owner selected **Render Free Web Service + Neon Free PostgreSQL**, with a target cost of
**Rp0/month** and no billing method, paid upgrade, or paid resource. This selection is recorded in
D-033. No provider account was accessed and no resources were created.

The pairing is compatible at the protocol level: Render can host the FastAPI HTTP service with
managed HTTPS, and Neon speaks PostgreSQL for SQLAlchemy/psycopg/Alembic. It is **not acceptable
for this staging environment's security/operations requirements**, so deployment stopped before
provisioning:

- Neon's current plan table lists **no IP allow rules and no private networking on Free**. Neon
  documents a public database endpoint; its free endpoint cannot be restricted to the Render
  service's outbound IP ranges. TLS and a secret password reduce exposure but do not satisfy the
  required backend-only network boundary / no-public-PostgreSQL requirement.
- Neon Free provides only one manual snapshot and a six-hour history window; scheduled snapshots
  are paid-plan-only. The requested automated/scheduled backup requirement is therefore unmet.
- Render Free Web Services sleep after 15 minutes without inbound traffic and can take about a
  minute to wake. They have 750 free instance-hours per workspace/month, ephemeral local storage,
  and can restart at any time.
- Render Free blocks outbound SMTP on ports 25, 465, and 587. TUNTAS currently sends OTP through
  SMTP (default port 587), so official registration/invitation flows are also blocked unless an
  authorized provider supports a permitted alternate transport. No alternate email API or bypass
  was introduced.
- Neon Free is limited to 100 CU-hours/project/month, 1 GB Postgres storage/project, 5 GB public
  transfer/project, and compute scales to zero after five idle minutes. Free-plan limits can
  suspend compute or block writes when exceeded.

Because the user explicitly requires free-tier-only deployment and says to stop when that tier
does not suffice, I did **not** create a publicly reachable database, weaken network restrictions,
switch providers, add an email bypass, or provision any service.

Official references checked on 2026-12-03:

- [Render pricing](https://render.com/pricing)
- [Render web services and TLS](https://render.com/docs/web-services)
- [Render free-plan limitations](https://render.com/docs/free)
- [Render outbound IP ranges](https://render.com/docs/outbound-ip-addresses)
- [Render health checks and restart behavior](https://render.com/docs/health-checks)
- [Neon pricing and plan limits](https://neon.com/pricing)
- [Neon PostgreSQL plans](https://neon.com/docs/introduction/plans)
- [Neon backup and restore](https://neon.com/docs/guides/backup-restore)

## Configuration prepared, but not deployable under the selected free plans

If a compliant free database option is later approved, the API deployment shape is:

- Public API service command: `python -m uvicorn app.main:app --host 0.0.0.0 --port $PORT`.
- Health check: `/api/v1/health/ready`.
- `APP_ENV=staging`.
- `DATABASE_URL` must be from an isolated database endpoint whose network policy permits only
  the API service; do not use the unrestricted Neon Free endpoint for this requirement.
- Independently generated `JWT_SECRET_KEY` and `OTP_VERIFIER_PEPPER` (each at least 32
  characters); provision only in the provider secret store.
- SMTP settings from an authorized staging-only provider so official registration/invitation OTP
  flows can be used. Do not put credentials in the repository or reports.
- A one-off/pre-deploy `python -m alembic upgrade head` only after confirming the target is the
  newly provisioned isolated staging database. Never point it at the local or production database.
- Android debug build with the approved HTTPS URL:
  `.\gradlew.bat :app:assembleDebug -PTUNTAS_API_BASE_URL=https://<approved-stage-host>/api/v1/ --no-configuration-cache --console=plain`.

These are preparation values, not commands executed against a provider. No provider-specific
manifest was added because the selected database tier fails the required network boundary.

## Stop condition and exact blocker

The selected Neon Free tier cannot enforce backend-only network access or scheduled backups.
Render Free also blocks the backend's default SMTP port. These are capability gaps, not missing
local commands or code credentials. No resource was created and no migration was run.

To continue while retaining **Rp0/month**, the owner must select a free PostgreSQL option that
provides backend-only ingress restriction and the required backup policy, and an OTP delivery
transport reachable from Render Free. Alternatively, the owner would need to explicitly change
the security/backup constraints or approve paid tiers; neither change is authorized by D-033.
Until resolved, no remote health, persistence, authentication, backup/restore, or
physical-device-network result can be claimed.
