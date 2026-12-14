# TUNTAS Implementation Status

This status describes actual implementation evidence. It must not be marked complete without testing and verification.

| Area | Status |
|---|---|
| Project Foundation | IMPLEMENTED |
| Product Validation | PASS WITH LIMITATIONS |
| Database Engineering | PHASE 02D.5 MIGRATION VERIFIED ON ISOLATED POSTGRESQL 19; ALEMBIC HEAD/DRIFT CHECK PASS |
| Backend Foundation | IMPLEMENTED; STAGING TLS/EMAIL CONFIGURATION HARDENED AND UNIT-TESTED; REMOTE STAGING NOT DEPLOYED — FREE-TIER BACKUP AND TRUSTED-PROXY CONFIGURATION BLOCKERS |
| Android | PHASE 02D.5 IN PROGRESS; NORMAL DEBUG APK BUILT/SIGNED/IDENTITY-VERIFIED AND DIRECTLY INSTALLED VIA ADB -d ON TECNO KM7 / ANDROID 15; LAUNCH, LOGIN AND REGISTRATION SCREENS OBSERVED; AUTHENTICATED WORKFLOWS NOT TESTED |
| Authentication | PHASE 02C.3C.1 PASS WITH LIMITATIONS |
| Core Features | PHASE 02D.4.2 IMPLEMENTED WITH LIMITATIONS |
| Synchronization | PHASE 02D.5 IN PROGRESS / BLOCKED - A.11 HARNESS RUNNER AND FRESH ARTIFACTS VERIFIED; PHYSICAL HARNESS RUNTIME AND E2E PENDING |
| AdMob | NOT STARTED |
| QA | PARTIAL - ANDROID JVM 33/33 PASS; BACKEND UNIT 32/32 PASS; PYTHON COMPILEALL AND ALEMBIC HEAD VERIFIED; APK BUILD/SIGNATURE AND DIRECT DEVICE INSTALL VERIFIED; REMOTE BACKEND/ROLE/SYNC E2E BLOCKED |
| Repository publication | PHASE 02E.1 SOURCE PACKAGE PREPARED FOR PRIVATE GITHUB; NOT COMMITTED OR PUSHED |

## Current execution checkpoint — 2026-12-04

### Phase 02E.1 — Private application repository preparation

A curated source package is available at `github-source-release/` for manual import into the
existing private `menitinviralsi-sys/tuntas` repository. It preserves the canonical Android,
FastAPI, documentation, database, and script trees while excluding local secrets, machine config,
virtual environments, build directories, generated APKs, raw device evidence, and the separate
landing-page package.

Actual Phase 02E.1 checks: backend unit tests **32/32 passed**; backend `compileall` and `pip check`
passed; Alembic reports the single source head `c3e4f5a6b7c8`; Android JVM tests **33/33 passed**
with Java compilation. No database was used for these checks. The remote repository visibility and
contents were not independently verified, and no commit, push, force push, or deployment occurred.

The package's exact inventory, secret-scan result, excluded files, Render/Supabase readiness, and
GitHub Desktop procedure are recorded in
[`PHASE_02E_1_REPOSITORY_PREPARATION_REPORT.md`](./reports/PHASE_02E_1_REPOSITORY_PREPARATION_REPORT.md).
Phase 02D.5 remains **IN PROGRESS / BLOCKED — NOT COMPLETE**; no roadmap implementation phase was
advanced by repository preparation.

### Phase 02D.5-A.14 — Free cloud staging preparation

Evaluated Render Free, Supabase Free, and Resend Free as **non-binding candidates**; no account,
service, database, domain, credential, or test account was created. Backend staging settings now
require certificate-verified PostgreSQL TLS and configured email delivery. A Resend HTTPS sender
supports registration and invitation OTP purposes; the previously failing SMTP invitation-purpose
path is corrected. Android staging debug configuration now rejects HTTP, IP-literal, and local
hosts and disables cleartext traffic.

Verification: backend unit tests **32/32 passed**; Python compile check and source Alembic-head
check passed; Android JVM tests **33/33 passed**; staging URL guard checks passed and the processed
staging manifest has `usesCleartextTraffic=false`. No staging APK was built. PostgreSQL integration
and migration upgrade/downgrade were blocked by the unavailable Docker daemon; no database was
used or modified. No cloud health, email delivery, four-role, phone, or network-independence test
was run.

Deployment remains **BLOCKED**: Supabase Free lacks automatic backups, and no compliant encrypted
off-site backup runner has been approved; Render proxy peer/client-IP handling is not verified for
the OTP rate-limit trust configuration. Supabase project network-restriction availability on Free
also remains unverified. Provider selection/provisioning is not approved by this evaluation. See
[`PHASE_02D_5A_14_FREE_CLOUD_DEPLOYMENT_REPORT.md`](./reports/PHASE_02D_5A_14_FREE_CLOUD_DEPLOYMENT_REPORT.md)
and decision-log entry D-034. Phase 02D.5 remains **IN PROGRESS / BLOCKED — NOT COMPLETE**; no later
phase was opened.

### Remote staging preparation

The backend now recognizes `APP_ENV=staging`, requires both `JWT_SECRET_KEY` and
`OTP_VERIFIER_PEPPER` to be at least 32 characters in staging/production, hides input values in
Pydantic validation errors, and disables SQL echo in both environments. Regression tests passed
**23/23**; `compileall` succeeded and the source Alembic head is `c3e4f5a6b7c8`.

The owner selected Render Free + Neon Free with a Rp0/month ceiling. No staging service or
database was provisioned. `backend\.env` and the required process configuration are absent.
PostgreSQL's local service is running on port 5432, but no database authentication/query was
attempted; port 5433 has no listener, and FastAPI has no port-8000 listener. Docker is installed,
but the only Compose file is the loopback/tmpfs PostgreSQL test container; there is no production
deployment manifest or cloud-provider CLI. No migration, remote resource, domain, account, or test
credential was created. Android already supports build-time debug `TUNTAS_API_BASE_URL` and
HTTPS-only release endpoint configuration, but no staging endpoint exists and no
staging-configured APK was built.

The selected free pairing is blocked before provisioning: Neon Free lacks IP allow rules and
private networking, so it cannot enforce backend-only database ingress; it also lacks scheduled
snapshots. Render Free blocks outbound SMTP on ports 25/465/587 used by the current OTP delivery
path. No resources were created and no security/cost constraint was relaxed. Details, official
source links, and exact prerequisites are in
[`TUNTAS_REMOTE_STAGING_DEPLOYMENT_REPORT.md`](./reports/TUNTAS_REMOTE_STAGING_DEPLOYMENT_REPORT.md).
The remote backend, four-account E2E, physical remote-connected flows, and overall readiness remain
**BLOCKED / NOT TESTED**; no roadmap phase was marked complete or advanced.

### Direct TECNO device deployment and smoke test

The normal debug APK was installed in place using ADB's hardware selector on the verified TECNO
KM7 (Android 15/API 35). Package `id.mfahmifauzy.tuntas`, version 1.0/code 1, and APK
signature/hash were verified. Launch resolved to `LoginActivity`; login and registration screens
were captured and inspected. Android JVM tests passed **33/33**, and the normal debug build
succeeded. See [`TUNTAS_DIRECT_DEVICE_E2E_REPORT.md`](./reports/TUNTAS_DIRECT_DEVICE_E2E_REPORT.md)
for device/build evidence and screenshots.

This verifies deployment and those two unauthenticated screens only. Dashboard, authenticated
navigation, workspace/business workflows, the four-role account chain, and synchronization were
not tested. PostgreSQL's Windows service is running, but authorized database/JWT/OTP configuration
is absent, FastAPI has no port-8000 listener, and laptop health checks returned no HTTP response.
Phone-to-backend connectivity is not established. No account data, database data, or app data was
cleared or modified by a test workflow. Phase 02D.5 remains **IN PROGRESS / BLOCKED — NOT
COMPLETE**.

