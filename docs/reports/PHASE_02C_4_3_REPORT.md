# TUNTAS Phase 02C.4.3 — FollowUp Management API

## 1. Executive summary

Implemented FollowUp Management API connected to the existing Matter, Task, EntityRevision,
SyncOperation/idempotency, and append-only ActivityLog foundations.

## 2. Final verdict

**PASS WITH LIMITATIONS — FollowUp lifecycle, Task/Matter relationships, deadline derivation,
revisions, replay, and activity evidence passed PostgreSQL 19.0 integration and backend
regression checks.**

FollowUp owner reassignment and notification delivery remain outside the implemented scope.

## 3. APIs implemented

| Method | Path | Purpose |
|---|---|---|
| POST | `/api/v1/matters/{matter_id}/follow-ups` | Create FollowUp |
| GET | `/api/v1/matters/{matter_id}/follow-ups` | Paginated/filterable FollowUp list |
| GET | `/api/v1/follow-ups/{follow_up_id}` | Authorized FollowUp detail |
| PATCH | `/api/v1/follow-ups/{follow_up_id}` | Update/reschedule/status |
| DELETE | `/api/v1/follow-ups/{follow_up_id}` | Soft-delete |
| POST | `/api/v1/follow-ups/{follow_up_id}/restore` | Restore |

## 4. FollowUp model/schema mapping

The existing model is used:

- `matter_id`
- optional `task_id`
- `owner_user_id`
- `note`
- `status`
- `due_at`
- `previous_due_at`
- `completed_at`
- `revision`
- `deleted_at`
- `deleted_by`

Status values are `PENDING`, `COMPLETED`, `POSTPONED`, and `CANCELLED`.

## 5. Matter and Task relationships

FollowUp always references one Matter. Optional Task reference is validated by:

- Task existence;
- `Task.matter_id == FollowUp.matter_id`;
- Task not soft-deleted;
- existing `(task_id, matter_id)` composite foreign key.

Cross-Matter and missing Task references are rejected.

## 6. Authorization policy

Personal FollowUps require Personal Matter ownership. SUPER_ADMIN has no implicit private access.
Team FollowUps require existing Matter mutation authority; workspace membership alone does not
grant mutation. Collaborators remain read-only.

## 7. FollowUp owner policy

To avoid assuming an unapproved ownership semantic, owner defaults to the Matter owner. Arbitrary
owner reassignment is rejected. The FollowUp owner does not grant access to the parent Matter.
Personal owner remains the Personal Workspace owner.

## 8. Deadline and rescheduling behavior

`due_at` must be timezone-aware. Reschedule captures the existing deadline in `previous_due_at`
before setting the new deadline. Repeated replay does not record a second revision.

## 9. Status and completion behavior

Creation in `COMPLETED` sets UTC `completed_at`. A non-completed status has no completion
timestamp; a follow-up returning from `COMPLETED` to another status clears `completed_at`.

No new status transition matrix was invented.

## 10. Overdue and upcoming calculation

At read time:

- overdue: due before UTC now and status `PENDING` or `POSTPONED`;
- upcoming: due after UTC now and status `PENDING` or `POSTPONED`;
- completed/cancelled and deleted FollowUps are excluded by terminal semantics or deletion filter.

Derived values do not change revision or create audit rows.

## 11. Soft delete and restore

Delete sets tombstone fields and revision increments once. Full snapshot and ActivityLog are
created in the same transaction. Restore clears the tombstone and creates a full post-restore
snapshot while preserving prior revision history.

## 12. EntityRevision implementation

Accepted create/update/delete/restore operations append exactly one FollowUp EntityRevision.
Partial snapshots are used for ordinary updates; full snapshots are used for delete/restore.
No EntityRevision is created for read/rejected/rollback/replay.

## 13. Idempotency and replay

All mutations accept a client operation UUID and request hash. Replay returns the original result
without duplicate FollowUp, revision, or ActivityLog. Operation collision with mismatched actor or
request is rejected.

## 14. ActivityLog implementation

Actions implemented:

- `FOLLOW_UP_CREATED`
- `FOLLOW_UP_UPDATED`
- `FOLLOW_UP_RESCHEDULED`
- `FOLLOW_UP_COMPLETED`
- `FOLLOW_UP_SOFT_DELETED`
- `FOLLOW_UP_RESTORED`

