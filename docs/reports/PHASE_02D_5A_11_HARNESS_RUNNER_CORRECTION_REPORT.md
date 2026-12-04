# Phase 02D.5-A.11 - Harness-Targeted Physical Runner Correction and Static Verification

**Verdict: IMPLEMENTED - STATICALLY VALIDATED - PHYSICAL RUNTIME STILL BLOCKED**

**Project status:** `Phase 02D.5 IN PROGRESS / BLOCKED - NOT COMPLETE`

**No physical device, ADB, USB inventory, APK installation, instrumentation execution,
WorkManager runtime execution, backend access, or A-I scenario was executed.**

## 1. Initial audit findings

- The harness variant already exists as `syncRuntimeHarness` with application ID
  `id.mfahmifauzy.tuntas.syncruntimeharness`.
- Normal debug remains `id.mfahmifauzy.tuntas`; normal debug and harness application identities
  are distinct.
- `SyncRuntimeHarnessApplication` is a no-op `Application` and does not create production
  session, Room, WorkManager, or scheduler state.
- The harness manifest removes only `androidx.work.WorkManagerInitializer`; the Startup provider,
  EmojiCompat, ProcessLifecycle, and ProfileInstaller initializers remain.
- The harness instrumentation manifest uses
  `androidx.test.runner.AndroidJUnitRunner` and targets
  `id.mfahmifauzy.tuntas.syncruntimeharness`.
- The exact harness instrumentation test is
  `id.mfahmifauzy.tuntas.data.sync.SyncRuntimeHarnessIsolationPreflightInstrumentedTest`.
- A dedicated harness runner and common validator already existed. The audit found no fallback to
  normal debug APK or normal debug instrumentation in their stage plans.
- The A.10 implementation report and generated build metadata match the current repository.

## 2. Dedicated runner

The dedicated entry point is
[scripts/Invoke-SyncRuntimeHarnessPreflight.ps1](../../scripts/Invoke-SyncRuntimeHarnessPreflight.ps1),
with shared validation in
[scripts/SyncRuntimeHarnessPreflight.Common.ps1](../../scripts/SyncRuntimeHarnessPreflight.Common.ps1).

The runner:

- requires explicit preflight owner approval and separate instrumentation approval;
- requires an explicit ADB executable path and explicit authorized serial;
- separates `Preflight` from `Instrumentation`;
- never launches instrumentation during preflight;
- requires exactly one authorized USB-connected TECNO KM7 Android 15/API 35 device;
- redacts serial-bearing text to the deterministic alias `DEVICE-01`;
- validates canonical harness application and instrumentation APK paths, output metadata,
  application/instrumentation package identity, variants, certificate, pair freshness, and
  exact target package/runner class;
- uses only `adb install -r` for the two future instrumentation-stage installs;
- restricts evidence to `docs/reports/evidence/phase_02d_5a_8/`;
- records no raw serial, no raw ADB inventory, and no A-I scenario.

## 3. Static runner verification

The static test suite is
[scripts/tests/SyncRuntimeHarness.Runner.Tests.ps1](../../scripts/tests/SyncRuntimeHarness.Runner.Tests.ps1).

Results:

| Verification | Result |
|---|---|
| Harness runner static gate | 163 assertions, 0 failures, exit 0 |
| Harness isolation static gate | 85 assertions, 0 failures, exit 0 |
| Existing A.9 common runner gate | 79 assertions, 0 failures, exit 0 |
| PowerShell syntax | 0 parse errors in the harness runner, harness common module, and runner test |

The runner tests cover normal/debug rejection, wrong target/runner, stale/mismatched APK pairs,
missing artifacts, wrong certificates, duplicate devices, owner approval, device properties,
USB transport, serial redaction, evidence paths, attempt reuse, preflight/instrumentation stage
separation, no fallback, no destructive command, and exact test-class eligibility.

## 4. Production behavior and manifests

Normal debug and release source manifests retain `TuntasApplication`, the production launcher, and
normal WorkManager initialization. The harness source and merged manifests use
`SyncRuntimeHarnessApplication`, remove the launcher in the source/variant manifest, and remove only
the WorkManager startup metadata node.

The production source manifest baseline remains
`B6CA5749F0CA017216771F9751E678963F1F0BA597630F409A49BB7E203F7F39`.

The `SyncWorkScheduler` seam remains testable without replacing production scheduler behavior.
No production API contract, PostgreSQL schema, Alembic migration, Room source-of-truth behavior,
or normal application initialization was changed in A.11.

Android JVM regression testing completed:

- `:app:testDebugUnitTest --rerun-tasks --no-configuration-cache`
- 32 tests, 0 failures, 0 errors, 0 skipped, 13 XML suites, exit 0.

## 5. Exact Gradle validation

The Android commands were run from `android/` with `--no-configuration-cache` and no `--continue`.

