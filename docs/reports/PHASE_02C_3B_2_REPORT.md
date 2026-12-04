# TUNTAS Phase 02C.3B.2 — Append-only Audit Enforcement

## 1. Executive summary

Added PostgreSQL triggers that reject `UPDATE`, `DELETE`, and `TRUNCATE` on `activity_logs` while
continuing to allow valid inserts. The migration and integration tests ran against the isolated
PostgreSQL 17.12 `TUNTAS_TEST` container. Existing ownership services continued writing audit events.

The test container and Compose network were removed after verification; the local secret was
preserved. No existing audit rows were changed by the migration or its downgrade.

## 2. Final verdict

**PASS — Phase 02C.3B.2 acceptance checks passed on isolated PostgreSQL 17.12.**

This verdict covers normal database DML and the tests listed here. It is not a claim that database
superusers or object owners cannot disable or remove these triggers.

## 3. Migration

Created Alembic revision `f4a2d8c91b63`, with `down_revision = "7b36d6ea4a91"`.
The initial migration and owner-invariant migration were not modified. No
`Base.metadata.create_all()` call or model/schema change was added.

The migration creates:

- Function `public.reject_activity_log_mutation()`.
- `trg_activity_logs_reject_update_delete`, a row-level `BEFORE UPDATE OR DELETE` trigger.
- `trg_activity_logs_reject_truncate`, a statement-level `BEFORE TRUNCATE` trigger.

Each prohibited operation raises SQLSTATE `55000`, primary message
`TUNTAS_ACTIVITY_LOG_APPEND_ONLY`, an operation-specific detail, and a safe hint to append a new
event instead. The triggers cover every row and do not intercept `INSERT`.

Downgrade drops both triggers before dropping the function. It does not update or delete existing
`activity_logs` rows.

## 4. PostgreSQL integration evidence

The focused append-only and ownership integration tests reported **35 passed** against the live
PostgreSQL test database.

| Requirement | Evidence |
|---|---|
| A. Valid insert | A valid `ActivityLog` insert committed and was readable. |
| B. Update rejected | `UPDATE` raised SQLSTATE `55000`; the original event remained unchanged. |
| C. Delete rejected | `DELETE` raised SQLSTATE `55000`; the original event remained present. |
| D. Truncate rejected | `TRUNCATE` raised SQLSTATE `55000`; audit row count and test history remained unchanged. |
| E. Multiple inserts | Two events inserted and committed in one transaction. |
| F. Rollback | Two inserted events were rolled back and were absent afterward. |
| G. Ownership compatibility | Workspace creation, owner transfer, former-owner revocation, and permitted non-owner suspension each inserted an audit event. |
| H. Downgrade | Downgrade to `7b36d6ea4a91` succeeded; both append-only triggers were absent afterward. |
| I. Upgrade | Upgrade to head succeeded; both triggers were restored. |
| J. Drift check | Alembic reported `No new upgrade operations detected.` |

During the downgrade/upgrade cycle, the database contained 78 test audit rows. The count was
unchanged across both migrations, confirming that the migration changes enforcement only and
preserves prior history.
All rows used generated test UUIDs in the ephemeral test database; rejected destructive statements
were rolled back, and no user database was targeted.

## 5. Backend regression and tooling

| Check | Result |
|---|---|
| Focused append-only + ownership tests | 35 passed |
| Full backend suite: `python -m pytest -q` | 64 passed, 1 third-party deprecation warning |
| `python -m pip check` | No broken requirements found |
| `python -m compileall -q app tests` | Passed |
| `python -m alembic heads` | `f4a2d8c91b63 (head)` |
| `python -m alembic check` | No new upgrade operations detected |
| `python -m alembic current` | `f4a2d8c91b63 (head)` |

The non-failing warning is Starlette's deprecation notice for its `httpx`-based `TestClient`.

## 6. Test environment, security, and limitations

| Item | Observed value |
|---|---|
| Docker Desktop | 4.82.0.233772 |
| Docker CLI / Engine | 29.6.1 |
| Docker Compose | v5.3.0 |
| Image / server | `postgres:17-alpine` / PostgreSQL 17.12 |
| Database / role | `TUNTAS_TEST` / `tuntas_test` |
| Host binding | `127.0.0.1:5433` → `5432` |
| Container health | `healthy` |
| Storage | 256 MiB `tmpfs`; no Docker volume or host mount |
| Network / privilege | `backend_default`; privileged mode `false` |

The test database role reported `rolsuper = true` and created/owns the migrated test objects.
Ordinary SQL statements executed by that role still fired the triggers and were rejected. However,
a PostgreSQL superuser or object owner can disable/drop user triggers or otherwise operate outside
ordinary DML enforcement. No runtime privilege separation was added, as required by scope. This is
not absolute protection from privileged database administrators.

No secrets or complete database URLs are included in this report. The existing
`backend/.env.test.local` remained present and was not modified. The ignore entry was verified in
`.gitignore`; `git check-ignore` is unavailable because the workspace has no Git metadata or Git
CLI.

## 7. Files created or modified

Created:

- `backend/alembic/versions/f4a2d8c91b63_activity_log_append_only.py`
- `backend/tests/integration/test_activity_log_append_only.py`
- `docs/reports/PHASE_02C_3B_2_REPORT.md`

Modified:

- `backend/tests/integration/test_team_workspace_ownership.py` — expect the new migration head.
- `docs/IMPLEMENTATION_STATUS.md`
- `docs/DEVELOPMENT_ROADMAP.md`

No ActivityLog model, ownership service, initial/owner migration, Compose file, Android code,
authentication, authorization service, sync engine, or decision-log entry was changed.

## 8. Cleanup and next step

Compose removed only `tuntas-test-postgres` and its `backend_default` network. Verification found no
matching container or network, no listener on port 5433, and the local test secret still present.
No Docker prune, volume deletion, or unrelated resource cleanup was run.

Stop after Phase 02C.3B.2 and await external audit before Phase 02C.3B.3.

## 9. Commands executed

Commands used (secret values and complete URLs intentionally omitted):

```text
docker --version
docker compose version
docker info --format '{{.ServerVersion}}'
docker compose --env-file .env.test.local -f docker-compose.test.yml up -d --wait --wait-timeout 90
docker exec tuntas-test-postgres psql -U tuntas_test -d TUNTAS_TEST -Atc 'SELECT current_database(), current_user, version(), rolsuper FROM pg_roles WHERE rolname=current_user'
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m pytest -q tests/integration/test_activity_log_append_only.py tests/integration/test_team_workspace_ownership.py
.\.venv\Scripts\python.exe -m alembic downgrade 7b36d6ea4a91
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m alembic heads
.\.venv\Scripts\python.exe -m alembic check
.\.venv\Scripts\python.exe -m alembic current
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m compileall -q app tests
docker compose --env-file .env.test.local -f docker-compose.test.yml down
```
