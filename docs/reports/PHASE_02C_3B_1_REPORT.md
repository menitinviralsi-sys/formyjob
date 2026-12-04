# TUNTAS Phase 02C.3B.1 — Team Workspace Owner Invariant

## 1. Executive summary

Implemented and verified the Team Workspace owner invariant using a new Alembic revision with
deferred PostgreSQL constraint triggers and internal SQLAlchemy transaction services. Verification
ran against the isolated PostgreSQL 17.12 `TUNTAS_TEST` container only. The tests cover owner
creation, transfer, status changes, closure behavior, rollback, direct SQL violations, and concurrent
operations.

The container and its Compose network were removed after verification. The local test secret was
preserved. No production or shared database was configured or modified.

## 2. Final verdict

**PASS WITH LIMITATIONS — Phase 02C.3B.1 owner-invariant checks passed against PostgreSQL 17.12.**

This verdict covers the migration, the internal owner transaction services, and the PostgreSQL
checks listed below. It does not certify production deployment, API authorization, general CLOSED
workspace mutation enforcement, immutable audit storage, or the complete D-020 `EntityRevision`
lifecycle.

## 3. Scope and decisions

- D-016 remains unchanged: ownership is atomic and an owner cannot be suspended or revoked while
  still the designated owner.
- D-021 remains unchanged and is the specific closure rule: CLOSED workspaces retain data,
  membership, audit, and owner invariants; no new memberships are allowed.
- Earlier implementation notes allowed a closure exception to the owner invariant. Those design
  notes were aligned with D-021; no decision-log entry was changed.
- No Phase 02C.3B.2 work was started.

## 4. PostgreSQL test environment and isolation

| Item | Observed value |
|---|---|
| Docker Desktop | 4.82.0.233772 |
| Docker CLI | 29.6.1 |
| Docker Desktop CLI plugin | v0.4.1 |
| Docker Engine | 29.6.1 |
| Docker Compose | v5.3.0 |
| Image | `postgres:17-alpine` |
| PostgreSQL server | 17.12 |
| Service / container | `postgres-test` / `tuntas-test-postgres` |
| Database / role | `TUNTAS_TEST` / `tuntas_test` |
| Host binding | `127.0.0.1:5433` → container port `5432` |
| Health before tests | `healthy` |
| Container privilege | `false` |
| Data storage | 256 MiB container `tmpfs`; no Docker volume or host mount |
| Network | Compose bridge network `backend_default`; only the TUNTAS test container was attached |

Observed connection output:

```text
TUNTAS_TEST|tuntas_test|PostgreSQL 17.12 on x86_64-pc-linux-musl, compiled by gcc (Alpine 15.2.0) 15.2.0, 64-bit
```

Port binding was loopback-only. Host networking and privileged mode were not used. No other
container, Windows PostgreSQL service, database, or volume was stopped, changed, or deleted.

## 5. Secret management

The existing local `backend/.env.test.local` supplied the randomly generated alphanumeric
`POSTGRES_PASSWORD`. Its contents and the complete database URL were not printed or recorded in
this report. The test process constructed `DATABASE_URL` and `TUNTAS_TEST_DATABASE_URL` in memory
from that local secret.

The root `.gitignore` contains the exact `backend/.env.test.local` ignore entry. `git check-ignore`
could not be run because this workspace has no `.git` directory and the Git CLI is unavailable.
The secret file was preserved and confirmed present after cleanup.

## 6. Migration and database enforcement

Created Alembic revision `7b36d6ea4a91`, descending from `04360f6fc87b`. It adds:

- `assert_team_workspace_owner_invariant()` and deferred, initially deferred constraint triggers on
  `team_workspaces` and `workspace_members`;
- `guard_closed_team_workspace_membership()` to reject membership inserts, updates, or deletes
  while the workspace is CLOSED;
- `preserve_team_workspace_membership_history()` to reject membership `DELETE` and `TRUNCATE`.

The cross-table validator checks the final transaction state for exactly one ACTIVE OWNER whose
`user_id` matches `team_workspaces.owner_user_id`, including when the workspace is CLOSED. The
existing partial unique indexes remain in place to reject duplicate active owner memberships and
duplicate active membership per user/workspace.

The migration was applied only to `TUNTAS_TEST`. Downgrade to `04360f6fc87b` and upgrade to head
both succeeded. Alembic autogenerate reported no schema drift:

```text
No new upgrade operations detected.
7b36d6ea4a91 (head)
```

No business tables or columns were added or changed. No migration was applied to production or a
shared database.

## 7. Internal transaction services

Added `app.services.team_workspace_ownership`:

- workspace creation verifies the designated user exists, then inserts the workspace, explicit
  ACTIVE OWNER membership, and creation audit row in one transaction;
- transfer locks the workspace and old/target membership rows, checks the expected current owner
  and active target membership, demotes the former owner before promoting the target (required by
  the existing immediate partial unique index), updates the owner reference and revision counters,
  and inserts an audit row atomically;
- non-owner suspension/revocation preserves the membership row and writes an audit event;
- active owner suspension/revocation requires transfer first; CLOSED workspaces reject transfer and
  membership changes.