### Lecturer demo recovery

Normal Java/XML debug app built successfully with a runtime-overridable LAN API URL. Android JVM
tests passed **33/33**; backend unit tests passed **18/18**. The verified APK is
`dist/lecturer-demo/TUNTAS-debug.apk`. See
[`LECTURER_DEMO_RECOVERY_REPORT.md`](./reports/LECTURER_DEMO_RECOVERY_REPORT.md) for package,
hash, certificate, and evidence.

Backend remains **BLOCKED**: PostgreSQL Windows service is running, but no app `DATABASE_URL` or
`backend\.env` is configured; read-only DB authentication failed because no password was
available. Uvicorn startup failed on required configuration and port 8000 has no listener.
Localhost and LAN health checks returned no HTTP response. No migrations or database writes were
performed. USB MTP transfer was confirmed during this earlier checkpoint; phone-to-backend
connectivity and authenticated feature tests remain **NOT TESTED**. Its owner-reported installation
was later independently superseded by the ADB deployment evidence above.

### Phase 02D.5-A.13 normal lecturer demo execution

Normal `debug` JVM tests passed **32/32** and the requested `:app:assembleDebug
--rerun-tasks --no-configuration-cache --console=plain` build succeeded. The normal APK identity,
size, SHA-256 and V2 debug certificate are recorded in
[`PHASE_02D_5A_13_LECTURER_DEMO_EXECUTION_REPORT.md`](./reports/PHASE_02D_5A_13_LECTURER_DEMO_EXECUTION_REPORT.md).
The configured backend health endpoints were unreachable from the laptop at check time, and no
demonstration credentials were verified. ADB showed one authorized entry but did not provide USB
transport metadata; the physical target was not established and installation stopped at that
checkpoint. The later direct deployment above supersedes that installation blocker; authenticated
feature tests and video remain **NOT TESTED**. Manual APK transfer/install steps and a prioritized
checklist are documented in the report. This does not advance or complete Phase 02D.5.

### Role workflow recovery — 2026-12-03

The source audit found and corrected two blockers: workspace ADMIN users could invoke ownership
transfer, and new invitees' already-verified OTP was verified a second time during acceptance.
Ownership transfer is now current-workspace-OWNER-only (D-032). New invitees accept with the
email- and purpose-bound one-use grant returned by OTP verification; Android no longer resubmits
the OTP. A backend integration test now covers the complete OWNER → MANAGER → SPV → STAFF role
mapping and hierarchy denials.

Verification: backend compileall passed and backend unit tests passed **18/18**; Android JVM tests
passed **33/33**; normal `:app:assembleDebug` succeeded and the verified APK was copied to
`dist/lecturer-demo/TUNTAS-debug.apk`. The APK was transferred by USB MTP to the TECNO's internal
shared storage `Download` folder. The owner confirmed successful installation and launch; this was
not independently observed and no screenshot was captured. The seven targeted PostgreSQL
integration cases were skipped because `TUNTAS_TEST_DATABASE_URL` is unset and localhost port 5433
is not listening. No demo accounts were created, FastAPI was not started, and no migration or
database write ran. At that checkpoint, no role workflow or backend connectivity had been tested,
and no screenshot or video had been captured. The later direct deployment above captured login
and registration screens only; role workflows and backend connectivity remain untested. See
[`ROLE_WORKFLOW_PHYSICAL_TEST_REPORT.md`](./reports/ROLE_WORKFLOW_PHYSICAL_TEST_REPORT.md).
Phase 02D.5 remains **IN PROGRESS / BLOCKED — NOT COMPLETE**.

Phase 02D.5 includes Room v7 with durable outbox/conflict-resolution intent, authenticated
WorkManager replay, server-persisted conflicts, authorized resolution endpoints, and Java/XML
conflict comparison/actions. Matter, Task, and FollowUp mutations enqueue optimistically in Room
transactions. The phase remains open because WorkManager race/recovery scenarios and credentialed
offline/online end-to-end verification have not been executed.

Verification: backend unit tests **18 passed**; PostgreSQL 19 integration tests **99 passed,
0 failed, 0 skipped**; Alembic current is `c3e4f5a6b7c8` (head), `alembic check` reports no drift,
`pip check` and `compileall` succeeded. Android clean unit tests **30 passed**, connected
instrumented tests on TECNO KM7 Android 15 **25 passed**, and instrumented test sources compiled.
`clean test assembleDebug` succeeded. Full physical offline/online flows were not run. See
[`PHASE_02D_5_FINAL_REPORT.md`](./reports/PHASE_02D_5_FINAL_REPORT.md).

## Explicit feature inventory

| Feature | Current state |
|---|---|
| Authentication, login/session, registration OTP and invitation acceptance | Source implemented; invitation grant acceptance corrected and Android request tests pass; Resend is the primary REST provider with Cloudflare and SMTP alternatives, but real email delivery and PostgreSQL-backed account acceptance remain unverified |
| OWNER → MANAGER → SPV → STAFF hierarchy and backend invitation enforcement | Source implemented; owner-only transfer and full role-chain integration regressions added but skipped because the isolated PostgreSQL test target is unavailable |
| Organization/workspace creation and personnel administration | Backend and Android surfaces implemented; complete hierarchy role-chain E2E remains unverified |
| Matter, Task, and FollowUp online lifecycle | Backend APIs, Android UI, Room cache, soft-delete/restore, revisions and audit are implemented; backend PostgreSQL regression passes, full Android E2E remains pending |
| Dashboard, workspace switching, profile | Basic foundation implemented; operational dashboard metrics and complete account/profile settings remain incomplete |
| Offline reads | Implemented through Room cache |
| Offline mutations, outbox, WorkManager, retry/backoff, idempotent sync, conflicts, tombstones and recovery UI | Local queue/replay, ACK/retry/auth recovery, backend conflict persistence/resolution, Android conflict UI, and durable resolution intent implemented; backend PostgreSQL and Room connected tests pass; WorkManager race/device E2E pending |
| EntityRevision and ActivityLog | PostgreSQL regression passes for implemented mutation services; full history UI and unimplemented entity lifecycles remain incomplete |
| Evidence/attachments, approval/review, notifications, analytics/reports, system settings | Not implemented |
| AdMob App Open Ads | Not implemented; external app/ad unit IDs, consent and policy configuration will be required |
| Presentation release and complete security/integration QA | Not complete; physical workflow, role-chain database tests, and offline synchronization scenarios have not been run |

### External configuration and blockers

- The isolated PostgreSQL 19 test database on localhost port 5433 was used only for this phase's
  migration and integration verification, then stopped and cleaned. No production/shared database
  was used.
- Real email delivery requires `RESEND_API_KEY` and a configured Resend sender, or credentials for
  the optional Cloudflare/SMTP provider. The earlier Resend HTTP 403 cause remains unverified and
  needs a controlled live test. OTP pepper, JWT keys, and bootstrap credentials must be provisioned
  outside source control.
- Live Android/API flows require an authorized backend `TUNTAS_API_BASE_URL` and valid test accounts.
- AdMob configuration and consent work are deferred with the AdMob roadmap phase.

## Current phase

Phase 01 Product Validation & Scope Finalization is complete with limitations. Its database-related gates were subsequently resolved through the approved decisions recorded in D-016 through D-023; remaining policy limitations are noted in the implementation reports.

Phase 01.1 decision resolution is complete with limitations: every eligible account may retain a Personal Workspace and join multiple Team Workspaces.

Phase 01.2 workspace governance readiness is complete with limitations. MVP workspace creation and membership administration policies are documented.

Phase 02A conceptual/logical database design is complete with limitations.

Phase 02A.1 decision finalization is complete with limitations. D-016, D-017, D-018, and D-019 are APPROVED. At that stage, no PostgreSQL schema or migration had been implemented.

Phase 02B PostgreSQL schema engineering is complete as documentation. At that stage, no database migration or SQLAlchemy model had been implemented.

