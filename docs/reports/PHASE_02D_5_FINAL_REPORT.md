# Phase 02D.5 Final Verification Report

**Status: IN PROGRESS / BLOCKED — NOT COMPLETE**

This report records implementation and verification completed through 2026-12-03. It does not
declare Phase 02D.5 complete and does not start Phase 02D.6. Connected Android tests and
physical offline/online end-to-end verification remain acceptance blockers.

## Environment recovery — 2026-12-02

- Windows: Microsoft Windows NT 10.0.26300.0.
- Java: 24.0.1.
- Python: 3.13.17.
- Android SDK Platform Tools: ADB 1.0.41 / 37.0.1.
- Device: TECNO KM7, Android 15, API 35, serial `DEVICE-01` (redacted alias).
- Docker: client 29.6.1 and Docker Desktop API became available.
- PostgreSQL: isolated Docker PostgreSQL 19.0 container bound only to
  `127.0.0.1:5433`, database `TUNTAS_TEST`, user `tuntas_test`.
- FastAPI test server: launched on `0.0.0.0:8000` for LAN access; `/api/v1/health/live`
  and `/api/v1/health/ready` both returned `200`.
- The isolated container and test server were stopped and removed after verification.

## Implemented

- Added PostgreSQL conflict persistence in Alembic revision `c3e4f5a6b7c8`, including the
  originating operation/account, workspace and Matter, entity identity/type, base and current
  revisions, classification, local request/server snapshot, resolution state/action, operation
  UUIDs, and timestamps.
- Added authenticated conflict list/detail/resolution endpoints:
  - `GET /api/v1/sync/conflicts`
  - `GET /api/v1/sync/conflicts/{conflict_id}`
  - `POST /api/v1/sync/conflicts/{conflict_id}/resolve`
- Conflict list/detail and resolution revalidate the account and current Matter/workspace access.
  Resolution is audited; the original operation remains `CONFLICTED`.
- Resolution policy remains non-destructive: Accept Server retains the server version;
  Reapply Local and Manual use a new operation UUID and latest server revision through existing
  mutation services. Manual patches are limited to supported update conflicts. Automatic
  last-write-wins is not used.
- Android Room v7 persists server conflict identity and exact resolution intent. Authenticated
  Java/XML list/detail comparison UI exposes only server-allowed actions, with confirmation,
  progress, and success/error feedback. A confirmed server response updates the local projection.
- Matter, Task, and FollowUp request hashes now canonicalize aware datetimes to UTC. This fixes
  idempotent replay when PostgreSQL returns the same instant in a different session timezone.
- Workspace-create replay now resolves the persisted server-generated workspace ID when the same
  actor, operation UUID, entity type, and request hash are replayed.
- Versioned WorkspaceMember snapshots accept the nullable organization position and reporting
  user fields while remaining compatible with existing snapshots.

## Database and API verification

Verification used only the isolated PostgreSQL 19.0 test database `TUNTAS_TEST` on
`127.0.0.1:5433` as `tuntas_test`; no production/shared database was used.

- Alembic current revision: `c3e4f5a6b7c8 (head)`.
- `alembic check`: **no new upgrade operations detected**.
- OpenAPI smoke check found all three conflict list/detail/resolve operations.
- Alembic upgrade-to-head, downgrade-to-base, and re-upgrade were verified earlier in the
  isolated Phase 02D.5 migration run; this final run rechecked current/head and model drift.
- The PostgreSQL integration suite ran against the migrated schema and passed all 99 tests.
- No migration was added by the final idempotency/snapshot corrections.

## Test results

