# Phase 02D.5-A.9 — Physical Preflight Runner Correction and Static Validation

**Verdict: RUNNER CORRECTION AND STATIC VALIDATION PASS — PHYSICAL RUNTIME STILL BLOCKED**  
**Phase 02D.5: IN PROGRESS / BLOCKED — NOT COMPLETE**  
**Phase 02D.5-A: BLOCKED — NO RUNTIME EVIDENCE**  
**Phase 02D.5-B / Phase 02D.6: NOT STARTED**

## Scope and stop line

This phase corrected the blocking findings recorded in A.8 and validated the corrected sources
without touching the physical TECNO KM7 device. The runner was **not invoked**, and
`-ConfirmOwnerApprovedPreflight` was not supplied.

The following were **not executed**: ADB, emulator commands, USB device access, APK installation,
`connectedDebugAndroidTest`, managed-device execution, physical instrumentation, WorkManager or
`SyncWorker` runtime execution, backend/PostgreSQL/session access, application-data clearing, and
uninstallation of TUNTAS. The only Android commands executed were the three permitted build/test
commands listed below.

No A–I scenario was selected or run.

## A.8 findings and corrections

| A.8 finding | Correction |
|---|---|
| Evidence root was `docs/reports/evidence/physical_sync_preflight/` instead of the approved A.8 path. | The runner now resolves exactly `docs/reports/evidence/phase_02d_5a_8/` and creates a timestamped attempt directory directly below it. Existing attempt directories are never reused. |
| Raw `adb devices -l` stdout would persist the complete device serial. | The inventory is captured in memory, parsed immediately, and never persisted. Only a serial-free summary is written. All other captured process output, JSON, events, XML, HTML, and exception text pass through one central redaction function using the deterministic alias `DEVICE-01`. |
| The runner did not read `ro.build.version.release`. | The runner now reads `ro.build.version.release` and validates Android 15 independently from API 35. Manufacturer, model, release, API level, and boot completion each produce independent rejection codes. |
| The preflight test did not directly observe WorkManager state. | Added a test-only WorkManager fixture that creates an isolated in-memory test WorkManager, snapshots work state before and after the preflight, asserts zero unfinished/scheduled/running/completed work, and asserts that no test worker was created. |

## Evidence-path and path-traversal correction

`scripts/PhysicalPreflight.Common.ps1` is now the shared source for evidence-path, redaction,
inventory, identity, and process-capture rules. It is dot-sourced by both the runner and the
script-level tests; the tests never invoke the runner.

The evidence helpers enforce:

- the exact approved root: `docs/reports/evidence/phase_02d_5a_8/`;
- a timestamped attempt identifier in the form `yyyyMMddTHHmmssfffZ`;
- a direct-child attempt directory that is never silently reused;
- rejection of rooted paths, drive qualifiers, UNC paths, `..` traversal, and destinations outside
  the attempt directory or approved root;
- repeated containment checks immediately before every evidence write;
- error handling that can only append to an already-initialized event log inside the approved
  attempt directory.

No attempt directory was created during A.9 because the runner was not invoked. The configured
root does not yet exist in the working tree; it will be created only by a later approved run.

## Serial-privacy correction

The runner no longer redirects raw child-process output directly to files. Process output is
captured in memory with `System.Diagnostics.Process`, redacted, and only then persisted.

The following paths are redacted before persistence or display:

- process stdout and stderr;
- command summaries and process events;
- inventory summaries and identity records;
- JSON evidence;
- JUnit XML;
- the HTML index;
- console error messages and caught exception messages.

The raw inventory strings are cleared after parsing and are not saved. The accepted inventory
summary contains only counts, state, transport metadata, and the `DEVICE-01` alias.

A deliberate evidence-capture change was made: guest logcat is no longer streamed into a raw
file. The runner performs one bounded post-run dump
(`adb -s <redacted> logcat -d -b all -v monotonic -t 5000`) and redacts the captured text before
writing it. This reduces the chance of preserving a serial or unbounded guest data in evidence,
but it can miss events outside the 5,000-line window. That limitation is accepted for this
privacy-sensitive preflight and is recorded here rather than presented as complete coverage.

