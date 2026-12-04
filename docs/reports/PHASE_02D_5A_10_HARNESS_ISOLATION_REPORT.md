# Phase 02D.5-A.10 — Isolated Sync Runtime Harness Variant

**Verdict: BUILD-ONLY HARNESS ISOLATION PASS — RUNTIME NOT EXECUTED**  
**Phase 02D.5: IN PROGRESS / BLOCKED — NOT COMPLETE**  
**Phase 02D.5-A: BLOCKED — NO RUNTIME EVIDENCE**  
**Phase 02D.5-B / Phase 02D.6: NOT STARTED**

## Scope and stop line

A.10 created a separately identified Android `syncRuntimeHarness` variant for a future physical
WorkManager preflight and validated it through local builds, merged-manifest inspection, APK
inspection, JVM unit tests, and PowerShell static checks. It did **not** execute a physical or
connected preflight.

The following were **not executed**: ADB, emulator commands, USB device access, APK installation,
`connectedDebugAndroidTest`, managed-device execution, instrumentation, WorkManager or
`SyncWorker` runtime execution, backend/PostgreSQL/session access, application-data clearing,
uninstallation, and any A–I scenario. No device authorization was requested or exercised. No
A.10 runtime evidence directory exists.

No backend API, PostgreSQL schema, Alembic migration, or production synchronization contract was
changed. No normal `debug` or `release` application behavior was intentionally changed.

## Implementation

### Harness build variant

`android/app/build.gradle.kts` now creates a `syncRuntimeHarness` build type that:

- initializes from `debug`;
- appends `.syncruntimeharness` to the production application ID;
- keeps `isDebuggable = true`;
- uses the existing debug signing configuration;
- enables the debug cleartext placeholder for loopback HTTP;
- declares a `debug` matching fallback for unflavored dependencies.

The harness is not the default test target. `testBuildType = "syncRuntimeHarness"` is applied only
when `-PsyncRuntimeHarnessTestBuild=true` is supplied. That property also selects the exact
instrumentation class filter
`id.mfahmifauzy.tuntas.data.sync.SyncRuntimeHarnessIsolationPreflightInstrumentedTest`, and it is
mutually exclusive with the existing managed/physical preflight filters. Normal `debug` and
`release` variants remain available and unchanged in identity.

### Dedicated harness application and manifest

`android/app/src/syncRuntimeHarness/AndroidManifest.xml` replaces the production application class
with `id.mfahmifauzy.tuntas.harness.SyncRuntimeHarnessApplication` and removes the production
`MainActivity` from the harness only. The harness therefore has no launcher entry point, which
prevents an ordinary launch of the production UI. Other production activities remain declared but
are not exported and are not a normal launch path.

The manifest keeps the AndroidX Startup `InitializationProvider`. It removes **only** the
`androidx.work.WorkManagerInitializer` metadata node. `EmojiCompatInitializer`,
`ProcessLifecycleInitializer`, and `ProfileInstallerInitializer` remain. WorkManager services,
providers, and APIs are not globally removed or disabled.

`SyncRuntimeHarnessApplication` is a no-op `Application`. It does not create `AppContainer`,
production authentication or session storage, Room, the production WorkManager singleton, or sync
scheduling. Instrumentation creates its own explicit fixtures.

### Scheduler isolation seam

A small production interface, `SyncWorkScheduler`, now defines the two `schedule` operations used
by `SyncWorker`. Production `SyncScheduler` implements it, and
`SyncWorkerDependencies.getSyncScheduler()` returns the interface. `SyncWorker` behavior is
unchanged; its calls resolve to the same production `SyncScheduler` in normal builds.

`AppContainer.getSyncScheduler()` still returns the production `SyncScheduler`, and
`WorkManager.getInstance(...)` remains confined to the production scheduler implementation. No
production `Application` or service-locator path initializes WorkManager directly.

Test code now supplies a scheduler explicitly. `SyncRuntimeWorkerTestDependencies` no longer
constructs `SyncScheduler`; harness/isolation tests receive `SyncRuntimeTestScheduler`, while the
existing production-bound lease-recovery test explicitly passes `new SyncScheduler(testContext)`.
The harness preflight therefore has no path to production scheduling.