| Task | Result | Exit |
|---|---|---:|
| `:app:processDebugMainManifest :app:processReleaseMainManifest :app:processSyncRuntimeHarnessMainManifest --rerun-tasks` | `BUILD SUCCESSFUL`; 6 tasks executed | 0 |
| `:app:processDebugManifest :app:processReleaseManifest :app:processSyncRuntimeHarnessManifest --rerun-tasks` | `BUILD SUCCESSFUL`; 12 tasks executed | 0 |
| `:app:compileDebugJavaWithJavac :app:compileReleaseJavaWithJavac :app:compileSyncRuntimeHarnessJavaWithJavac --rerun-tasks` | `BUILD SUCCESSFUL` | 0 |
| `:app:testDebugUnitTest --rerun-tasks` | `BUILD SUCCESSFUL`; 32 tests passed | 0 |
| `:app:compileSyncRuntimeHarnessAndroidTestJavaWithJavac -PsyncRuntimeHarnessTestBuild=true --rerun-tasks` | `BUILD SUCCESSFUL`; exact harness class filter printed | 0 |
| `:app:assembleDebug :app:assembleSyncRuntimeHarness :app:assembleSyncRuntimeHarnessAndroidTest -PsyncRuntimeHarnessTestBuild=true --rerun-tasks` | `BUILD SUCCESSFUL`; 101 tasks executed | 0 |

The managed device and Android test execution task graphs were not invoked.

## 6. Generated manifest proof

| Variant | Package/application ID | Application class | WorkManager initializer | Launcher |
|---|---|---|---|---|
| Debug | `id.mfahmifauzy.tuntas` | `id.mfahmifauzy.tuntas.TuntasApplication` | Present | Present |
| Release | `id.mfahmifauzy.tuntas` | `id.mfahmifauzy.tuntas.TuntasApplication` | Present | Present |
| Harness | `id.mfahmifauzy.tuntas.syncruntimeharness` | `id.mfahmifauzy.tuntas.harness.SyncRuntimeHarnessApplication` | Absent | Absent |
| Harness test | `id.mfahmifauzy.tuntas.syncruntimeharness.test` | n/a | n/a | n/a |

The generated harness test manifest declares:

- runner: `androidx.test.runner.AndroidJUnitRunner`
- target package: `id.mfahmifauzy.tuntas.syncruntimeharness`
- test class: `id.mfahmifauzy.tuntas.data.sync.SyncRuntimeHarnessIsolationPreflightInstrumentedTest`

## 7. Fresh APK verification

| Artifact | Path | Size | SHA-256 | Package/identity | Signing certificate SHA-256 |
|---|---|---:|---|---|---|
| Normal debug | `android/app/build/outputs/apk/debug/app-debug.apk` | 9,066,021 | `7E7374DAF68BDE2928C4FA5B78504A231146BB92869F81830BB3ACB74B3C42BD` | `id.mfahmifauzy.tuntas` / debug | `02808bd2c499789a9be8d8c8090ec1328320be1583491c4a62d4b0b9ee5d36e7` |
| Harness application | `android/app/build/outputs/apk/syncRuntimeHarness/app-syncRuntimeHarness.apk` | 9,066,161 | `FA58F6A7AA39438FE01D6414F840920522454C224D4D39744531D4D2B32D8145` | `id.mfahmifauzy.tuntas.syncruntimeharness` / syncRuntimeHarness | `02808bd2c499789a9be8d8c8090ec1328320be1583491c4a62d4b0b9ee5d36e7` |
| Harness instrumentation | `android/app/build/outputs/apk/androidTest/syncRuntimeHarness/app-syncRuntimeHarness-androidTest.apk` | 925,167 | `F2E728E7CBE5D5DA4033581D61B3C9B8075A9473DBAD60A0FB0311D09D2567F7` | `id.mfahmifauzy.tuntas.syncruntimeharness.test` / syncRuntimeHarnessAndroidTest | `02808bd2c499789a9be8d8c8090ec1328320be1583491c4a62d4b0b9ee5d36e7` |

The instrumentation APK targetPackage is exactly the harness application ID. All three APKs used
the same expected Android debug certificate and were independently inspected with `aapt` and
`apksigner`.

## 8. Host resource gate

The measured host values were:

- total physical memory: 8,315,834,368 bytes;
- available physical memory: 649,166,848 bytes;
- C: free disk: 112,793,649,152 bytes;
- C: total disk: 510,723,616,768 bytes.

No emulator memory threshold was invented or imposed. Host readiness remains `UNVERIFIED`.
No physical device resource or USB inventory was inspected.

## 9. Privacy and evidence

No A.11 physical evidence attempt directory was created. No raw serial or ADB inventory was
persisted. New tests use synthetic serials only. Existing historical evidence was preserved.

## 10. Final state

- Verdict: `IMPLEMENTED - STATICALLY VALIDATED`
- Phase status: `Phase 02D.5 IN PROGRESS / BLOCKED - NOT COMPLETE`
- Device access: NO
- ADB: NO
- Emulator: NO
- APK installation: NO
- Instrumentation: NO
- WorkManager/SyncWorker runtime: NO
- Backend/PostgreSQL: NO
- A-I scenarios: NO

The dedicated harness runner is **statically eligible** for a future separate owner-authorized
physical preflight, but this phase did not authorize or execute that preflight.

Recommended next phase remains **no advance**: a separate future owner-authorized harness
physical preflight must pass the real device/resource gate before any Phase 02D.5-B or 02D.6 work.