## Device-identity correction

The runner reads and validates all of the following independently:

- `ro.product.manufacturer` — normalized `TECNO`;
- `ro.product.model` — normalized `KM7` or `TECNO KM7`;
- `ro.build.version.release` — exactly `15`;
- `ro.build.version.sdk` — exactly `35`;
- `sys.boot_completed` — exactly `1`.

Android 14, Android 16 or later, unknown release strings, any API other than 35, unknown
manufacturer/model values, incomplete boot, emulator serials, wireless transports, extra devices,
and non-USB transports are rejected before installation or instrumentation. The identity record
stores normalized values and rejection reasons, not device serials.

## WorkManager non-execution evidence

`SyncRuntimeWorkManagerFixture.java` creates the WorkManager testing implementation directly with
`TestWorkManagerImplKt.createTestWorkManagerImpl`. It deliberately does not call
`WorkManagerTestInitHelper.initializeTestWorkManager` and does not call `WorkManagerImpl.setDelegate`,
so it does not replace the process-global WorkManager delegate.

The fixture:

- requires the instrumentation package context and verifies that it maps to the target package;
- creates a WorkDatabase from that instrumentation context using the in-memory test path;
- verifies that the database name is empty and that the persistent WorkManager path remains inside
  the instrumentation package storage;
- accepts only the isolated `SyncRuntimeTestWorkerFactory`;
- snapshots total WorkSpecs, unfinished work, scheduled work, running work, recently completed
  work, and created-worker count before and after the preflight;
- asserts that every counter is zero and unchanged, then closes the test database.

The physical preflight test now also asserts that `getCreatedWorkerCount()` remains zero. It does
not open the production `tuntas_local_cache` database, does not call `SyncScheduler`, does not run
`SyncWorker`, and does not use `AppContainer`.

### Documented isolation limitation

The merged target application manifest still contains the default AndroidX Startup
`androidx.work.WorkManagerInitializer`. The fixture itself never initializes or queries the
production singleton, but source inspection cannot prove that the target application process has
no production WorkManager instance created by that startup path. Runtime absence of production
WorkManager therefore remains **unverified**. The before/after snapshot proves only the state of
the isolated test instance. A later approved physical run must not claim process-wide WorkManager
absence without additional runtime evidence.

The fixture and its assertions compiled but were **not executed** in A.9. There is no WorkManager
runtime evidence, no JUnit result from a device, and no proof that the preflight body passed.

## Preserved runner safety properties

The corrected runner still:

- requires an explicit ADB executable path and explicit authorized serial;
- requires exactly one authorized, online USB device and rejects emulator and wireless transports;
- validates TECNO KM7 Android 15 API 35 identity;
- requires `-ConfirmOwnerApprovedPreflight` before installation or instrumentation;
- verifies both APK package names, matching signing certificates, SHA-256 hashes, and the exact
  instrumentation runner/target package;
- uses only `adb install -r` for the target and instrumentation APKs;
- contains no uninstall, `pm clear`, wipe, reset, connected-test fallback, managed-device fallback,
  or A–I scenario selection;
- invokes only
  `id.mfahmifauzy.tuntas.data.sync.SyncRuntimePhysicalIsolationPreflightInstrumentedTest` through
  an explicit `-e class` argument;
- writes result XML/HTML only after redaction.

## Verification executed

The PowerShell test was run from the repository root. The Android commands were run from
`android/` with no configuration cache.

