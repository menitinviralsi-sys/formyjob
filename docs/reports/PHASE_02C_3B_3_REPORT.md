# TUNTAS Phase 02C.3B.3 — EntityRevision Lifecycle

## 1. Executive summary

Implemented transactional EntityRevision recording for the existing Team Workspace ownership and
membership mutation services. Accepted changes now update current revision counters, append
versioned full snapshots, persist operation/idempotency results, and write correlated ActivityLog
events in one transaction. Operation replay returns the original result without another revision.
Row locking serializes competing ownership changes.

Alembic revision `b91f65c8d204` adds append-only protection against ordinary EntityRevision
`UPDATE`, `DELETE`, and `TRUNCATE`, plus a unique constraint preventing one operation from writing
multiple revisions for the same entity. Validation used an isolated PostgreSQL 19.0 Docker
container only. That container and its network were removed after all checks.

## 2. Final verdict

**PASS WITH LIMITATIONS — implemented lifecycle behavior passed the required PostgreSQL and
regression checks for the currently supported mutation services.**

This is not a claim that every TUNTAS entity has a mutation service or revision lifecycle. The
implemented scope is Team Workspace creation, ownership transfer, and membership status changes.
Matter, Task, FollowUp, User, PersonalWorkspace, tombstone/delete, conflict-resolution, and
break-glass mutation services remain unimplemented and were not simulated.

## 3. Scope clarification and decisions

The project owner confirmed during this phase that `sync_operations` are operation/idempotency
evidence rather than revisioned domain entities. The revision specification and decision log were
reconciled under D-025; no `revision` column or `EntityRevision` rows were added for sync operations.
D-015 through D-024 remain unchanged.

No authentication or authorization API, Matter/Task/FollowUp CRUD, sync engine, Android code, or
runtime database privilege separation was added. Existing ownership invariant behavior was
preserved.

## 4. Implemented lifecycle

`app.services.entity_revision` now:

- reserves globally unique operation UUIDs and computes stable request hashes;
- rejects operation-ID reuse with a different actor or request;
- replays an acknowledged idempotent operation from its existing record without mutating entities
  or creating another revision;
- validates full versioned snapshots with Pydantic, entity-specific fields/types, timezone-aware
  timestamps, and secret-key rejection;
- records EntityRevision rows and completes the SyncOperation/IdempotencyRecord within the caller's
  transaction.

The existing ownership service now integrates this lifecycle:

| Service mutation | Revision rows per accepted operation | Atomic evidence |
|---|---:|---|
| Team Workspace creation | 1 workspace + 1 owner membership, both at revision 1 | Operation, idempotency record, full snapshots, ActivityLog |
| Owner transfer | Workspace + former-owner membership + new-owner membership, each incremented once | Operation, idempotency record, three full snapshots, ActivityLog |
| Membership suspend/revoke | One membership incremented once | Operation, idempotency record, full snapshot, ActivityLog |

Owner transfer continues to lock the workspace and affected membership rows and enforce the
existing expected-owner and D-016/D-019 invariants. A no-op same-owner transfer, a read, a rejected
mutation, and an idempotency replay produce no EntityRevision. Failures roll back the mutation,
revision rows, operation record, idempotency result, and audit event together.

Full snapshots include all columns for the supported workspace/membership models and a
`schema_version`. Snapshot validators reject unknown fields, unsupported versions, malformed
entity state, non-JSON values, naive timestamps, and secret-bearing field names. Snapshots are
constructed from explicit non-secret entity fields; they do not serialize credentials.

## 5. Migration and enforcement

Alembic revision `b91f65c8d204` descends from `f4a2d8c91b63`. It:

- creates unique constraint `uq_entity_revisions_operation_entity` on
  `(operation_id, entity_type, entity_id)`;
- creates `public.reject_entity_revision_mutation()`;
- adds row-level `BEFORE UPDATE OR DELETE` and statement-level `BEFORE TRUNCATE` triggers.

Rejected DML raises SQLSTATE `55000` with message
`TUNTAS_ENTITY_REVISION_APPEND_ONLY`. Downgrade drops the triggers, then the function, then the
unique constraint. No existing revision or audit row is modified by either migration direction.
No `Base.metadata.create_all()` or manual schema deployment was used.

The test role `tuntas_test` reports `rolsuper = true` and owns the migrated objects. The triggers
reject ordinary DML even for this role, as verified. A PostgreSQL superuser/object owner can
disable or remove triggers or use privileged paths; protection is not absolute. Runtime privilege
separation was explicitly out of scope.

## 6. PostgreSQL test evidence

Observed server output:

```text
TUNTAS_TEST|tuntas_test|PostgreSQL 19.0 on x86_64-pc-linux-musl, compiled by gcc (Alpine 15.2.0) 15.2.0, 64-bit
```

Docker CLI/Engine was 29.6.1 and Docker Compose was v5.3.0. The test image was
`postgres:19-alpine`, service `postgres-test`, container `tuntas-test-postgres`, database
`TUNTAS_TEST`, role `tuntas_test`, and host mapping `127.0.0.1:5433` to container port 5432. The
container reached `healthy`; `pg_isready` reported that PostgreSQL was accepting connections. It
used a 256 MiB `tmpfs` at `/var/lib/postgresql`, had no Docker mounts, and was not privileged.

The focused PostgreSQL test command reported **61 passed**. It included 10 tests in
`test_entity_revision_lifecycle.py`, covering:

1. Workspace creation revisions and full snapshots.
2. Operation/actor/result linkage and idempotent replay without duplicate revisions.
3. Request-hash mismatch rejection.
4. Read and rejected mutation without a revision.
5. Transaction rollback after database flush, including entity, revision, operation, and audit rows.
6. Atomic owner-transfer revisions for the workspace and both memberships, correlated ActivityLog,
   and revision counters.