Phase 02B.1 enforcement hardening is complete as documentation.

Phase 02B.2 implementation contract finalization is complete as documentation; no migration had been created at that stage.

Phase 02B.2.1 implementation contract verification is complete as documentation; no migration had been created at that stage.

Phase 02B.2.2 final contract reconciliation is complete as documentation.

Phase 02B.2.3 records approved D-021 workspace closure and D-022 Sync Option A.

Phase 02B.2.4 final approval-readiness reconciliation is complete. CLOSED membership semantics and pending-sync BLOCKED behavior are documented.

Phase 02B.2.5 records project-owner approval of D-020 and D-023; model implementation and migration testing had not started at that stage.

Phase 02C.1 FastAPI/PostgreSQL foundation is implemented and unit-tested. Phase 02C.1.1 verified real PostgreSQL 17 connectivity with psycopg 3 against an isolated test container: 13 backend tests passed, including 2 PostgreSQL integration tests. The container was removed after testing.

Phase 02C.2 defines all 15 approved-scope SQLAlchemy models and verifies PostgreSQL metadata and constraints against PostgreSQL 17. The combined backend suite reports 25 passed tests (10 PostgreSQL model integration tests); `pip check`, `compileall`, and Alembic environment loading also succeeded. Test schema was dropped, and no migration was created or applied. See `docs/reports/PHASE_02C_2_REPORT.md`.

Phase 02C.2.1 audited all 15 models against the approved contract and design documents. Added the explicitly required first BLOCKED timestamp and retry self-reference guard; applied owner-approved D-024 choices for deletion semantics, Task/FollowUp primary keys, selected column lengths, and defaults; and aligned the traceability documents. PostgreSQL 17 model integration tests report 14 passed, and the complete backend suite reports 29 passed with one non-failing deprecation warning. `pip check`, `compileall`, and Alembic environment loading succeeded. The report verdict is **PASS for model contract reconciliation, with limitations**: `docs/reports/PHASE_02C_2_1_REPORT.md`.

Phase 02C.3A created and verified the single initial Alembic revision `04360f6fc87b` against isolated PostgreSQL 17 `TUNTAS_TEST` only. All 15 model tables were created; autogenerate found no drift; nine grouped migrated-schema constraint checks passed; the backend suite reports 29 passed; and downgrade-to-base/upgrade-to-head succeeded. `pip check`, `compileall`, and Alembic metadata loading passed. See `docs/reports/PHASE_02C_3A_REPORT.md`.

The Phase 02C.3A migration was not applied to production or any shared database. Its test container and Compose network were removed and its local test secret was preserved. At that point, owner cross-table consistency and EntityRevision transaction lifecycle guarantees remained limitations.

## Phase 02C.3B.1 Team Workspace owner invariant

Phase 02C.3B.1 added Alembic revision `7b36d6ea4a91` and internal SQLAlchemy transaction services for atomic Team Workspace ownership changes. PostgreSQL 17.12 integration checks verified the deferred cross-table owner invariant, CLOSED workspace membership protections, transfer/rollback behavior, and concurrency. The focused owner/model tests passed (41); the full backend suite passed (56), with one unrelated Starlette/httpx deprecation warning. Alembic downgrade/upgrade and drift checks passed; `pip check` and `compileall` passed.

This work was applied only to the isolated `TUNTAS_TEST` container. The container and Compose network were removed, the local secret was preserved, and no production database, API, authentication service, sync engine, or Android code was changed. At completion of Phase 02C.3B.1, the D-020 `EntityRevision` mutation lifecycle, caller-side authorization, audit append-only enforcement, and broader CLOSED-workspace mutation restrictions remained limitations. See [the Phase 02C.3B.1 report](./reports/PHASE_02C_3B_1_REPORT.md); append-only audit enforcement was subsequently implemented in Phase 02C.3B.2.

## Phase 02C.3B.2 append-only audit enforcement

Added migration `f4a2d8c91b63` with PostgreSQL triggers rejecting `UPDATE`, `DELETE`, and `TRUNCATE` on `activity_logs`, while allowing valid inserts. PostgreSQL 17.12 integration tests verified insert, mutation rejection, transaction rollback, and ownership-service audit writes. The focused tests passed (35); the full backend suite passed (64) with one unrelated deprecation warning. Downgrade/upgrade preserved all 78 pre-cycle test audit rows; `alembic check`, `pip check`, and `compileall` passed.

The migration was applied only to isolated `TUNTAS_TEST`; its container and network were removed and the local secret preserved. Superuser/object-owner trigger bypass remains possible and runtime privilege separation was not in scope. See [the Phase 02C.3B.2 report](./reports/PHASE_02C_3B_2_REPORT.md).

## Phase 02C.3B.3 EntityRevision lifecycle

Added migration `b91f65c8d204` for append-only `entity_revisions` protection and per-operation/per-entity uniqueness. Ownership services now atomically persist revision rows, current revision counters, sync-operation/idempotency results, and correlated ActivityLog entries for Team Workspace creation, owner transfer, and membership suspend/revoke. Owner transfer records full versioned snapshots for the workspace and both affected memberships. PostgreSQL 19.0 testing passed: 61 focused integration tests and 74 full backend tests (one third-party deprecation warning); rollback, replay, stale/concurrent transfer, snapshot secret-key rejection, and UPDATE/DELETE/TRUNCATE protection were verified. Migration downgrade/upgrade preserved 430 revision rows and 229 audit rows. Alembic reported no drift; `pip check` and `compileall` passed.

The test container and phase-specific network were removed; port 5433 is not listening and the ignored local secret remains present. Only Team Workspace and WorkspaceMember lifecycle operations are integrated; other entity mutations, authentication/authorization APIs, and runtime privilege separation remain out of scope. Project-owner clarification D-025 defines `sync_operations` as operation/idempotency evidence rather than revisioned entities; D-015 through D-024 remain unchanged. See [the Phase 02C.3B.3 report](./reports/PHASE_02C_3B_3_REPORT.md). Stop here and await external audit.

## Phase 02C.3C.1 authentication and identity foundation

Added migration `c6d3f1a2b8e4` for password hash storage and server-persisted refresh/login
attempt state. Implemented Argon2-compatible password verification, signed JWT access tokens,
opaque refresh-token rotation, replay-family revocation, logout, `/auth/me`, explicit
SUPER_ADMIN bootstrap, Personal Workspace provisioning, and read-only workspace context endpoints.
PostgreSQL 19.0 verification passed: 14 focused authentication/workspace tests and 88 full backend
tests (one non-failing Starlette/httpx deprecation warning). `pip check`, `compileall`, Alembic
head/check/current, OpenAPI, and health smoke checks passed.

No public registration or role elevation endpoint was added. Matter APIs, invitations,
SUPER_ADMIN break-glass, sync, Android, and runtime privilege separation remain out of scope.
The authentication migration downgrade removes refresh/login tables and the password hash column;
it restored 110 test users and 23 Personal Workspaces while authentication session data was
intentionally removed by rollback. The test container and phase network were removed and the local
secret preserved. See [the Phase 02C.3C.1 report](./reports/PHASE_02C_3C_1_REPORT.md). Stop here
and await external audit before Phase 02C.3C.2.

## Phase 02C.3C.2 Team Workspace administration and membership API

Added FastAPI endpoints for SUPER_ADMIN Team Workspace creation, member listing, membership
provisioning, role/status updates, and explicit revoke. Workspace creation uses the existing
atomic ownership service. Membership changes use revision, EntityRevision, SyncOperation,
IdempotencyRecord, and correlated ActivityLog integration. Global ADMIN authorization requires
an active WorkspaceAdminScope row; workspace OWNER/ADMIN roles may administer their own workspace.
Workspace UUIDs do not grant access.

