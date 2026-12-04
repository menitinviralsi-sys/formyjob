# Phase 02D.5-A.3 — Isolated WorkManager Runtime Test Harness

**Verdict: BLOCKED — harness implemented and compiled; runtime isolation preflight not executed**

Official status is unchanged: Phase 02D.5 remains **IN PROGRESS / BLOCKED — NOT COMPLETE**;
Phase 02D.5-A.1 and A.2 remain blocked. Phase 02D.5-B and Phase 02D.6 were not started.
This work prepares the test environment and cases; it does not claim WorkManager runtime
acceptance or backend idempotency.

## 1. Executive summary

The real production `SyncWorker` now accepts an injectable dependency provider. Instrumentation
fixtures provide a separately named Room database, test-only preferences/session, loopback-only
MockWebServer, and a WorkManager `WorkerFactory` that refuses a database whose name is not
`tuntas_sync_runtime_test`. The existing unsafe A.1 test fixture was replaced with isolated
fixtures and prepared cases for A–I.

The test sources compiled and the Android-test APK packaged. Thirty-two Android JVM unit tests
executed and passed. A Gradle Managed Device was registered, and its exact test task was
inspected using `--dry-run`. No instrumented test, preflight, A–I scenario, connected-device
test, ADB command, or backend request was executed. Therefore isolation assertions have not yet
been observed on a device and the verdict remains **BLOCKED**.

## 2. Source audit and dependency design

Before this change, `SyncWorker` obtained its API, Room database, current account, scheduler,
clock, and successful-sync persistence through `TuntasApplication.getAppContainer()`. The
default WorkManager constructor continues to use that production provider.

The bounded test seam is `SyncWorkerDependencies`:

- The normal two-argument Worker constructor resolves the production `AppContainer`.
- A three-argument constructor accepts a dependency provider; the Worker's production sync
  logic remains the same.
- `AppContainer` implements the provider using its existing API, Room, session lookup,
  scheduler, system clock, and last-sync preference.
- The post-claim callback defaults to a no-op in production and is overridden by the test
  provider to coordinate cancellation/interruption cases.
- `TuntasApplication` creates `AppContainer` lazily so merely starting the instrumentation
  process does not eagerly initialize application Room or encrypted preferences.

`SyncScheduler`, the DAO claim/update SQL, `SyncOutboxEntity`, Room schema version 7, migrations,
API contracts, retry policy, 10-minute lease, account gate, unique-work name/policy, and
conflict-handling rules were not changed for this harness.

## 3. Isolation design

| Boundary | Test implementation | Guard / present evidence |
|---|---|---|
| Room | `Room.databaseBuilder(testContext, TuntasDatabase.class, "tuntas_sync_runtime_test")` | Test context must not have the target package name. The fixture and WorkerFactory assert the exact database name. Teardown closes and deletes only this named test database. |
| Preferences/session | `sync_runtime_test_session` in the instrumentation package | Constructor rejects the target package. Uses fixture account IDs and synthetic access/refresh tokens; supports sign-in, account switch, token rotation, sign-out, and cleanup. No token is written to logs. |
| Worker dependencies | `SyncRuntimeWorkerTestDependencies` plus a test `WorkerFactory` | Injects the test Room instance, session, test clock, scheduler, and Retrofit API. It does not call `TuntasApplication`, `AppContainer`, `TuntasDatabase.getInstance`, `TokenVault`, or the production API base URL. |
| HTTP | MockWebServer `4.12.0` as `androidTestImplementation` | Server binds to `127.0.0.1`; Retrofit receives its URL from the test server, not `BuildConfig.API_BASE_URL`. No production server or PostgreSQL is used. |
| WorkManager | `WorkManagerTestInitHelper`, `TestDriver`, and custom `WorkerFactory` | Initialized with the instrumentation context and test executors. The test WorkerFactory rejects any database other than the named test database. |

Static inspection of the new test fixture files found no references to the production database
name, `TuntasDatabase.getInstance`, `AppContainer`, `TokenVault`, encrypted preferences, or
`BuildConfig.API_BASE_URL`. The instrumentation test compares the test and target package names.
These checks and assertions **compiled but were not executed**; they are not device-side proof.