| Verification | Result |
|---|---:|
| 2026-12-02 Android unit/build/instrumented source compile | **Passed; 31 JVM unit tests passed, debug APK built, instrumented sources compiled** |
| 2026-12-02 connected Android instrumentation | **27 passed, 0 failed, 0 skipped** on TECNO KM7, Android 15, API 35 |
| Backend unit + PostgreSQL 19 integration (`pytest tests/unit tests/integration`) | **117 passed, 0 failed, 0 skipped** |
| Backend unit subset | 18 passed |
| PostgreSQL 19 integration subset | 99 passed |
| `pip check` | Passed; no broken requirements |
| `compileall app` | Passed |
| Alembic heads | `c3e4f5a6b7c8 (head)` only |
| Alembic upgrade/downgrade/re-upgrade | Passed on empty isolated PostgreSQL 19 database |
| `alembic check` | Passed; no new upgrade operations detected |
| Android `clean test assembleDebug compileDebugAndroidTestJavaWithJavac` | **Build successful; 31 unit tests passed, 0 failed, 0 skipped** |
| Physical app login | **Passed** with an official test-account provisioning service and authenticated `/auth/login`, `/auth/me`, and `/workspaces` responses |
| Offline Matter list | **Passed**: live device showed offline cache state and an enabled create control |
| Physical Matter create/update/delete/restore submission | **BLOCKED**: automated UI interaction did not reach a stable create form after repeated bounded attempts |

The backend run emitted three non-failing third-party deprecation warnings. The connected suite
covers its listed Room migration/outbox/conflict and UI cases but does not establish untested
WorkManager race/recovery behavior.

## Android build artifact

- Path: `android/app/build/outputs/apk/debug/app-debug.apk`
- Size: **9,039,929 bytes**
- Build timestamp: **2026-12-02T05:12:12.4169266Z**
- SHA-256: `5D203A3E1AAC68E62768A2CCE60610541D1FAFE2357319AB3D3FA2A2B647E297`

## Changes made during final regression repair

- Added a debug-only cleartext network security configuration so the debug APK can reach the
  isolated LAN test server. Release retains the restricted HTTPS-only network configuration.
- Removed connectivity-only presentation gates for Matter create/edit/delete/restore and the
  Task/FollowUp mutation controls. Mutations remain optimistic and enter the authenticated
  Room outbox; backend identity, revision, membership, and permission checks remain unchanged.
- Android processing recovery now uses a 10-minute stale lease. A second worker cannot reset
  an operation that is actively `PROCESSING`; stale-only recovery is covered by a new connected
  Room test, and atomic duplicate claim protection is covered by a new Room test.
- Android instrumented test sources compile with the lease API, and the 30-case JVM unit suite
  plus debug APK build passed in this closeout run.

- `backend/app/services/entity_revision.py`: hierarchy fields in the snapshot schema and the
  generated Team Workspace create replay comparison.
- `backend/app/services/matter_management.py`,
  `backend/app/services/task_management.py`, and
  `backend/app/services/follow_up_management.py`: UTC normalization for timestamp values in
  mutation idempotency hashes.
- Integration tests now use a sufficiently long test-only OTP pepper, represent the approved
  OWNER → MANAGER → SPV → STAFF relationship, align workspace creation expectations with D-026,
  and select the same earliest Super Admin as the bootstrap service.
- Updated the API, architecture, security, product specification, schema traceability, roadmap,
  implementation-status, Android README, and root README documentation to match current behavior
  and verification evidence. D-031 records the UTC idempotency-hash detail.

## Remaining limitations and technical debt

- Environment recovery succeeded: ADB, Docker, and PostgreSQL 19 are now available.
- The Phase 02D.5-A verification run found no running test containers or test API server; the
  existing local PostgreSQL listener was not used. The runtime acceptance status and test matrix
  are in [`PHASE_02D_5A_WORKMANAGER_RUNTIME_REPORT.md`](./PHASE_02D_5A_WORKMANAGER_RUNTIME_REPORT.md).
- The latest Android clean run passed 32 JVM tests, built the debug APK, and compiled
  instrumented sources; 27 connected tests passed on TECNO KM7. These are not WorkManager
  runtime evidence.
- The first Phase 02D.5-A connected run exposed that `TokenVaultInstrumentedTest` cleared the
  target app's encrypted session preferences. The test was corrected to redirect to a test-only
  preferences filename; no credentials were read, and any pre-existing session may need device
  re-login.
