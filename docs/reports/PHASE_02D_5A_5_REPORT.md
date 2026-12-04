# Phase 02D.5-A.5 — Diagnostic Collector Sequencing Correction

**Verdict: DOCUMENTATION CORRECTION COMPLETE — NO RUNTIME RETRY PERFORMED**  
**Phase 02D.5: IN PROGRESS / BLOCKED — NOT COMPLETE**  
**Phase 02D.5-B / Phase 02D.6: NOT STARTED**

## Scope and outcome

This change corrects the ADB diagnostic procedure only. The previous readiness procedure
started `adb -s emulator-5554 wait-for-device` before Gradle started the managed emulator. That
ordering could leave the collector waiting without a bound while the emulator had not yet been
launched. It also meant guest logcat could not start before ADB exposed the emulator.

The corrected workflow starts a host-side polling watcher before the managed-device task. The
watcher polls `adb devices -l`, waits for the exact `emulator-5554` serial to report state
`device`, and then starts `adb -s emulator-5554 logcat -b all -v monotonic`. No guest command is
issued until that serial is online. Each short ADB client request has a timeout; output, errors,
exit codes/timeouts, and collector exceptions are saved. The watcher exits using an attempt-
specific stop file after Gradle returns and stops only the specific logcat process it started.

The collector records host UTC timestamps, guest `/proc/uptime`, the first time the managed
serial is observed online, the first observed `sys.boot_completed=1`, and a PackageManager
readiness probe (`pm path android`) when successful. Missing observations are recorded as
unavailable. The report explicitly prohibits claiming pre-ADB or earliest-boot log coverage.

## Final diagnostic sequence

1. Disconnect physical USB devices and wireless debugging; perform the existing pre-run ADB
   visibility gate. Do not query or issue commands to physical-device serials.
2. Create the attempt evidence directory, capture host UTC and initial device-list output, and
   inspect the managed-device `--dry-run` graph and exact preflight class filter.
3. Start the guest polling watcher, host memory/disk sampling, and emulator process start/stop
   event capture **before** invoking Gradle.
4. If every isolation/resource gate passes and a future attempt is explicitly approved, run only
   `:app:tuntasManagedRuntime021A1DebugAndroidTest` with
   `-PincludeSyncRuntimeAcceptance=true` and `-PruntimeIsolationPreflightOnly=true`.
5. On Gradle exit, create the collector stop marker, preserve Gradle output/exit code, export
   process events, and note any unavailable evidence. Do not replace the managed task with a
   connected-device task.

The full prepared PowerShell watcher and supporting procedures are in
[`PHASE_02D_5A_ADB_ISOLATION_READINESS.md`](./PHASE_02D_5A_ADB_ISOLATION_READINESS.md).

## Evidence availability

- The host watcher records ADB device-list stdout/stderr and result status. Listing devices does
  not send shell/logcat commands to them; all guest commands use the exact managed serial.
- Guest logcat stdout/stderr is captured only after ADB reports the managed emulator online.
  Earlier guest boot events may therefore remain unavailable.
- Gradle stdout/stderr and its exit code are captured. Worker selection, emulator PID, and child
  process exit details are captured only if Gradle/AGP emits them; absent details remain an
  evidence gap.
- Managed-emulator console output may be forwarded in Gradle output, as some `INFO |` lines were
  in the saved R1 log, but independent emulator stdout/stderr is not guaranteed by this procedure.
- Host process start/stop events, memory samples, and disk snapshots are collected where the
  Windows event provider and counters are available. Failures are retained, not silently replaced.
- Instrumentation XML, `test-result.pb`, and HTML are runtime outputs only. Their absence or a
  zero-test summary does not establish that instrumentation ran.

## Prepared commands and execution status

Prepared for a separately approved future attempt, but **not executed**:

- Host-side `adb devices -l` pre-run listing and bounded polling watcher.
- Exact managed task graph inspection:
  `:app:tuntasManagedRuntime021A1DebugAndroidTest -PincludeSyncRuntimeAcceptance=true -PruntimeIsolationPreflightOnly=true --dry-run`
- Exact managed preflight task:
  `:app:tuntasManagedRuntime021A1DebugAndroidTest -PincludeSyncRuntimeAcceptance=true -PruntimeIsolationPreflightOnly=true --rerun-tasks --no-configuration-cache --console=plain`
- Host memory/disk sampling and emulator process start/stop event capture.

No `adb wait-for-device` is part of the corrected procedure.

## Implementation report

- **Verdict:** DOCUMENTATION CORRECTION COMPLETE.
- **Sequencing defect corrected:** Replaced the pre-Gradle unbounded `wait-for-device` step with
  a bounded host-side ADB-list polling watcher that starts before Gradle and launches guest
  logcat when only the expected managed serial is reported as `device`.
- **Collector workflow:** Host polling and resource/process collectors start before the managed
  task; guest commands are pinned to `emulator-5554`; timestamps and readiness observations are
  recorded; collectors stop through an attempt-specific marker.
- **Commands prepared but not run:** Listed above and fully specified in the readiness report.
- **Files changed:** `PHASE_02D_5A_ADB_ISOLATION_READINESS.md`,
  `PHASE_02D_5A_5_REPORT.md`, `IMPLEMENTATION_STATUS.md`, and `DEVELOPMENT_ROADMAP.md`.
- **Production files changed:** NO.
- **ADB/Gradle/emulator command executed:** NO.
- **Runtime test executed:** NO.
- **Physical device accessed:** NO.
- **Retry readiness:** The procedure is corrected, but the environment is **NOT READY TO RUN**
  until the isolation/resource checklist is checked. A future diagnostic run is
  **READY FOR APPROVAL only**; this work does not authorize or perform a retry.
- **Remaining limitation:** Logcat cannot capture guest activity from before ADB exposes the
  emulator. If the guest fails before that point, the host/Gradle/emulator-process diagnostics
  remain necessary and guest logcat must be reported unavailable.

Phase 02D.5 remains **IN PROGRESS / BLOCKED — NOT COMPLETE**. Phase 02D.5-B and Phase 02D.6
remain **NOT STARTED**.
