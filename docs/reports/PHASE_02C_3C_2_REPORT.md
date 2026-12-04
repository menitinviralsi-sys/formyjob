# TUNTAS Phase 02C.3C.2 — Team Workspace Administration and Membership API

## 1. Executive summary

Phase 02C.3C.2 implements the Team Workspace administration API over the existing authentication,
owner-invariant, revision, and audit foundations. SUPER_ADMIN can create Team Workspaces with an
explicit owner. Authorized administrators can list and provision members, change member roles,
suspend/reactivate/revoke memberships, and transfer ownership through the existing atomic service.

No schema migration was required. Migration head remains `c6d3f1a2b8e4`. Verification used an
isolated PostgreSQL 19.0 container and the full Alembic chain.

## 2. Final verdict

**PASS WITH LIMITATIONS — Team Workspace and membership administration passed PostgreSQL 19.0
integration and backend regression tests.**

The implementation does not claim a general organizational-scope model or Matter-level
authorization. Global ADMIN workspace creation is limited because no approved scope model exists
for an as-yet-uncreated workspace.

## 3. APIs implemented

| Method | Path | Purpose |
|---|---|---|
| POST | `/api/v1/workspaces` | SUPER_ADMIN workspace creation |
| GET | `/api/v1/workspaces` | Personal and accessible Team contexts |
| GET | `/api/v1/workspaces/{workspace_id}` | One authorized workspace context |
| GET | `/api/v1/workspaces/{workspace_id}/members` | Paginated member history/list |
| POST | `/api/v1/workspaces/{workspace_id}/members` | Provision existing user |
| PATCH | `/api/v1/workspaces/{workspace_id}/members/{user_id}` | Role or status transition |
| DELETE | `/api/v1/workspaces/{workspace_id}/members/{user_id}` | Explicit revoke transition |

Member provisioning accepts exactly one of `user_id` or exact normalized `email`. It does not add
public user discovery or return credential fields.

## 4. Authorization matrix

| Actor | Workspace creation | Existing workspace membership administration |
|---|---|---|
| SUPER_ADMIN | Allowed | Allowed globally, subject to workspace/owner rules |
| Global ADMIN | Denied because no scope exists for a new workspace | Allowed only for an ACTIVE `WorkspaceAdminScope` |
| Workspace OWNER | Not for new workspace | Allowed for its workspace |
| Workspace ADMIN | Not for new workspace | Allowed for its workspace |
| Workspace MEMBER | Denied | Denied |
| PERSONAL | Denied | Denied |

Authorization reads current account status and role from PostgreSQL on every protected request.
JWT role claims do not override the database. Workspace UUID possession is not authorization.
Suspended or revoked memberships cannot administer workspace members.

## 5. Workspace creation behavior

`POST /workspaces` requires SUPER_ADMIN and uses
`team_workspace_ownership.create_team_workspace`. The request requires:

- non-empty workspace name;
- explicit `owner_user_id`;
- stable client `operation_id`.

The creator is not assigned as owner. The transaction inserts the workspace, active OWNER
membership, revision rows, operation/idempotency evidence, and correlated ActivityLog event.
An invalid owner or database constraint rolls back the complete workspace creation.

Workspace replay with the same operation, actor, and request hash returns the original workspace
UUID without duplicate revision or audit evidence. A changed request for an existing operation
is rejected.

## 6. Membership lifecycle behavior

Approved transitions:

- provision existing ACTIVE user as MEMBER or ADMIN;
- change ACTIVE membership between MEMBER and ADMIN;
- transfer OWNER through the existing owner-transfer service;
- SUSPENDED transition for ACTIVE non-owner;
- ACTIVE reactivation only for SUSPENDED membership;
- REVOKED transition for ACTIVE non-owner;
- preserve revoked membership history.

Rejected transitions include:

- duplicate ACTIVE membership;
- revoked member silent reactivation;
- owner suspension or revocation without transfer;
- role mutation while workspace is CLOSED or SUSPENDED;
- owner role change by ordinary role mutation;
- cross-workspace or unrelated-workspace manipulation.

`DELETE` performs a status transition to REVOKED; it does not delete the membership row.

## 7. Admin scope behavior

Global ADMIN authorization checks an ACTIVE `WorkspaceAdminScope` with matching:

- `admin_user_id`;
- `team_workspace_id`;
- `status = ACTIVE`;
- no revoked timestamp.

Workspace OWNER/ADMIN membership also authorizes administration of the target workspace. A global
ADMIN outside scope receives 403. ADMIN creation is intentionally unavailable for an as-yet
uncreated workspace because no approved organizational scope model exists.

## 8. Transaction and EntityRevision integration

Membership provisioning creates one revisioned `workspace_member` row at revision 1 and an
acknowledged SyncOperation/IdempotencyRecord. Role and status mutations increment the membership
revision once and append one full snapshot plus one correlated audit event.

Owner transfer continues to update:

- workspace owner reference;
- former and new membership roles;
- workspace and membership revision counters;
- full EntityRevision snapshots;
- correlated ActivityLog;
- SyncOperation and IdempotencyRecord.

All changes remain in the existing SQLAlchemy transaction and roll back together on failure.
Idempotency replay returns the existing result and does not append duplicate revisions or audit.

## 9. ActivityLog evidence

New actions include:

- `TEAM_WORKSPACE_MEMBER_PROVISIONED`;
- `TEAM_WORKSPACE_MEMBER_ROLE_CHANGED`;
- `TEAM_WORKSPACE_MEMBER_SUSPENDED`;
- `TEAM_WORKSPACE_MEMBER_REVOKED`;
- `TEAM_WORKSPACE_MEMBER_ACTIVE`;
- existing workspace creation and ownership-transfer events.

Events use `correlation_id` containing the operation UUID and no password, refresh token, or
credential fields.

## 10. PostgreSQL 19 test results

Docker Engine was 29.6.1, Docker Compose was v5.3.0, and the test container used
`postgres:19-alpine`. Observed server:

```text
PostgreSQL 19.0 on x86_64-pc-linux-musl, compiled by gcc (Alpine 15.2.0) 15.2.0, 64-bit
```

Configuration:

- database `TUNTAS_TEST`;
- role `tuntas_test`;
- host `127.0.0.1:5433`;
- container port `5432`;
- loopback-only binding;
- privileged mode false;
- 256 MiB `tmpfs`;
- no volume or host database mount.

Focused Team Workspace API tests: **7 passed**.

Coverage includes:

- SUPER_ADMIN workspace creation with explicit owner;
- creator not becoming owner;
- invalid owner rollback;
- replay and idempotency;
- stale JWT database-role enforcement;
- global ADMIN in/out of scope;
- provisioning and duplicate active membership;
- suspend/reactivate/revoke;
- revoked-membership reactivation rejection;
- role change and owner transfer;
- owner suspension/revocation protection;
- tenant isolation and manipulated UUID rejection;
- CLOSED workspace mutation rejection and read behavior.

## 11. Migration information

No migration was created or modified for Phase 02C.3C.2.

Current head remains `c6d3f1a2b8e4`. The authentication migration remains the latest head.
Historical migrations remain unchanged. No `Base.metadata.create_all()` deployment was used.

## 12. Downgrade and upgrade evidence

Before the cycle:

```text
174 users
56 team workspaces
96 workspace memberships
167 entity revisions
200 activity logs
```

Downgrade to `b91f65c8d204` and upgrade back to `c6d3f1a2b8e4` succeeded. Counts remained
unchanged through both directions. Downgrade removes authentication-only tables/columns as defined
by migration `c6d3f1a2b8e4`; it did not alter the historical Team Workspace, membership,
EntityRevision, or ActivityLog evidence.

## 13. Full backend regression