PostgreSQL 19.0 verification passed 7 focused Team Workspace API tests and 95 backend tests
(one non-failing deprecation warning). `pip check`, `compileall`, Alembic head/check/current,
OpenAPI, and health smoke passed. No migration was required; head remains `c6d3f1a2b8e4`.
Downgrade to `b91f65c8d204` and upgrade to head preserved 174 users, 56 team workspaces,
96 memberships, 167 revision rows, and 200 audit rows.

The test container/network were removed, port 5433 is not listening, and the local secret remains
preserved. ADMIN creation for an unrepresented organizational scope remains unsupported; public
registration and Matter authorization remain outside scope. See
[the Phase 02C.3C.2 report](./reports/PHASE_02C_3C_2_REPORT.md). Stop here and await external
audit before Matter CRUD.

## Phase 02C.4.1 Matter Management API

Implemented Matter create/list/detail/update/soft-delete/restore/timeline APIs with Personal
Workspace and Team Workspace tenant validation. Matter updates require base revision, stale writes
return 409, and mutations use the existing EntityRevision/operation/idempotency/ActivityLog
transaction pattern. Personal Matters remain private; Team Matter reads require Matter ownership
or active MatterCollaborator grant plus active Team membership.

PostgreSQL 19.0 verification passed 5 focused Matter tests and 100 full backend tests (one
non-failing Starlette/httpx warning). `pip check`, `compileall`, Alembic head/check/current,
OpenAPI, and health smoke passed. No migration was required; head remains `c6d3f1a2b8e4`.

The Matter implementation does not add collaborator write administration or a fixed Matter
category vocabulary. Task and FollowUp remain outside scope. The test container/network were
removed and the local secret preserved. See [the Phase 02C.4.1 report](./reports/PHASE_02C_4_1_REPORT.md).
Stop here and await external audit before Task or FollowUp implementation.

## Phase 02C.4.2 Task Management API

Implemented Task create/list/detail/update/soft-delete/restore APIs tied to parent Matters.
Task mutations use owner-authorized Matter checks, existing revision/idempotency/ActivityLog
infrastructure, and full delete/restore snapshots. Personal assignees are owner-only or null;
Team assignees must be active members of the same workspace. Collaborators retain read access.

PostgreSQL 19.0 verification passed 3 focused Task tests and 103 full backend tests (one or more
non-failing deprecation warnings). `pip check`, `compileall`, Alembic head/check/current,
OpenAPI, and health smoke passed. No migration was required; head remains `c6d3f1a2b8e4`.
Matter progress is derived from non-deleted Tasks, with completed and pending counts and percentage.

The test container/network were removed, port 5433 is not listening, and the local secret remains
preserved. FollowUp, evidence, approval, notifications, sync, and collaborator write policy remain
outside scope. See [the Phase 02C.4.2 report](./reports/PHASE_02C_4_2_REPORT.md). Stop here and
await external audit before FollowUp implementation.

## Phase 02C.4.3 FollowUp Management API

Implemented FollowUp create/list/detail/update/soft-delete/restore APIs linked to one Matter and
an optional same-Matter Task. FollowUp owner defaults to the Matter owner; arbitrary reassignment
is not implemented. Rescheduling preserves `previous_due_at`; completion sets UTC `completed_at`,
and reopening/status changes clear it according to the implemented status semantics.

PostgreSQL 19.0 verification passed 3 focused FollowUp tests and 106 full backend tests (three
non-failing deprecation warnings). `pip check`, `compileall`, Alembic head/check/current,
OpenAPI, and health smoke passed. No migration was required; head remains `c6d3f1a2b8e4`.

Overdue/upcoming values are derived from UTC due date and active status; no persisted overdue
status is added. Soft-deleted FollowUps are excluded from normal reads. The test container/network
were removed and the local secret preserved. See
[the Phase 02C.4.3 report](./reports/PHASE_02C_4_3_REPORT.md). Stop here and await external audit
before Android or notification implementation.

## Phase 02D.1 Android foundation and workspace integration

The canonical `android/app` Java/XML application now includes login, session restore, encrypted
token storage, Retrofit/OkHttp auth and workspace endpoints, Room cached user/workspaces,
offline read fallback, LiveData MVVM, dashboard/workspace/profile navigation, and Indonesian
Material UI. Unit tests passed 8 cases; connected-device instrumented tests passed 4 cases on
TECNO KM7 Android 15. `gradlew clean test assembleDebug` and `connectedDebugAndroidTest` passed.
The debug APK is `android/app/build/outputs/apk/debug/app-debug.apk` (8,532,190 bytes).

Real HTTP smoke evidence used a test FastAPI/PostgreSQL environment: login 200, `/auth/me` 200,
workspace list 1 item, liveness/readiness 200, logout 204. The test server/container was stopped
and removed; no credential or token was stored in source or reports.

Matter, Task, and FollowUp Android UI, outbox, WorkManager sync, conflict UI, and AdMob remain
outside this phase. See [the Phase 02D.1 report](./reports/PHASE_02D_1_REPORT.md).

## Phase 02D.2 Android Matter Management UI

The reconciled canonical `android/app` Java/XML application implements the Matter Management UI:
Matter List with pull-to-refresh, status/priority/category/search filtering, Room offline caching,
Create Matter form with backend validation and timezone-aware due dates, Matter Detail view with real
progress percentage, Edit Matter form with `base_revision` concurrency check and conflict handling,
soft delete with confirmation, restore functionality, and read-only Matter Timeline.

Room version 2 migration (`MIGRATION_1_2`) added `cached_matters` table with workspace isolation,
preserving existing User and Workspace data. Unit tests passed 13 test cases, including MockWebServer Matter/API and 409 conflict tests;
instrumented tests passed 9 test cases on TECNO KM7 Android 15 (including Room migration 1->2).
`gradlew clean test assembleDebug` and `connectedDebugAndroidTest` passed.
The debug APK is `android/app/build/outputs/apk/debug/app-debug.apk` (8,586,705 bytes).

Task UI, FollowUp UI, offline mutation outbox, WorkManager sync, notifications, and AdMob remain outside
this phase. See [the Phase 02D.2 report](./reports/PHASE_02D_2_REPORT.md).

## Phase 02D.2.1 Room Migration Safety & Matter Integration Hardening

Corrective hardening phase completed:
1. Removed all destructive Room migration fallback configuration from `TuntasDatabase.java` to prevent user data loss.
2. Verified Room migration 1 → 2 and added missing-migration safety test proving Room fails safely with `IllegalStateException` when a migration route is missing without wiping database files.
3. Enforced strict workspace isolation in Room DAOs (`observeByWorkspaceAndId`) and verified with instrumented workspace isolation tests.
4. Strengthened MockWebServer network error tests (401, 403, 404, 409, 422, 5xx, timeout, concurrent refresh).
5. Prefilled and validated Owner UUID on Matter creation based on workspace type.
6. Verified TokenVault backup rules (`data_extraction_rules.xml` excludes secure session and database files from cloud backup and device transfer).

Unit tests passed 13 test cases; instrumented tests passed 9 test cases on TECNO KM7 Android 15.
The debug APK is `android/app/build/outputs/apk/debug/app-debug.apk` (8,586,705 bytes).
See [the Phase 02D.2.1 report](./reports/PHASE_02D_2_1_REPORT.md).

## Phase 02D.3 Task and FollowUp Android UI

The canonical Java/XML Android application now integrates Task and FollowUp management in Matter Detail.
Task/FollowUp Retrofit endpoints, cache entities/DAOs/repositories, create/detail/edit/delete/restore
flows and Room version 3 migration (`MIGRATION_2_3`) are implemented.

Final verification:
- 23 unit tests passed.
- 13 TECNO KM7 connected instrumented tests passed.
- 6 focused PostgreSQL Task/FollowUp backend tests passed.
- 106 full backend tests passed.
- Clean APK build succeeded: `android/app/build/outputs/apk/debug/app-debug.apk`, 8,651,750 bytes.
- PostgreSQL 19.0 and Alembic head `c6d3f1a2b8e4` verified; Alembic check found no drift.