The Room test database uses the production Room entities/DAOs to exercise actual Worker logic;
no production schema or migration was added. The fixture uses a unique filename and does not
call the production database singleton.

## 4. HTTP harness and idempotency recorder

The local server queues fixtures for successful Matter acknowledgement, retryable HTTP failure,
401, revision conflict, and invalid acknowledgement. It records request count, operation UUID,
account/user ID derived from the synthetic authorization header, workspace ID, entity ID, HTTP
status, loopback host, mutation count, duplicate-request count, and duplicate-mutation count.
The in-memory recorder treats an operation UUID as the mutation idempotency key.

This recorder is a **test-server model**, not evidence that the production FastAPI/PostgreSQL
backend enforces idempotency. No server was started in this run; actual request and mutation
counts are unavailable.

## 5. Prepared scenarios

All cases below are present in
`SyncWorkerLeaseRecoveryInstrumentedTest.java`. They were **compiled only**.

| Case | Prepared behavior and assertions |
|---|---|
| Isolation preflight | Checks test package/database/session and loopback URL; expects no HTTP requests. Not executed. |
| A. Active lease early rerun | Runs immediate and delayed WorkManager items; asserts active row remains `PROCESSING` with unchanged timestamp, delayed work is enqueued/executed, and request count is zero. |
| B. Lease expiry without UI activity | Advances the injected clock past lease expiry, triggers delayed work with `TestDriver`, and checks the outbox becomes `SYNCED` with one recorded test-server mutation. |
| C. Account switch after claim | Blocks after Account A's claim, switches session to B under `SyncAccountGate`, and asserts no request, no B claim of A's row, and A-scoped recovery. |
| D. Worker interruption | Cancels a worker while blocked after claim, verifies `CANCELLED`/`PROCESSING`, reinitializes the test WorkManager, then starts fresh work after lease expiry. This models worker/WorkManager reinitialization, **not an operating-system application process death**. |
| E. Concurrent claims | Enqueues two independent actual `SyncWorker` requests, pauses the first after its claim, and lets the second claim another operation. Checks each operation is claimed once, both rows sync, and request/mutation UUIDs are distinct. |
| F. Same UUID replay | Models a committed mutation followed by HTTP 503 and retries the same UUID; asserts two requests but one test-server mutation and one duplicate-mutation observation. |
| G. Retryable response | Models HTTP 503 without mutation, advances the test clock, then acknowledges the retry; checks retry and terminal Room state. |
| H. Authentication block/resume | Models 401, verifies `BLOCKED_AUTH`, verifies Account B cannot unblock Account A's row, and resumes only after returning to Account A. |
| I. Revision conflict | Models structured 409 conflict and asserts `CONFLICT`, retained snapshot/conflict ID, and no automatic retry/mutation. |

The concurrent-claim case intentionally creates two independent WorkRequests to stress the atomic
DAO claim; it is not a test of the scheduler's unique-work enqueue policy. The production
`SyncScheduler` implementation and its `APPEND_OR_REPLACE` policy were left unchanged.

## 6. Device isolation

Gradle Managed Devices now declares exactly one local managed device named
`tuntasManagedRuntime021A1` (Pixel 2, API 37, Google system image). The generated task is
`:app:tuntasManagedRuntime021A1DebugAndroidTest`; its distinct name avoids ambiguity with the
existing `TuntasRuntime021A1` AVD. It uses the managed-device provider rather than
`connectedDebugAndroidTest`.

The following configuration checks were performed:

- `:app:tasks --all` registered `tuntasManagedRuntime021A1Setup` and
  `tuntasManagedRuntime021A1DebugAndroidTest`.
- `:app:tuntasManagedRuntime021A1DebugAndroidTest --dry-run` showed the managed-device setup and
  managed test task; it did not show a connected-device test task.
- The managed test task was **not executed**, so no device was booted, no device inventory was
  captured, and no test-runner device-selection log exists.
- No ADB or emulator command was issued during A.3. TECNO KM7 was not targeted. This report
  makes no new claim about the physical device's current state.