- WorkManager retry/interruption/concurrency runtime acceptance has not been executed with
  deterministic 429/500/timeout/reset/process-stop responses. Room lease and claim behavior was
  executed on TECNO, but this is not a full WorkManager runtime result.
- The Phase 02D.5-A.1 source audit identified a control-flow path where an active `PROCESSING`
  lease may lack a future wake-up after an early rerun or account switch. It was not runtime-
  reproduced and is not recorded as a confirmed defect. A minimal delayed-recovery safeguard and
  emulator-gated WorkManager tests were added; the tests compiled but could not be executed
  because the isolated AVD remained offline. See
  [`PHASE_02D_5A_1_RECOVERY_SCHEDULING_REPORT.md`](./PHASE_02D_5A_1_RECOVERY_SCHEDULING_REPORT.md).
- The final connected regression rerun passed 27 tests on TECNO KM7 with runtime-only tests
  excluded. The initial rerun recorded two assumption failures because those tests were
  discovered on the physical device; the source gate was corrected and the final XML has zero
  failures. This does not establish WorkManager runtime acceptance.
- The Phase 02D.5-A.2 run booted `TuntasRuntime021A1` (API 37), installed the current debug APK
  there, passed 32 Android JVM tests, and compiled the gated recovery-test source. It did not
  execute the WorkManager class: source audit found that it accesses the target app's
  `tuntas_local_cache` database instead of a test-only Room database, and the required isolated
  HTTP/backend harness is absent. See
  [`PHASE_02D_5A_2_WORKMANAGER_RUNTIME_EXECUTION_REPORT.md`](./PHASE_02D_5A_2_WORKMANAGER_RUNTIME_EXECUTION_REPORT.md).
- During the same A.2 run, a connected regression command unexpectedly selected TECNO as well
  as the AVD. Gradle may have installed the debug/test APKs and launched the target app there.
  The TECNO XML reports 27 tests passed, but this violated the requested device boundary; no
  before/after app-data snapshot was taken, so this run cannot certify that the physical app
  session/database remained unchanged. No further direct ADB commands were issued to TECNO.
  WorkManager state, request count, server mutation count and duplicate-request count remain
  unobserved.
- Full physical offline/online Matter, Task, and FollowUp create/update/delete/restore workflows
  are not claimed. A live TECNO offline state was verified, but stable automated form submission
  and server-side synchronization evidence are incomplete.
- Parent-child dependency, duplicate protection, and ambiguous-response replay were not
  executed end to end on the physical device.
- Two-session conflict resolution E2E was not executed.
- The complete authenticated OWNER → MANAGER → SPV → STAFF role-chain was not executed through
  Android and authenticated APIs.
- Worker interruption, simultaneous workers, account switch during an in-flight request,
  membership revocation while queued, and full parent/child dependency race scenarios still need
  runtime/integration verification beyond the current suite.
- The complete OWNER → MANAGER → SPV → STAFF authenticated workflow and credentialed online API
  synchronization have not been run end to end.
- Real email delivery still requires authorized SMTP configuration. AdMob, evidence/attachments,
  approval/review, notifications, analytics, and system settings remain planned work.
- Phase 02D.5 remains open until the connected Room/WorkManager and offline/online E2E acceptance
  checks have actual evidence. No Phase 02D.6 work was started.

## Phase 02D.5-A.3 isolated WorkManager test harness — 2026-12-02

The harness report is
[`PHASE_02D_5A_3_ISOLATED_TEST_HARNESS_REPORT.md`](./PHASE_02D_5A_3_ISOLATED_TEST_HARNESS_REPORT.md).
It records a test-only Room database and session, injected real `SyncWorker` dependencies,
loopback MockWebServer/idempotency recorder, WorkManager test factory, Gradle Managed Device
task, and prepared A–I instrumentation cases.

