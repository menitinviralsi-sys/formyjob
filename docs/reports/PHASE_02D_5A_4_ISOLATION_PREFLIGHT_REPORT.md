# Phase 02D.5-A.4 — Isolated Runtime Preflight

**Verdict: BLOCKED — NOT PASS**

Phase 02D.5 remains **IN PROGRESS / BLOCKED — NOT COMPLETE**. Phases 02D.5-A.1 and A.2 remain
blocked; A.3 harness work remains implemented/compiled but not runtime-accepted. Phase 02D.5-B
and Phase 02D.6 have not started.

This execution attempted only the isolation preflight on the Gradle Managed Device
`tuntasManagedRuntime021A1`. No A–I scenario was selected or executed, and no connected-device
task or physical-device ADB command was run.

## Result summary

| Category | Result |
|---|---|
| IMPLEMENTED | Dedicated `SyncRuntimeIsolationPreflightInstrumentedTest`, runner class filter, and test-only WorkerFactory database-name guard. |
| COMPILED | Instrumentation Java compilation and `assembleDebugAndroidTest` succeeded, including the test-storage directory fix. |
| EXECUTED | The preflight method executed once on the managed device and failed in setup before reaching the test body. |
| VERIFIED | Dry-run task graph contained the named managed-device setup/test tasks and no connected-device task. Runtime runner invocation and XML each selected exactly the preflight method. The early device/package/name checks were reached before the Room open error. |
| BLOCKED | Test-only Room database file creation failed because the instrumentation package data directory did not exist. A source fix was compiled, but the next run could not install the debug APK (`package` service broken pipe), so the fix has no runtime evidence. |
| NOT TESTED | Session/preferences assertions, WorkerFactory accept/reject assertions, HTTP loopback and request-count assertions, outbox query, fixture cleanup, and all WorkManager behavior. |

The only produced preflight XML reports **1 test, 1 failure, 0 errors, 0 skipped**. The test runner
started `verifiesIsolationBoundariesWithoutRunningWork` in
`SyncRuntimeIsolationPreflightInstrumentedTest`; the failure was a `SQLiteCantOpenDatabaseException`
for the test-package path `/data/user/0/id.mfahmifauzy.tuntas.test/databases/tuntas_sync_runtime_test`
because the `databases` directory did not exist. The exception occurred in setup at the explicit
test-database open. The test body did not run.

## Audit and source changes

The A.3 harness and the current `SyncWorker` dependency seam were audited before this attempt.
The preflight is now separate from `SyncWorkerLeaseRecoveryInstrumentedTest`, whose A–I cases
remain intact. The preflight does not initialize WorkManager, construct a Worker, schedule work,
or call a sync API.

Changes made for A.4:

- Added `SyncRuntimeIsolationPreflightInstrumentedTest` with managed-device/API, package,
  test-database, synthetic-session, WorkerFactory, loopback-URL, no-request, and no-outbox-change
  assertions.
- Added `runtimeIsolationPreflightOnly` Gradle property. When enabled with
  `includeSyncRuntimeAcceptance=true`, the Android test runner receives the exact class filter
  `id.mfahmifauzy.tuntas.data.sync.SyncRuntimeIsolationPreflightInstrumentedTest`.
- Extracted the test WorkerFactory to `SyncRuntimeTestWorkerFactory`; its database-name guard
  accepts only `tuntas_sync_runtime_test`. The preflight's production-name rejection check passes
  `tuntas_local_cache` as a string and does not open that database.
- Added test-only session package identity and HTTP harness host/port accessors.
- After the first runtime failure, updated `SyncRuntimeDatabaseFixture` to create the
  instrumentation package's own data directory before Room opens it. This change compiled, but
  the subsequent APK install failed before the test could verify it.

Static inspection of the preflight and its dedicated WorkerFactory found no use of
`TokenVault`, encrypted preferences, the production application container, WorkManager APIs, or
the production database singleton. `BuildConfig.API_BASE_URL` is only compared in the test body;
the test dependency provider constructs Retrofit from MockWebServer's URL. Because the first run
failed before the body and before session/server construction, these are source/configuration
checks, not runtime-verified isolation results.

No backend source, API contract, Room schema, migration, production credentials, or physical
device data was changed.