No offline mutation outbox or WorkManager sync was added. Direct credentialed Task/FollowUp mutation
from TECNO was not performed. See [the Phase 02D.3 report](./reports/PHASE_02D_3_REPORT.md).
## Phase 02D.4 Account Registration and Invitation Administration

Implemented public account registration and delegated invitation workflows:
- Public registration OTP challenge and PERSONAL account/Personal Workspace provisioning.
- SUPER_ADMIN/SPV/Staff role mapping with no new client-controlled global role.
- SPV invitations and scoped Staff invitations.
- Existing-account and new-account invitation acceptance.
- Migration `2d4f9a1c7e83` with registration OTP and invitation tables.
- SMTP abstraction with fail-closed unavailable-provider behavior.
- Android registration link/form and Super Admin/SPV personnel management UI.

Verification:
- 109 backend tests passed.
- 26 Android unit tests passed.
- 15 TECNO KM7 connected instrumented tests passed.
- `pip check`, compileall and Alembic no-drift/head/current passed.
- Debug APK 8,673,890 bytes.

Real SMTP delivery and direct credentialed Android registration/invitation mutation are not claimed.
No outbox, WorkManager, notifications, evidence or AdMob was added.
Stop here and await external audit before Phase 02D.5.

## Phase 02D.4.1 OTP Security and Invitation Acceptance Hardening

Implemented OTP HMAC-SHA-256 verifier binding, purpose separation, persistent hashed
identifier limits, invitation verification grants, and the Android invitation acceptance activity.

Verification in this session:
- 15 backend unit tests passed.
- Android `testDebugUnitTest` passed.
- Android debug APK assembled successfully.
- Alembic revision graph resolved head `a1b2c3d4e5f6`.

PostgreSQL integration, real SMTP, and TECNO connected tests were not available. See
[the Phase 02D.4.1 report](./reports/PHASE_02D_4_1_REPORT.md).

## Phase 02D.4.2 Four-Level Organization Hierarchy

Owner self-registration, organization membership positions, reporting relationships, and
OWNER → MANAGER → SPV → STAFF invitation authorization have been implemented with backward-compatible
legacy membership handling. Alembic head is `b2c3d4e5f6a7`.

Available verification: backend unit suite passed 15 tests; Android unit tests passed; Android APK
assembled successfully. PostgreSQL integration and TECNO connected tests remain unavailable.
See [the Phase 02D.4.2 report](./reports/PHASE_02D_4_2_REPORT.md).

## Phase 02D.5 Offline Mutation Synchronization — IN PROGRESS / BLOCKED

Implemented: Room v7 durable outbox and resolution intent; optimistic Matter, Task, and FollowUp
create/update/delete/restore; authenticated dependency-ordered WorkManager replay; server ID
mapping, typed acknowledgement validation, retry/backoff/auth recovery, tombstones, conflict
persistence, authorized resolution APIs, audit events, and Java/XML conflict list/detail actions.
The backend conflict migration is `c3e4f5a6b7c8`; the original conflicting operation remains
`CONFLICTED` while resolution uses a separate audited state.

Verification executed:

- Backend unit + PostgreSQL integration: **117 passed, 0 failed, 0 skipped**.
- Backend unit tests: **18 passed, 0 failed**.
- PostgreSQL 19 integration tests: **99 passed, 0 failed, 0 skipped**.
- Alembic `current`: `c3e4f5a6b7c8 (head)`; `alembic check`: no new upgrade operations.
- Backend `pip check` and `compileall`: passed.
- Android `clean test assembleDebug`: passed; **32 unit tests passed, 0 failed, 0 skipped**.
- `compileDebugAndroidTestJavaWithJavac`: passed; instrumented test sources compiled.
- Stale-lease processing recovery and concurrent claim protection were corrected and covered by
  new connected Room assertions; these assertions require a device/emulator for execution.
- `connectedDebugAndroidTest`: **27 passed, 0 failed, 0 skipped** on TECNO KM7, Android 15 (API 35).
- Physical login and live offline Matter/Room state were verified on TECNO.
- Physical offline create submission and server synchronization: BLOCKED at stable UI automation.
- WorkManager runtime 429/500/timeout/reset/process interruption/concurrency: not executed.
- Docker/PostgreSQL and backend test environment were recovered and then cleaned up.

### Phase 02D.5-A runtime acceptance — 2026-12-02

The acceptance audit and regression commands are recorded in
[`PHASE_02D_5A_WORKMANAGER_RUNTIME_REPORT.md`](./reports/PHASE_02D_5A_WORKMANAGER_RUNTIME_REPORT.md).
The fresh clean Android run passed 32 JVM tests, built the debug APK, and compiled instrumented
sources. `connectedDebugAndroidTest` passed 27 tests on TECNO KM7 (Android 15/API 35), including
in-memory Room lease, atomic-claim, account-scoping, and dependency tests. These are not
WorkManager runtime results.

The controlled backend/database and Android WorkManager test support were unavailable in this
run. Network/HTTP retry, worker interruption/recovery, WorkManager concurrency, in-flight account
switching, live authentication recovery, and server-side idempotency remain **BLOCKED**. The
audit also records an unverified risk that an interrupted operation may remain `PROCESSING`
after a worker rerun before lease expiry. No confirmed defect was reproduced and no production
behavior or schema was changed in the Phase 02D.5-A run. Phase 02D.5 stayed
**IN PROGRESS / BLOCKED — NOT COMPLETE**. The later A.1 follow-up is recorded below.
Phase 02D.5-B and Phase 02D.6 have not started.

The connected token-vault test was found to have used the target app context and cleared its
encrypted session preferences. It now redirects to a test-only preferences filename; no
credentials were read. Any session stored in those preferences was not recoverable by the test
and may require a device login.

### Phase 02D.5-A.1 lease recovery investigation — 2026-12-02

The follow-up report is
[`PHASE_02D_5A_1_RECOVERY_SCHEDULING_REPORT.md`](./reports/PHASE_02D_5A_1_RECOVERY_SCHEDULING_REPORT.md).
Static tracing identified the path where an early worker rerun or account switch can leave an
active `PROCESSING` lease without a future wake-up. It was not runtime-reproduced and is not
recorded as a confirmed defect. A minimal account-scoped delayed-rescheduling safeguard was
implemented without changing the lease, retry policy, account gate, or idempotency behavior.

The Android unit suite passed 32/32, the runtime-test sources compiled with
`-PincludeSyncRuntimeAcceptance=true`, the debug APK built, and the final existing TECNO connected
suite passed 27/27. The two new WorkManager tests were not executed: the isolated AVD stayed
offline, and the TECNO device was not used for tests that touch the application WorkManager or
outbox. HTTP/backend state and process-stop/restart evidence are absent. Phase 02D.5 and
Phase 02D.5-A remain **IN PROGRESS / BLOCKED — NOT COMPLETE**; Phase 02D.5-B and Phase 02D.6
have not started.

The debug APK size, UTC timestamp, and SHA-256 are in
[`PHASE_02D_5_FINAL_REPORT.md`](./reports/PHASE_02D_5_FINAL_REPORT.md). Phase 02D.5 remains open:
WorkManager-specific retry/interruption/concurrency, dependency and account/membership race
scenarios, and credentialed offline/online end-to-end verification still need execution. Phase
02D.6 has not started.

### Phase 02D.5-A.2 runtime environment and execution — 2026-12-02

The AVD `TuntasRuntime021A1` was booted (Android API 37, `sys.boot_completed=1`), ADB became
online, and the current debug APK was installed on the AVD. Android JVM tests passed 32/32;
debug build and gated instrumented-source compilation succeeded. The A.1 WorkManager test class
was not executed: it reads the target app's normal `tuntas_local_cache` database rather than a
test-only Room database, and no isolated HTTP/backend harness is available.