The services do not implement authentication or authorization. Callers remain responsible for
validating the actor and permissions; no API, CRUD, authentication, or sync service was added.

## 8. PostgreSQL integration evidence

The 41 focused tests passed against the live PostgreSQL test database. Coverage includes:

- migration head, deferred-trigger metadata, and retained partial unique indexes;
- workspace creation with an explicitly designated owner, actor distinct from owner, and rollback
  on invalid membership/audit insertion;
- rejection at commit of ownerless workspaces, owner-reference mismatch, direct owner-reference
  changes, owner role changes, and direct owner suspension/revocation;
- a valid transfer with intermediate role state, revision increments, audit evidence, membership
  history preservation, and unchanged global roles;
- invalid/stale/inactive/same-owner transfer behavior and transaction rollback;
- service and database prevention of owner suspension/revocation without transfer;
- CLOSED workspace owner retention and rejection of owner transfer, membership mutation, and
  membership provisioning;
- rejection of membership `DELETE` and `TRUNCATE`;
- distinct owners across separate workspaces;
- PostgreSQL concurrency: competing transfers, transfer versus suspend/revoke, and workspace
  creation racing a conflicting owner membership insert.

The concurrency test asserted rejection by the workspace foreign key if the parent was still
uncommitted, or by the active-owner unique index if the insert proceeded after the parent committed.
In both cases the committed workspace retained one matching active owner.

## 9. Regression and tooling results

| Check | Result |
|---|---|
| Focused owner/model PostgreSQL tests | 41 passed |
| Full backend suite: `python -m pytest -q` | 56 passed, 1 third-party deprecation warning |
| `python -m pip check` | No broken requirements found |
| `python -m compileall -q app tests` | Passed |
| Alembic downgrade/upgrade | Passed |
| `python -m alembic check` | No new upgrade operations detected |
| Alembic head/current | `7b36d6ea4a91 (head)` |

The single warning is Starlette's deprecation notice for its `httpx`-based `TestClient`; it did not
fail tests and is unrelated to this phase.

## 10. Files created or modified

Created:

- `backend/alembic/versions/7b36d6ea4a91_team_workspace_owner_invariant.py`
- `backend/app/services/__init__.py`
- `backend/app/services/team_workspace_ownership.py`
- `backend/tests/integration/test_team_workspace_ownership.py`
- `docs/reports/PHASE_02C_3B_1_REPORT.md`

Modified:

- `backend/tests/integration/test_model_metadata.py`
- `docs/database/OWNER_INVARIANT_IMPLEMENTATION_SPEC.md`
- `docs/database/IMPLEMENTATION_CONTRACT.md`
- `docs/database/SCHEMA_ENFORCEMENT_REVIEW.md`
- `docs/database/CONSTRAINT_AND_INDEX_DESIGN.md`
- `docs/database/ERD_LOGICAL.md`
- `docs/IMPLEMENTATION_STATUS.md`
- `docs/DEVELOPMENT_ROADMAP.md`

`backend/docker-compose.test.yml`, `backend/.env.test.local`, production configuration, Android
files, and the Phase 02C.3A report were not modified.

## 11. Scope exclusions and remaining risks

- No `EntityRevision` rows or synthetic `SyncOperation` records are created by these services.
  Workspace and membership `revision` counters are incremented on transfer, but the D-020 contract
  for one `EntityRevision` per accepted server mutation remains unimplemented and must be resolved
  before claiming the complete revision lifecycle.
- ActivityLog rows are inserted transactionally, but database-level append-only privileges or
  triggers are not established here.
- The CLOSED guard enforces membership restrictions and the owner invariant. Enforcement of all
  other operational-mutation restrictions remains outside this phase.
- The services rely on an authorized caller and do not replace backend authentication,
  authorization, account-status policy, or request validation.
- `git check-ignore` evidence is unavailable in this non-Git workspace; the exact ignore rule was
  verified directly in `.gitignore`.

## 12. Cleanup and stop condition

After verification, Compose removed only `tuntas-test-postgres` and its `backend_default` network.
Post-cleanup checks found no matching container, no matching network, no listener on host port 5433,
and the local secret file still present. No Docker prune or volume deletion was run. The database
disappeared with its ephemeral container layer.

Stop after Phase 02C.3B.1 and await external audit before any Phase 02C.3B.2 work.

## 13. Commands executed

Commands used (secret values and complete URLs intentionally omitted):

```text
docker --version
docker compose version
docker info --format '{{.ServerVersion}}'
docker compose --env-file .env.test.local -f docker-compose.test.yml up -d --wait --wait-timeout 90
docker exec tuntas-test-postgres psql -U tuntas_test -d TUNTAS_TEST -Atc 'SELECT current_database(), current_user, version()'
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m alembic downgrade 04360f6fc87b
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m alembic check
.\.venv\Scripts\python.exe -m alembic heads
.\.venv\Scripts\python.exe -m alembic current
.\.venv\Scripts\python.exe -m pytest -q tests/integration/test_team_workspace_ownership.py tests/integration/test_model_metadata.py
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m compileall -q app tests
.\.venv\Scripts\python.exe -m pip check
docker compose --env-file .env.test.local -f docker-compose.test.yml down
```
