# Phase 02D.5-A.8 — Physical Device Isolation Preflight

**Verdict: BLOCKED — PREFLIGHT NOT EXECUTED**  
**Phase 02D.5: IN PROGRESS / BLOCKED — NOT COMPLETE**  
**Phase 02D.5-B / Phase 02D.6: NOT STARTED**

## Stop decision

The project owner authorized one isolated preflight. The source audit required before any ADB
command found that the existing runner would write evidence outside the required A.8 directory
and preserve the complete device serial in its captured ADB inventory output. The task requires
stopping if the runner exceeds the evidence/privacy boundary. Therefore the run stopped before
`adb devices -l`, before any device identity query, and before invoking the runner.

The A.8 authorization was **not exercised**. No attempt was made to work around or modify the
script.

## Audit findings

1. **Evidence directory mismatch — blocking.** The script sets its evidence root to
   `docs/reports/evidence/physical_sync_preflight` and appends a timestamp
   (`run-physical-sync-preflight.ps1`, lines 30–32). A.8 requires all evidence under
   `docs/reports/evidence/phase_02d_5a_8/`.
2. **Full serial would be retained — blocking.** `Invoke-CapturedProcess` redirects raw stdout to
   per-command files (lines 68–89); the `adb devices -l` inventory is captured with that helper
   (lines 265–266). Its stdout includes the full serial. A.8 explicitly prohibits full serials in
   evidence. No inventory was run, so no serial was collected or written during this task.
3. **Android release check is absent from the runner.** The script reads manufacturer, model,
   API SDK, boot completion, and uptime, but does not read `ro.build.version.release` (line 295
   is the SDK property). A.8 separately requires Android 15 to be verified before running the
   script. No device property was queried.
4. **WorkManager absence is not directly observed.** The preflight test source does not call
   `WorkManager` or `SyncWorker`, and it asserts zero outbox rows and zero HTTP/mutation counts
   (lines 98, 148–152). It does not collect WorkManager state. This is source-level isolation
   evidence only; no runtime assertion was executed.

The script's actual parameters are `-AuthorizedSerial`, `-AdbPath`, and
`-ConfirmOwnerApprovedPreflight`. The last is a switch. Its install commands are `adb install -r`
for the target and instrumentation APKs, and its instrumentation command supplies only the exact
`SyncRuntimePhysicalIsolationPreflightInstrumentedTest` class. The inspected script contains no
`adb uninstall`, `pm clear`, wipe/reset, connected-test fallback, or A–I invocation. These
observations do not override the evidence/privacy blockers above.

## Execution evidence

| Requirement | Result |
|---|---|
| ADB inventory | **NOT RUN**; `adb devices -l` was not executed |
| Physical device serial / identity | **NOT READ**; no serial queried or included in this report |
| Android 15 / API 35 | Not verified in this execution |
| Host RAM / committed memory / commit limit / C: free space | Not measured |
| Current APK hashes / package identities / signatures | Not rechecked; A.7 hashes are historical artifacts only |
| APK installation | **NO** |
| Instrumentation class executed | **NO** |
| JUnit XML / HTML result | None produced |
| Room/session cleanup | Not executed |
| HTTP requests / server mutations | None sent; runtime counters unavailable |
| A–I / WorkManager scenario | **NOT RUN** |
| Device data changed by this task | **NO**; no device command or installation occurred |

No evidence folder was created because the runner was not invoked. No ADB, emulator, Gradle,
installation, instrumentation, or backend command was executed. Only source/report inspection
was performed.

## Files changed

- `docs/reports/PHASE_02D_5A_8_PHYSICAL_PREFLIGHT_REPORT.md`
- `docs/IMPLEMENTATION_STATUS.md`
- `docs/DEVELOPMENT_ROADMAP.md`
- `docs/reports/PHASE_02D_5_FINAL_REPORT.md`

No script, application source, backend, API, database, or device data was changed.

## Required follow-up and stop condition

Do not invoke the current script. The evidence destination and serial-redaction behavior must be
reviewed and corrected through an explicitly approved change; the Android 15 property check and
the requested WorkManager non-execution evidence also need to be resolved. Then repeat the
read-only audit and verify APK hashes before any new execution decision. This report does not
authorize another preflight.

**Final implementation report:** A.8 is **BLOCKED before ADB inventory**. Physical device
accessed: **NO**. APK installed: **NO**. Runtime instrumentation executed: **NO**. Production
data changed by this task: **NO**. Phase 02D.5 remains **IN PROGRESS / BLOCKED — NOT COMPLETE**;
Phase 02D.5-B and Phase 02D.6 remain **NOT STARTED**.

**A.9 follow-up (2026-12-03):** the evidence-path, serial-redaction, Android release, and
WorkManager-observation findings above were corrected and statically validated. The physical
preflight remains unexecuted and requires new owner approval. See
[`PHASE_02D_5A_9_RUNNER_CORRECTION_REPORT.md`](./PHASE_02D_5A_9_RUNNER_CORRECTION_REPORT.md).