The connected regression attempt unexpectedly selected both TECNO KM7 and the AVD despite a
serial property. Its saved TECNO XML shows 27/27 existing tests, but this was outside the
requested device boundary; Gradle may have installed APKs and launched the target app there.
No before/after app-data snapshot exists, so this run cannot prove that the physical app's
session/database remained unchanged. No further direct ADB commands were issued to TECNO. No
WorkManager result XML, HTTP request count, or server mutation evidence exists.
See [`PHASE_02D_5A_2_WORKMANAGER_RUNTIME_EXECUTION_REPORT.md`](./reports/PHASE_02D_5A_2_WORKMANAGER_RUNTIME_EXECUTION_REPORT.md).

Phase 02D.5 and Phase 02D.5-A remain **IN PROGRESS / BLOCKED — NOT COMPLETE**. Phase 02D.5-B
and Phase 02D.6 have not started.

### Phase 02D.5-A.3 isolated WorkManager test harness — 2026-12-02

Implemented a test-only Room database (`tuntas_sync_runtime_test`), test-package preferences and
synthetic session, loopback-only MockWebServer dependency/recorder, WorkManager `WorkerFactory`
injection, and prepared A–I instrumentation cases. The production Worker remains the code under
test. Android JVM tests executed: **32 passed**. Debug APK build, gated instrumentation source
compilation, instrumentation APK packaging, and managed-device task registration/dry-run all
succeeded.

No instrumented preflight or A–I case was executed. The managed device was not booted in A.3;
there is no current device inventory, WorkInfo/outbox runtime observation, HTTP request or
mutation count, or production idempotency evidence. Static isolation checks and runtime guards
are implemented but have not yet been observed on-device. Verdict: **BLOCKED**. See
[`PHASE_02D_5A_3_ISOLATED_TEST_HARNESS_REPORT.md`](./reports/PHASE_02D_5A_3_ISOLATED_TEST_HARNESS_REPORT.md).

Phase 02D.5 remains **IN PROGRESS / BLOCKED — NOT COMPLETE**; A.1 and A.2 remain blocked.
Phase 02D.5-B and Phase 02D.6 have not started.

### Phase 02D.5-A.4 isolated runtime preflight — 2026-12-02

Added a dedicated preflight instrumentation class, test-only WorkerFactory database-name guard,
and Gradle runner class filter. Instrumentation Java compilation and test APK packaging succeeded.
The managed-device dry run showed the `tuntasManagedRuntime021A1` setup/test tasks only, with no
connected-device task. The first managed execution selected and ran only
`SyncRuntimeIsolationPreflightInstrumentedTest.verifiesIsolationBoundariesWithoutRunningWork`,
but failed before its test body: the instrumentation package lacked its data directory, so Room
could not create/open `tuntas_sync_runtime_test`. The test-only directory-creation fix compiled;
the second managed attempt failed to install the debug APK because the package service returned
`Broken pipe (32)`, and no test ran on that attempt. A–I were not selected or executed.

The preflight is **BLOCKED — NOT PASS**. Runtime session/preferences, WorkerFactory acceptance and
rejection, MockWebServer loopback/request count, outbox query, and cleanup remain unverified.
No WorkManager worker or backend request was executed. See
[`PHASE_02D_5A_4_ISOLATION_PREFLIGHT_REPORT.md`](./reports/PHASE_02D_5A_4_ISOLATION_PREFLIGHT_REPORT.md)
and the retained XML/logcat evidence under
[`evidence/phase_02d_5a_4/`](./reports/evidence/phase_02d_5a_4/).

### Phase 02D.5-A.4-R1 focused preflight recovery — 2026-12-02

The test-only Room fixture now creates and validates only the instrumentation package's
`databases` directory before Room opens `tuntas_sync_runtime_test`; no production database
fallback exists. Instrumentation compilation and APK packaging succeeded. The managed-device
dry-run selected only `tuntasManagedRuntime021A1` and the exact preflight class; no connected
task was present. A normal repeat was Gradle `UP-TO-DATE`, so it did not run. The single forced
run attempted installation on the managed device and failed with
`Failure calling service package: Broken pipe (32)`. The Gradle HTML summary contains 0 tests,
and no R1 XML was produced. Gradle's `BUILD SUCCESSFUL`/exit code 0 does not establish a test
pass. The underlying cause of the package-service pipe failure remains undetermined.

The preflight method and all runtime isolation assertions remain **NOT EXECUTED**. No A-I case,
WorkManager worker, backend request, connected test, or physical-device ADB command was run.
R1 verdict: **BLOCKED — NOT PASS**. See
[`PHASE_02D_5A_4R1_PREFLIGHT_RECOVERY_REPORT.md`](./reports/PHASE_02D_5A_4R1_PREFLIGHT_RECOVERY_REPORT.md)
and
[`evidence/phase_02d_5a_4r1/`](./reports/evidence/phase_02d_5a_4r1/).

Phase 02D.5 and Phase 02D.5-A remain **IN PROGRESS / BLOCKED — NOT COMPLETE**. Phase 02D.5-B
and Phase 02D.6 have not started.

### Phase 02D.5-A.4-R2 managed-device forensic audit — 2026-12-02

The read-only audit found that the first post-fix R1 managed run did boot the API 37 emulator:
the log records `sys.boot_completed=1` and PackageManager ready. Later, Binder calls report a
dead/dying target, a `system_server` process is recorded as exiting with status 0, and zygote
restart/teardown events appear shortly before `AdbApkInstaller` reports
`Failure calling service package: Broken pipe (32)`. This makes guest framework/package-service
loss the **probable immediate mechanism**, but the reason for the process exit and the cause of
the failures in other attempts remain **undetermined**. It is not evidence that attachment
retries caused the broken pipe.

The same log reports host available RAM of 7,930 MiB against the emulator's suggested 16,384 MiB
minimum; disk and hypervisor checks passed. Guest memory diagnostics show low Normal-zone free
memory but substantial free swap and no recorded OOM kill. Resource pressure is a risk indicator,
not a confirmed cause. Gradle's managed-device ADB helper also discovered the connected TECNO
serial, although the worker arguments selected only `emulator-5554`; no R1 install/test targeting
TECNO is evidenced. Earlier A.2 connected-test evidence on TECNO remains a separate known
isolation incident.

No Gradle, ADB, emulator, installation, or runtime-test command was run during R2. No source,
build configuration, or physical device was changed or accessed in this audit. No retry is
recommended until a future, explicitly approved diagnostic run can capture full guest
system-server/logcat and emulator/host resource/process evidence in an ADB-isolated environment.
See
[`PHASE_02D_5A_4R2_MANAGED_DEVICE_FORENSIC_AUDIT.md`](./reports/PHASE_02D_5A_4R2_MANAGED_DEVICE_FORENSIC_AUDIT.md).

**A.4-R2 verdict: FORENSIC AUDIT COMPLETE; runtime preflight remains BLOCKED — NOT PASS.**
Phase 02D.5 remains **IN PROGRESS / BLOCKED — NOT COMPLETE**. Phase 02D.5-B and Phase 02D.6
have not started.

### Phase 02D.5-A ADB isolation and managed-emulator readiness — 2026-12-02

Preparation documentation is complete; no ADB, Gradle, emulator, installation, or runtime-test
command was executed. The recommended isolation is to disconnect physical USB devices and
wireless debugging, verify the ADB device list, and require the managed worker to select only
`emulator-5554`. Project inspection found an explicit managed-device task and preflight class
filter, but no source-level block on manually invoking connected-test tasks. No separate ADB
server port is configured, and AGP's support for a custom server remains unverified.

R1 resource evidence remains a warning, not a proven cause: host available RAM was below the
emulator suggestion, guest Normal-zone free memory was near its low watermark, and no OOM kill
was recorded. The report defines resource gates and a diagnostic capture plan; current device
visibility and host resources were not checked. Therefore the environment is **NOT READY TO
RUN** until the checklist passes. Preparation is **READY FOR APPROVAL** of a future diagnostic
attempt only. See
[`PHASE_02D_5A_ADB_ISOLATION_READINESS.md`](./reports/PHASE_02D_5A_ADB_ISOLATION_READINESS.md).

