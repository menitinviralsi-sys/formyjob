# TUNTAS Development Roadmap

The roadmap is a sequence of planned work and is not evidence of implementation completion.

1. Project Foundation
2. Product Validation & Scope Finalization
3. Database Engineering
4. Backend Foundation
5. Authentication & Authorization
6. Android Foundation
7. Dashboard & Navigation
8. Core Case Management
9. Task Management
10. Follow-up Management
11. Evidence Management
12. Approval & Collaboration
13. Personal & Team Workspace
14. Offline-first Synchronization
15. Notification & Reminder
16. Analytics & Reporting
17. AdMob App Open Ads
18. Security & Quality Assurance
19. Final Integration & Presentation Release

## Current execution checkpoint — 2026-12-04

### Phase 02E.1 — Private application repository preparation

Prepared `github-source-release/` as a curated source package for the existing private GitHub
repository. The package contains the canonical `android/`, `backend/`, `docs/`, `scripts/`, and
`database/` trees plus root policy files. Local environment files, Android machine configuration,
virtual environments, caches, build output, APKs, signing material, database dumps, raw device
evidence, the legacy root Android project, and the separate landing-page package are excluded.

Actual checks: backend unit tests **32/32 passed**, `compileall` and `pip check` passed, and the
single Alembic source head is `c3e4f5a6b7c8`; Android JVM tests **33/33 passed** with Java
compilation. No database, device, remote repository, cloud service, or deployment was modified.
Git and `.git` metadata are absent, so the existing private repository must be imported manually
through GitHub Desktop. Nothing was committed or pushed.

This is repository preparation, not an implementation roadmap advance. Phase 02D.5 remains
**IN PROGRESS / BLOCKED — NOT COMPLETE**. Phase 02D.5-B, Phase 02D.6, and later feature phases have
not started. See
[`PHASE_02E_1_REPOSITORY_PREPARATION_REPORT.md`](./reports/PHASE_02E_1_REPOSITORY_PREPARATION_REPORT.md).

### Phase 02D.5-A.14 — Free cloud staging preparation

Prepared, but did not deploy, the proposed Render Free + Supabase Free + Resend Free candidate
combination. Added backend TLS/CA and email-provider fail-fast configuration, a mocked Resend
HTTPS sender for both OTP purposes, and Android staging-only HTTPS/remote-host checks with
cleartext disabled. Backend unit tests passed **32/32**, Android JVM tests **33/33**,
`compileall` and the Alembic source-head check passed, and the staging URL/manifest checks passed.
No provider resources or secrets were created, and no staging APK was built.

PostgreSQL integration and migration round-trip checks are blocked because the Docker daemon is
unavailable. Deployment, real OTP, four-role, physical-device, and network-independence checks
remain untested. Supabase Free's lack of automatic backups and the unapproved compliant backup
runner block the required backup policy; Render trusted-proxy configuration for OTP IP rate limits
also requires verification. The Free-plan network-restriction control must be confirmed in an
actual project. Provider evaluation is non-binding and does not authorize provisioning. See
[`PHASE_02D_5A_14_FREE_CLOUD_DEPLOYMENT_REPORT.md`](./reports/PHASE_02D_5A_14_FREE_CLOUD_DEPLOYMENT_REPORT.md)
and D-034 in the decision log. No phase advanced; Phase 02D.5 remains
**IN PROGRESS / BLOCKED — NOT COMPLETE**.

### Remote staging preparation

Added fail-fast configuration support for a production-like `staging` environment: staging and
production require 32-character minimum JWT and OTP-verifier secrets, validation output hides
provided values, and SQL echo is disabled. Backend unit tests passed **23/23**, Python
`compileall` succeeded, and the source migration graph reports head `c3e4f5a6b7c8`.

The owner selected Render Free + Neon Free with a Rp0/month limit. Provisioning is **BLOCKED
BEFORE RESOURCE CREATION** because Neon Free has no IP allow rules/private networking and cannot
enforce backend-only database ingress; scheduled snapshots are also unavailable. Render Free
blocks outbound SMTP ports used by the current OTP flow. No account was accessed, no resource or
domain was created, and no secret or migration was applied. Existing Android build configuration
accepts a debug API URL through `TUNTAS_API_BASE_URL` and requires HTTPS for release, but a
staging APK was not built. No roadmap phase was advanced. See
[`TUNTAS_REMOTE_STAGING_DEPLOYMENT_REPORT.md`](./reports/TUNTAS_REMOTE_STAGING_DEPLOYMENT_REPORT.md).

### Direct TECNO device deployment and smoke test

The normal debug APK was built, verified, and installed in place using ADB's hardware selector
on the TECNO KM7 running Android 15/API 35. The installed package/version and APK identity were
verified. Launch, login-screen display, and registration-screen display were observed and captured;
Android JVM tests passed **33/33**. Authenticated screens, business workflows, role-chain behavior,
and synchronization remain **NOT TESTED**. Backend runtime and phone-to-backend connectivity are
**BLOCKED** by missing authorized local database/JWT/OTP configuration and the absent FastAPI
listener. See [`TUNTAS_DIRECT_DEVICE_E2E_REPORT.md`](./reports/TUNTAS_DIRECT_DEVICE_E2E_REPORT.md).
Phase 02D.5 remains **IN PROGRESS / BLOCKED — NOT COMPLETE**; no later phase was opened.

### Lecturer demo recovery — normal debug APK

