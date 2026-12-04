# TUNTAS Phase 02C.3A — Initial Alembic Migration Verification

## 1. Executive summary

One initial Alembic revision was generated from the approved SQLAlchemy metadata, reviewed, and applied to the isolated PostgreSQL 17 test database only. The revision creates all 15 model tables, their keys, constraints, indexes, and server defaults. A PostgreSQL autogenerate comparison found no drift, direct migrated-schema constraint checks succeeded, the backend regression suite passed, and downgrade-to-base followed by upgrade-to-head succeeded.

No production database was configured or changed. No business API, authentication, trigger, function, or Android implementation was added.

## 2. Final verdict

**PASS — Phase 02C.3A acceptance checks passed on the isolated `TUNTAS_TEST` database.**

This verdict covers the initial migration and its verification only. It does not imply production deployment or enforce application-level lifecycle and cross-table invariants that require future services or database mechanisms.

## 3. Test environment and isolation

| Item | Observed value |
|---|---|
| Docker Desktop | 4.82.0.233772 |
| Docker Desktop CLI plugin | v0.4.1 |
| Docker Engine | 29.6.1 |
| Docker Compose | v5.3.0 |
| PostgreSQL image | `postgres:17-alpine` |
| PostgreSQL server | 17.12 |
| Service / container | `postgres-test` / `tuntas-test-postgres` |
| Database / role | `TUNTAS_TEST` / `tuntas_test` |
| Host binding | `127.0.0.1:5433` → container port `5432` |
| Health | `healthy` before verification |
| Container image ID | `sha256:f9cf3e1f0066f0eb0c48707d864f0ac5941e9ff454a072077d97a4d278d07d73` |

Compose uses a memory-backed `tmpfs` for PostgreSQL data; no host database directory or named Docker volume is mounted. `docker inspect` reported no mounts. The service is not privileged and does not use host networking. The generated Compose network was `backend_default`; inspection before cleanup showed only the TUNTAS test container attached.

The local `backend/.env.test.local` secret file was used without printing its contents or including a credential or complete connection URL in this report. It was preserved during cleanup.

## 4. Migration and file changes

Revision `04360f6fc87b` (`initial_schema`) is the single initial revision and has no parent revision. It was generated from the shared `Base.metadata` after importing all model modules. The generated revision was reviewed; an import for PostgreSQL JSONB types was added.

Files created or modified for this phase:

- Created `backend/alembic/versions/04360f6fc87b_initial_schema.py`.
- Modified `backend/alembic/env.py` to enable `compare_server_default=True`, so drift checks include server defaults.
- Modified `backend/tests/integration/conftest.py` to preserve an already-migrated test schema and validate its recorded Alembic revision rather than dropping migration-managed tables.
- Modified `backend/tests/integration/test_model_metadata.py` to allow the Alembic infrastructure table when checking the 15 model tables.
- Created this report.
- Updated `docs/IMPLEMENTATION_STATUS.md` and `docs/DEVELOPMENT_ROADMAP.md`.

The existing test Compose configuration and ignored local secret were reused, not modified. No migration, trigger, or function was added beyond the one revision.

## 5. Migration contents and schema verification

The revision creates exactly these 15 model tables:

`users`, `personal_workspaces`, `team_workspaces`, `workspace_members`, `workspace_admin_scopes`, `matters`, `matter_collaborators`, `tasks`, `follow_ups`, `activity_logs`, `personal_workspace_access_grants`, `sync_operations`, `sync_conflicts`, `idempotency_records`, and `entity_revisions`.

After upgrade, PostgreSQL contained those 15 tables plus `alembic_version`, with revision `04360f6fc87b`. Alembic autogenerate comparison reported:

```text
No new upgrade operations detected.
```

The check was run with server-default comparison enabled. It covered the database schema against the imported model metadata, including column types, nullability, constraints, indexes, and server defaults.

No business rows remained after verification; direct constraint checks ran in a transaction that was rolled back.

## 6. PostgreSQL constraint and identity evidence

Nine grouped checks were executed directly against the migrated PostgreSQL schema:

1. The schema had precisely 15 model tables plus the Alembic version table.
2. The unique personal-workspace-owner constraint rejected a second workspace for one owner.
3. Partial indexes rejected duplicate active membership and a second active `OWNER`.
4. Foreign keys rejected a nonexistent referenced user.
5. `ck_matters_workspace_xor` accepted either one workspace reference and rejected both/neither.
6. `fk_follow_ups_task_same_matter` rejected a FollowUp whose Task belongs to another Matter.
7. A retry used a distinct operation UUID, referenced its predecessor, and had its own idempotency record.
8. BLOCKED-operation details, retry self-reference, missing retry target, idempotency uniqueness, and the composite operation/client FK were checked.
9. EntityRevision accepted a positive revision and rejected revision zero; its operation and actor references were checked.

The complete PostgreSQL model integration tests also ran against the migrated schema and verified additional metadata, defaults, soft-delete fields, owner-index behavior, task/follow-up keys, and revision snapshot metadata.

## 7. Downgrade and re-upgrade

The initial test database was empty before the migration. The formal migration cycle completed successfully:

- `alembic downgrade base` removed all 15 model tables; no business table remained and the recorded revision was base.
- `alembic upgrade head` recreated all 15 model tables and recorded `04360f6fc87b`.
- All model tables were empty after re-upgrade.
- A subsequent `alembic check` again reported no new upgrade operations.

The downgrade is destructive to these tables and is only suitable for a disposable database without data.

## 8. Regression and tooling results

| Check | Result |
|---|---|
| `python -m pytest -q` | **29 passed**, 1 non-failing Starlette/httpx deprecation warning |
| Direct migrated-schema PostgreSQL checks | **9 grouped checks passed** |
| `python -m pip check` | No broken requirements |
| `python -m compileall -q app tests` | Passed |
| `python -m alembic heads` | `04360f6fc87b (head)` |
| Model metadata load | 15 tables registered |
| `python -m alembic check` | No new upgrade operations detected |

The first full-suite attempt ended with 1 failed, 28 passed, and 1 teardown error because the existing fixture assumed no `alembic_version` table existed. The fixture and table-count assertion were updated to support a migrated schema. The test-only schema was restored through Alembic tooling, and the final full-suite run passed. The final regression run preserved the migration-managed schema and rolled back test data.

## 9. Commands executed

Commands were run from `backend/` using `.venv\Scripts\python.exe`; the database URL was assembled in-process from the local secret and was not printed.

```text
docker --version
docker compose version
docker info --format '{{.ServerVersion}}'
docker compose --env-file .env.test.local -f docker-compose.test.yml up -d
python -m alembic revision --autogenerate -m "initial_schema"
python -m alembic upgrade head
python -m alembic check
python -m alembic heads
python -m pytest -q
python -m pip check
python -m compileall -q app tests
python -m alembic downgrade base
python -m alembic upgrade head
docker stop tuntas-test-postgres
docker rm tuntas-test-postgres
docker network rm backend_default
```

During test-only schema recovery after the initial fixture failure, `python -m alembic stamp base` was used before reapplying `python -m alembic upgrade head`; no manual schema edits were made. A direct Python/SQLAlchemy verification script exercised PostgreSQL constraints using savepoints and rolled back its transaction.

Cleanup commands stopped and removed only `tuntas-test-postgres`, then removed `backend_default` after confirming it had no attached containers.

## 10. Scope exclusions and remaining risks

- The partial unique active-OWNER index ensures **at most one** active OWNER; it does not ensure there is at least one, or that the membership owner matches `team_workspaces.owner_user_id`. Full owner transfer and consistency still require the approved transaction/locking/service and deferred enforcement design. No trigger or service was introduced.
- Exactly one EntityRevision per accepted server mutation, revision increments in the same transaction, and exclusions for rejected/replayed/read-only operations are lifecycle guarantees not established by this migration alone.
- Audit immutability, tenant authorization, sync retry revalidation, and workspace reopening behavior remain outside migration scope.
- The revision was applied only to disposable `TUNTAS_TEST`; no production or shared database was targeted.
- No migration deployment to an existing data-bearing database was tested.
- The test container, its ephemeral database, and its empty Compose network were removed. Host port 5433 was no longer listening. The local secret file remains.

## 11. Recommendation

Stop at Phase 02C.3A. Preserve this revision for external audit before proceeding to Phase 02C.3B or any non-test deployment. Carry the owner-invariant and revision-lifecycle limitations into the next approved implementation phase; do not treat this migration as enforcing those cross-table or transactional guarantees.