7. Membership role changes through ownership transfer; suspend and revoke revisions.
8. Sequential contiguous revisions.
9. Competing concurrent transfers: one accepted, one stale/rejected, with no duplicate or skipped
   workspace revision.
10. Versioned snapshot schema, secret-key rejection, and append-only UPDATE/DELETE/TRUNCATE
    protection. The database unique constraint also rejected a second revision for the same
    operation/entity.

The focused run also included owner-invariant, append-only ActivityLog, model metadata, and real
connection/session integration tests. `SELECT 1`, database identity, and distinct session/rollback
behavior passed against the container.

## 7. Migration downgrade/upgrade evidence

Downgrade from `b91f65c8d204` to `f4a2d8c91b63` succeeded. At the lower revision, the test query
found zero EntityRevision enforcement triggers and zero new uniqueness constraints, while retaining
all data. Upgrade back to head succeeded.

```text
counts_before=430|229
counts_and_enforcement_after_downgrade=430|229|0|0
counts_after_upgrade=430|229
b91f65c8d204 (head)
```

The count pair is `entity_revisions|activity_logs`; the final two values during downgrade count
EntityRevision triggers and the new unique constraint. No user database or persistent test data was
targeted.

## 8. Regression and tooling

| Check | Result |
|---|---|
| Focused PostgreSQL integration tests | 61 passed |
| EntityRevision lifecycle tests | 10 passed |
| Full backend suite: `python -m pytest -q` | 74 passed; 1 non-failing third-party deprecation warning |
| `python -m pip check` | No broken requirements found |
| `python -m compileall -q app tests` | Passed |
| `python -m alembic heads` | `b91f65c8d204 (head)` |
| `python -m alembic check` | No new upgrade operations detected |
| `python -m alembic current` | `b91f65c8d204 (head)` |
| Alembic downgrade/upgrade | Passed; 430 revision rows and 229 audit rows preserved |

The warning is Starlette's existing deprecation notice for the `httpx`-based `TestClient`; it did
not fail tests.

## 9. Files created or modified

Created:

- `backend/app/services/entity_revision.py`
- `backend/alembic/versions/b91f65c8d204_entity_revision_lifecycle.py`
- `backend/tests/integration/test_entity_revision_lifecycle.py`
- `docs/reports/PHASE_02C_3B_3_REPORT.md`

Modified:

- `backend/app/db/models/sync.py` — add per-operation/entity uniqueness metadata.
- `backend/app/services/team_workspace_ownership.py` — transactional revisions, idempotency, and
  ActivityLog correlation.
- `backend/tests/integration/test_team_workspace_ownership.py`
- `backend/tests/integration/test_activity_log_append_only.py`
- `backend/tests/integration/test_model_metadata.py`
- `backend/tests/integration/test_postgres_connection.py`
- `backend/tests/integration/conftest.py`
- `backend/docker-compose.test.yml` — isolated PostgreSQL 19 image and in-memory storage path.
- `backend/README.md` — current test database version.
- `docs/database/REVISION_AND_JSONB_IMPLEMENTATION_SPEC.md` — D-025 scope clarification.
- `docs/DECISION_LOG.md` — record owner-approved D-025.
- `docs/IMPLEMENTATION_STATUS.md`
- `docs/DEVELOPMENT_ROADMAP.md`

The existing `.env.test.local` remained present and was not printed or modified.

## 10. Cleanup and remaining limitations

Compose removed only container `tuntas-test-postgres` and network
`tuntas-phase-02c-3b-3_default`. Post-cleanup checks found no matching container/network, no
listener on port 5433, and the local test secret still present. No Docker prune, volume prune,
Windows PostgreSQL service, or unrelated resource was touched.

Remaining limitations:

- Revision lifecycle integration covers only Team Workspace and WorkspaceMember mutation services
  currently present in the backend.
- No mutation service exists here for User, PersonalWorkspace, Matter, Task, FollowUp, tombstone
  deletion/restore, conflict resolution, or break-glass grant lifecycle; those snapshots and
  transactions are not claimed complete.
- `sync_operations` is operation/idempotency evidence under D-025 and is intentionally not itself
  revisioned.
- The test role is a superuser/object owner; triggers protect ordinary DML but privileged bypass is
  possible.
- Existing services still rely on callers for authentication and authorization.

## 11. Commands executed

Commands used (secret values and complete database URLs intentionally omitted):

```text
docker manifest inspect postgres:19-alpine
docker pull postgres:19-alpine
docker compose -p tuntas-phase-02c-3b-3 --env-file .env.test.local -f docker-compose.test.yml up -d --wait --wait-timeout 120
docker exec tuntas-test-postgres pg_isready -U tuntas_test -d TUNTAS_TEST
docker exec tuntas-test-postgres psql -U tuntas_test -d TUNTAS_TEST -Atc 'SELECT current_database(), current_user, version()'
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m pytest -q tests/integration/test_entity_revision_lifecycle.py tests/integration/test_team_workspace_ownership.py tests/integration/test_activity_log_append_only.py tests/integration/test_model_metadata.py tests/integration/test_postgres_connection.py
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m compileall -q app tests
.\.venv\Scripts\python.exe -m alembic heads
.\.venv\Scripts\python.exe -m alembic check
.\.venv\Scripts\python.exe -m alembic current
.\.venv\Scripts\python.exe -m alembic downgrade f4a2d8c91b63
.\.venv\Scripts\python.exe -m alembic upgrade head
docker compose -p tuntas-phase-02c-3b-3 --env-file .env.test.local -f docker-compose.test.yml down
```

Stop after Phase 02C.3B.3 and await external audit; do not begin the next phase.