Normal Java/XML `debug` build and signature verification passed; Android JVM tests passed
**33/33** and backend unit tests **18/18**. The APK is distributed at
`dist/lecturer-demo/TUNTAS-debug.apk`, with dynamic debug LAN URL configuration and a separate
HTTPS-only release URL. See
[`LECTURER_DEMO_RECOVERY_REPORT.md`](./reports/LECTURER_DEMO_RECOVERY_REPORT.md).

Backend remains **BLOCKED**: PostgreSQL service/listener exists, but an authorized application
database password/`DATABASE_URL` is missing. FastAPI startup failed before listen; localhost and
LAN health checks produced no HTTP response. No Alembic migration or database modification was
attempted. The Wi-Fi profile is Public and Windows Defender Firewall profiles were reported
Disabled; no firewall settings were changed. This checkpoint predates the direct device deployment
below; authenticated workflows and phone-to-backend connectivity remain **NOT TESTED**.
Phase 02D.5 remains **IN PROGRESS / BLOCKED — NOT COMPLETE**; no later phase was opened.

### Phase 02D.5-A.13 — normal lecturer demo execution

The normal debug JVM suite passed **32/32** and the requested normal debug APK build and V2
signature verification succeeded. APK identity and digest, backend check, and installation
blocker are recorded in
[`PHASE_02D_5A_13_LECTURER_DEMO_EXECUTION_REPORT.md`](./reports/PHASE_02D_5A_13_LECTURER_DEMO_EXECUTION_REPORT.md).
The configured backend health endpoints were unreachable from the laptop, and no valid demo
credentials were verified. At that checkpoint one authorized ADB entry lacked USB transport
metadata, so installation stopped before device-property reads. The later direct deployment above
supersedes that installation blocker; authenticated physical tests remain **NOT TESTED**. Manual
transfer steps and a 6-7 minute truthful demo script are available in the report. No roadmap phase
advanced; status remains **Phase 02D.5 IN PROGRESS / BLOCKED — NOT COMPLETE**.

### Role workflow recovery — 2026-12-03

The authorization audit corrected owner transfer to require the current workspace OWNER and
corrected new-account invitation acceptance to consume the already-verified OTP grant instead of
revalidating the OTP. Java/XML acceptance now sends the grant but not the OTP again. A complete
role-chain integration regression and direct owner-transfer denial regression were added.
Backend unit tests passed **18/18**, backend compileall passed, Android JVM tests passed **33/33**,
and the normal debug APK build succeeded. Seven PostgreSQL integration cases were skipped because
`TUNTAS_TEST_DATABASE_URL` is unset and the isolated test database port is unavailable. No role
accounts were provisioned. The APK was transferred by USB MTP, and the owner confirmed successful
installation and launch; this was not independently observed at that time. The later direct
deployment independently verified installation and captured the login and registration screens,
but no role workflow or backend connectivity was tested. Details are in
[`ROLE_WORKFLOW_PHYSICAL_TEST_REPORT.md`](./reports/ROLE_WORKFLOW_PHYSICAL_TEST_REPORT.md).
No phase advanced; Phase 02D.5 remains **IN PROGRESS / BLOCKED — NOT COMPLETE**.

Phases through 02D.4.2 are implemented with the limitations recorded in their reports. A
corrective integration batch made Android personnel access and invitation choices depend on the
server-returned organization position; see
`docs/reports/PHASE_02D_4_2_1_ORGANIZATION_PERMISSION_UI_REPORT.md`.

Phase 02D.5 remains IN PROGRESS / BLOCKED. Android has a Room v7 outbox, authenticated WorkManager replay,
retry/auth recovery, and conflict list/detail/resolution UI. Backend conflict persistence and
audited resolution use migration `c3e4f5a6b7c8`. The isolated PostgreSQL 19 regression suite passed
99 integration tests and the full backend suite passed 117 tests. Alembic upgrade/downgrade/re-upgrade
and drift check passed at the single head. Android 32 unit tests and 27 TECNO connected instrumented
tests passed. Physical login and live offline cache state passed. WorkManager runtime
race/recovery, complete offline Matter/Task/FollowUp E2E, parent-child/duplicate protection,
conflict resolution E2E, and the authenticated role-chain remain open.
See `docs/reports/PHASE_02D_5_FINAL_REPORT.md`. Evidence/approval, notifications, analytics,
AdMob, and system settings remain planned work; none are being dropped.

Phase 02D.5-A runtime acceptance was audited on 2026-12-02. A fresh Android clean run passed 32
JVM tests, built the debug APK, and compiled instrumented sources; 27 connected tests passed on
TECNO KM7 (Android 15/API 35). These connected checks cover Room/UI behavior and do not establish
WorkManager runtime acceptance. No isolated backend/test database was running, and the requested
HTTP retry, process interruption, live concurrency, account-switch, authentication-recovery, and
server idempotency scenarios remain BLOCKED. A potential lease-expiry rescheduling gap is
documented but not runtime-reproduced. See
`docs/reports/PHASE_02D_5A_WORKMANAGER_RUNTIME_REPORT.md`.

Phase 02D.5-A.1 added an account-scoped delayed wake-up for active `PROCESSING` leases and
recovery-before-account-guard handling. This is a conservative fix for a statically traced path,
not a runtime-confirmed defect. The new WorkManager tests compile but remain unexecuted because
the isolated AVD is offline; the final TECNO regression suite passed 27 tests with runtime-only
tests excluded. No backend or Room schema changes were made. See
`docs/reports/PHASE_02D_5A_1_RECOVERY_SCHEDULING_REPORT.md`.

