# Phase 02D.5-A.4-R2 — Managed Device Installation Failure Forensic Audit

**Verdict: FORENSIC AUDIT COMPLETE**  
**Root cause: PROBABLE immediate mechanism; underlying trigger UNDETERMINED**  
**Runtime retry: NOT PERFORMED**

Phase 02D.5 remains **IN PROGRESS / BLOCKED — NOT COMPLETE**. Phase 02D.5-B and Phase 02D.6
remain **NOT STARTED**.

## Scope and safety

This was a read-only audit of saved reports, logs, XML/HTML results, and Gradle configuration.
No Gradle task, ADB command, emulator command, APK installation, connected test, wipe, reset, or
runtime test was run. No production source, backend, API, Room schema/migration, session, or build
configuration was changed.

The R2 audit did not access a physical device. Historical evidence is separate: the A.2 report
and the supplied prior execution excerpt record a `connectedDebugAndroidTest` run on TECNO KM7.
That prior run is not part of R2. In addition, the R1 Gradle log internally enumerated a serial
identified in prior project records as TECNO KM7, but its worker arguments selected
`emulator-5554`; the R1 logs do not show an APK installation or instrumentation run targeting
TECNO.

## Evidence inspected

- [`PHASE_02D_5A_4_ISOLATION_PREFLIGHT_REPORT.md`](./PHASE_02D_5A_4_ISOLATION_PREFLIGHT_REPORT.md)
- [`PHASE_02D_5A_4R1_PREFLIGHT_RECOVERY_REPORT.md`](./PHASE_02D_5A_4R1_PREFLIGHT_RECOVERY_REPORT.md)
- [`PHASE_02D_5A_2_WORKMANAGER_RUNTIME_EXECUTION_REPORT.md`](./PHASE_02D_5A_2_WORKMANAGER_RUNTIME_EXECUTION_REPORT.md)
- [`PHASE_02D_5_FINAL_REPORT.md`](./PHASE_02D_5_FINAL_REPORT.md)
- A.4 attempt-01 logcat and XML under `evidence/phase_02d_5a_4/attempt-01/` (raw evidence excluded from repository)
- A.4 attempt-02 managed-run summary under `evidence/phase_02d_5a_4/attempt-02/` (raw evidence excluded from repository)
- R1 verbose log, dry-run, cached invocation, forced invocation, and HTML summary under `evidence/phase_02d_5a_4r1/` (raw evidence excluded from repository)
- `android/app/build.gradle.kts`, `android/build.gradle.kts`,
  `android/gradle/wrapper/gradle-wrapper.properties`, and `android/settings.gradle.kts`
- Existing device-identification evidence in the A.2 and Phase 02D.5 final reports

The A.4 attempt-01 XML is from the earlier test-only Room directory failure; it is not an R1
result. The forced R1 HTML reports zero tests, and no R1 XML or `test-result.pb` was produced.

## Timeline

Times below use the saved evidence timestamps (UTC) where available and emulator uptime from the
R1 guest log. Emulator uptime is not host wall-clock time.

| Sequence | Evidence |
|---|---|
| A.4 attempt-01 | The pre-fix isolation test did start on the managed emulator. XML timestamp: `2026-12-02T15:30:34Z`; it records 1 test, 1 failure, 0 errors, 0 skipped. The failure is `SQLiteCantOpenDatabaseException` because the instrumentation package's `databases` directory did not exist. |
| A.4 attempt-02 | The saved summary reports the managed device and preflight class, then failure installing `app-debug.apk`: `Failure calling service package: Broken pipe (32)`. It reports no `test-result.pb`; summary says `BUILD SUCCESSFUL in 3m 53s`. It is not a test pass. The two A.4 summary files have nearly identical last-write timestamps, so their metadata alone does not establish a finer ordering. |
| R1 first post-fix execution | The Gradle task selected `tuntasManagedRuntime021A1`. Initial ADB lookup retries and an offline emulator entry are followed by attachment as `emulator-5554`; the log records `sys.boot_completed=1`, boot complete, and PackageManager ready. R1 log last-write time: `2026-12-02T15:50:16Z`. |
| R1 guest uptime 592.1–597.1 s | Binder transactions to PID 696 fail with `vma cleared, target dead or dying`. At uptime `597.119157`, init records an untracked process named `system_server` exiting with status 0. |
| R1 guest uptime 598.1–601.9 s | The `activity` service cannot be found; zygote receives SIGKILL at `599.134`; zygote `onrestart` actions execute around `601.84–601.89`; other service cleanup follows. |
| R1 installation failure | Interleaved with guest uptime around 602 s, the runner reports failure on `emulator-5554` while streaming `app-debug.apk`: `cmd: Failure calling service package: Broken pipe (32)`. No `test-result.pb` is found. The host emulator process is subsequently closed by the managed task; the log does not show a host emulator crash before the install error. |
| R1 ordinary repeat | The saved invocation at `2026-12-02T15:54:35Z` marks the managed Android test task `UP-TO-DATE`; it did not execute instrumentation. |
| R1 forced repeat | The forced managed run again selects `tuntasManagedRuntime021A1` and fails at APK installation with the same package-service error. Forced log last-write time: `2026-12-02T16:00:39Z`; HTML last-write time: `2026-12-02T16:00:38Z`. HTML reports 0 tests. No per-device guest trace or XML exists for this forced attempt. |