The task configuration gives a dedicated managed-device route, but the absence of an executed
device-side preflight means runtime isolation is still **unverified**. Do not use a connected
Gradle test task for these scenarios.

## 7. Commands and actual results

Commands below ran from PowerShell on Windows; `-p` points to the canonical Android project.

| Command | Actual result |
|---|---|
| `& 'C:\Project\TUNTAS\android\gradlew.bat' -p 'C:\Project\TUNTAS\android' :app:tasks --all` (initial managed-device DSL attempt) | **Failed** during configuration: initial `devices` DSL was unresolved. Corrected to `testOptions.managedDevices.localDevices`. |
| `& 'C:\Project\TUNTAS\android\gradlew.bat' -p 'C:\Project\TUNTAS\android' :app:tasks --all` after correction | **BUILD SUCCESSFUL**; the corrected `localDevices` DSL registered one managed device and its setup/test tasks. |
| `& 'C:\Project\TUNTAS\android\gradlew.bat' -p 'C:\Project\TUNTAS\android' :app:testDebugUnitTest :app:assembleDebug :app:compileDebugAndroidTestJavaWithJavac -PincludeSyncRuntimeAcceptance=true` (first compile attempt) | Overall build **failed** because the HTTP fixture caught an `IOException` that `Buffer.readUtf8()` does not throw. The unit-test task executed in this graph; its XML reports 32 tests, 0 failures/errors/skips. |
| `& 'C:\Project\TUNTAS\android\gradlew.bat' -p 'C:\Project\TUNTAS\android' :app:testDebugUnitTest :app:assembleDebug :app:compileDebugAndroidTestJavaWithJavac -PincludeSyncRuntimeAcceptance=true` (after removing the invalid catch) | **BUILD SUCCESSFUL**. Debug APK assembled; `compileDebugAndroidTestJavaWithJavac` compiled the runtime acceptance class. The JVM test task was up to date from its completed run. |
| `& 'C:\Project\TUNTAS\android\gradlew.bat' -p 'C:\Project\TUNTAS\android' :app:testDebugUnitTest --rerun-tasks` | **BUILD SUCCESSFUL**; explicitly executed the JVM suite. XML: 32 tests, 0 failures, 0 errors, 0 skipped. |
| `& 'C:\Project\TUNTAS\android\gradlew.bat' -p 'C:\Project\TUNTAS\android' :app:compileDebugAndroidTestJavaWithJavac -PincludeSyncRuntimeAcceptance=true` | **BUILD SUCCESSFUL** after final test fixture edits. Runtime test class `.class` file exists. |
| `& 'C:\Project\TUNTAS\android\gradlew.bat' -p 'C:\Project\TUNTAS\android' :app:assembleDebugAndroidTest -PincludeSyncRuntimeAcceptance=true` | **BUILD SUCCESSFUL**; test APK packaged. This is compilation/packaging, not test execution. |
| `& 'C:\Project\TUNTAS\android\gradlew.bat' -p 'C:\Project\TUNTAS\android' :app:tuntasManagedRuntime021A1DebugAndroidTest --dry-run -PincludeSyncRuntimeAcceptance=true` | **BUILD SUCCESSFUL**; task graph inspected only; no device or test started. |
| `:app:connectedDebugAndroidTest` | **Not run**. |
| Managed runtime preflight and scenarios A–I | **Not run**. |

The final JVM XML results are under
`android/app/build/test-results/testDebugUnitTest/`: 13 XML files, 32 tests, 0 failures,
0 errors, 0 skipped. The existing A.2 connected XML is retained from that earlier run and is
not A.3 evidence. No new instrumentation result XML was produced.

## 8. Evidence classification

### IMPLEMENTED

- Production Worker dependency seam and production `AppContainer` provider.
- Test-only Room database, preferences/session provider, loopback HTTP harness/recorder, and
  WorkManager test initialization/custom WorkerFactory.
- Prepared isolation preflight and A–I instrumentation cases.
- Single Gradle Managed Device configuration.

### COMPILED / PACKAGED