Phase 02D.5-A.2 booted `TuntasRuntime021A1` (API 37), installed the debug APK on that AVD, passed
32 Android JVM tests, and compiled the gated A.1 instrumentation source. The WorkManager class
was not run because it uses the target app's production-named Room database and there is no
isolated observable HTTP/backend harness. A connected-suite attempt unexpectedly selected TECNO
as well as the AVD; Gradle may have installed APKs and launched the target app there. Its 27-test
XML is not accepted as proof of the required no-device-data-change condition. No request/mutation
counts or runtime WorkManager XML exist. See
`docs/reports/PHASE_02D_5A_2_WORKMANAGER_RUNTIME_EXECUTION_REPORT.md`.

Phase 02D.5-A.3 implemented a Worker dependency seam, test-only Room/preferences/session
fixtures, loopback MockWebServer with an idempotency recorder, WorkManager test initialization,
and prepared A–I cases. JVM tests passed 32/32; gated instrumentation sources compiled and the
test APK packaged. A single Gradle Managed Device task was registered and inspected with
`--dry-run`, but neither the device nor the isolation preflight was run. No A–I runtime,
request/mutation, or production backend evidence is claimed. Verdict remains **BLOCKED**; see
`docs/reports/PHASE_02D_5A_3_ISOLATED_TEST_HARNESS_REPORT.md`.

Phase 02D.5-A.4 added a separate isolation-preflight test and exact runner class filter. The
managed-device task graph was verified with no connected task. One preflight method executed but
failed before its test body because the instrumentation package data directory was absent, so the
test-only Room database could not be opened. A test-package directory fix compiled; the next
managed attempt failed installing the app APK (`package` service broken pipe) and did not execute
instrumentation. A–I were not run. Runtime isolation remains unverified; A.4 verdict:
**BLOCKED — NOT PASS**. See
`docs/reports/PHASE_02D_5A_4_ISOLATION_PREFLIGHT_REPORT.md` and the retained evidence under
`docs/reports/evidence/phase_02d_5a_4/`.

Phase 02D.5-A.4-R1 fixed and compiled the test-only instrumentation database-directory creation
and revalidated the managed-only task graph and exact class filter. The first post-fix run and
the final forced run both failed before instrumentation while installing the debug APK:
`Failure calling service package: Broken pipe (32)`. An intermediate invocation was
`UP-TO-DATE` and did not execute tests. The forced run generated an HTML summary with 0 tests and
no R1 XML; Gradle's successful build/exit status is not a runtime pass. Logs do not establish the
underlying cause of the package-service failure. Runtime isolation remains unverified; A.4-R1
verdict is **BLOCKED — NOT PASS**. See
`docs/reports/PHASE_02D_5A_4R1_PREFLIGHT_RECOVERY_REPORT.md` and
`docs/reports/evidence/phase_02d_5a_4r1/`.

Phase 02D.5-A.4-R2 was a read-only forensic audit; no runtime retry was performed. The R1 verbose
log shows the managed emulator booted (`sys.boot_completed=1`, PackageManager ready), followed
later by Binder/service failures, a `system_server` exit, zygote restart/teardown events, and the
package-service broken pipe during APK installation. Guest framework/package-service loss is a
**probable immediate mechanism**; the reason for the process exit and the causes of the other
attempts remain **undetermined**. Host RAM was below the emulator's suggested minimum, but no
OOM kill or causal link was found. Gradle's helper discovered a connected TECNO serial while the
instrumentation worker selected `emulator-5554`; no R1 install/test targeting TECNO is evidenced.
No retry is recommended until additional diagnostic evidence can be captured safely. See
`docs/reports/PHASE_02D_5A_4R2_MANAGED_DEVICE_FORENSIC_AUDIT.md`.

Phase 02D.5 remains **IN PROGRESS / BLOCKED — NOT COMPLETE**. Phase 02D.5-B and Phase 02D.6 have
not started.

Phase 02D.5-A ADB isolation/readiness preparation is documented in
`docs/reports/PHASE_02D_5A_ADB_ISOLATION_READINESS.md`. It recommends disconnecting physical and
wireless devices, verifying ADB visibility, and asserting the managed worker selects only
`emulator-5554`; a separate ADB server is not required for this method and its Gradle integration
remains unverified. Resource gates and a pre-start diagnostic capture plan are prepared. No ADB,
Gradle, emulator, install, or runtime-test command was executed, and the readiness checklist was
not run. The current environment is **NOT READY TO RUN** until the checklist passes; the plan is
**READY FOR APPROVAL** only.

Phase 02D.5 remains **IN PROGRESS / BLOCKED — NOT COMPLETE**. Phase 02D.5-B and Phase 02D.6 have
not started.

Phase 02D.5-A.5 corrected the diagnostic collector sequence in
`docs/reports/PHASE_02D_5A_ADB_ISOLATION_READINESS.md`: a host-side watcher now polls the ADB
device list before Gradle, waits only for `emulator-5554` to report `device`, then starts
monotonic guest logcat and host/guest time anchors. Bounded ADB calls, separate stdout/stderr,
explicit collector errors, readiness timestamps, and a stop marker are documented. The procedure
does not claim pre-ADB boot logging and records guest-logcat unavailability if the serial never
becomes online. This was documentation-only; no ADB, Gradle, emulator, install, or runtime-test
command ran. The environment is **NOT READY TO RUN** until the isolation/resource checklist
passes; the procedure is **READY FOR APPROVAL only**. See
`docs/reports/PHASE_02D_5A_5_REPORT.md`.

Phase 02D.5 remains **IN PROGRESS / BLOCKED — NOT COMPLETE**. Phase 02D.5-B and Phase 02D.6 have
not started.

