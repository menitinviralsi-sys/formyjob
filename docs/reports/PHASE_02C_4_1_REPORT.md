# TUNTAS Phase 02C.4.1 — Matter Management API

## 1. Executive summary

Implemented Matter Management APIs for Personal and Team workspaces using the existing PostgreSQL
model, authentication, owner-invariant, EntityRevision, SyncOperation/idempotency, and append-only
ActivityLog foundations. No schema migration was required.

## 2. Final verdict

**PASS WITH LIMITATIONS — Matter create/read/update/soft-delete/restore/timeline behavior passed
PostgreSQL 19.0 integration and full backend regression checks.**

Collaborator write administration was not added because approved source documents define
MatterCollaborator roles but do not establish the complete write-policy matrix.

## 3. Matter APIs implemented

| Method | Path | Purpose |
|---|---|---|
| POST | `/api/v1/workspaces/{workspace_id}/matters` | Create Personal or Team Matter |
| GET | `/api/v1/workspaces/{workspace_id}/matters` | Paginated/filterable Matter list |
| GET | `/api/v1/matters/{matter_id}` | Authorized Matter detail |
| PATCH | `/api/v1/matters/{matter_id}` | Partial authorized update |
| DELETE | `/api/v1/matters/{matter_id}` | Soft-delete tombstone |
| POST | `/api/v1/matters/{matter_id}/restore` | Restore active Matter |
| GET | `/api/v1/matters/{matter_id}/timeline` | Paginated Matter ActivityLog |

## 4. Personal and Team ownership

Personal creation requires owner equals the Personal Workspace owner and denies SUPER_ADMIN private
Workspace access. Team creation requires ACTIVE workspace status and active membership. Matter owner
must be an active member of the Team Workspace. Workspace MEMBER may own its own Matter; workspace
OWNER/ADMIN or SUPER_ADMIN may designate another active member. Global ADMIN designation is limited
by an existing active WorkspaceAdminScope.

The Matter XOR constraint remains authoritative: exactly one Personal or Team Workspace foreign key
is populated.

## 5. Authorization matrix

| Actor/context | Read | Mutation |
|---|---|---|
| Personal Matter owner | Allowed | Allowed |
| Other Personal Workspace owner | Denied | Denied |
| SUPER_ADMIN | No implicit private access | No implicit private access |
| Team Matter owner | Allowed with active membership | Owner-only |
| Active MatterCollaborator OWNER/EDITOR/VIEWER | Read allowed | Deferred |
| Team member without owner/collaborator grant | Workspace read only, Matter denied | Denied |
| Workspace OWNER/ADMIN | Matter owner/collaborator grant still required | Matter owner only |
| GLOBAL ADMIN | Matter owner/collaborator grant still required | Matter owner only |

## 6. Matter lifecycle

Creation initializes revision 1 and inserts exactly one Matter EntityRevision. Ordinary updates
require `base_revision`, increment revision once, and append one partial snapshot. Stale revisions
return HTTP 409.

Delete sets `deleted_at/deleted_by`, increments revision once, and appends a full tombstone snapshot.
Repeated deletion is safe and does not add a second revision. Restore clears both tombstone fields,
increments revision once, and appends a full post-restore snapshot.

## 7. EntityRevision and idempotency

Matter snapshots use `schema_version=1`, timezone-aware fields, explicit allowed fields, and
secret-key rejection. Full snapshots are used for delete and restore; partial snapshots are used
for ordinary updates.

Accepted mutations:

- reserve the operation UUID;
- increment the Matter revision exactly once;
- append Matter EntityRevision;
- create ActivityLog;
- acknowledge SyncOperation and IdempotencyRecord;
- commit together.

Replay returns the existing Matter and no second mutation/revision/audit. Operation UUID reuse with
a mismatched request is rejected.

No `EntityRevision` was added for `sync_operations`.

## 8. Activity timeline

Timeline verifies Matter authorization before reading, filters exact
`target_entity_type='matter'` and Matter UUID, paginates, and returns actor/action/timestamps plus
sanitized prior/result JSON. Secret-bearing keys are removed recursively. Timeline exposes no audit
creation/update/delete endpoint.

## 9. PostgreSQL 19 evidence

