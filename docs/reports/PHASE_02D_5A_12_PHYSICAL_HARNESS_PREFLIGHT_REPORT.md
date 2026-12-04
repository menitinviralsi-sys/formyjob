# Phase 02D.5-A.12 - Owner-Authorized Physical Harness Preflight (Read-Only)

**Verdict: BLOCKED — USB TRANSPORT UNVERIFIED**

**Project status:** `Phase 02D.5 IN PROGRESS / BLOCKED - NOT COMPLETE`

The owner-authorized read-only preflight was executed. It reached ADB inventory and stopped
before device-property queries because ADB did not independently identify the listed connection
as USB.

No APK was installed, no instrumentation ran, and no runtime, backend, or data-modification
operation occurred.

## Initial static audit

The following files were audited:

- `scripts/Invoke-SyncRuntimeHarnessPreflight.ps1`
- `scripts/SyncRuntimeHarnessPreflight.Common.ps1`
- `scripts/tests/SyncRuntimeHarness.Runner.Tests.ps1`
- A.10 and A.11 harness reports
- harness application and instrumentation output metadata
- existing evidence-path restrictions

The runner's `Preflight` stage was confirmed read-only. Its approved command plan contains only:

- `adb devices -l`
- five read-only `adb shell getprop` property queries

It contains no install, instrumentation, uninstall, clear, wipe, reset, reboot, or managed/emulator
command. `install -r` and `am instrument` commands exist only in the separate `Instrumentation`
stage.

No discrepancy was found between the runner and the A.11 report.

## Static verification

- Harness runner static tests: **167 assertions, 0 failures, exit 0**
- `Preflight` stage: accepted, 0 APK installs, 0 instrumentation launches
- `Instrumentation` stage: 2 APK installs and 1 instrumentation launch in the separate plan
- Evidence root remains `docs/reports/evidence/phase_02d_5a_8/`
- Serial redaction and destructive-command guards remain statically validated

## Current APK static evidence

The current files were rehashed without rebuilding or invoking ADB.

| Artifact | Path | Size | SHA-256 | Package |
|---|---|---:|---|---|
| Normal debug | `android/app/build/outputs/apk/debug/app-debug.apk` | 9,066,021 | `7E7374DAF68BDE2928C4FA5B78504A231146BB92869F81830BB3ACB74B3C42BD` | `id.mfahmifauzy.tuntas` |
| Harness application | `android/app/build/outputs/apk/syncRuntimeHarness/app-syncRuntimeHarness.apk` | 9,066,161 | `FA58F6A7AA39438FE01D6414F840920522454C224D4D39744531D4D2B32D8145` | `id.mfahmifauzy.tuntas.syncruntimeharness` |
| Harness instrumentation | `android/app/build/outputs/apk/androidTest/syncRuntimeHarness/app-syncRuntimeHarness-androidTest.apk` | 925,167 | `F2E728E7CBE5D5DA4033581D61B3C9B8075A9473DBAD60A0FB0311D09D2567F7` | `id.mfahmifauzy.tuntas.syncruntimeharness.test` |

The expected signing certificate remains
`02808bd2c499789a9be8d8c8090ec1328320be1583491c4a62d4b0b9ee5d36e7`.

## Automatic discovery correction

The runner no longer declares or accepts an owner-provided device serial. It discovers the
ADB-listed serial internally, retains it only in memory, and uses `DEVICE-01` for output and
evidence. Static tests cover exactly-one discovery, zero devices, multiple devices, unauthorized
state, wireless/emulator rejection, serial redaction, and absence of owner serial prompts.

## Owner authorization and executed operations

The separate read-only preflight was owner-authorized. The exact ADB executable was
`C:\Users\<local-user>\AppData\Local\Android\Sdk\platform-tools\adb.exe`.

- ADB version: **1.0.41 / 37.0.1-15733141**, exit 0
- Read-only inventory: `adb devices -l`, exit 0
- One device row was listed; USB transport was not independently confirmed
- Device property queries were not attempted after the transport rejection
- No APK was installed
- No instrumentation was launched
- No application data was changed

## Host resources

Host measurements captured by the runner:

- start: total RAM 8,315,834,368 bytes; available 780,488,704 bytes;
  memory used 7,535,345,664 bytes; C: 510,723,616,768 bytes total,
  110,793,576,448 bytes free
- end: total RAM 8,315,834,368 bytes; available 567,156,736 bytes;
  memory used 7,748,677,632 bytes; C: 510,723,616,768 bytes total,
  110,777,987,072 bytes free
- host readiness: `UNVERIFIED`
- no project-specific memory threshold was established

## USB and device identity result

Inventory summary:

- listed devices: 1
- state: `device`
- USB transport marker: absent
- USB transport verified: false
- result: `TRANSPORT_NOT_USB`

Manufacturer, model, Android release, API, and boot completion were not verified because the
absolute USB stop condition occurred first.

## Privacy and evidence

The evidence contains `DEVICE-01` and redacted inventory metadata. Raw `adb devices -l` stdout
was not persisted, and no raw serial-bearing file was found in the attempt directory.
Existing historical evidence was not rewritten.

Evidence attempt:
`docs/reports/evidence/phase_02d_5a_8/20261203T070311031Z/`

## Remaining blocker

USB transport cannot be independently established from the available ADB evidence. A separate
future owner-authorized retry may proceed only after USB transport evidence is available and
the corrected runner/inventory checks pass again.

The final project status remains `Phase 02D.5 IN PROGRESS / BLOCKED - NOT COMPLETE`.
Phase 02D.5-B and Phase 02D.6 remain NOT STARTED.
