# TUNTAS Phase 02C.3C.1 — Authentication and Identity Foundation

## 1. Final verdict

**PASS WITH LIMITATIONS — authentication, refresh-session persistence, explicit SUPER_ADMIN
bootstrap, Personal Workspace provisioning, and workspace context reads passed PostgreSQL 19.0
integration and full backend regression checks.**

Public registration, invitation flows, Matter APIs, sync, Android, break-glass workflow, and
runtime privilege separation remain outside this phase.

## 2. Executive summary

Phase 02C.3C.1 adds a usable backend identity foundation:

- email/password login using Argon2-compatible maintained password hashing;
- signed HS256 JWT access tokens with issuer, audience, expiration, subject, and token-type checks;
- opaque refresh tokens stored only as SHA-256 hashes;
- refresh-session persistence, rotation, replay detection, and logout revocation;
- configurable login attempt lockout;
- explicit first-Super-Admin bootstrap with no default credential;
- transactional User plus Personal Workspace provisioning;
- authenticated workspace list/detail reads with separate global and workspace role checks.

No public registration endpoint or global-role elevation endpoint was created.

## 3. Implemented endpoints

| Method | Path | Purpose |
|---|---|---|
| POST | `/api/v1/auth/login` | Validate email/password, create refresh session, return access/refresh tokens |
| POST | `/api/v1/auth/refresh` | Rotate a valid refresh session |
| POST | `/api/v1/auth/logout` | Revoke the named refresh session for the current access-token user |
| GET | `/api/v1/auth/me` | Return current identity and global role |
| GET | `/api/v1/workspaces` | List Personal Workspace and authorized Team Workspaces |
| GET | `/api/v1/workspaces/{workspace_id}` | Read one authorized workspace context |

Existing health endpoints remain under `/api/v1/health`.

## 4. Files created or modified

Created:

- `backend/app/db/models/auth.py`
- `backend/app/services/authentication.py`
- `backend/app/services/passwords.py`
- `backend/app/core/tokens.py`
- `backend/app/schemas/auth.py`
- `backend/app/schemas/workspaces.py`
- `backend/app/api/auth.py`
- `backend/app/api/workspaces.py`
- `backend/app/api/dependencies/auth.py`
- `backend/app/api/dependencies/__init__.py`
- `backend/app/management/__init__.py`
- `backend/app/management/bootstrap_super_admin.py`
- `backend/alembic/versions/c6d3f1a2b8e4_authentication_identity.py`
- `backend/tests/integration/test_auth_identity.py`
- `docs/reports/PHASE_02C_3C_1_REPORT.md`

Modified:

- `backend/pyproject.toml`
- `backend/app/core/config.py`
- `backend/app/db/models/identity.py`
- `backend/app/db/models/__init__.py`
- `backend/app/api/router.py`
- `backend/tests/integration/conftest.py`
- `backend/tests/integration/test_activity_log_append_only.py`
- `backend/tests/integration/test_team_workspace_ownership.py`
- `backend/tests/integration/test_model_metadata.py`
- `backend/tests/unit/test_models.py`
- `backend/.env.example`
- `backend/README.md`
- `docs/API_CONTRACT.md`
- `docs/SECURITY_GUIDELINES.md`
- `docs/IMPLEMENTATION_STATUS.md`
- `docs/DEVELOPMENT_ROADMAP.md`

No Android, public registration, invitation, Matter, Task, FollowUp, sync engine, or break-glass
implementation was added.

## 5. Authentication and token lifecycle

Argon2 uses a maintained `argon2-cffi` hasher. Password hashes are stored in `users.password_hash`
and are excluded from response schemas.

Access tokens use configured issuer/audience/TTL and include `sub`, `email`, `global_role`,
`type=access`, `iat`, `exp`, and `jti`. Invalid signatures, malformed claims, wrong issuer/audience,
wrong token type, and expiration are rejected.

Refresh tokens are generated with a cryptographically secure random generator and stored only as
SHA-256 hashes. A refresh session is identified by:

- `id`;
- `user_id`;
- `token_hash`;
- `family_id`;
- issue/expiry UTC timestamps;
- rotation/revocation timestamps;
- replacement session ID;
- revoked reason.

The normal refresh path serializes the session with `SELECT ... FOR UPDATE`, inserts a new session,
marks the old session as `ROTATED`, and returns a new pair. Replay of a `ROTATED` token reuses the
family lock and revokes all active family sessions with `REUSE`. Logout revokes only the named
session owned by the current user.

Login attempt rows are keyed by a SHA-256 identifier derived from normalized email. Failed attempts
increment under a database row lock; configurable thresholds establish a UTC lockout. Successful
login resets/removes the attempt row. The API returns the same generic login failure for unknown
email, wrong password, and inactive account.

## 6. SUPER_ADMIN bootstrap and provisioning

The explicit bootstrap command reads:

- `TUNTAS_BOOTSTRAP_SUPER_ADMIN_EMAIL`;
- `TUNTAS_BOOTSTRAP_SUPER_ADMIN_PASSWORD`.

The command does not print the credential or provide a default password. It uses a PostgreSQL
advisory transaction lock, verifies that no different SUPER_ADMIN exists, and is idempotent for
the same existing SUPER_ADMIN with the matching password.

Bootstrap will not:

- promote an existing non-Super-Admin account;
- replace a different existing SUPER_ADMIN;
- silently alter the role or status of an existing account;
- create a public registration path.

Internal provisioning creates a User and exactly one Personal Workspace in one SQLAlchemy
transaction. It permits `ADMIN`, `MEMBER`, or `PERSONAL` only; SUPER_ADMIN creation remains
reserved for bootstrap. Existing email is rejected.

## 7. User and Personal Workspace integration

The approved existing account statuses `ACTIVE`, `SUSPENDED`, and `DEACTIVATED` are used.
No new account status was invented.

Each provisioned account receives one Personal Workspace through `PersonalWorkspace.owner_user_id`.
The existing unique owner constraint remains. Personal Workspace reads require owner identity,
active account state, and a non-deleted workspace. SUPER_ADMIN role alone does not grant access.

## 8. Workspace authorization matrix

| Context | Required condition |
|---|---|
| Personal Workspace | Active account, non-deleted workspace, `owner_user_id = current user` |
| Team Workspace ACTIVE | Active account, non-deleted workspace, ACTIVE membership |
| Team Workspace CLOSED | Active account, non-deleted workspace, ACTIVE membership; mutations disabled |
| Team Workspace SUSPENDED | Not listed in MVP reads |
| Suspended/revoked membership | Not listed |
| Global ADMIN | No automatic Team OWNER/ADMIN role |
| SUPER_ADMIN | No automatic Personal Workspace access |

Global and workspace roles remain separate. Workspace membership does not imply Matter-level
permission.

## 9. Migration

Alembic revision `c6d3f1a2b8e4` descends from `b91f65c8d204`.

It adds:

- `users.password_hash`;
- `auth_refresh_sessions`;
- refresh-session FK/index/uniqueness/expiry and revocation constraints;
- `auth_login_attempts`;
- login-attempt index and failed-attempt constraint.

No historical migration was modified. The migration was applied only through Alembic.

## 10. PostgreSQL 19 integration evidence

Docker CLI/Engine was 29.6.1 and Docker Compose was v5.3.0. The isolated image was
`postgres:19-alpine`, container `tuntas-test-postgres`, database `TUNTAS_TEST`, role
`tuntas_test`, and binding `127.0.0.1:5433`.

Observed server output:

```text
TUNTAS_TEST|tuntas_test|PostgreSQL 19.0 on x86_64-pc-linux-musl, compiled by gcc (Alpine 15.2.0) 15.2.0, 64-bit
```

The container was healthy, loopback-only, privileged mode false, and used 256 MiB of `tmpfs`
without a Docker volume or host database mount.

Focused authentication/identity tests reported **14 passed**. They cover login success/failure,
inactive accounts, valid/invalid/expired access tokens, refresh rotation/replay/logout, concurrent
refresh, bootstrap idempotency and role protection, Personal Workspace uniqueness and isolation,
Team membership visibility, CLOSED workspace read behavior, global ADMIN separation, and
provisioning rollback.