| Check | Command | Result | Exit code |
|---|---|---|---|
| PowerShell script tests | `powershell.exe -NoProfile -ExecutionPolicy Bypass -File scripts\tests\PhysicalPreflight.Common.Tests.ps1` (from the repository root) | **79 assertions, 0 failures** | **0** |
| PowerShell syntax | `[System.Management.Automation.Language.Parser]::ParseFile(...)` for both scripts | **0 parse errors** | n/a |
| Android JVM unit tests | `.\gradlew.bat :app:testDebugUnitTest --rerun-tasks --no-configuration-cache` | **32 tests, 0 failures, 0 errors, 0 skipped** (13 XML suites); `BUILD SUCCESSFUL` in 2m53s | **0** |
| Instrumentation source compilation | `.\gradlew.bat :app:compileDebugAndroidTestJavaWithJavac -PincludeSyncRuntimeAcceptance=true -PphysicalRuntimePreflightOnly=true --rerun-tasks --no-configuration-cache` | **BUILD SUCCESSFUL** in 53s; Gradle printed the exact physical preflight class filter | **0** |
| Instrumentation APK packaging | `.\gradlew.bat :app:assembleDebugAndroidTest -PincludeSyncRuntimeAcceptance=true -PphysicalRuntimePreflightOnly=true --rerun-tasks --no-configuration-cache` | **BUILD SUCCESSFUL** in 1m24s | **0** |

The packaged instrumentation APK is
`android/app/build/outputs/apk/androidTest/debug/app-debug-androidTest.apk`
(929,063 bytes, SHA-256
`0C5EE23C985152BEC99894B9A5F8E997353AD6827E3FA96571E5A7F98EBEF764`).

The debug application APK was not rebuilt in A.9. The existing A.7 artifact remains
`android/app/build/outputs/apk/debug/app-debug.apk`
(9,065,901 bytes, SHA-256
`BB991098B5D058A91D47495C6781D84E4B5EC7D0D027DA97610CE7BF9ACE352D`).
Its hash and signature were not verified against a device in this phase.

The PowerShell tests use only synthetic data (`TEST-SERIAL-123456` and a second synthetic serial),
a temporary sandbox, and a local `cmd.exe` process. They do not invoke ADB, the runner, Gradle,
an emulator, or a device.

## Evidence location

The corrected evidence root is:

`docs/reports/evidence/phase_02d_5a_8/`

No attempt directory exists because the runner was not invoked. No A.9 runtime evidence was
fabricated, copied, or inferred from build output. The existing `phase_02d_5a_4/` evidence
directory was not modified. Four pre-existing physical-device lines in
`phase_02d_5a_4r1/managed-preflight-attempt-01.log` were redacted in place to `DEVICE-01`; no
other content was changed.

## Privacy verification

- No full device serial appears in any A.9-created or A.9-modified source, test, script, or report.
- The script-level tests contain only the synthetic serial `TEST-SERIAL-123456`; the real serial
  was not used in any command.
- The corrected runner stores the deterministic alias `DEVICE-01` and contains no raw inventory
  file path.
- No A.9 evidence, XML, HTML, JSON, console output, exception, or log was produced from a device.
- The pre-existing IDE execution-target cache in `.idea/workspace.xml` was changed from the real
  serial to `DEVICE-01`.
- The historical serial line in `PHASE_02D_5_FINAL_REPORT.md` was replaced with `DEVICE-01` while
  updating that report.
- The pre-existing A.4-R1 managed-device evidence log was redacted in place: four physical-device
  lines now use `DEVICE-01`, and the log contains no full serial. No other log content was changed.
- Older historical reports still contain the real serial. They were not rewritten, consistent with
  the prior decision to preserve historical records. They are outside A.9's new evidence path;
  A.9 does not add to them.

## Source audit classification

| Occurrence | Classification |
|---|---|
| `WorkManager.getInstance` in `SyncScheduler.java` | Expected production scheduling boundary; not touched by the physical preflight. |
| `WorkManagerTestInitHelper.initializeTestWorkManager` and `WorkManager.getInstance` in `SyncWorkerLeaseRecoveryInstrumentedTest.java` | Existing separate acceptance test; not the physical preflight class. The physical runner passes an exact `-e class` filter, and A.9 did not execute it. |
| `WorkManagerTestInitHelper` type reference in `SyncRuntimeWorkManagerFixture.java` | Used only for the `ExecutorsMode` enum value; the fixture contains no initializer call and no `setDelegate` call. Static test assertions enforce this. |
| `WorkManager.getInstance` in the physical preflight test or fixture | None. |
| `Start-Process`, `adb uninstall`, `pm clear`, wipe/reset, or connected/managed fallback in the corrected runner | None. |
| A–I scenario selection in the corrected runner | None. |
| Backend, PostgreSQL, session, or application-data changes | None. |