The Android JVM suite executed **32 tests, 0 failures, 0 errors, 0 skipped**. Debug and
instrumentation APKs built; gated instrumentation sources compiled; the managed-device task graph
was inspected without execution. The preflight and A–I scenarios were not run. No current device
inventory, runtime WorkInfo/outbox state, HTTP request count, server mutation count, or production
idempotency evidence is available. The MockWebServer idempotency recorder is only a local test
model, not backend evidence.

Latest debug APK: 9,119,304 bytes, written
`2026-12-02T14:44:51.9623117Z`, SHA-256
`E4C16ED5158C630432CC84CDDB39C3C69A8F5E4E650FBC6107A8E7F66FF53677`.

**A.3 verdict: BLOCKED.** Phase 02D.5 remains **IN PROGRESS / BLOCKED — NOT COMPLETE**;
Phase 02D.5-A.1/A.2 remain blocked. Phase 02D.5-B and Phase 02D.6 have not started.

## Phase 02D.5-A.4 isolated runtime preflight — 2026-12-02

The detailed report is
[`PHASE_02D_5A_4_ISOLATION_PREFLIGHT_REPORT.md`](./PHASE_02D_5A_4_ISOLATION_PREFLIGHT_REPORT.md).
The dedicated preflight class and Gradle class filter were implemented and instrumentation
compilation/test APK packaging succeeded. Dry-run evidence showed only the
`tuntasManagedRuntime021A1` managed-device task path and no connected-device task. The runner
executed exactly one preflight method; it failed during setup because the instrumentation
package's data directory did not exist, preventing creation/opening of
`tuntas_sync_runtime_test`. A test-only directory-creation fix compiled, but the next managed
attempt could not install the debug APK (`package` service broken pipe) and did not execute tests.
The only XML records 1 test, 1 failure, 0 errors, 0 skipped. No A–I scenario, WorkManager worker,
or backend request ran.

Room file creation/cleanup, session/preferences, WorkerFactory rejection, loopback HTTP
configuration/request count, and outbox assertions remain unverified. The test-only storage fix
has not been observed on-device. Evidence is retained under
`evidence/phase_02d_5a_4/` (raw evidence excluded from repository).

**A.4 verdict: BLOCKED — NOT PASS.** Phase 02D.5 remains **IN PROGRESS / BLOCKED — NOT
COMPLETE**. Phase 02D.5-B and Phase 02D.6 have not started.

## Phase 02D.5-A.4-R1 focused preflight recovery — 2026-12-02

The test-only database fixture now creates and verifies the instrumentation package's database
directory before opening `tuntas_sync_runtime_test`. The source compiled and the managed-device
dry-run confirmed the exact preflight class filter with no connected-device task. A normal
repeat was `UP-TO-DATE`; the one forced execution reached the managed test runner but failed
installing `app-debug.apk` with `Failure calling service package: Broken pipe (32)`. The generated
HTML summary reports 0 tests; no R1 XML exists. Gradle returned `BUILD SUCCESSFUL`/exit code 0,
but no instrumentation method ran, so this is not a runtime pass.

The first post-fix log shows device-attachment retries followed by `PackageManager is ready`;
neither that log nor the final forced-run log identifies why the package-service pipe broke.
No explicit storage exhaustion, install timeout, or package-manager-not-ready cause is proven.
The R1 verdict is **BLOCKED — NOT PASS**; Room/session/HTTP/outbox runtime assertions and all A-I
scenarios remain untested. No production logic, backend, schema, connected test, or physical
device was targeted. See
[`PHASE_02D_5A_4R1_PREFLIGHT_RECOVERY_REPORT.md`](./PHASE_02D_5A_4R1_PREFLIGHT_RECOVERY_REPORT.md)
and the retained logs and zero-test HTML under
`evidence/phase_02d_5a_4r1/` (raw evidence excluded from repository).

**A.4-R1 verdict: BLOCKED — NOT PASS.** Phase 02D.5 remains **IN PROGRESS / BLOCKED — NOT
COMPLETE**. Phase 02D.5-B and Phase 02D.6 have not started.

## Phase 02D.5-A.7 physical-device harness preparation — 2026-12-03