The 22 numbered acceptance items are not each implemented as separate test names; coverage was
combined and traced as follows:

1-20: login, access/refresh, logout, bootstrap, workspace isolation, and response secret checks;
21: SQLAlchemy flush/rollback test proves no partial provisioning row;
22: full suite proves no backend regression.

## 11. Regression and tooling

| Check | Result |
|---|---|
| Focused authentication/workspace tests | 14 passed |
| Full backend suite | 88 passed; 1 non-failing third-party deprecation warning |
| `python -m pip check` | No broken requirements found |
| `python -m compileall -q app tests` | Passed |
| `python -m alembic heads` | `c6d3f1a2b8e4 (head)` |
| `python -m alembic check` | No new upgrade operations detected |
| `python -m alembic current` | `c6d3f1a2b8e4 (head)` |
| OpenAPI smoke | HTTP 200; 8 documented paths |
| Liveness smoke | HTTP 200; alive |
| Readiness smoke | HTTP 200; ready |

The single warning is Starlette's existing deprecation notice for `httpx`-based `TestClient`.

## 12. Downgrade and upgrade evidence

Before rollback:

```text
110 users
23 personal workspaces
92 activity logs
14 refresh sessions
2 login-attempt rows
```

Downgrade to `b91f65c8d204` succeeded. It removed:

- `auth_refresh_sessions`;
- `auth_login_attempts`;
- `users.password_hash`.

Core test counts after downgrade remained `110 users | 23 personal workspaces | 92 activity logs`.
Upgrade to `c6d3f1a2b8e4` succeeded and restored both auth tables and the password hash column,
with no core-row deletion. The test database after upgrade contained zero refresh/login rows and
zero password hashes because rollback is structural and does not preserve runtime credential or
session data.

Alembic remained at `c6d3f1a2b8e4 (head)` and reported no drift after upgrade.

## 13. Remaining limitations

- No public user registration endpoint was added by design.
- Provisioning policy for ordinary users remains internal; external provisioning decisions require
  a future approved phase.
- Access tokens remain short-lived JWTs; logout revokes refresh sessions and does not add a server
  access-token revocation blocklist.
- Downgrade removes password hashes and refresh/login session data. Production deployment must
  treat downgrade as data-destructive for authentication state or add an explicitly approved
  archival/backup migration.
- Login attempt limiting is PostgreSQL-persisted but not IP-address based.
- SUPER_ADMIN break-glass remains unchanged and is not implemented.
- Matter-level authorization dependencies are not added because Matter APIs do not exist.

## 14. Cleanup

Compose removed only the TUNTAS test container and phase-specific network after all verification.
Post-cleanup checks found no matching container/network, no listener on port 5433, and
`backend/.env.test.local` still present. No Docker prune, volume prune, Windows PostgreSQL service,
production database, or unrelated resource was changed.

## 15. Commands executed

Secret values and complete database URLs are intentionally omitted:

```text
docker --version
docker compose version
docker info --format "{{.ServerVersion}}"
docker compose -p tuntas-phase-02c-3c-1 --env-file .env.test.local -f docker-compose.test.yml up -d --wait --wait-timeout 120
docker exec tuntas-test-postgres pg_isready -U tuntas_test -d TUNTAS_TEST
docker exec tuntas-test-postgres psql -U tuntas_test -d TUNTAS_TEST -Atc "SELECT current_database(), current_user, version()"
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m pytest -q tests/integration/test_auth_identity.py
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m compileall -q app tests
.\.venv\Scripts\python.exe -m alembic heads
.\.venv\Scripts\python.exe -m alembic check
.\.venv\Scripts\python.exe -m alembic current
.\.venv\Scripts\python.exe -m alembic downgrade b91f65c8d204
.\.venv\Scripts\python.exe -m alembic upgrade head
docker compose -p tuntas-phase-02c-3c-1 --env-file .env.test.local -f docker-compose.test.yml down
```

Stop after Phase 02C.3C.1 and await external audit before Phase 02C.3C.2.