Phase 02D.5 remains **IN PROGRESS / BLOCKED — NOT COMPLETE**. Phase 02D.5-B and Phase 02D.6
remain **NOT STARTED**.

### Phase 02D.5-A.5 diagnostic collector sequencing correction — 2026-12-02

Corrected the ADB readiness procedure: the earlier sequence invoked `adb -s emulator-5554
wait-for-device` before Gradle could start the managed emulator, risking an unbounded wait and
missing guest logs until ADB became available. The revised host watcher starts before Gradle,
polls `adb devices -l` with bounded ADB client calls, and starts `logcat -b all -v monotonic`
only when the exact managed serial reports state `device`. It records ADB stdout/stderr and
failures, host UTC/guest uptime anchors, first-visible time, boot completion, and PackageManager
probe availability; logs before ADB readiness are explicitly not claimed. A stop marker ends
the guest and host sampling loops after the attempt.

This was a documentation/procedure-only correction. No ADB, Gradle, emulator, install, or runtime
test command was executed, and no physical device or production file was accessed or changed.
The procedure is **READY FOR APPROVAL only**; the environment remains **NOT READY TO RUN**
until the existing isolation and resource checklist is verified. See
[`PHASE_02D_5A_5_REPORT.md`](./reports/PHASE_02D_5A_5_REPORT.md) and the updated
[`PHASE_02D_5A_ADB_ISOLATION_READINESS.md`](./reports/PHASE_02D_5A_ADB_ISOLATION_READINESS.md).

Phase 02D.5 remains **IN PROGRESS / BLOCKED — NOT COMPLETE**. Phase 02D.5-B and Phase 02D.6
remain **NOT STARTED**.

### Phase 02D.5-A.6 final environment readiness gate — 2026-12-03

The permitted ADB inventory returned only `List of devices attached`; no physical or
unidentified device was listed online, and no serial-specific command was sent. The read-only
host resource snapshot found 7,931 MiB total RAM, 1,233 MiB available RAM, 14,993 MiB committed,
and a 22,445 MiB commit limit. C: had 106.09 GiB free; the SDK and project are also on C:.
Available memory is below the required 16,384 MiB target, so the environment is **NOT READY**.

Read-only inspection confirmed `tuntasManagedRuntime021A1`, Pixel 2, API 37, Google APIs
x86_64, with no change from the A.5 managed-device configuration. The requested Gradle dry-run
printed the exact preflight class filter and included the managed setup/test tasks; no
connected-device task appeared, and all tasks were `SKIPPED`. The `BUILD SUCCESSFUL` dry-run is
not runtime evidence. A.5 collector procedures were reviewed but not executed; no emulator was
started, APK installed, or test run.

No retry is authorized or recommended at this resource level. See
[`PHASE_02D_5A_6_READINESS_GATE_REPORT.md`](./reports/PHASE_02D_5A_6_READINESS_GATE_REPORT.md).
Phase 02D.5 remains **IN PROGRESS / BLOCKED — NOT COMPLETE**. Phase 02D.5-B and Phase 02D.6
remain **NOT STARTED**.

### Phase 02D.5-A.7 physical-device harness preparation — 2026-12-03

Prepared a separate TECNO KM7 / Android 15 (API 35) isolation preflight, a test-only Gradle
runner class filter, additional loopback HTTP response fixtures, and a fail-closed explicitly
serial-targeted PowerShell runner. The test validates device identity before opening its named
instrumentation-only Room database or preferences, rejects the production database name in its
WorkerFactory, and asserts zero outbox rows and HTTP mutations. The script requires a supplied
serial and ADB path, a one-device USB inventory, and `-ConfirmOwnerApprovedPreflight` before
installation or instrumentation. It uses no connected/managed Gradle task or automatic fallback.

The Android JVM suite was actually executed and passed **32/32**. The debug APK and instrumentation
APK were built; the gated Android test sources compiled with the exact physical preflight class
filter. These results prove buildability only. The script was syntax-parsed but not executed.
No ADB/emulator command, physical-device access, APK install, connected test, instrumentation,
WorkManager job, backend request, or A–I scenario occurred. The current device/resource state was
not rechecked; A.6's available RAM measurement remains below its 16,384 MiB target. See
[`PHASE_02D_5A_7_PHYSICAL_DEVICE_HARNESS_REPORT.md`](./reports/PHASE_02D_5A_7_PHYSICAL_DEVICE_HARNESS_REPORT.md).

**A.7 verdict: PREPARATION COMPLETE — RUNTIME NOT EXECUTED.** The physical-device preflight
requires separate explicit owner approval. Phase 02D.5 remains **IN PROGRESS / BLOCKED — NOT
COMPLETE**; Phase 02D.5-B and Phase 02D.6 remain **NOT STARTED**.

### Phase 02D.5-A.8 physical-device preflight — 2026-12-03

The approved one-time preflight was stopped during the required source audit, before ADB
inventory. The existing PowerShell runner writes evidence to
`docs/reports/evidence/physical_sync_preflight/` rather than the A.8 evidence directory and
captures raw `adb devices -l` stdout, which would retain a full serial. The runner also does not
check Android release 15; the preflight test has no direct WorkManager-state observation.

No ADB, device property, host-resource, APK hash, install, instrumentation, or backend command was
run. No serial was collected, no evidence folder was created, and no device data was changed by
this task. The A.8 authorization was not exercised. See
[`PHASE_02D_5A_8_PHYSICAL_PREFLIGHT_REPORT.md`](./reports/PHASE_02D_5A_8_PHYSICAL_PREFLIGHT_REPORT.md).

**A.8 verdict: BLOCKED — PREFLIGHT NOT EXECUTED.** Do not invoke the current runner. Phase
02D.5 remains **IN PROGRESS / BLOCKED — NOT COMPLETE**; Phase 02D.5-B and Phase 02D.6 remain
**NOT STARTED**.

### Phase 02D.5-A.9 runner correction and static validation - 2026-12-03

Corrected the A.8 blockers without device access. The runner now uses the exact evidence root
`docs/reports/evidence/phase_02d_5a_8/` with a timestamped attempt child, rejects traversal and
external destinations, captures process output in memory, redacts all evidence and error text to
the deterministic alias `DEVICE-01`, and never persists raw `adb devices -l` output. It now reads
`ro.build.version.release` and validates Android 15 and API 35 independently, along with the
TECNO/KM7 and boot checks.

The physical preflight test now creates an isolated test-only WorkManager with an in-memory
WorkDatabase and the existing isolated WorkerFactory. It snapshots WorkManager state before and
after the test body, asserts zero total/unfinished/scheduled/running/recently-completed work and
zero created workers, and never calls the process-global WorkManager initializer or singleton.
The target manifest still contains the default WorkManager startup initializer, so process-wide
production WorkManager absence remains unverified; the fixture proves only that it does not query
or initialize the production singleton itself. The fixture compiled but was not executed.

Verification executed: PowerShell script tests **79 assertions, 0 failures, exit 0**; both
PowerShell scripts parsed with **0 errors**; Android JVM tests **32 passed, 0 failed, 0 errors,
0 skipped, exit 0**; gated instrumentation compilation and APK packaging both **BUILD SUCCESSFUL,
exit 0**. The packaged instrumentation APK is 929,063 bytes. No ADB, emulator, USB device, APK
installation, instrumentation, WorkManager/SyncWorker runtime, backend/PostgreSQL/session access,
application-data clear, uninstall, or A-I scenario was executed. The runner was not invoked, so
no A.9 attempt directory or runtime evidence exists. See
[`PHASE_02D_5A_9_RUNNER_CORRECTION_REPORT.md`](./reports/PHASE_02D_5A_9_RUNNER_CORRECTION_REPORT.md).