Prepared the physical TECNO KM7 / Android 15 (API 35) preflight route without running it. The
new test uses instrumentation-only Room/preferences, synthetic account/token values, an isolated
WorkerFactory with an explicit `tuntas_local_cache` rejection, and a loopback-only HTTP harness.
It checks for zero test-outbox rows, requests, and server mutations and does not enqueue
WorkManager work. Additional MockWebServer fixtures cover 403, 429/`Retry-After`, 500/503,
connection interruption, timeout, and acknowledgement replay.

Added a separate Gradle class filter and a physical ADB script that requires an explicit serial,
one matching USB device, TECNO/KM7/API 35 identity and boot checks, APK package/signature/hash
checks, and `-ConfirmOwnerApprovedPreflight` before install or instrumentation. It invokes only
the physical preflight class, has no connected/managed fallback, does not uninstall or clear
application data, and captures host/device logs and XML/HTML runner evidence. The script was
syntax-parsed, not executed.

Verification executed:

- `:app:testDebugUnitTest --rerun-tasks`: **32 passed, 0 failed, 0 errors, 0 skipped**.
- `:app:assembleDebug --rerun-tasks`: **BUILD SUCCESSFUL**.
- `:app:compileDebugAndroidTestJavaWithJavac` with both runtime/preflight properties:
  **BUILD SUCCESSFUL**; Gradle printed the exact physical preflight class filter.
- `:app:assembleDebugAndroidTest` with both properties: **BUILD SUCCESSFUL**.
- The debug APK SHA-256 is
  `BB991098B5D058A91D47495C6781D84E4B5EC7D0D027DA97610CE7BF9ACE352D`
  (9,065,901 bytes; written `2026-12-02T17:38:37.9431947Z`). The instrumentation APK is
  926,419 bytes with SHA-256
  `7D3B7E06193427CEF00F7B8A3ACB4DB2B6FFF43CBD765160E78BD48C9B7EDDD0`.

These are compilation/package checks, not a physical runtime pass. No ADB, emulator, connected
or managed test, physical-device access, APK installation, instrumentation, WorkManager job,
backend request, or A–I scenario was executed. There is no runtime evidence for production-data
non-mutation, physical device identity, server idempotency, or preflight assertions. The previous
A.6 RAM measurement was below the 16,384 MiB available target and was not rechecked.

See [`PHASE_02D_5A_7_PHYSICAL_DEVICE_HARNESS_REPORT.md`](./PHASE_02D_5A_7_PHYSICAL_DEVICE_HARNESS_REPORT.md)
for exact commands and limitations. A subsequent physical preflight requires separate explicit
project-owner approval.

**A.7 verdict: PREPARATION COMPLETE — RUNTIME BLOCKED / NOT EXECUTED.** Phase 02D.5 remains
**IN PROGRESS / BLOCKED — NOT COMPLETE**. Phase 02D.5-B and Phase 02D.6 remain **NOT STARTED**.

## Phase 02D.5-A.8 physical-device preflight — 2026-12-03

The explicitly approved one-time preflight did **not** proceed to ADB inventory. The mandatory
audit found that the existing runner writes artifacts to
`docs/reports/evidence/physical_sync_preflight/`, not the required
`docs/reports/evidence/phase_02d_5a_8/`, and saves raw `adb devices -l` stdout, which includes
the full device serial. That violates the approved evidence path and serial-redaction boundary.
The runner also does not check `ro.build.version.release`; the test source asserts zero outbox
rows and HTTP/mutation counts but does not directly observe WorkManager state.

No ADB command, device-property read, host-resource snapshot, APK hash check, installation,
instrumentation, or backend request was performed. No serial was collected, no evidence directory
was created, and no device data was changed by this task. APK hashes and device identity therefore
remain unverified for A.8. No JUnit XML or HTML result exists. The approval was not exercised.

See [`PHASE_02D_5A_8_PHYSICAL_PREFLIGHT_REPORT.md`](./PHASE_02D_5A_8_PHYSICAL_PREFLIGHT_REPORT.md).
Do not invoke the current runner; any remediation requires review before another execution
decision.

