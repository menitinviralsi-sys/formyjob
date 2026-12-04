# TUNTAS Architecture

## System model

TUNTAS is a hybrid online/offline monorepo with an Android client and FastAPI backend.

```text
Android Room UI state
  -> Android ViewModel / use case
  -> Repository
  -> Retrofit API or Room local data source
  -> FastAPI /api/v1
  -> PostgreSQL
```

## Android

- Language: Java
- UI: XML
- Design: Material Design
- Architecture: MVVM
- Local database: Room / SQLite
- API client: Retrofit
- Background jobs: WorkManager
- Observable state: LiveData or a consistently applied Java-compatible mechanism
- Offline: local-first UI and sync outbox

Phase 02D.1 implemented the canonical Android login/workspace read foundation.
Phase 02D.2 implemented the canonical Android Matter Management UI.
Phase 02D.3 implements the canonical Android Task and FollowUp Management UI integrated within
Matter Detail, backed by Room version 3 cache (`cached_tasks`, `cached_follow_ups`) and Retrofit endpoints.
Outbox mutation, WorkManager sync, notifications, evidence management, and AdMob remain later phases.

Phase 02D.4 adds public account registration with server-side OTP challenges, account/invitation
migrations, and delegated Super Admin/SPV/Staff administration. Public registration always provisions
`PERSONAL`; existing SUPER_ADMIN bootstrap remains the only Super Admin creation mechanism. Android
does not receive OTP/password in Room or preferences.
Phase 02D.4.1 separates registration and invitation OTP purposes and uses challenge-bound
HMAC-SHA-256 verification with an environment-managed pepper.
Phase 02D.4.2 adds workspace-scoped organization positions and direct reporting relationships
for OWNER, MANAGER, SPV, and STAFF. Organization access remains separate from global platform role.
Phase 02D.5 adds PostgreSQL-persisted sync conflict records and authorized resolution endpoints.
Android Room v7 retains conflict identity and a durable resolution request; Java/XML conflict UI
uses the authenticated Retrofit API and applies the returned server snapshot to Room only after
server confirmation. PostgreSQL remains authoritative, and the original conflicting operation is
retained as history.

Android must never connect directly to PostgreSQL.

## Backend

- Python
- FastAPI
- SQLAlchemy 2.x
- Alembic
- Pydantic
- REST under `/api/v1`

The backend separates routers, Pydantic schemas, services, repositories, and SQLAlchemy models.

## Data ownership

- Room is the source for the Android UI.
- PostgreSQL is authoritative for shared matters, identity, memberships, permissions, and synchronized server records.
- Every offline mutation enters an outbox and remains until server acknowledgement.
- Synchronization requires idempotency keys and conflict handling.
- Mutation request hashes canonicalize timestamps to UTC so equal instants replay identically
  across PostgreSQL session time zones. Server-generated workspace IDs are recovered from the
  original create-operation receipt on replay.

## Workspace domain model

- A user identity is one UUID account.
- Every user has one Personal Workspace UUID context owned by that user.
- A user may have membership records in multiple Team Workspaces.
- Workspace context selection is an application and server authorization concern.
- Personal matters reference the Personal Workspace/owner scope.
- Team matters reference exactly one Team Workspace.
- Collaborators and tasks/follow-ups inherit the matter's workspace scope.
- Team membership and matter collaboration are independent checks.
- Android must send the active workspace context and authenticated identity to the server; it must not infer authorization locally.

## MVP workspace governance

Team Workspace creation is owner self-registration; membership administration remains a
controlled operation:

- An authenticated eligible account creates its own Team Workspace and is assigned OWNER by the
  backend; the operation does not change its global role.
- SUPER_ADMIN administration is global and audited.
- ADMIN administration is scoped to explicitly authorized workspaces.
- Invitations follow OWNER → MANAGER → SPV → STAFF and are revalidated by the backend.
- Every active workspace operation rechecks user identity, global role, workspace scope, membership status, and matter-level permission.
- A workspace UUID is tenant context, never an authorization credential.

## Database design boundary

The PostgreSQL logical model separates:

- account and global role;
- Personal and Team Workspace ownership;
- Team Workspace membership and workspace role;
- scoped global ADMIN authority;
- matter ownership and matter-level collaborator access;
- task/follow-up scope derived from matter;
- append-only audit history;
- server synchronization operations and idempotency records.

Android Room remains a local projection. PostgreSQL remains authoritative. Room and PostgreSQL do not need identical schemas.

## Monorepo boundaries

- `android/`: canonical Android project using Java and XML; `android/app/` is the application module
- `app/` at the repository root: temporary legacy Kotlin/Compose project; keep separate and do not delete or merge
- `backend/`: API source
- `database/`: database design and migration support
- `docs/`: canonical specifications
- `scripts/`: automation
- `.github/`: repository rules and workflows

## Phase 02C.1 backend foundation

Phase 02C.1 establishes only:

- centralized Pydantic Settings configuration;
- one SQLAlchemy engine and SessionLocal factory;
- FastAPI session dependency and transaction rollback;
- PostgreSQL psycopg 3 connection readiness;
- Alembic environment metadata integration;
- liveness and readiness endpoints.

Business SQLAlchemy models and database migrations are deferred until the audited Phase 02C.2 schema implementation.