## Managed-device selection and task graph

Configured device: `tuntasManagedRuntime021A1`, Pixel 2 profile, API 37, Google x86_64 image.
The managed-device task output identified the device as `tuntasManagedRuntime021A1`; the first
attempt eventually started instrumentation on the managed emulator (Gradle's runner used
`emulator-5554`). Gradle logged repeated initial ADB attachment failures before the test runner
started. The preflight's API-37 and Google-emulator fingerprint checks were passed before setup
reached the database-open failure. No manual `adb devices`, physical-device command, wipe, or
reset was issued.

Dry-run command:

```powershell
Set-Location 'C:\Project\TUNTAS\android'
$env:JAVA_HOME = 'C:\Program Files\Java\jdk-24'
$env:PATH = "$env:JAVA_HOME\bin;$env:PATH"
.\gradlew.bat :app:tuntasManagedRuntime021A1DebugAndroidTest --dry-run `
  -PincludeSyncRuntimeAcceptance=true -PruntimeIsolationPreflightOnly=true `
  --no-configuration-cache --console=plain
```

The graph ended with:

```text
:app:tuntasManagedRuntime021A1Setup SKIPPED
:app:tuntasManagedRuntime021A1DebugAndroidTest SKIPPED
:app:mergeDebugAndroidTestTestResultProtos SKIPPED
BUILD SUCCESSFUL
```

No `connectedDebugAndroidTest` or other connected-device task appeared. Configuration output
reported the preflight class filter. The first execution log also records the runner invocation
with `-e class id.mfahmifauzy.tuntas.data.sync.SyncRuntimeIsolationPreflightInstrumentedTest`.
The XML contains only the one preflight method; no A–I test was selected.

## Commands and outcomes

Commands ran from the canonical `C:\Project\TUNTAS\android` project unless stated otherwise.

Exact test/build command lines (the initial compile attempt was run at the repository root):

```powershell
# Initial wrong-root attempt; rejected as evidence.
.\gradlew.bat :app:compileDebugAndroidTestJavaWithJavac :app:assembleDebugAndroidTest -PincludeSyncRuntimeAcceptance=true -PruntimeIsolationPreflightOnly=true

# Canonical project compile/package before the test-storage fix.
Set-Location 'C:\Project\TUNTAS\android'; $env:JAVA_HOME = 'C:\Program Files\Java\jdk-24'; $env:PATH = "$env:JAVA_HOME\bin;$env:PATH"; Write-Output "Gradle project: $(Get-Location)"; java -version; .\gradlew.bat :app:compileDebugAndroidTestJavaWithJavac :app:assembleDebugAndroidTest -PincludeSyncRuntimeAcceptance=true -PruntimeIsolationPreflightOnly=true --no-configuration-cache

# Managed-device task graph check.
Set-Location 'C:\Project\TUNTAS\android'; $env:JAVA_HOME = 'C:\Program Files\Java\jdk-24'; $env:PATH = "$env:JAVA_HOME\bin;$env:PATH"; $logDir = 'app\build\reports\phase-02d-5a-4'; New-Item -ItemType Directory -Force -Path $logDir | Out-Null; .\gradlew.bat :app:tuntasManagedRuntime021A1DebugAndroidTest --dry-run -PincludeSyncRuntimeAcceptance=true -PruntimeIsolationPreflightOnly=true --no-configuration-cache --console=plain 2>&1 | Tee-Object -FilePath "$logDir\managed-task-dry-run.log"; if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

# First managed-device execution; test failed during setup.
Set-Location 'C:\Project\TUNTAS\android'; $env:JAVA_HOME = 'C:\Program Files\Java\jdk-24'; $env:PATH = "$env:JAVA_HOME\bin;$env:PATH"; $logDir = 'app\build\reports\phase-02d-5a-4'; .\gradlew.bat :app:tuntasManagedRuntime021A1DebugAndroidTest -PincludeSyncRuntimeAcceptance=true -PruntimeIsolationPreflightOnly=true --no-configuration-cache --console=plain --info 2>&1 | Tee-Object -FilePath "$logDir\managed-preflight-execution.log"; if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

# Canonical project compile/package after the test-storage fix.
Set-Location 'C:\Project\TUNTAS\android'; $env:JAVA_HOME = 'C:\Program Files\Java\jdk-24'; $env:PATH = "$env:JAVA_HOME\bin;$env:PATH"; .\gradlew.bat :app:compileDebugAndroidTestJavaWithJavac :app:assembleDebugAndroidTest -PincludeSyncRuntimeAcceptance=true -PruntimeIsolationPreflightOnly=true --no-configuration-cache --console=plain

# Second managed-device attempt; APK installation failed before instrumentation.
Set-Location 'C:\Project\TUNTAS\android'; $env:JAVA_HOME = 'C:\Program Files\Java\jdk-24'; $env:PATH = "$env:JAVA_HOME\bin;$env:PATH"; $attempt = 'app\build\reports\phase-02d-5a-4\attempt-02'; New-Item -ItemType Directory -Force -Path $attempt | Out-Null; .\gradlew.bat :app:tuntasManagedRuntime021A1DebugAndroidTest -PincludeSyncRuntimeAcceptance=true -PruntimeIsolationPreflightOnly=true --no-configuration-cache --console=plain 2>&1 | Tee-Object -FilePath "$attempt\managed-preflight-execution.log"; if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
```