Phase 02D.5-A.6 performed the final read-only readiness gate. `adb devices -l` listed no
devices. Host available RAM was 1,233 MiB versus the 16,384 MiB target, so the environment is
**NOT READY**. Configuration inspection confirmed the managed Pixel 2 / API 37 / Google APIs
x86_64 image tuple. The exact preflight filter was printed in a Gradle `--dry-run`; all tasks
were skipped and no connected-device task appeared. The A.5 collectors were reviewed, not
executed. No emulator, install, or runtime test was run. See
`docs/reports/PHASE_02D_5A_6_READINESS_GATE_REPORT.md`. Phase 02D.5 remains
**IN PROGRESS / BLOCKED — NOT COMPLETE**; Phase 02D.5-B and Phase 02D.6 remain **NOT STARTED**.

Phase 02D.5-A.7 prepared a separate physical TECNO KM7/API 35 preflight harness, loopback HTTP
fixtures, a physical-only class filter, and an explicitly targeted fail-closed PowerShell runner.
The unit suite was executed (32 passed); debug and instrumentation APKs were built, and gated
instrumentation sources compiled. The runner was syntax-parsed only. No ADB, device, install,
connected/managed task, instrumentation, WorkManager runtime, backend, or A–I execution occurred.
This is preparation evidence, not runtime acceptance. A.6's last available-RAM measurement was
below the 16,384 MiB target; resources were not rechecked. The next physical preflight requires
separate project-owner approval. See
`docs/reports/PHASE_02D_5A_7_PHYSICAL_DEVICE_HARNESS_REPORT.md`.

Phase 02D.5 remains **IN PROGRESS / BLOCKED — NOT COMPLETE**. Phase 02D.5-B and Phase 02D.6
remain **NOT STARTED**.

Phase 02D.5-A.8 was stopped before ADB inventory during the mandatory runner audit. The script's
evidence directory does not match the approved A.8 path and raw inventory capture would retain
the full device serial. It also lacks an Android release 15 check; the test does not directly
observe WorkManager state. No ADB/device/resource/APK/install/instrumentation/backend command was
run. No device was accessed or changed, and the one-time authorization was not exercised. See
`docs/reports/PHASE_02D_5A_8_PHYSICAL_PREFLIGHT_REPORT.md`.

Phase 02D.5-A.9 corrected those runner gates without device access. Evidence is now constrained
to `docs/reports/evidence/phase_02d_5a_8/`, all serial-bearing text is centrally redacted to
`DEVICE-01`, raw inventory is not persisted, and Android 15 release is validated independently
from API 35. The preflight test now observes an isolated in-memory WorkManager before and after
the test body, asserts zero work and zero created workers, and does not call the production
WorkManager initializer or singleton. The target manifest's default WorkManager startup
initializer remains a documented limitation: process-wide production WorkManager absence is not
proven. PowerShell tests passed 79/79; Android JVM tests passed 32/32; gated instrumentation
compilation and APK packaging succeeded. The runner was not invoked; no physical device, ADB,
installation, instrumentation, WorkManager runtime, backend, or A–I evidence exists. See
`docs/reports/PHASE_02D_5A_9_RUNNER_CORRECTION_REPORT.md`.

Phase 02D.5 remains **IN PROGRESS / BLOCKED — NOT COMPLETE**. Phase 02D.5-A remains **BLOCKED**;
Phase 02D.5-B and Phase 02D.6 remain **NOT STARTED**.

Phase 02D.5-A.11 audited and statically validated a dedicated
`syncRuntimeHarness` physical-runner path
(`scripts/Invoke-SyncRuntimeHarnessPreflight.ps1`). It pins the harness application and
instrumentation IDs, exact instrumentation runner/test class, canonical fresh APK paths,
certificate, merged manifests, and stage separation. It rejects normal debug identities and has no
destructive or fallback command path. Harness runner tests passed 163/163, harness isolation tests
85/85, and the existing A.9 gate passed 79/79. Android JVM tests passed 32/32; fresh debug,
harness, and harness instrumentation APK builds succeeded. No ADB or device task was executed.
The runner may be considered eligible for a separate future owner-authorized physical preflight
only after the real device/resource gate passes; A.11 itself does not authorize it.

See `docs/reports/PHASE_02D_5A_11_HARNESS_RUNNER_CORRECTION_REPORT.md`.

Phase 02D.5 remains **IN PROGRESS / BLOCKED — NOT COMPLETE**. Phase 02D.5-A remains **BLOCKED**;
Phase 02D.5-B and Phase 02D.6 remain **NOT STARTED**.

Phase 02D.5-A.12 corrected the harness runner to discover the connected serial internally; static
tests passed 167/167 and the runner never requests the serial. The owner-authorized read-only
preflight used ADB 1.0.41 and `adb devices -l`, exit 0, but the one listed device lacked an
independently recognizable USB transport marker. The result is
**BLOCKED - USB TRANSPORT UNVERIFIED**. No device properties, APK install, instrumentation,
WorkManager runtime, or data modification occurred.

See `docs/reports/PHASE_02D_5A_12_PHYSICAL_HARNESS_PREFLIGHT_REPORT.md`.

For lecturer demonstration recovery, normal application preparation takes priority over
further A.12 work. The normal debug APK assembled successfully and 32 JVM tests passed.
The demo plan and real-device checklist are at
`docs/reports/TUNTAS_LECTURER_DEMO_PLAN.md`; the source/build readiness audit is at
`docs/reports/TUNTAS_DEMO_READINESS_REPORT.md`. Physical PASS/FAIL/BLOCKED rows remain pending
owner testing.