### Harness isolation preflight test

`SyncRuntimeHarnessIsolationPreflightInstrumentedTest` runs only against the harness application
and verifies:

- the target package is `id.mfahmifauzy.tuntas.syncruntimeharness` and the instrumentation package
  is its `.test` package;
- `BuildConfig.APPLICATION_ID` matches the target package and is not the production ID;
- the running `Application` is the dedicated harness class;
- the Startup provider remains, `WorkManagerInitializer` is absent, and the three unrelated
  initializers remain;
- the isolated Room database opens as `tuntas_sync_runtime_test` with zero outbox rows;
- the test session uses test-package preferences, a synthetic account, and synthetic access/refresh
  tokens;
- the HTTP harness binds to `127.0.0.1` on a loopback port and records zero requests, mutations, and
  duplicates;
- an explicit test WorkManager is created with the test `WorkerFactory` and an in-memory
  WorkDatabase; total/unfinished/scheduled/running/recently-completed work and created workers are
  zero before and after the test body;
- the test WorkManager storage identity contains the instrumentation test package and
  `databaseName=in-memory`;
- the test scheduler records zero calls;
- the production Room database, production WorkManager database, and production session preferences
  were not created.

The test deliberately does not call `WorkManager.getInstance()`, construct production
`SyncScheduler`, use `AppContainer`, use `TokenVault`, or reference `TuntasApplication`.

## Automated harness gate

`scripts/tests/SyncRuntimeHarness.Isolation.Tests.ps1` inspects sources and merged manifests. It
fails on:

- the same application ID being used for the harness and production app, or the harness ID being
  changed anywhere except the harness suffix;
- the WorkManager initializer remaining in the merged harness manifest, the entire Startup provider
  being removed, or an unrelated initializer being removed;
- drift in the pinned production source manifest SHA-256, loss of `TuntasApplication`, or loss of the
  production launcher activity;
- the harness manifest or merged harness application using the production `Application`;
- harness/shared test code referencing `WorkManager.getInstance`, production `SyncScheduler`,
  `AppContainer`, `TokenVault`, or `TuntasApplication`;
- the harness test manifest targeting production or using a different instrumentation runner.

The merged-manifest checks consume the outputs of the permitted manifest tasks. The gate does not
invoke ADB, Gradle, an emulator, instrumentation, WorkManager, the backend, or a device.

## Verification executed

Android commands were run from `android/` with `--no-configuration-cache` and no `--continue`.
PowerShell commands were run from the repository root.

