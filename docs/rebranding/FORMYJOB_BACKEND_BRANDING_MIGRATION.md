# FormyJob Backend Branding Migration

## Purpose

This document records the backend-facing R03B branding migration for the backend previously
displayed as TUNTAS.

## Applied in R03B

- FastAPI default display name changed to `FormyJob API`.
- FastAPI OpenAPI description changed to an accurate backend description.
- Backend README display heading changed to FormyJob.
- Backend environment examples changed to `APP_NAME=FormyJob API`.
- Staging sender display example changed to `FormyJob <no-reply@<VERIFIED_SENDING_DOMAIN>>`.
- Backend package description and package docstrings changed to FormyJob where branding-only.
- A canonical FormyJob backend documentation set was added.

## Not Changed

- JWT issuer and audience.
- API routes and schemas.
- Environment variable names.
- Database connection settings.
- PostgreSQL schema or records.
- Alembic migration history.
- Email delivery logic or Resend endpoint.
- Resend API key or sender domain.
- Android source and Room database.
- DNS, hosting or TLS configuration.

## Future Changes

Any of the following requires a separate approved phase:

- JWT issuer or audience rotation.
- TUNTAS environment variable aliases or removals.
- Email sender domain verification.
- Render custom-domain configuration.
- Supabase display/auth URL changes.
- Android package or API URL migration.
- Production API `api.formyjob.my.id` rollout.