Phase 02D.5-A.10 added a separate build-only `syncRuntimeHarness` Android variant with application
ID `id.mfahmifauzy.tuntas.syncruntimeharness`, a dedicated no-op application, and a harness-only
manifest that removes the launcher activity and only the WorkManager Startup metadata. Normal
debug/release identities and the production application manifest remain unchanged. A
`SyncWorkScheduler` boundary keeps production scheduling in `SyncScheduler` while allowing the
harness tests to supply a non-production scheduler. The harness preflight test covers package and
application identity, Startup metadata, isolated Room/session/HTTP, explicit in-memory WorkManager,
zero work/workers/scheduler calls, and absence of production storage. The harness static gate passed
85/85 assertions; the A.9 gate passed 79/79; Android JVM tests passed 32/32; manifest, compilation,
and APK packaging tasks succeeded for debug, harness, and harness instrumentation. Fresh artifacts
are the debug APK (9,066,021 bytes, SHA-256 `7E7374DAF68BDE2928C4FA5B78504A231146BB92869F81830BB3ACB74B3C42BD`),
harness APK (9,066,161 bytes, `FA58F6A7AA39438FE01D6414F840920522454C224D4D39744531D4D2B32D8145`),
and harness instrumentation APK (925,167 bytes, `F2E728E7CBE5D5DA4033581D61B3C9B8075A9473DBAD60A0FB0311D09D2567F7`).
The harness test has not executed, process-wide runtime WorkManager absence is unverified, and the
existing physical runner is still debug-targeted. See
`docs/reports/PHASE_02D_5A_10_HARNESS_ISOLATION_REPORT.md`.

Phase 02D.5 remains **IN PROGRESS / BLOCKED — NOT COMPLETE**. Phase 02D.5-A remains **BLOCKED**;
Phase 02D.5-B and Phase 02D.6 remain **NOT STARTED**.

Continue within the explicitly approved Master Execution Prompt. Do not mark a roadmap phase
complete without its implementation and verification evidence; preserve the remaining roadmap
items and their documented dependencies.

Phase 00.3 Android Java/XML foundation is implemented and audited. It must not be rebuilt during later phases.

For MVP, minimal Team Workspace access is required:

- Display available Team Workspaces.
- Switch the active workspace context.
- Verify membership before team matter access.
- Create and participate in team matters only through backend-authorized membership.

MVP workspace creation is owner self-registration. The authenticated account becomes OWNER and
cannot choose another owner or elevate its global role. Membership provisioning and invitations
remain controlled:

- SUPER_ADMIN, scoped ADMIN, and authorized workspace administrators act only within their
  backend-validated scope.
- OWNER → MANAGER → SPV → STAFF invitation permissions are enforced by the backend.
- Invitation links/codes and public workspace discovery remain deferred.

Self-service Team Workspace creation is implemented under D-026; self-service invitations and
public discovery remain deferred.

## Dependency-aware implementation order

The original numbered roadmap is preserved, but implementation must follow these prerequisite layers:

1. **Project Foundation and product validation** - documentation and approved scope
2. **Database engineering** - tenancy, UUID, UTC timestamps, revisions, indexes, and migrations
3. **Backend foundation** - application structure, SQLAlchemy, Pydantic, configuration, logging
4. **Authentication** - identity, secure credential handling, sessions/tokens
5. **Authorization** - role/workspace policies and server-enforced permissions
6. **Android foundation** - already implemented at Phase 00.3; later phases extend navigation and repositories rather than rebuild
7. **Room integration** - local entities, DAOs, repository local source, outbox
8. **Retrofit integration** - API client, request/response mapping, authentication headers
9. **Core backend APIs** - personal/team matters, tasks, follow-ups
10. **Dashboard and navigation** - only after matter/task APIs and local state exist
11. **Core matter and task workflow** - backend first, Android after contract stabilization
12. **Follow-up workflow** - after matter/task ownership and due-date rules
13. **Offline synchronization** - after stable mutations, outbox, revisions, and server acknowledgements exist
14. **Evidence and attachments** - after secure storage decisions
15. **Approval and collaboration** - after evidence and role policy stabilization
16. **Notifications** - after assignment/follow-up events exist
17. **Analytics** - after operational data quality and report scope
18. **AdMob** - after authenticated launch/navigation is stable
19. **Security QA and presentation release**

Database implementation precedes backend persistence. Authentication precedes protected APIs. Authorization precedes admin and workspace features. Room, Retrofit, and WorkManager may be added only after their contracts are approved. Evidence and approval must not precede secure storage and backend authorization.

## Phase 02C.1 foundation gate

Phase 02C.1 provides FastAPI startup, Pydantic configuration, SQLAlchemy engine/session infrastructure, Alembic configuration, and health/readiness endpoints. It does not implement business models or migrations.

## Phase 02C.1.1 PostgreSQL test verification

The isolated PostgreSQL 17 test container and real psycopg 3 connection checks are documented in `docs/reports/PHASE_02C_1_1_REPORT.md`. The container is test-only, localhost-bound, and removed after verification. This verification creates no business schema, migration, or database implementation and does not advance Phase 02C.2.

## Phase 02C.2 ORM model verification

The 15 SQLAlchemy models and live PostgreSQL metadata/constraint tests are documented in `docs/reports/PHASE_02C_2_REPORT.md`. `create_all` and `drop_all` run only within the isolated test fixture; the test schema was removed afterward. No initial migration, business schema deployment, trigger, function, authentication, or business API was added. This phase awaits the requested audit before further implementation.

## Phase 02C.2.1 model contract reconciliation