| Check | Command | Result | Exit code |
|---|---|---|---|
| Harness static gate | `& .\scripts\tests\SyncRuntimeHarness.Isolation.Tests.ps1` | **85 assertions, 0 failures** | **0** |
| Existing A.9 gate | `& .\scripts\tests\PhysicalPreflight.Common.Tests.ps1` | **79 assertions, 0 failures** | **0** |
| PowerShell syntax | `[System.Management.Automation.Language.Parser]::ParseFile(...)` for the shared preflight module, runner, A.9 tests, and A.10 tests | **0 parse errors** | n/a |
| Main manifests | `.\gradlew.bat :app:processDebugMainManifest :app:processReleaseMainManifest :app:processSyncRuntimeHarnessMainManifest --rerun-tasks --no-configuration-cache` | **BUILD SUCCESSFUL** (6 tasks executed) | **0** |
| Packaged manifests | `.\gradlew.bat :app:processDebugManifest :app:processReleaseManifest :app:processSyncRuntimeHarnessManifest --rerun-tasks --no-configuration-cache` | **BUILD SUCCESSFUL** (12 tasks executed) | **0** |
| Production/harness Java | `.\gradlew.bat :app:compileDebugJavaWithJavac :app:compileReleaseJavaWithJavac :app:compileSyncRuntimeHarnessJavaWithJavac --rerun-tasks --no-configuration-cache` | **BUILD SUCCESSFUL** | **0** |
| Harness instrumentation compile | `.\gradlew.bat :app:compileSyncRuntimeHarnessAndroidTestJavaWithJavac -PsyncRuntimeHarnessTestBuild=true --rerun-tasks --no-configuration-cache` | **BUILD SUCCESSFUL**; exact harness class filter printed | **0** |
| Production instrumentation compile | `.\gradlew.bat :app:compileDebugAndroidTestJavaWithJavac -PincludeSyncRuntimeAcceptance=true -PphysicalRuntimePreflightOnly=true --rerun-tasks --no-configuration-cache` | **BUILD SUCCESSFUL**; exact physical class filter printed | **0** |
| Android JVM tests | `.\gradlew.bat :app:testDebugUnitTest --rerun-tasks --no-configuration-cache` | **32 tests, 0 failures, 0 errors, 0 skipped** (13 XML suites) | **0** |
| Normal debug APK | `.\gradlew.bat :app:assembleDebug --rerun-tasks --no-configuration-cache` | **BUILD SUCCESSFUL** | **0** |
| Harness APK | `.\gradlew.bat :app:assembleSyncRuntimeHarness --rerun-tasks --no-configuration-cache` | **BUILD SUCCESSFUL** (35 tasks executed) | **0** |
| Harness instrumentation APK | `.\gradlew.bat :app:assembleSyncRuntimeHarnessAndroidTest -PsyncRuntimeHarnessTestBuild=true --rerun-tasks --no-configuration-cache` | **BUILD SUCCESSFUL** | **0** |
| Normal task retention | `.\gradlew.bat :app:tasks --all --no-configuration-cache` | `testDebugUnitTest`, `assembleDebug`, `assembleDebugAndroidTest`, and `assembleRelease` still exist | **0** |
| APK identity/signature | `aapt dump badging`, `aapt dump xmltree`, `apksigner verify --verbose --print-certs`, SHA-256 | Host-side inspection passed; all three artifacts use APK Signature Scheme v2 | **0** |

These are compilation, packaging, static, and JVM-test results. They are not physical runtime
evidence.

## Artifact evidence

| Artifact | Path | Bytes | SHA-256 | Application ID | Variant | Signed certificate SHA-256 | Written (UTC) |
|---|---|---:|---|---|---|---|---|
| Normal debug | `android/app/build/outputs/apk/debug/app-debug.apk` | 9,066,021 | `7E7374DAF68BDE2928C4FA5B78504A231146BB92869F81830BB3ACB74B3C42BD` | `id.mfahmifauzy.tuntas` | `debug` | `02808bd2c499789a9be8d8c8090ec1328320be1583491c4a62d4b0b9ee5d36e7` | `2026-12-03T03:23:43.2490290Z` |
| Harness app | `android/app/build/outputs/apk/syncRuntimeHarness/app-syncRuntimeHarness.apk` | 9,066,161 | `FA58F6A7AA39438FE01D6414F840920522454C224D4D39744531D4D2B32D8145` | `id.mfahmifauzy.tuntas.syncruntimeharness` | `syncRuntimeHarness` | `02808bd2c499789a9be8d8c8090ec1328320be1583491c4a62d4b0b9ee5d36e7` | `2026-12-03T03:25:02.1070769Z` |
| Harness instrumentation | `android/app/build/outputs/apk/androidTest/syncRuntimeHarness/app-syncRuntimeHarness-androidTest.apk` | 925,167 | `F2E728E7CBE5D5DA4033581D61B3C9B8075A9473DBAD60A0FB0311D09D2567F7` | `id.mfahmifauzy.tuntas.syncruntimeharness.test` | `syncRuntimeHarnessAndroidTest` | `02808bd2c499789a9be8d8c8090ec1328320be1583491c4a62d4b0b9ee5d36e7` | `2026-12-03T03:29:32.8973436Z` |

All three were verified as APK Signature Scheme v2-signed with the Android debug certificate
`02808bd2c499789a9be8d8c8090ec1328320be1583491c4a62d4b0b9ee5d36e7`. The harness and production
APKs are distinct installable identities but share the local debug signing key. No device verified
these hashes or signatures.

