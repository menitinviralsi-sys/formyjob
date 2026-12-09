# FormyJob Backend Overview

The backend application is formerly known as TUNTAS. The current product-facing name is
FormyJob, and the API title is `FormyJob API`.

## Architecture

- Framework: Python FastAPI.
- API version prefix: `/api/v1`.
- Data access: SQLAlchemy 2.x and psycopg 3.
- Schema management: Alembic.
- Request validation: Pydantic.
- Local application package: `app`.
- Entry point: `app.main:app`.
- Server database: PostgreSQL.
- Android: Room is the local UI source and is not a PostgreSQL client.

## Implemented Areas

The backend includes account authentication, refresh/logout sessions, workspaces, workspace
membership, account registration, invitations, matters, tasks, follow-ups, organization positions,
and synchronized conflict management. Authorization is enforced by backend dependencies and
database-backed services.

## Data and Synchronization

PostgreSQL remains authoritative for accounts, authorization, shared entities and synchronization.
Offline Android mutations remain in Room and sync through authenticated API operations.

Preserved behavior includes:

- Stable operation identifiers and idempotency.
- Server acknowledgement before successful outbox removal.
- Retry and permanent failure states.
- Conflict preservation and explicit resolution.
- Personal and Team Workspace authorization.
- SUPER_ADMIN limits and break-glass authorization.

## Compatibility Identity

The following are not rebranded in R03B:

- JWT issuer: `TUNTAS`.
- JWT audience: `tuntas-api`.
- API prefix: `/api/v1`.
- PostgreSQL schema and migration history.
- Room database name: `tuntas_local_cache`.
- Room version: `7`.
- Existing TUNTAS environment variable names.

## Domains

Domains are display and deployment targets only:

- Primary: `formyjob.my.id`
- Web: `app.formyjob.my.id`
- API: `api.formyjob.my.id`

No DNS, hosting or TLS configuration is assumed complete.