- Debug app build succeeded.
- Gated instrumentation Java sources compiled with
  `-PincludeSyncRuntimeAcceptance=true`.
- Instrumentation test APK assembled successfully.
- Managed-device task registration and dry-run task graph were checked.

### EXECUTED

- Android JVM unit tests: **32 passed, 0 failed, 0 errors, 0 skipped**.

### VERIFIED

- The configured managed task graph routes through the single named Gradle Managed Device task,
  not the connected-device task.
- Static source search found no production-storage/session/API-base-url access from the new
  fixture files.
- The code contains runtime assertions for test package/database and loopback host.

### BLOCKED / NOT TESTED

- Instrumented isolation preflight has not run on the managed device.
- Scenarios A–I have not run; WorkInfo and runtime outbox states are unavailable.
- No runtime request count, operation/account/workspace record, HTTP response, server mutation
  count, or duplicate mutation count exists.
- The in-memory recorder does not prove production backend idempotency or PostgreSQL mutation
  counts.
- No real process death/restart was simulated.
- No current ADB inventory or device-side proof that TECNO was absent from a runtime test exists.

## 9. APK artifacts

Latest debug app APK:

- Path: `android/app/build/outputs/apk/debug/app-debug.apk`
- Size: **9,119,304 bytes**
- Last write UTC: **2026-12-02T14:44:51.9623117Z**
- SHA-256: `E4C16ED5158C630432CC84CDDB39C3C69A8F5E4E650FBC6107A8E7F66FF53677`

Packaged instrumentation APK:

- Path: `android/app/build/outputs/apk/androidTest/debug/app-debug-androidTest.apk`
- Size: **1,559,359 bytes**
- Last write UTC: **2026-12-02T14:55:37.4161624Z**
- SHA-256: `EFB62752E2F5B8E5A2817DC04A14D5AE24756ADB9D61F830053501F9568B4D1E`

## 10. Files changed

- `android/app/build.gradle.kts`
- `android/app/src/main/java/id/mfahmifauzy/tuntas/TuntasApplication.java`
- `android/app/src/main/java/id/mfahmifauzy/tuntas/core/common/AppContainer.java`
- `android/app/src/main/java/id/mfahmifauzy/tuntas/data/sync/SyncWorker.java`
- `android/app/src/main/java/id/mfahmifauzy/tuntas/data/sync/SyncWorkerDependencies.java`
- `android/app/src/androidTest/java/id/mfahmifauzy/tuntas/data/sync/SyncRuntimeDatabaseFixture.java`
- `android/app/src/androidTest/java/id/mfahmifauzy/tuntas/data/sync/SyncRuntimeHttpHarness.java`
- `android/app/src/androidTest/java/id/mfahmifauzy/tuntas/data/sync/SyncRuntimeTestSession.java`
- `android/app/src/androidTest/java/id/mfahmifauzy/tuntas/data/sync/SyncRuntimeWorkerTestDependencies.java`
- `android/app/src/androidTest/java/id/mfahmifauzy/tuntas/data/sync/SyncWorkerLeaseRecoveryInstrumentedTest.java`
- `docs/reports/PHASE_02D_5A_3_ISOLATED_TEST_HARNESS_REPORT.md`
- `docs/IMPLEMENTATION_STATUS.md`
- `docs/DEVELOPMENT_ROADMAP.md`
- `docs/reports/PHASE_02D_5_FINAL_REPORT.md`

No backend source, PostgreSQL schema, Room schema/migration, API contract, production credentials,
or device data was changed by A.3.

## 11. Remaining gate

Next, run the isolation preflight only through
`:app:tuntasManagedRuntime021A1DebugAndroidTest` after confirming the dedicated managed device boots.
Do not invoke `connectedDebugAndroidTest`. Inspect the device and preflight output before
allowing any A–I scenario. The preflight itself and all runtime acceptance remain pending.

**Phase 02D.5 remains IN PROGRESS / BLOCKED — NOT COMPLETE. A.1 and A.2 remain BLOCKED.
Do not start Phase 02D.5-B or Phase 02D.6.**