| Command | Outcome |
|---|---|
| Initial `.\gradlew.bat :app:compileDebugAndroidTestJavaWithJavac :app:assembleDebugAndroidTest ...` from repository root | Invalid project invocation; failed because that root uses the legacy project and selected JRE lacked `jlink`. Discarded as project-test evidence. |
| `:app:compileDebugAndroidTestJavaWithJavac :app:assembleDebugAndroidTest -PincludeSyncRuntimeAcceptance=true -PruntimeIsolationPreflightOnly=true --no-configuration-cache --console=plain` with JDK 24, before storage fix | **BUILD SUCCESSFUL** for the canonical Android project. |
| `:app:tuntasManagedRuntime021A1DebugAndroidTest --dry-run -PincludeSyncRuntimeAcceptance=true -PruntimeIsolationPreflightOnly=true --no-configuration-cache --console=plain` | **BUILD SUCCESSFUL**; task graph and configured filter inspected, no test execution. |
| `:app:tuntasManagedRuntime021A1DebugAndroidTest -PincludeSyncRuntimeAcceptance=true -PruntimeIsolationPreflightOnly=true --no-configuration-cache --console=plain --info` | Managed preflight method executed; **failed** during setup opening the test-only Room database. XML: 1 test, 1 failure. No A–I method ran. Gradle task failed. |
| Same compile/package command after adding test-package data-directory creation | **BUILD SUCCESSFUL**; the instrumentation source and APK were rebuilt. |
| `:app:tuntasManagedRuntime021A1DebugAndroidTest -PincludeSyncRuntimeAcceptance=true -PruntimeIsolationPreflightOnly=true --no-configuration-cache --console=plain` | Managed runner failed installing `app-debug.apk`: `Failure calling service package: Broken pipe (32)`. No new instrumentation result was produced; the runner reported no `test-result.pb`. No further retries were attempted. |

No Android JVM unit suite, debug-build regression suite, connected suite, or A–I scenario was run
as part of A.4. Instrumentation compilation is not a runtime pass.

## Isolation evidence by boundary

### Room and WorkerFactory

- The test context and target package differ; the fixture's package guard and preflight package
  assertions were passed before the database-open failure.
- The fixture's Room database name check completed for `tuntas_sync_runtime_test`; the exception
  path also names only that test database.
- The Room file was **not successfully created or opened** in attempt 1. The source now creates
  the instrumentation package data directory first, but attempt 2 failed before instrumentation.
- `tuntas_local_cache` was not opened. WorkerFactory acceptance/rejection was not reached at
  runtime; its production-name check remains compiled only.

### Session/preferences

Session setup occurs after the database open in `@Before`, so it was not reached. No runtime
evidence exists for test preferences, synthetic tokens, session cleanup, or production
`TokenVault` isolation. No production session was intentionally read or modified.

### HTTP and backend

The test HTTP harness and Retrofit test dependency are constructed after session setup; neither
was reached. Runtime host, port, URL comparison, and `MockWebServer` request count are therefore
**unavailable**, not observed as zero. The test did not invoke a worker or API request, and the
production backend was not contacted by the preflight path. Production idempotency and mutation
counts remain untested.