The complete 15-model audit and PostgreSQL evidence are in `docs/reports/PHASE_02C_2_1_REPORT.md`. The first BLOCKED timestamp and retry self-reference guard are implemented and tested. D-024 resolves deletion-state representation, Task/FollowUp PKs, selected VARCHAR lengths, and defaults; the aligned model metadata passed 14 targeted PostgreSQL tests and the 29-test backend suite. `pip check`, `compileall`, and Alembic environment loading also succeeded. At the end of Phase 02C.2.1, work stopped before the first migration pending external audit and approval; the subsequent Phase 02C.3A verification is recorded below. Owner-invariant cross-table enforcement and revision transaction semantics remain future service/trigger responsibilities.

## Phase 02C.3A initial migration verification

The single initial Alembic revision `04360f6fc87b` is documented in `docs/reports/PHASE_02C_3A_REPORT.md`. It creates all 15 approved model tables and was tested only against the isolated PostgreSQL 17 `TUNTAS_TEST` database. The migrated schema had no autogenerate drift, nine grouped PostgreSQL constraint checks passed, the backend suite reported 29 passed, and downgrade-to-base/upgrade-to-head succeeded. The test container and its empty Compose network were removed after verification; the ignored local secret was preserved.

This phase did not represent production deployment or enforcement of owner consistency and revision transaction lifecycle guarantees. Phase 02C.3B.1 was subsequently authorized as a separate test-only implementation phase; its results follow.

## Phase 02C.3B.1 Team Workspace owner invariant

Added revision `7b36d6ea4a91` with PostgreSQL deferred owner-invariant triggers, CLOSED-workspace membership protections, and internal SQLAlchemy transaction services for create, transfer, and non-owner suspend/revoke operations. D-021 was used to align implementation documents: CLOSED workspaces retain an active matching OWNER membership, and closure is not an invariant bypass.

Verification against isolated PostgreSQL 17.12 `TUNTAS_TEST` passed: 41 focused owner/model tests, 56 total backend tests (one non-failing third-party deprecation warning), Alembic downgrade/upgrade and no-drift checks, `pip check`, and `compileall`. The test container and network were removed after verification; the ignored local secret was preserved. No production/shared database, API, authentication, sync engine, or Android code was changed.

**Status: PASS WITH LIMITATIONS for Phase 02C.3B.1 only.** EntityRevision lifecycle guarantees, append-only audit enforcement, caller authorization, and broader CLOSED-workspace operational restrictions remain outstanding. See [the Phase 02C.3B.1 report](./reports/PHASE_02C_3B_1_REPORT.md). Phase 02C.3B.2 was subsequently authorized and is recorded below.

## Phase 02C.3B.2 append-only audit enforcement

Added revision `f4a2d8c91b63`, which rejects normal ActivityLog `UPDATE`, `DELETE`, and `TRUNCATE` operations and allows inserts. PostgreSQL 17.12 testing passed: 35 focused append-only/ownership tests and 64 full backend tests (one non-failing deprecation warning). The required migration downgrade/upgrade preserved all 78 test audit rows; Alembic found no drift, and `pip check` plus `compileall` passed.

Verification used only isolated `TUNTAS_TEST`; the container and network were removed afterward and the local secret preserved. Superuser and object-owner trigger bypass remains possible; runtime privilege separation was not implemented. See [the Phase 02C.3B.2 report](./reports/PHASE_02C_3B_2_REPORT.md).

## Phase 02C.3B.3 EntityRevision lifecycle

Added migration `b91f65c8d204`, an append-only database guard for `entity_revisions`, and a uniqueness constraint preventing an operation from recording the same entity more than once. Team Workspace creation, ownership transfer, and membership suspend/revoke now commit current revisions, full versioned snapshots, EntityRevision history, idempotency records, and ActivityLog correlation atomically. PostgreSQL 19.0 verification passed: 61 focused integration tests, 74 backend tests (one non-failing deprecation warning), `pip check`, `compileall`, Alembic no-drift, and downgrade/upgrade. The migration cycle preserved all 430 revision rows and 229 audit rows in the test database.

D-025 records the project-owner clarification that `sync_operations` are operation/idempotency evidence, not revisioned domain entities. Only Team Workspace and WorkspaceMember mutation services are integrated; other entity lifecycles and runtime privilege separation remain limitations. The PostgreSQL test container and its phase-specific network were removed, port 5433 is not listening, and the local secret was preserved. See [the Phase 02C.3B.3 report](./reports/PHASE_02C_3B_3_REPORT.md). **Stop here and await external audit.**

## Phase 02C.3C.1 authentication and identity foundation

Added migration `c6d3f1a2b8e4` for password credential storage, refresh sessions, and login attempt
lockout state. FastAPI now provides login, refresh, logout, current-user identity, workspace list,
and workspace detail endpoints. Passwords use Argon2-compatible hashing and JWT access validation;
refresh tokens are opaque, hashed, rotated, replay-protected, and server-persisted.

The explicit CLI bootstrap creates or verifies only the first SUPER_ADMIN and always provisions
exactly one Personal Workspace. PostgreSQL 19.0 verification passed 14 focused
authentication/workspace tests and 88 total backend tests (one non-failing deprecation warning).
Tooling, OpenAPI, health smoke, and Alembic no-drift checks passed.

Downgrade removes authentication-only tables and the password hash column; test verification
restored 110 users and 23 Personal Workspaces, while authentication session data was removed and
password hashes were not preserved by a downgrade/upgrade cycle. Public registration, invitation,
Matter CRUD, break-glass, sync, Android, and runtime privilege separation remain outside this
phase. The test container/network were removed and the local secret preserved. See
[the Phase 02C.3C.1 report](./reports/PHASE_02C_3C_1_REPORT.md). **Stop here and await external
audit before Phase 02C.3C.2.**

