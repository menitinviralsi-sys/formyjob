# Phase 02D.5-A.7 — Physical Device WorkManager Runtime Harness Preparation

**Verdict: PREPARATION COMPLETE — RUNTIME NOT EXECUTED**  
**Official Phase 02D.5 status: IN PROGRESS / BLOCKED — NOT COMPLETE**  
**Phase 02D.5-B / Phase 02D.6: NOT STARTED**

## Scope and safety

This work prepared a physical TECNO KM7 / Android 15 (API 35) preflight route. It did not
install an APK, run instrumentation, run WorkManager, execute scenarios A–I, or contact any
backend. No ADB, emulator, connected-test, managed-device, or physical-device command was run.
The physical device was not accessed.

The existing managed-device configuration was left unchanged. The new physical runner path
uses direct ADB calls only after explicit serial selection and an exact one-device inventory;
it has no Gradle connected/managed-test fallback.

## Harness changes

- Added `SyncRuntimePhysicalIsolationPreflightInstrumentedTest`. Its `@Before` validates TECNO
  manufacturer, KM7 model, API 35, and distinct target/instrumentation package names before
  opening any test database. Assertions cover the exact `tuntas_sync_runtime_test` Room database
  under instrumentation storage, the `sync_runtime_test_session` preferences file, synthetic
  account/token fixtures, isolated WorkerFactory acceptance and explicit rejection of
  `tuntas_local_cache`, and a loopback-only HTTP base URL distinct from the configured API URL.
- The test asserts zero outbox rows, HTTP requests, server mutations, and duplicate requests. It
  does not invoke a worker or schedule WorkManager work. Cleanup is limited to the named test
  database, preferences, and local HTTP server.
- Added the separate Gradle property
  `-PphysicalRuntimePreflightOnly=true`, which selects only the new class. It requires
  `-PincludeSyncRuntimeAcceptance=true` and cannot be combined with the managed preflight filter.
- Extended `SyncRuntimeHttpHarness` fixtures for 403, 429 with `Retry-After`, 500/503,
  connection interruption, timeout, and acknowledgement replay. The existing recorder tracks
  operation UUIDs and counts distinct mutations/duplicate submissions; these are test-harness
  capabilities, not production backend idempotency evidence. No dependency change was needed:
  the existing Android-test dependency is MockWebServer 4.12.0.
- Added `scripts/run-physical-sync-preflight.ps1`. It requires an explicitly supplied ADB path
  and serial; accepts exactly one matching online device; rejects emulator, wireless serial
  patterns, extra/unknown devices, and connections without USB transport metadata; and checks
  read-only manufacturer/model/API/boot properties before continuing. APK package names,
  signatures, and SHA-256 values are inspected before installation.
- The script requires `-ConfirmOwnerApprovedPreflight` before any install or instrumentation
  command. It uses only explicitly `-s`-targeted ADB commands after inventory validation, installs
  with `adb install -r` only (no uninstall/clear-data path), and invokes only the exact physical
  preflight class. It captures ADB stdout/stderr/exit codes, host UTC process events, guest
  monotonic logcat, a host/guest uptime anchor, host memory/disk snapshots, and creates JUnit XML
  and HTML from the runner output. The script was syntax-parsed but never executed.

## Build and verification evidence

| Category | Command/result | Evidence meaning |
|---|---|---|
| Android JVM tests | `:app:testDebugUnitTest --rerun-tasks` — **32 passed, 0 failures, 0 errors, 0 skipped** | Actually executed; XML under `android/app/build/test-results/testDebugUnitTest/` |
| Initial unit-test invocation | Same task without `--rerun-tasks` — `UP-TO-DATE` | Not counted as test execution |
| Debug APK | `:app:assembleDebug --rerun-tasks` — **BUILD SUCCESSFUL** | APK packaged; not installed |
| Instrumentation source compilation | `:app:compileDebugAndroidTestJavaWithJavac -PincludeSyncRuntimeAcceptance=true -PphysicalRuntimePreflightOnly=true --rerun-tasks` — **BUILD SUCCESSFUL** | Source compiled; no test method executed |
| Instrumentation APK | `:app:assembleDebugAndroidTest -PincludeSyncRuntimeAcceptance=true -PphysicalRuntimePreflightOnly=true --rerun-tasks` — **BUILD SUCCESSFUL** | APK packaged; not installed |
| PowerShell script syntax | `Parser::ParseFile(...)` reported no syntax errors | Static parse only; script body was not invoked |
| Existing connected tests | **NOT RUN** | No device access |
| WorkManager runtime / A–I | **NOT RUN** | No runtime evidence |

The Gradle output printed the exact physical class filter:

```text
id.mfahmifauzy.tuntas.data.sync.SyncRuntimePhysicalIsolationPreflightInstrumentedTest
```

The debug APK is `android/app/build/outputs/apk/debug/app-debug.apk`:

- Size: **9,065,901 bytes**
- Filesystem write time: **2026-12-02T17:38:37.9431947Z**
- SHA-256: `BB991098B5D058A91D47495C6781D84E4B5EC7D0D027DA97610CE7BF9ACE352D`

The instrumentation APK is `android/app/build/outputs/apk/androidTest/debug/app-debug-androidTest.apk`:

- Size: **926,419 bytes**
- Filesystem write time: **2026-12-02T17:40:53.2844021Z**
- SHA-256: `7D3B7E06193427CEF00F7B8A3ACB4DB2B6FFF43CBD765160E78BD48C9B7EDDD0`

All four build/test commands exited 0. The debug build emitted the existing API 37 managed-image
page-alignment warning; no managed-device task was run and no setting was changed.

## Exact commands executed

From `C:\Project\TUNTAS\android`:

```powershell
.\gradlew.bat :app:testDebugUnitTest --no-configuration-cache --console=plain
.\gradlew.bat :app:testDebugUnitTest --rerun-tasks --no-configuration-cache --console=plain
.\gradlew.bat :app:assembleDebug --rerun-tasks --no-configuration-cache --console=plain
.\gradlew.bat :app:compileDebugAndroidTestJavaWithJavac -PincludeSyncRuntimeAcceptance=true -PphysicalRuntimePreflightOnly=true --rerun-tasks --no-configuration-cache --console=plain
.\gradlew.bat :app:assembleDebugAndroidTest -PincludeSyncRuntimeAcceptance=true -PphysicalRuntimePreflightOnly=true --rerun-tasks --no-configuration-cache --console=plain
```

The script syntax-only check was:

```powershell
$tokens = $null
$parseErrors = $null
[System.Management.Automation.Language.Parser]::ParseFile(
  'C:\Project\TUNTAS\scripts\run-physical-sync-preflight.ps1',
  [ref]$tokens,
  [ref]$parseErrors
) | Out-Null
```

No ADB, emulator, install, `connectedDebugAndroidTest`, `connectedCheck`, managed-device,
instrumentation-runner, or backend command was executed.

One initial local artifact-summary PowerShell one-liner exited 1 with a parser error
(`An empty pipe element is not allowed`) before its summary operations ran. The corrected
read-only XML/hash aggregation exited 0 and produced the totals and APK hashes above; this had no
effect on Gradle outputs or device state.

## Files changed

- `android/app/build.gradle.kts`
- `android/app/src/androidTest/java/id/mfahmifauzy/tuntas/data/sync/SyncRuntimePhysicalIsolationPreflightInstrumentedTest.java`
- `android/app/src/androidTest/java/id/mfahmifauzy/tuntas/data/sync/SyncRuntimeHttpHarness.java`
- `scripts/run-physical-sync-preflight.ps1`
- `docs/reports/PHASE_02D_5A_7_PHYSICAL_DEVICE_HARNESS_REPORT.md`
- `docs/IMPLEMENTATION_STATUS.md`
- `docs/DEVELOPMENT_ROADMAP.md`
- `docs/reports/PHASE_02D_5_FINAL_REPORT.md`

Production business logic, backend, API, database schema/migrations, and session implementation
were not changed. The Android Gradle configuration changed only to add the test-only runner
filter; the new Java class and HTTP fixture changes are under `androidTest`.

## Implementation report summary

| Item | Result |
|---|---|
| Final verdict | **PREPARATION COMPLETE — RUNTIME NOT EXECUTED** |
| Physical-device compatibility | Harness and APKs compile/package; TECNO runtime behavior is unverified |
| Emulator dependency in physical preflight path | **NO**; managed-device config remains unchanged elsewhere |
| Storage/session isolation | Instrumentation context, named test Room DB/preferences, synthetic account/tokens; runtime assertions not executed |
| WorkerFactory / HTTP | Isolated DB accepted, production DB name rejected; loopback fixtures/recorder prepared |
| Explicit ADB targeting | Mandatory caller-supplied serial/path, one online USB device, identity checks, serial-targeted commands |
| Production runtime/backend/API/Room/session source changed | **NO** |
| Android Gradle build configuration changed | **YES**, only to add the test-only class filter |
| Physical device accessed | **NO** |
| APK installed | **NO** |
| Runtime instrumentation executed | **NO** |
| Backend request executed | **NO** |
| A–I executed | **NO** |
| Existing connected tests | **NOT RUN** |

## Remaining blockers and next action

- The physical device identity, USB transport metadata, available device storage, APK installation,
  and actual instrumentation behavior remain unverified because no device was accessed.
- Compilation does not prove instrumentation isolation, zero production-data changes, or runtime
  success. The test assertions and script collectors have not run.
- No HTTP request/mutation or WorkManager state was observed. MockWebServer replay accounting
  cannot substitute for production backend idempotency evidence.
- The A.6 host readiness measurement was below the 16,384 MiB available-RAM target; resources
  were not re-measured for A.7.
- The script deliberately fails closed if ADB does not expose a USB transport marker. Confirm
  that behavior on a separately approved isolated test setup before any physical-device run.

**Recommendation:** Request explicit project-owner approval for a separate, isolated physical
preflight. Before that approval, do not invoke the script with its confirmation switch. This
preparation does not authorize installation or runtime testing.

**A.7 result:** Harness preparation and build verification complete; physical runtime preflight
remains **BLOCKED / NOT EXECUTED**. Phase 02D.5 remains **IN PROGRESS / BLOCKED — NOT COMPLETE**.
Phase 02D.5-B and Phase 02D.6 remain **NOT STARTED**.