The last successful R1 milestones visible before the failure were managed-device attachment,
`sys.boot_completed=1`, PackageManager readiness, and launch of the Gradle Android-test worker.
The first reported failed operation was `AdbApkInstaller.installApk` for the target app APK,
before instrumentation began. A Gradle `BUILD SUCCESSFUL` line after this runner error does not
mean a test ran or passed.

## Configuration and environment evidence

- Gradle wrapper: **9.6.0**.
- Android Gradle Plugin: **9.4.1**.
- Managed device: Gradle local device `tuntasManagedRuntime021A1`, configured as Pixel 2,
  API 37, Google system image.
- R1 emulator output: emulator **37.2.13.0**, build ID **16740729**; image path is
  `android-37.0/google_apis/x86_64`.
- Hypervisor compatibility and disk-space checks passed in the R1 log.
- The emulator reported host available RAM **7,930 MiB** against its suggested minimum
  **16,384 MiB** and increased guest RAM to **4,096 MB**.
- Guest `Mem-Info` reported Normal-zone free memory **19,444 kB** against a low watermark of
  **19,628 kB**; DMA32 free was about **68,456 kB**. Free swap was **2,996,572 kB** of
  **3,005,276 kB**. This indicates resource pressure risk, not an OOM event.
- The guest log contains memory/backtrace diagnostics and `crash_dump64` process entries, but no
  explicit OOM-kill record or fatal-signal record linking a memory event to the `system_server`
  exit.
- Gradle's R1 ADB helper logged discovery of the TECNO serial. The worker properties and
  `Running tests on devices` record select only `emulator-5554`, with the exact preflight class
  filter. This establishes enumeration, not APK installation or test targeting on TECNO.

## Findings by evidence level

### Confirmed facts

1. R1's managed emulator booted: the log contains `sys.boot_completed=1`, boot-completed output,
   and `PackageManager is ready`.
2. The runner failed while installing `app-debug.apk` through a streamed install, returning
   `Failure calling service package: Broken pipe (32)`.
3. The same guest log records Binder calls to a dead/dying target, a process named
   `system_server` exiting with status 0, and zygote/service restart or teardown activity shortly
   before the runner error.
4. The R1 worker selected `emulator-5554`; no test method executed and no R1 XML was created.
5. The host RAM warning is explicit. Disk and hypervisor checks passed.
6. Gradle internally discovered the serial associated with TECNO during device lookup. The R1
   worker did not select that serial.
7. The forced retry log has no guest trace to correlate with the first attempt. Its HTML summary
   says zero tests.

### Probable immediate mechanism

Guest Android framework/service unavailability is the **probable immediate mechanism** for the
first R1 package-service pipe failure. The system-server/Binder/zygote events precede the
installer error by seconds in the same captured guest log, and the package service is reported
unavailable through a broken pipe. This is a strong temporal and subsystem correlation, but it
does not prove the causal chain: the process exit is recorded with status 0, the installer error
has no precise guest-uptime timestamp, and the available log does not identify which event
initiated the teardown.

### Undetermined underlying cause

The logs do not establish why the `system_server` process exited or whether the same sequence
caused each repeated package-service error. Possible contributors—resource pressure, emulator
runtime/image behavior, Gradle Managed Device lifecycle, or a transient guest/ADB interaction—
remain hypotheses only.

## Alternative explanations assessed

| Candidate | Assessment |
|---|---|
| Emulator failed to boot | Not supported for the first R1 attempt: it attached, reported `sys.boot_completed=1`, and reached PackageManager readiness. |
| ADB transport disconnected | Initial attachment retries are confirmed, but the emulator later attached and ran the test worker. No explicit ADB transport loss is recorded at the install failure. A later transient loss cannot be ruled out. |
| Package Manager was never ready | Not supported: PackageManager readiness was logged before the install. A later framework/service loss is probable, not an initial readiness failure. |
| `system_server`/framework service loss | Probable immediate mechanism for the first R1 failure based on the sequence above; reason for exit is undetermined. |
| Gradle Managed Device lifecycle fault | Not confirmed. Setup and test-worker launch occurred; the log shows managed-device cleanup after the error but no direct lifecycle exception causing it. |
| AGP/Gradle/emulator/system-image incompatibility | Not confirmed. The versions and API 37 image are recorded, but no incompatibility error or causal signature appears. API 37 page-alignment and malformed `vm.heapSize='0'` warnings are not linked to the failure. |
| Host or guest memory pressure | A credible risk indicator: host available RAM was below the emulator suggestion, and the guest Normal-zone free memory was near/below its low watermark. No OOM kill or evidence tying memory pressure to the process exit is present. |
| Attachment retries caused the broken pipe | Not established. The retries precede successful emulator attachment and PackageManager readiness; no causal link to the later install failure is logged. |