**A.8 verdict: BLOCKED — PREFLIGHT NOT EXECUTED.** Phase 02D.5 remains
**IN PROGRESS / BLOCKED — NOT COMPLETE**. Phase 02D.5-B and Phase 02D.6 remain **NOT STARTED**.

## Phase 02D.5-A.9 runner correction and static validation — 2026-12-03

Corrected the A.8 runner blockers without touching a device. Evidence is now written only below
`docs/reports/evidence/phase_02d_5a_8/` in a timestamped attempt directory. Process output is
captured in memory, serial-bearing text is centrally redacted to `DEVICE-01`, raw inventory is
never persisted, and error/JSON/XML/HTML output uses the same redaction path. The runner reads
`ro.build.version.release` and validates Android 15 and API 35 independently together with the
TECNO/KM7 and boot checks.

The physical preflight test now creates a test-only WorkManager with an in-memory WorkDatabase and
the isolated WorkerFactory, snapshots state before and after the test body, and asserts zero work
counts and zero created workers. It does not call the process-global WorkManager initializer or
query the production singleton. The target manifest's default AndroidX Startup
`WorkManagerInitializer` remains a documented limitation: the fixture proves only its own
isolation, not process-wide production WorkManager absence.

Verification executed: PowerShell tests **79 assertions, 0 failures, exit 0**; both scripts parsed
with **0 errors**; Android JVM tests **32 passed, 0 failed, 0 errors, 0 skipped, exit 0**; gated
instrumentation compilation and APK packaging both **BUILD SUCCESSFUL, exit 0**. The packaged
instrumentation APK is 929,063 bytes with SHA-256
`0C5EE23C985152BEC99894B9A5F8E997353AD6827E3FA96571E5A7F98EBEF764`. The debug application APK
was not rebuilt; the A.7 artifact remains 9,065,901 bytes.

The runner was not invoked. No ADB, emulator, USB device, APK installation, instrumentation,
WorkManager/SyncWorker runtime, backend/PostgreSQL/session access, application-data clear,
uninstall, or A–I scenario was executed. No A.9 evidence attempt or runtime XML/HTML exists.

See [`PHASE_02D_5A_9_RUNNER_CORRECTION_REPORT.md`](./PHASE_02D_5A_9_RUNNER_CORRECTION_REPORT.md).

**A.9 verdict: CORRECTION AND STATIC VALIDATION PASS — PHYSICAL RUNTIME STILL BLOCKED.** Phase
02D.5 remains **IN PROGRESS / BLOCKED — NOT COMPLETE**; Phase 02D.5-A remains **BLOCKED**; Phase
02D.5-B and Phase 02D.6 remain **NOT STARTED**.

## Phase 02D.5-A.10 isolated runtime harness variant — 2026-12-03

Added a separate `syncRuntimeHarness` build type with application ID
`id.mfahmifauzy.tuntas.syncruntimeharness` and a dedicated no-op
`SyncRuntimeHarnessApplication`. The harness-only manifest replaces the production application
class, removes the production launcher activity, and removes **only** the
`androidx.work.WorkManagerInitializer` metadata from the AndroidX Startup provider. EmojiCompat,
ProcessLifecycle, and ProfileInstaller initializers remain. Normal debug/release manifests retain
`TuntasApplication`, the launcher, and the WorkManager initializer.

A production `SyncWorkScheduler` interface now defines the scheduling operations used by
`SyncWorker`; `SyncScheduler` implements it, and `SyncWorkerDependencies` exposes the interface.
Normal production behavior still resolves to `SyncScheduler`, and `WorkManager.getInstance` remains
confined to that class. Shared test dependencies now require an explicit scheduler. Harness tests
use `SyncRuntimeTestScheduler`; the existing lease-recovery test explicitly uses production
`SyncScheduler`. No production Application or service locator initializes WorkManager directly.

