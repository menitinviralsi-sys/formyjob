# FormyJob Backend Deployment Readiness

## Current Status

R03B branding documentation is separate from deployment readiness.

The proposed domains remain not verified:

- `formyjob.my.id`
- `app.formyjob.my.id`
- `api.formyjob.my.id`

No DNS, hosting, TLS, Render, Supabase or Resend configuration was changed.

## Backend Requirements

- Python 3.11 or newer.
- FastAPI entry point `app.main:app`.
- PostgreSQL through psycopg 3.
- PostgreSQL TLS verification when using staging/production.
- Existing JWT and OTP secrets in provider secret storage.
- Existing database pool settings.
- Existing Resend or SMTP configuration.

## Preserved Compatibility

- API prefix `/api/v1`.
- JWT issuer `TUNTAS`.
- JWT audience `tuntas-api`.
- Existing environment variable names.
- Existing PostgreSQL schema and Alembic history.
- Existing offline/sync and authorization behavior.

## Domain Migration Gates

Before a custom domain or API hostname becomes an application target:

1. Confirm owner DNS control.
2. Configure app/API DNS records.
3. Configure the web host.
4. Configure the API host.
5. Verify TLS certificates.
6. Verify live health endpoints.
7. Verify Android HTTPS connectivity.
8. Verify JWT and account compatibility.
9. Verify existing PostgreSQL data remains unchanged.

## Resend Gates

No live sender change or delivery test has been authorized in R03B.

Before sender branding changes:

- Verify the FormyJob sending domain.
- Create an approved sender-only key.
- Preserve OTP purpose separation.
- Do not send live OTP until the controlled test succeeds.