## Evidence gaps

- No full Android logcat, system-server tombstone/crash report, or emulator diagnostic bundle was
  retained that explains the status-0 process exit.
- The R1 forced retry and A.4 install-failure attempt have no guest trace; their matching error
  text does not prove they had the same underlying event.
- The installer exception is not stamped with an exact guest uptime, so the few-second ordering
  supports correlation but cannot prove causality.
- No host process exit code, Windows memory/commit trace, or contemporaneous ADB transport state
  at the precise install failure is available.
- The available records do not conclusively map the logged system-server PID/exit to the
  package-service endpoint that returned the broken pipe.

## Device-isolation correction

The R1 report's earlier statement that no device enumeration occurred was inaccurate. The R1
verbose Gradle log contains `Found device` entries for the serial associated with TECNO KM7.
The managed test worker's `device-serials` and device ID are `emulator-5554`, and the selected
device is `tuntasManagedRuntime021A1`. The R1 logs therefore show physical-device enumeration
but do **not** show physical-device installation or instrumentation. No manual ADB command,
wipe, or reset targeting TECNO was run during R1.

Separately, the prior A.2 report and supplied execution excerpt record a connected regression
run on TECNO. That historical run did touch the physical test target and could not certify
unchanged app data because no before/after snapshot was taken. It is outside R2 and is not
evidence that R1 installed to TECNO.

## Minimal next action and retry safety

No source or Gradle configuration correction is justified by the current evidence. Do not
speculatively change the system image, Gradle/AGP versions, emulator memory settings, or APK
installation behavior.

**It is not currently safe to retry on the same setup.** The underlying process-exit trigger is
unknown, host memory is below the emulator's own recommendation, and the managed Gradle process
enumerated a connected physical-device serial. Before any future attempt—and only with explicit
approval—use an ADB-isolated environment where the physical device is not visible to the test
runner, and collect one preflight-only diagnostic trace that starts before emulator setup:

- full guest `logcat -b all` plus emulator stdout/stderr through the failure;
- Gradle worker/device-selection output and emulator host-process exit status;
- host available/committed memory and disk measurements at start and failure;
- guest system-server crash/exit diagnostics and exact ordering against the APK install request.

Do not run connected-device tests, A–I, or a runtime retry as part of this forensic audit.

## Commands executed during R2

Only read-only local inspection was performed:

- `rg -n -C 2 'Broken pipe|Running tests on devices|device-serials=|test-result\.pb|BUILD SUCCESSFUL|UP-TO-DATE|Found device:|PackageManager is ready|sys\.boot_completed|16,384|7,930|MemAvailable|MemTotal|Out of memory|lowmemory|crash_dump|system_server' docs\reports\evidence\phase_02d_5a_4 docs\reports\evidence\phase_02d_5a_4r1`
- `rg -n 'system_server|crash_dump|Mem-Info|free:|Normal free|RAM size|host memory|16,384|7,930|Disk space|hypervisor|Emulator version|Build ID|API level|google_apis' docs\reports\evidence\phase_02d_5a_4r1\managed-preflight-attempt-01.log`
- PowerShell read-only log extraction: `$lines = Get-Content -LiteralPath 'C:\Project\TUNTAS\docs\reports\evidence\phase_02d_5a_4r1\managed-preflight-attempt-01.log' -Encoding Unicode`, followed by bounded output for lines 748–766, 918–986, 1084–1190, 1188–1280, 1360–1408, and 1430–1490.
- PowerShell read-only evidence ordering: `Get-ChildItem -LiteralPath 'C:\Project\TUNTAS\docs\reports\evidence\phase_02d_5a_4' -Recurse -File | Sort-Object LastWriteTimeUtc` and `Get-ChildItem -LiteralPath 'C:\Project\TUNTAS\docs\reports\evidence\phase_02d_5a_4r1' -File | Sort-Object LastWriteTimeUtc`.
- Read-only file views of the reports, XML/HTML summaries, Gradle scripts, and wrapper settings.

No Gradle, ADB, emulator, install, connected-test, wipe, or reset command was executed in R2.

## Completion record

- **Verdict:** FORENSIC AUDIT COMPLETE.
- **Root cause:** PROBABLE immediate guest framework/package-service loss; underlying trigger
  UNDETERMINED.
- **Evidence inspected:** A.4 and R1 reports/logs/results, managed-device and version
  configuration, prior A.2 device evidence, and the supplied prior execution excerpt.
- **Runtime test executed in R2:** NO.
- **Physical device accessed in R2:** NO. Historical pre-R2 project evidence records a
  connected test on TECNO; the R1 managed task separately enumerated TECNO but selected the AVD.
- **Production files changed:** NO.
- **Files changed:** this forensic report, the R1 report correction, `IMPLEMENTATION_STATUS.md`,
  and `DEVELOPMENT_ROADMAP.md`.
- **Phase 02D.5-A:** BLOCKED — NOT PASS.
- **Phase 02D.5-B:** NOT STARTED.
- **Phase 02D.6:** NOT STARTED.

Stop here. No retry or next phase is authorized by this audit.