The normal debug instrumentation APK was **not** rebuilt in A.10. The A.9 artifact
`android/app/build/outputs/apk/androidTest/debug/app-debug-androidTest.apk` remains 929,063 bytes
with SHA-256 `0C5EE23C985152BEC99894B9A5F8E997353AD6827E3FA96571E5A7F98EBEF764`.

## Manifest evidence

The production source manifest SHA-256 remains
`B6CA5749F0CA017216771F9751E678963F1F0BA597630F409A49BB7E203F7F39`.

| Manifest | Package | Application class | WorkManager initializer | Other Startup initializers | Launcher |
|---|---|---|---|---|---|
| Debug merged | `id.mfahmifauzy.tuntas` | `id.mfahmifauzy.tuntas.TuntasApplication` | Present | Present | Present |
| Release merged | `id.mfahmifauzy.tuntas` | `id.mfahmifauzy.tuntas.TuntasApplication` | Present | Present | Present |
| Harness merged | `id.mfahmifauzy.tuntas.syncruntimeharness` | `id.mfahmifauzy.tuntas.harness.SyncRuntimeHarnessApplication` | **Absent** | Present | **Absent** |
| Harness test merged | `id.mfahmifauzy.tuntas.syncruntimeharness.test` | n/a | n/a | n/a | n/a |

The harness test manifest targets `id.mfahmifauzy.tuntas.syncruntimeharness` and uses
`androidx.test.runner.AndroidJUnitRunner`.

`aapt dump xmltree` on the packaged harness APK confirmed the harness application class and the
absence of `WorkManagerInitializer`. The same inspection on the debug APK confirmed
`TuntasApplication` and the presence of `WorkManagerInitializer`.

## Isolation boundaries and limitations

- **Harness application process is uninitialized by production code.** The manifest application is
  the no-op harness class; `AppContainer`, production session storage, Room, production
  WorkManager, and sync scheduling are not created by it.
- **WorkManager is explicit and test-owned in the harness test.** The test creates its own in-memory
  testing implementation and dedicated `WorkerFactory`. It does not query the process-global
  singleton.
- **Process-wide WorkManager absence is still unverified.** The manifest has no WorkManager startup
  initializer, but the harness preflight has never executed on a device. No runtime claim is made
  that the harness process can never create a WorkManager instance.
- **Production classes remain packaged in the harness APK.** The harness shares the single `:app`
  module, so production classes are present in the APK. Isolation depends on the harness manifest,
  no-op application, non-production test fixtures, and package identity, not on stripping those
  classes from the artifact.
- **The existing physical runner remains production-debug-targeted.** It hardcodes the production
  target package, production test package, and debug APK paths. It cannot drive the harness variant.
  Adapting it to the harness is approval-gated future work and was not performed in A.10.
- **No device or host-resource gate was run.** A.6's last available-RAM measurement remains below
  its 16,384 MiB target; A.10 did not recheck it.

## Privacy and evidence

- No full device serial appears in any A.10-created or A.10-modified source, test, script, or report.
  A targeted scan of all modified files returned zero matches.
- No ADB inventory, device property, or raw process output was collected.
- No `docs/reports/evidence/phase_02d_5a_10/` directory exists, and no
  `docs/reports/evidence/phase_02d_5a_8/` directory was created.
- Existing evidence directories `phase_02d_5a_4/` and `phase_02d_5a_4r1/` were not modified.

## Physical preflight readiness

**No.** An owner-authorized physical preflight cannot yet be safely prepared from A.10 alone. The
harness variant is buildable and the static isolation gates pass, but a physical run still requires
a separately reviewed harness-targeted runner (the current runner is debug-only), a fresh
device/resource readiness gate, and explicit owner approval. The harness instrumentation test has
never executed, so there is no runtime evidence for its assertions. Until those prerequisites are
approved and completed, no physical harness execution should be attempted.

**A.10 verdict: BUILD-ONLY HARNESS ISOLATION PASS — PHYSICAL RUNTIME STILL BLOCKED.** Phase 02D.5
remains **IN PROGRESS / BLOCKED — NOT COMPLETE**; Phase 02D.5-A remains **BLOCKED**; Phase 02D.5-B
and Phase 02D.6 remain **NOT STARTED**.