Events include actor, FollowUp, Matter, optional Task, workspace, correlation, UTC timestamp,
and minimal prior/result state.

## 15. PostgreSQL 19 evidence

Docker Engine 29.6.1, Docker Compose v5.3.0, image `postgres:19-alpine`.

Observed server:

```text
PostgreSQL 19.0 on x86_64-pc-linux-musl, compiled by gcc (Alpine 15.2.0) 15.2.0, 64-bit
```

Configuration:

- database `TUNTAS_TEST`
- role `tuntas_test`
- host `127.0.0.1:5433`
- container port `5432`
- privileged false
- 256 MiB tmpfs
- no volume or host database mount

Final row counts:

```text
users=157
matters=14
tasks=6
follow_ups=8
entity_revisions=151
activity_logs=183
```

## 16. Migration details

No migration was created. Existing FollowUp columns and composite foreign key are sufficient.

Alembic head remains:

```text
c6d3f1a2b8e4 (head)
```

## 17. Focused test results

Focused FollowUp tests: **3 passed**.

Coverage:

- Personal create/replay/read isolation
- reschedule with previous deadline
- stale revision
- completion/reopening
- delete/restore/full snapshots
- upcoming/overdue
- naive timestamp rejection
- Team same-Matter Task link
- cross-Matter Task rejection

## 18. Full regression

| Check | Result |
|---|---|
| Focused FollowUp tests | 3 passed |
| Full backend suite | 106 passed; 3 non-failing deprecation warnings |
| `python -m pip check` | No broken requirements found |
| `python -m compileall -q app tests` | Passed |
| `python -m alembic heads` | `c6d3f1a2b8e4 (head)` |
| `python -m alembic current` | `c6d3f1a2b8e4 (head)` |
| `python -m alembic check` | No new upgrade operations detected |
| OpenAPI | HTTP 200; 20 paths |
| Liveness | HTTP 200; alive |
| Readiness | HTTP 200; ready |

## 19. OpenAPI verification

OpenAPI JSON and all FollowUp route schemas returned successfully. Protected mutations require
Bearer authentication and Pydantic validates UUID, status, and timezone-aware due date.

## 20. Files created or modified

Created:

- `backend/app/schemas/follow_ups.py`
- `backend/app/services/follow_up_management.py`
- `backend/app/api/follow_ups.py`
- `backend/tests/integration/test_follow_up_api.py`
- `docs/reports/PHASE_02C_4_3_REPORT.md`

Modified:

- `backend/app/services/entity_revision.py`
- `backend/app/api/router.py`
- `docs/API_CONTRACT.md`
- `docs/SECURITY_GUIDELINES.md`
- `docs/IMPLEMENTATION_STATUS.md`
- `docs/DEVELOPMENT_ROADMAP.md`

No historical migration or Android file was modified.

## 21. Remaining limitations

- arbitrary FollowUp owner reassignment is not implemented;
- no notification or reminder delivery;
- no explicit status transition matrix beyond existing CHECK vocabulary;
- no collaborator write permission;
- no permanent deletion;
- no offline sync.

## 22. Actual commands executed

Secret values and complete database URLs are omitted:

```text
docker compose -p tuntas-phase-02c-4-3 --env-file .env.test.local -f docker-compose.test.yml up -d --wait --wait-timeout 120
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m pytest -q tests/integration/test_follow_up_api.py
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m compileall -q app tests
.\.venv\Scripts\python.exe -m alembic heads
.\.venv\Scripts\python.exe -m alembic current
.\.venv\Scripts\python.exe -m alembic check
docker compose -p tuntas-phase-02c-4-3 --env-file .env.test.local -f docker-compose.test.yml down
```

## 23. Docker cleanup

Compose removed only container `tuntas-test-postgres` and network
`tuntas-phase-02c-4-3_default`. No Docker prune, volume prune, Windows PostgreSQL service, or
unrelated resource was changed. The local test secret remains present.

## 24. Recommendation

Backend core Matter/Task/FollowUp APIs are implemented. The next approved phase can begin Android
integration or notification design after external audit. Do not add notifications or Android in
this phase.

Stop after Phase 02C.4.3 and await external audit.