| Check | Result |
|---|---|
| Focused Team Workspace API tests | 7 passed |
| Full backend suite | 95 passed; 1 non-failing third-party deprecation warning |
| `python -m pip check` | No broken requirements found |
| `python -m compileall -q app tests` | Passed |
| `python -m alembic heads` | `c6d3f1a2b8e4 (head)` |
| `python -m alembic current` | `c6d3f1a2b8e4 (head)` |
| `python -m alembic check` | No new upgrade operations detected |
| OpenAPI smoke | HTTP 200; 10 paths |
| Liveness smoke | HTTP 200; alive |
| Readiness smoke | HTTP 200; ready |

The warning is Starlette's existing deprecation notice for `httpx`-based `TestClient`.

## 14. OpenAPI verification

OpenAPI JSON returned HTTP 200 and 10 path operations. Authentication and workspace endpoints are
included with Pydantic request/response schemas and HTTP bearer security for protected routes.

## 15. Security review

- current database account, account status, and role are rechecked;
- refresh replay protection remains server-side;
- password hashes and refresh tokens are not returned;
- exact email lookup is restricted to authorized workspace administrators;
- cross-workspace UUID manipulation is rejected;
- SUPER_ADMIN does not receive implicit Personal Workspace access;
- owner invariant and CLOSED membership protections remain database/service enforced;
- no access-token blacklist or IP rate-limiter was added.

## 16. Files created or modified

Created:

- `backend/tests/integration/test_team_workspace_api.py`
- `docs/reports/PHASE_02C_3C_2_REPORT.md`

Modified:

- `backend/app/schemas/workspaces.py`
- `backend/app/api/workspaces.py`
- `backend/app/api/dependencies/auth.py`
- `backend/app/services/team_workspace_ownership.py`
- `docs/API_CONTRACT.md`
- `docs/SECURITY_GUIDELINES.md`
- `docs/IMPLEMENTATION_STATUS.md`
- `docs/DEVELOPMENT_ROADMAP.md`

No Android or historical migration file was modified.

## 17. Known limitations

- no public registration or ordinary-user provisioning API;
- no exact-email lookup endpoint; exact email lookup is available only as part of the authorized
  membership-provisioning request;
- no new global ADMIN organizational scope can authorize workspace creation;
- no Matter-level authorization dependency exists yet;
- no invitation or cross-workspace sharing;
- no access-token revocation blocklist;
- no IP-based login lockout/rate limiting.

## 18. Remaining risks

- privileged database users/object owners remain able to disable triggers;
- short-lived access tokens require current database-role verification to prevent stale JWT roles;
- login-attempt lockout is identifier based and must be monitored for abuse;
- no application-level audit deletion procedure exists outside append-only audit behavior;
- SUPER_ADMIN administrative access must remain explicitly audited by future API middleware.

## 19. Actual commands executed

Secret values and complete database URLs are omitted:

```text
docker compose -p tuntas-phase-02c-3c-2 --env-file .env.test.local -f docker-compose.test.yml up -d --wait --wait-timeout 120
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m pytest -q tests/integration/test_team_workspace_api.py
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m compileall -q app tests
.\.venv\Scripts\python.exe -m alembic heads
.\.venv\Scripts\python.exe -m alembic current
.\.venv\Scripts\python.exe -m alembic check
.\.venv\Scripts\python.exe -m alembic downgrade b91f65c8d204
.\.venv\Scripts\python.exe -m alembic upgrade head
docker compose -p tuntas-phase-02c-3c-2 --env-file .env.test.local -f docker-compose.test.yml down
```

## 20. Cleanup evidence

Compose removed only container `tuntas-test-postgres` and network
`tuntas-phase-02c-3c-2_default`. No Docker prune, volume prune, Windows PostgreSQL service, or
unrelated container/volume was touched. The local test secret remained present.

Stop after Phase 02C.3C.2 and await external audit. Do not start Matter CRUD.