## Phase 02C.3C.2 Team Workspace administration and membership API

Implemented Team Workspace creation and membership administration endpoints. Workspace creation
requires SUPER_ADMIN and uses explicit owner assignment through `team_workspace_ownership.py`.
Member provisioning, role/status transitions, owner transfer, suspend/reactivate/revoke, duplicate
active-membership protection, and CLOSED-workspace rejection are integrated with revision,
idempotency, and audit evidence.

PostgreSQL 19.0 testing passed 7 focused workspace API tests and 95 full backend tests (one
non-failing deprecation warning). `pip check`, `compileall`, Alembic no-drift/current/head,
OpenAPI, and health smoke checks passed. No migration was required. Downgrade to
`b91f65c8d204` and upgrade preserved 174 users, 56 workspaces, 96 memberships, 167 revision rows,
and 200 audit rows.

ADMIN workspace creation is limited because no approved organizational scope model exists for a
new workspace; existing-workspace scope is enforced through `workspace_admin_scopes`.
Public registration, invitations, Matter CRUD, sync, Android, and AdMob remain outside scope.
The test container/network were removed and the local secret preserved. See
[the Phase 02C.3C.2 report](./reports/PHASE_02C_3C_2_REPORT.md). **Stop here and await external
audit before Matter CRUD.**

## Phase 02C.4.1 Matter Management API

Implemented Matter creation, pagination/filtering, detail, partial update, soft delete, restore,
and timeline APIs. Personal ownership and Team tenant XOR constraints are enforced. Team
collaborator reads use `OWNER`, `EDITOR`, or `VIEWER`; mutations remain owner-authorized because
collaborator write semantics require a later approved policy.

Matter mutations increment revision once, append a versioned snapshot, persist SyncOperation/
IdempotencyRecord evidence, and append correlated ActivityLog. Delete/restore use full snapshots.
PostgreSQL 19.0 testing passed 5 focused Matter tests and 100 full backend tests (one
non-failing deprecation warning). Tooling, Alembic no-drift, OpenAPI, and health smoke passed.
No migration was required.

Task, FollowUp, evidence, approval, collaborator administration, and Android remain outside this
phase. The test container/network were removed and the local secret preserved. See
[the Phase 02C.4.1 report](./reports/PHASE_02C_4_1_REPORT.md). **Stop here and await external
audit before Task or FollowUp implementation.**

## Phase 02C.4.2 Task Management API

Implemented Task create/list/detail/update/soft-delete/restore APIs under Matter ownership rules.
Task assignees are validated in the Personal or Team tenant. Task updates use stale revision
detection and no new status vocabulary is introduced. Task mutations append one versioned revision,
operation/idempotency evidence, and correlated ActivityLog event.

PostgreSQL 19.0 testing passed 3 focused Task tests and 103 full backend tests (one or more
non-failing deprecation warnings). `pip check`, `compileall`, Alembic no-drift/head/current,
OpenAPI, and health smoke passed. No migration was required.

Matter progress is derived from non-deleted Tasks and status `COMPLETED`. FollowUp, evidence,
approval, notifications, sync, Android, and collaborator write policy remain outside scope. The
test container/network were removed and the local secret preserved. See
[the Phase 02C.4.2 report](./reports/PHASE_02C_4_2_REPORT.md). **Stop here and await external
audit before FollowUp implementation.**

## Phase 02C.4.3 FollowUp Management API

Implemented FollowUp creation/list/detail/reschedule/status/update/soft-delete/restore APIs with
Matter tenant validation and optional same-Matter Task linkage. FollowUp owner defaults to the
Matter owner; reassignment is not supported in this phase.

The existing status vocabulary is used: `PENDING`, `COMPLETED`, `POSTPONED`, `CANCELLED`.
Rescheduling records `previous_due_at`; completion records UTC `completed_at`. Overdue/upcoming
are derived without a persisted status column.

PostgreSQL 19.0 verification passed 3 focused FollowUp tests and 106 full backend tests (three
non-failing deprecation warnings). `pip check`, `compileall`, Alembic no-drift/head/current,
OpenAPI, and health smoke passed. No migration was required.

The test container/network were removed and the local secret preserved. Notifications, Android,
offline sync, evidence, approval, and collaborator write policy remain outside scope. See
[the Phase 02C.4.3 report](./reports/PHASE_02C_4_3_REPORT.md). **Stop here and await external
audit before Android or notification implementation.**

## Phase 02D.1 Android foundation and workspace integration

The canonical Java/XML Android application was implemented with MVVM, Retrofit/OkHttp,
Android Keystore-backed encrypted token storage, Room user/workspace cache, LiveData, login,
session restore, workspace selection, dashboard, profile, and offline cached read behavior.

Unit tests passed 8 cases; connected-device instrumented tests passed 4 cases on TECNO KM7
Android 15. `gradlew clean test assembleDebug` passed and produced
`android/app/build/outputs/apk/debug/app-debug.apk` at 8,532,190 bytes.

A real FastAPI/PostgreSQL test smoke passed login, `/auth/me`, workspace list, liveness/readiness,
and logout. The test container/server was cleaned afterward.

Matter/Task/FollowUp Android screens, sync outbox, WorkManager, notifications, and AdMob remain
outside scope. See [the Phase 02D.1 report](./reports/PHASE_02D_1_REPORT.md).

## Phase 02D.2 Android Matter Management UI