`SyncRuntimeHarnessIsolationPreflightInstrumentedTest` verifies the harness package and application
class, Startup initializer set, isolated Room database and synthetic session, loopback HTTP harness,
explicit in-memory WorkManager with the dedicated test `WorkerFactory`, zero work/workers/scheduler
calls, and absence of production Room, WorkManager, and session storage. It does not call
`WorkManager.getInstance()`, construct production `SyncScheduler`, use `AppContainer` or
`TokenVault`, or reference `TuntasApplication`.

Verification executed: harness static gate **85 assertions, 0 failures, exit 0**; A.9 gate
**79 assertions, 0 failures, exit 0**; four PowerShell scripts parsed with **0 errors**; Android JVM
tests **32 passed, 0 failed, 0 errors, 0 skipped, exit 0**; manifest processing, production/harness
Java compilation, harness and production instrumentation compilation, and all three required APK
builds **BUILD SUCCESSFUL, exit 0**. Fresh artifacts:

- debug APK: 9,066,021 bytes, SHA-256
  `7E7374DAF68BDE2928C4FA5B78504A231146BB92869F81830BB3ACB74B3C42BD`;
- harness APK: 9,066,161 bytes, SHA-256
  `FA58F6A7AA39438FE01D6414F840920522454C224D4D39744531D4D2B32D8145`;
- harness instrumentation APK: 925,167 bytes, SHA-256
  `F2E728E7CBE5D5DA4033581D61B3C9B8075A9473DBAD60A0FB0311D09D2567F7`.

All three are v2-signed with the Android debug certificate SHA-256
`02808bd2c499789a9be8d8c8090ec1328320be1583491c4a62d4b0b9ee5d36e7`. No device verified these
identities.

No ADB, emulator, USB device, APK installation, instrumentation, WorkManager/SyncWorker runtime,
backend/PostgreSQL/session access, application-data clear, uninstall, or A–I scenario was executed.
No A.10 evidence directory exists, and no raw device serial was collected. The harness test has
never run, so its runtime assertions and process-wide WorkManager absence remain unverified.
Production classes remain packaged in the harness APK because it shares the single `:app` module;
isolation relies on the manifest, no-op application, test fixtures, and distinct package identity.
The A.9 runner is still hardcoded to the production debug target/test packages and debug APK paths,
so it cannot safely drive the harness.

An owner-authorized physical preflight **cannot yet be safely prepared from A.10 alone**. A future
approval-gated task must first adapt and review a harness-targeted runner, re-run the device/resource
readiness gate, and obtain explicit owner approval; execution must wait until then.

See [`PHASE_02D_5A_10_HARNESS_ISOLATION_REPORT.md`](./PHASE_02D_5A_10_HARNESS_ISOLATION_REPORT.md).

**A.10 verdict: BUILD-ONLY HARNESS ISOLATION PASS — PHYSICAL RUNTIME STILL BLOCKED.** Phase 02D.5
remains **IN PROGRESS / BLOCKED — NOT COMPLETE**; Phase 02D.5-A remains **BLOCKED**; Phase 02D.5-B
and Phase 02D.6 remain **NOT STARTED**.

## Phase 02D.5-A.11 harness-targeted runner correction - 2026-12-03

Added/reviewed a dedicated harness runner and validator for the `syncRuntimeHarness` variant.
The exact target is `id.mfahmifauzy.tuntas.syncruntimeharness`; the exact instrumentation target
package and runner are the harness package and `androidx.test.runner.AndroidJUnitRunner`. The
runner invokes only
`id.mfahmifauzy.tuntas.data.sync.SyncRuntimeHarnessIsolationPreflightInstrumentedTest` in the
future instrumentation stage and has no normal-debug fallback.

Static runner tests passed **163 assertions, 0 failures**; harness isolation tests passed
**85 assertions, 0 failures**; the existing A.9 gate passed **79 assertions, 0 failures**.
Android JVM tests passed **32 tests, 0 failures**. Fresh manifest, Java compilation, harness
instrumentation compilation, and all required APK assembly tasks returned exit 0.