**A.9 verdict: CORRECTION AND STATIC VALIDATION PASS — PHYSICAL RUNTIME STILL BLOCKED.** Phase
02D.5 remains **IN PROGRESS / BLOCKED — NOT COMPLETE**; Phase 02D.5-A remains **BLOCKED**; Phase
02D.5-B and Phase 02D.6 remain **NOT STARTED**.

### Phase 02D.5-A.10 isolated runtime harness variant - 2026-12-03

Added a separately identified `syncRuntimeHarness` Android variant with application ID
`id.mfahmifauzy.tuntas.syncruntimeharness`, a dedicated no-op `SyncRuntimeHarnessApplication`, and
a harness-only manifest. Normal `debug`/`release` identities, the production application class,
and the production source manifest are unchanged. The harness manifest removes the production
launcher activity and **only** the `androidx.work.WorkManagerInitializer` metadata; the Startup
provider and the EmojiCompat, ProcessLifecycle, and ProfileInstaller initializers remain. The
harness build type is selected as the test target only with
`-PsyncRuntimeHarnessTestBuild=true`.

Added `SyncWorkScheduler` as the production scheduling boundary. `SyncScheduler` implements it, and
`SyncWorkerDependencies` exposes the interface. Test dependencies now require an explicit scheduler:
the harness/isolation tests use the non-production `SyncRuntimeTestScheduler`, while the existing
lease-recovery test explicitly uses production `SyncScheduler`. No production Application or
service-locator path initializes WorkManager directly; `WorkManager.getInstance` remains confined to
`SyncScheduler`.

`SyncRuntimeHarnessIsolationPreflightInstrumentedTest` verifies the harness package/application,
Startup metadata, isolated Room database (`tuntas_sync_runtime_test`), synthetic test session and
loopback HTTP harness, an explicit in-memory test WorkManager with the dedicated test
`WorkerFactory`, zero work/workers/scheduler calls, and absence of production Room, WorkManager, and
session storage. It does not call `WorkManager.getInstance()`, construct production `SyncScheduler`,
use `AppContainer` or `TokenVault`, or reference `TuntasApplication`.

Verification executed: harness static gate **85 assertions, 0 failures, exit 0**; existing A.9 gate
**79 assertions, 0 failures, exit 0**; four PowerShell scripts parsed with **0 errors**; Android JVM
tests **32 passed, 0 failed, 0 errors, 0 skipped, exit 0**; manifest tasks, production/harness Java
compilation, harness and production instrumentation compilation, and all three required APK builds
**BUILD SUCCESSFUL, exit 0**. Fresh artifacts: debug APK 9,066,021 bytes / SHA-256
`7E7374DAF68BDE2928C4FA5B78504A231146BB92869F81830BB3ACB74B3C42BD`; harness APK 9,066,161 bytes /
`FA58F6A7AA39438FE01D6414F840920522454C224D4D39744531D4D2B32D8145`; harness instrumentation APK
925,167 bytes / `F2E728E7CBE5D5DA4033581D61B3C9B8075A9473DBAD60A0FB0311D09D2567F7`. All use the
debug certificate SHA-256
`02808bd2c499789a9be8d8c8090ec1328320be1583491c4a62d4b0b9ee5d36e7`. No device verified these
artifacts.

No ADB, emulator, USB device, APK installation, instrumentation, WorkManager/SyncWorker runtime,
backend/PostgreSQL/session access, application-data clear, uninstall, or A-I scenario was executed.
The harness test has never run, so process-wide runtime WorkManager absence remains unverified. The
A.9 physical runner is still debug-targeted and cannot drive the harness. See
[`PHASE_02D_5A_10_HARNESS_ISOLATION_REPORT.md`](./reports/PHASE_02D_5A_10_HARNESS_ISOLATION_REPORT.md).

**A.10 verdict: BUILD-ONLY HARNESS ISOLATION PASS — PHYSICAL RUNTIME STILL BLOCKED.** Phase 02D.5
remains **IN PROGRESS / BLOCKED — NOT COMPLETE**; Phase 02D.5-A remains **BLOCKED**; Phase 02D.5-B
and Phase 02D.6 remain **NOT STARTED**.

### Phase 02D.5-A.11 harness-targeted runner correction - 2026-12-03

Added/reviewed the dedicated harness runner
`scripts/Invoke-SyncRuntimeHarnessPreflight.ps1` and its shared harness-only validator.
The runner explicitly targets `id.mfahmifauzy.tuntas.syncruntimeharness`, requires harness
application and instrumentation APK metadata, verifies the exact instrumentation runner and
target package, and keeps preflight and instrumentation in separate stages. Normal debug APK and
legacy physical test-class targets are rejected.

Static verification passed: harness runner **163 assertions, 0 failures**; harness isolation
**85 assertions, 0 failures**; existing A.9 common runner gate **79 assertions, 0 failures**.
Android JVM tests passed **32/32**, and fresh debug, harness, and harness instrumentation APKs
were assembled successfully.

Fresh signing certificate SHA-256 is
`02808bd2c499789a9be8d8c8090ec1328320be1583491c4a62d4b0b9ee5d36e7` for all three APKs.
Fresh APK hashes are debug
`7E7374DAF68BDE2928C4FA5B78504A231146BB92869F81830BB3ACB74B3C42BD`, harness
`FA58F6A7AA39438FE01D6414F840920522454C224D4D39744531D4D2B32D8145`, and harness instrumentation
`F2E728E7CBE5D5DA4033581D61B3C9B8075A9473DBAD60A0FB0311D09D2567F7`.

No ADB, USB inventory, physical device, managed/emulator task, APK installation,
instrumentation, WorkManager runtime, or backend operation was executed. Host readiness remains
unverified. The runner is **statically validated**, not a physical-runtime pass.

See
[`PHASE_02D_5A_11_HARNESS_RUNNER_CORRECTION_REPORT.md`](./reports/PHASE_02D_5A_11_HARNESS_RUNNER_CORRECTION_REPORT.md).

### Phase 02D.5-A.12 read-only physical harness preflight - 2026-12-03

The runner was corrected to discover and retain the device serial internally; it never requests
the serial from the owner. Harness runner static tests pass **167/167**.

Owner authorization was obtained. ADB 1.0.41 / 37.0.1-15733141 ran; `adb devices -l` returned
exit 0 and listed exactly one row, but no independent USB transport marker was present. The
preflight stopped as **BLOCKED - USB TRANSPORT UNVERIFIED** before `getprop`, APK installation,
instrumentation, or data modification.

Host readiness remains `UNVERIFIED`. The evidence attempt is
`docs/reports/evidence/phase_02d_5a_8/20261203T070311031Z/`.

See
[`PHASE_02D_5A_12_PHYSICAL_HARNESS_PREFLIGHT_REPORT.md`](./reports/PHASE_02D_5A_12_PHYSICAL_HARNESS_PREFLIGHT_REPORT.md).

### Lecturer demonstration readiness - 2026-12-03

The normal application remains the demonstration target. The normal debug APK assembled
successfully and the normal JVM suite passed 32/32. It is not yet physically device-tested.

Normal debug package: `id.mfahmifauzy.tuntas`

Normal debug APK: `android/app/build/outputs/apk/debug/app-debug.apk`

APK size: 9,066,021 bytes

APK SHA-256: `7E7374DAF68BDE2928C4FA5B78504A231146BB92869F81830BB3ACB74B3C42BD`

Signing certificate SHA-256:
`02808bd2c499789a9be8d8c8090ec1328320be1583491c4a62d4b0b9ee5d36e7`

See [`TUNTAS_DEMO_READINESS_REPORT.md`](./reports/TUNTAS_DEMO_READINESS_REPORT.md) and
[`TUNTAS_LECTURER_DEMO_PLAN.md`](./reports/TUNTAS_LECTURER_DEMO_PLAN.md).
The physical checklist remains PENDING because no owner-performed real-device PASS is available.
