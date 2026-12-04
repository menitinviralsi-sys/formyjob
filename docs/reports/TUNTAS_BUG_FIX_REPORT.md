# TUNTAS Bug Fix Report — Staging Configuration

**Date:** 2026-12-03  
**Status:** **FIX IMPLEMENTED; REMOTE DEPLOYMENT NOT YET TESTED**

## Defects addressed

1. `APP_ENV` rejected `staging`, preventing a clearly separated production-like staging
   configuration.
2. Production configuration could start with an absent/short JWT signing key and fail later,
   when token issuance or verification was attempted, rather than failing configuration validation.
3. SQL statement echo could be enabled in the new staging environment.
4. Pydantic validation error text could show supplied input values, including secret values.

## Changes

- Added `staging` to the supported backend environment values.
- Require `JWT_SECRET_KEY` and `OTP_VERIFIER_PEPPER` to be at least 32 characters for staging and
  production.
- Enable Pydantic `hide_input_in_errors` for backend settings validation.
- Disable SQL echo in staging and production.
- Documented staging configuration in `backend/README.md`.
- Added regression coverage for missing deployment secrets in both environments, secret-value
  redaction, valid staging settings, and SQL-echo suppression.

Files changed:

- `backend/app/core/config.py`
- `backend/app/db/session.py`
- `backend/tests/unit/test_config.py`
- `backend/README.md`

No API contract, database schema, Alembic migration, Android source, or business permission rule
was changed.

## Verification

| Command/check | Result |
|---|---|
| `python -m pytest tests\unit -q` | **23 passed**, 1 existing Starlette/httpx deprecation warning |
| `python -m compileall -q app tests` | Passed |
| `python -m alembic heads` | `c3e4f5a6b7c8 (head)` |

No database connection or migration was attempted. PostgreSQL integration tests were not run
because `TUNTAS_TEST_DATABASE_URL` is not configured and the isolated test database is not
listening. The owner selected Render Free + Neon Free, but no provider account or resource was
accessed/created after the review found Neon Free cannot enforce the required backend-only
database network boundary.

## Remaining work

The new startup validation has only been verified by unit tests. It has not been exercised in a
remote staging process, with provider-managed secrets, or against a staging PostgreSQL database.
Deployment is blocked pending a compliant free database/OTP option or explicit authorization to
change the cost/security constraints.
See the [remote staging deployment report](./TUNTAS_REMOTE_STAGING_DEPLOYMENT_REPORT.md).