Fresh hashes:

- normal debug: `7E7374DAF68BDE2928C4FA5B78504A231146BB92869F81830BB3ACB74B3C42BD`;
- harness: `FA58F6A7AA39438FE01D6414F840920522454C224D4D39744531D4D2B32D8145`;
- harness instrumentation: `F2E728E7CBE5D5DA4033581D61B3C9B8075A9473DBAD60A0FB0311D09D2567F7`.

All three used certificate
`02808bd2c499789a9be8d8c8090ec1328320be1583491c4a62d4b0b9ee5d36e7`.

No ADB, device, managed/emulator task, APK installation, instrumentation, WorkManager runtime,
backend/PostgreSQL operation, or A-I scenario was executed. Host readiness remains unverified.

**A.11 verdict: IMPLEMENTED - STATICALLY VALIDATED - PHYSICAL RUNTIME STILL BLOCKED.**
Phase 02D.5 remains **IN PROGRESS / BLOCKED - NOT COMPLETE**; Phase 02D.5-A remains **BLOCKED**;
Phase 02D.5-B and Phase 02D.6 remain **NOT STARTED**.

See
[`PHASE_02D_5A_11_HARNESS_RUNNER_CORRECTION_REPORT.md`](./PHASE_02D_5A_11_HARNESS_RUNNER_CORRECTION_REPORT.md).

## Phase 02D.5-A.12 read-only physical harness preflight - 2026-12-03

The mandatory initial audit was completed with no ADB or device access. The A.10/A.11 runner and
reports were consistent. The `Preflight` stage contains inventory and read-only `getprop`
commands only; installation and instrumentation are confined to the separate
`Instrumentation` stage. Harness runner tests passed **163 assertions, 0 failures**.

Current APK hashes were recomputed and match A.11: normal debug
`7E7374DAF68BDE2928C4FA5B78504A231146BB92869F81830BB3ACB74B3C42BD`, harness
`FA58F6A7AA39438FE01D6414F840920522454C224D4D39744531D4D2B32D8145`, and harness
instrumentation `F2E728E7CBE5D5DA4033581D61B3C9B8075A9473DBAD60A0FB0311D09D2567F7`.

The runner was corrected to discover and retain the device serial internally without requesting
it from the owner. Static tests passed **167/167**.

Owner authorization was obtained. ADB 1.0.41 / 37.0.1-15733141 ran; `adb devices -l` returned
exactly one row with exit 0. The row did not provide an independently recognizable USB transport
marker, so the verdict is **BLOCKED - USB TRANSPORT UNVERIFIED**. Device property checks,
APK installation, instrumentation, and runtime execution were not reached.

See
[`PHASE_02D_5A_12_PHYSICAL_HARNESS_PREFLIGHT_REPORT.md`](./PHASE_02D_5A_12_PHYSICAL_HARNESS_PREFLIGHT_REPORT.md).

## Lecturer demonstration recovery - 2026-12-03

The normal Android application was prioritized over further harness preparation. The normal
debug APK assembled successfully and the normal JVM suite passed 32 tests, 0 failures.

Normal debug package:
`id.mfahmifauzy.tuntas`

APK:
`android/app/build/outputs/apk/debug/app-debug.apk`

APK size:
9,066,021 bytes

APK SHA-256:
`7E7374DAF68BDE2928C4FA5B78504A231146BB92869F81830BB3ACB74B3C42BD`

The V2 signing certificate SHA-256 is
`02808bd2c499789a9be8d8c8090ec1328320be1583491c4a62d4b0b9ee5d36e7`.

See [`TUNTAS_LECTURER_DEMO_PLAN.md`](./TUNTAS_LECTURER_DEMO_PLAN.md) and
[`TUNTAS_DEMO_READINESS_REPORT.md`](./TUNTAS_DEMO_READINESS_REPORT.md).
Physical checklist outcomes remain PENDING. The USB/ADB harness remains separately blocked and
the owner can install the normal APK manually.