The canonical Java/XML Android application was extended to support full Matter Management UI:
Matter List with pull-to-refresh and filtering, Create Matter form with backend contract validation,
Matter Detail view, Edit Matter form with `base_revision` concurrency control, soft delete, restore,
and read-only Matter Timeline.

Room database version 2 migration (`MIGRATION_1_2`) introduced `cached_matters` with workspace isolation
and zero destructive fallback. Unit tests passed 13 cases, and connected-device instrumented tests
passed 9 cases on TECNO KM7 Android 15. `gradlew clean test assembleDebug` and `connectedDebugAndroidTest`
passed, producing `android/app/build/outputs/apk/debug/app-debug.apk` at 8,586,705 bytes.

Task/FollowUp UI, offline mutation outbox, WorkManager sync, notifications, and AdMob remain outside scope.
See [the Phase 02D.2 report](./reports/PHASE_02D_2_REPORT.md).

## Phase 02D.2.1 Room Migration Safety & Matter Integration Hardening

Corrective hardening completed:
- Removed destructive Room migration fallback in `TuntasDatabase.java`.
- Verified Room migration 1 → 2 and added missing-migration safety test.
- Enforced strict workspace isolation in `MatterDao` and `MatterRepository`.
- Added MockWebServer error response tests (401, 403, 404, 409, 422, 5xx, timeout).
- Prefilled and validated Owner UUID in `MatterCreateActivity`.
- Verified TokenVault backup exclusion rules.

Unit tests passed 13 cases; instrumented tests passed 9 cases on TECNO KM7 Android 15.
See [the Phase 02D.2.1 report](./reports/PHASE_02D_2_1_REPORT.md).

## Phase 02D.3 Task and FollowUp Android UI

Implemented Task and FollowUp management inside Matter Detail with Java/XML, Retrofit/OkHttp,
LiveData, Room cache entities/DAOs and explicit migration 2→3.

Verification: 23 unit tests passed; 13 TECNO connected tests passed; 6 focused PostgreSQL
Task/FollowUp tests passed; 106 full backend tests passed; pip/compile/Alembic checks passed.
Final debug APK is `android/app/build/outputs/apk/debug/app-debug.apk` at 8,651,750 bytes.
No direct credentialed Android Task/FollowUp mutation or offline sync was claimed.
See [the Phase 02D.3 report](./reports/PHASE_02D_3_REPORT.md).

## Phase 02D.4 Account Registration, OTP and Invitation Administration

Implemented public PERSONAL registration, hashed one-use OTP challenges, SMTP abstraction,
SPV/Staff invitations, scope validation and existing-account acceptance. Migration
`2d4f9a1c7e83` adds registration OTP and invitation tables. Android RegistrationActivity and
server-gated personnel management are included.

Verification: 109 backend tests passed; 26 Android unit tests passed; 15 TECNO connected tests passed;
Alembic check and tooling passed; final APK is 8,673,890 bytes.

Real email delivery and credentialed Android mutation are limitations. No next phase or excluded feature was started.

## Phase 02D.4.1 OTP Security and Invitation Acceptance Hardening

Implemented HMAC-SHA-256 challenge verification, purpose separation, persistent hashed
identifier limits, invitation verification grants, and Java/XML invitation acceptance UI.
Added Alembic revision `a1b2c3d4e5f6`.

Available verification: 15 backend unit tests passed, Android unit tests passed, and debug APK
build passed. PostgreSQL, real SMTP, and connected TECNO verification remain required before audit.

## Phase 02D.4.2 Organization Hierarchy

Implemented OWNER self-registration, organization position and reporting fields, and invitation
authorization for OWNER → MANAGER → SPV → STAFF. Existing memberships are conservatively preserved
as LEGACY where no reliable evidence maps them to the new positions.

PostgreSQL 19 migration and connected-device verification remain required before audit.

## Phase 02A to 02B gate

Phase 02A produced conceptual and logical database design artifacts. Its database implementation gates were subsequently resolved through D-016 to D-023 before Phase 02C model work.

The approvals required before implementation were:

- approve workspace owner and membership invariants;
- approve global ADMIN scoping representation;
- approve SUPER_ADMIN Personal Workspace access policy;
- approve the delete-versus-update conflict proposal;
- confirm retention remains a later open policy;
- convert approved logical entities into PostgreSQL migrations.

Phase 02A.1 approved design gates:

- Team Workspace owner invariant and active OWNER membership.
- Atomic owner transfer and membership history.
- Break-glass grant lifecycle and backend revalidation.
- Delete-versus-update conflict preservation and explicit resolution.
- Workspace role `OWNER`, `ADMIN`, `MEMBER` separate from global roles.

D-021 Team Workspace closure lifecycle is approved. Initial database design must preserve existing data, memberships, audit, owner invariant, and reopen authorization. No retention duration or physical deletion is implied.

## Phase 02B documentation gate

Phase 02B PostgreSQL schema engineering output was design-only and was followed by the Phase 02C.2 ORM model implementation. The initial migration was subsequently created in Phase 02C.3A and applied only to the isolated test database; no production or shared business schema was deployed.

Future database enforcement and migrations must preserve these approved contract decisions:

- the owner invariant mechanism is approved;
- break-glass grant behavior is approved;
- conflict lifecycle and acknowledgement transitions are approved;
- Alembic migration scope is approved.

D-020 is approved as the database implementation contract. D-023 requires all BLOCKED operations to be retried through a new operation UUID with a separate idempotency record and a reference to the original operation. Deferred retention and other open policy details remain subject to the contract; the Phase 02C.2 report describes model-specific limitations for audit.