## Files changed

- `scripts/PhysicalPreflight.Common.ps1` — shared evidence, redaction, inventory, identity, and
  process-capture helpers.
- `scripts/run-physical-sync-preflight.ps1` — corrected evidence root, redaction, Android release
  check, bounded logcat, and sanitized error handling.
- `scripts/tests/PhysicalPreflight.Common.Tests.ps1` — 79 synthetic-data assertions covering the
  A–J correction groups.
- `android/app/src/androidTest/java/id/mfahmifauzy/tuntas/data/sync/SyncRuntimeWorkManagerFixture.java`
  — isolated test WorkManager and zero-state snapshot.
- `android/app/src/androidTest/java/id/mfahmifauzy/tuntas/data/sync/SyncRuntimeTestWorkerFactory.java`
  — created-worker counter.
- `android/app/src/androidTest/java/id/mfahmifauzy/tuntas/data/sync/SyncRuntimePhysicalIsolationPreflightInstrumentedTest.java`
  — before/after WorkManager state assertions, storage/state logging, and cleanup.
- `.idea/workspace.xml` — pre-existing selected-device serial alias correction.
- `docs/reports/evidence/phase_02d_5a_4r1/managed-preflight-attempt-01.log` — four pre-existing
  physical-device serial lines redacted in place to `DEVICE-01`.
- `docs/reports/PHASE_02D_5A_9_RUNNER_CORRECTION_REPORT.md` — this report.
- `docs/reports/PHASE_02D_5A_8_PHYSICAL_PREFLIGHT_REPORT.md` — forward pointer to A.9.
- `docs/reports/PHASE_02D_5_FINAL_REPORT.md`, `docs/IMPLEMENTATION_STATUS.md`,
  `docs/DEVELOPMENT_ROADMAP.md` — A.9 status updates.

No backend, database schema, API, production Android behavior, or device data was changed.

## Remaining blockers

1. **Physical preflight not executed.** Android 15/API 35 identity, TECNO KM7 model, USB-only
   inventory, APK hashes/signatures, and the preflight assertions have no runtime evidence.
2. **WorkManager runtime absence not proven.** The isolated fixture compiled but did not run, and
   the target manifest's default WorkManager startup initializer prevents a source-only claim that
   the production process never initializes WorkManager.
3. **A–I scenarios remain unexecuted.** No WorkManager retry, interruption, concurrency, backend,
   HTTP, outbox, or conflict-resolution runtime result exists.
4. **A.6 resource state not rechecked.** The last available-RAM measurement was below the
   16,384 MiB target. A.9 did not measure host resources.
5. **The debug application APK was not rebuilt.** A later run must build and inspect a fresh
   matching target/instrumentation APK pair before installation.

## Next approval gate

Do not invoke `run-physical-sync-preflight.ps1`. The corrected runner and tests are ready for
review only. A new one-time physical preflight requires explicit project-owner approval after
reviewing this report, rebuilding both APKs, rechecking host resources, and confirming the
single-device USB-only environment. Until then, Phase 02D.5 remains **IN PROGRESS / BLOCKED —
NOT COMPLETE**, Phase 02D.5-A remains **BLOCKED**, and Phase 02D.5-B and Phase 02D.6 remain
**NOT STARTED**.

## Final confirmations

- Physical device accessed: **NO**
- ADB command executed: **NO**
- Emulator command executed: **NO**
- APK installed: **NO**
- Instrumentation executed: **NO**
- WorkManager or SyncWorker runtime executed: **NO**
- Backend/PostgreSQL/session accessed: **NO**
- Application data cleared or app uninstalled: **NO**
- A–I scenario executed: **NO**
- Test totals: PowerShell **79/79**; Android JVM **32/32**; instrumentation compile/package
  **BUILD SUCCESSFUL**.