### WorkManager and outbox

The preflight contains no WorkManager initialization or worker scheduling. The test failed before
its body, so the read-only test outbox count assertion was not reached; no Room outbox state is
claimed. No worker state, claim, replay, or mutation occurred in this preflight attempt. System
logcat contains unrelated platform/Google-app WorkManager messages; they are not evidence of a
TUNTAS worker run.

### Main application data

The failed Room path was under the instrumentation package (`id.mfahmifauzy.tuntas.test`), not
the target application's package. The preflight did not invoke the production database or
preferences providers. No physical device or production backend was targeted. A before/after
snapshot of target-app data was not taken, so unchanged main-app data is not independently
verified.

## Test evidence and APK hashes

Attempt 1:

- XML: [`TEST-tuntasManagedRuntime021A1.xml`](./evidence/phase_02d_5a_4/attempt-01/TEST-tuntasManagedRuntime021A1.xml)
- Device logcat: [`preflight-logcat.txt`](./evidence/phase_02d_5a_4/attempt-01/preflight-logcat.txt)
- Filtered task output: [`managed-run-summary.txt`](./evidence/phase_02d_5a_4/attempt-01/managed-run-summary.txt)
- Task graph: [`managed-task-dry-run.log`](./evidence/phase_02d_5a_4/managed-task-dry-run.log)

Attempt 2 install failure: [`managed-run-summary.txt`](./evidence/phase_02d_5a_4/attempt-02/managed-run-summary.txt).
There is no attempt-2 test XML because instrumentation did not start.

Current APKs:

- Debug APK: `android/app/build/outputs/apk/debug/app-debug.apk`, 9,119,304 bytes,
  SHA-256 `E4C16ED5158C630432CC84CDDB39C3C69A8F5E4E650FBC6107A8E7F66FF53677` (unchanged).
- Instrumentation APK: `android/app/build/outputs/apk/androidTest/debug/app-debug-androidTest.apk`,
  1,559,359 bytes, SHA-256
  `A3F8CE5804AA06D1709ACEF86FAF0F283A008154138D73D40BCDA28818DB7CE4`.

## Changed files

- `android/app/build.gradle.kts`
- `android/app/src/androidTest/java/id/mfahmifauzy/tuntas/data/sync/SyncRuntimeDatabaseFixture.java`
- `android/app/src/androidTest/java/id/mfahmifauzy/tuntas/data/sync/SyncRuntimeHttpHarness.java`
- `android/app/src/androidTest/java/id/mfahmifauzy/tuntas/data/sync/SyncRuntimeIsolationPreflightInstrumentedTest.java`
- `android/app/src/androidTest/java/id/mfahmifauzy/tuntas/data/sync/SyncRuntimeTestSession.java`
- `android/app/src/androidTest/java/id/mfahmifauzy/tuntas/data/sync/SyncRuntimeTestWorkerFactory.java`
- `android/app/src/androidTest/java/id/mfahmifauzy/tuntas/data/sync/SyncRuntimeWorkerTestDependencies.java`
- `android/app/src/androidTest/java/id/mfahmifauzy/tuntas/data/sync/SyncWorkerLeaseRecoveryInstrumentedTest.java`
- `docs/IMPLEMENTATION_STATUS.md`
- `docs/DEVELOPMENT_ROADMAP.md`
- `docs/reports/PHASE_02D_5_FINAL_REPORT.md`
- `docs/reports/PHASE_02D_5A_4_ISOLATION_PREFLIGHT_REPORT.md`
- `docs/reports/evidence/phase_02d_5a_4/` (dry-run, XML, and filtered test/task logs)

## Remaining blockers and stop point

The test-only storage fix has not been runtime-verified, and the managed runner's subsequent APK
installation failed with a package-service broken pipe. Per the A.4 stop conditions, no further
device attempt was made. Runtime session, WorkerFactory rejection, loopback URL, request count,
outbox, and cleanup assertions remain blocked/not tested. The preflight is **not verified** and
Phase 02D.5-A cannot be marked PASS.

Stop here for audit. Do not run A–I, Phase 02D.5-B, or Phase 02D.6.