Observed server:

```text
PostgreSQL 19.0 on x86_64-pc-linux-musl, compiled by gcc (Alpine 15.2.0) 15.2.0, 64-bit
```

Container configuration:

- Docker Engine 29.6.1
- Docker Compose v5.3.0
- image `postgres:19-alpine`
- database `TUNTAS_TEST`
- role `tuntas_test`
- `127.0.0.1:5433` → container `5432`
- health `healthy`
- privileged false
- 256 MiB tmpfs, no Docker volume or host database mount

Focused Matter tests: **5 passed**.

Coverage includes:

- Personal Matter create/replay/read/update/stale/update-replay/delete/repeated-delete/restore;
- cross-owner Personal Matter isolation;
- timeline retrieval and secret-safe event output;
- Team Matter create/list and unrelated-member isolation;
- CLOSED Team Workspace rejection;
- collaborator read and owner-only mutation;
- invalid Matter priority rejection.

Evidence row counts after testing:

```text
users=167
matters=12
entity_revisions=146
activity_logs=188
```

## 10. Migration information

No migration was created or modified. The existing Matter columns and XOR constraints were sufficient.

Alembic remains at:

```text
c6d3f1a2b8e4 (head)
```

`alembic check` reported no new upgrade operations detected.

## 11. Full regression

| Check | Result |
|---|---|
| Focused Matter integration tests | 5 passed |
| Full backend suite | 100 passed; 1 non-failing third-party deprecation warning |
| `python -m pip check` | No broken requirements found |
| `python -m compileall -q app tests` | Passed |
| `python -m alembic heads` | `c6d3f1a2b8e4 (head)` |
| `python -m alembic current` | `c6d3f1a2b8e4 (head)` |
| `python -m alembic check` | No new upgrade operations detected |
| OpenAPI smoke | HTTP 200; 14 paths |
| Liveness | HTTP 200; alive |
| Readiness | HTTP 200; ready |

The warning is Starlette's existing `httpx`-based `TestClient` deprecation.

## 12. Files created or modified

Created:

- `backend/app/services/matter_management.py`
- `backend/app/schemas/matters.py`
- `backend/app/api/matters.py`
- `backend/tests/integration/test_matter_api.py`
- `docs/reports/PHASE_02C_4_1_REPORT.md`

Modified:

- `backend/app/services/entity_revision.py`
- `backend/app/api/router.py`
- `docs/API_CONTRACT.md`
- `docs/SECURITY_GUIDELINES.md`
- `docs/IMPLEMENTATION_STATUS.md`
- `docs/DEVELOPMENT_ROADMAP.md`

No Android, migration, Task, FollowUp, sync engine, or API outside Matter scope was added.

## 13. Remaining limitations

- collaborator write semantics were not invented or implemented;
- no fixed Matter category vocabulary was introduced;
- Matter owner reassignment is supported only for active Team members and remains owner-authorized;
- no global ADMIN Matter behavior beyond existing workspace scope and Matter owner/collaborator rules;
- no permanent deletion;
- no Task or FollowUp lifecycle;
- no collaborator-administration endpoint.

## 14. Actual commands executed

Secret values and complete database URLs are omitted:

```text
docker compose -p tuntas-phase-02c-4-1 --env-file .env.test.local -f docker-compose.test.yml up -d --wait --wait-timeout 120
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m pytest -q tests/integration/test_matter_api.py
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m compileall -q app tests
.\.venv\Scripts\python.exe -m alembic heads
.\.venv\Scripts\python.exe -m alembic current
.\.venv\Scripts\python.exe -m alembic check
docker compose -p tuntas-phase-02c-4-1 --env-file .env.test.local -f docker-compose.test.yml down
```

## 15. Cleanup evidence

Compose removed only `tuntas-test-postgres` and network `tuntas-phase-02c-4-1_default`. No Docker
prune, volume prune, Windows PostgreSQL service, or unrelated resource was changed. The local test
secret remained present.

## 16. Recommendation

The next approved phase should implement Task or FollowUp APIs only after external audit. It should
reuse Matter tenant authorization and EntityRevision patterns without expanding collaborator write
policy.

Stop after Phase 02C.4.1 and await external audit.
