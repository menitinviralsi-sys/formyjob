# Phase 02D.5-A.2 — WorkManager Runtime Environment & Execution

**Verdict: BLOCKED — NOT PASS**

Phase 02D.5 remains **IN PROGRESS / BLOCKED — NOT COMPLETE**. Phase 02D.5-A.1 is still
**BLOCKED — NOT PASS**. Phase 02D.5-B and Phase 02D.6 were not started.

## 1. Summary

The `TuntasRuntime021A1` AVD was successfully booted and the current debug APK was installed
on that AVD. Android JVM tests passed, the debug APK task completed, and the gated A.1
instrumentation source compiled.

The WorkManager acceptance class was **not executed**. Source audit found that it obtains the
target app's `AppContainer` and its normal Room database (`tuntas_local_cache`), rather than a
test-only database. The test APK also has no MockWebServer dependency in `androidTest`; the
existing MockWebServer dependency is JVM-test-only. Running the class would violate the required
data/server isolation, and no server-side request or mutation evidence is available.

An attempted connected regression command unexpectedly selected both the TECNO phone and the
AVD despite the supplied serial property. Its saved TECNO XML reports 27/27 tests, but the
connected Gradle process was stopped after this device-selection problem was discovered. The
connected Gradle task may have installed the debug and test APKs on TECNO and launched the
target app during UI tests. This was outside the requested device boundary. There is no pre/post
device-data snapshot, so unchanged physical-app data/session cannot be certified. No further
direct ADB command was sent to the phone.

## 2. A.1 source audit against current files

- [`SyncOutboxDao.java`](../../android/app/src/main/java/id/mfahmifauzy/tuntas/data/local/dao/SyncOutboxDao.java)
  atomically claims only `PENDING`/`RETRY`; stale recovery only resets account-matching
  `PROCESSING` rows older than the cutoff. The earliest active lease query is scoped by
  `clientUserId`.
- [`SyncWorker.java`](../../android/app/src/main/java/id/mfahmifauzy/tuntas/data/sync/SyncWorker.java)
  performs stale recovery before the current-account check. When no operation is ready or the
  account changes after claim, it schedules a delayed wake-up for the original account's
  earliest processing lease. The request gate rechecks the account before replay.
- [`SyncScheduler.java`](../../android/app/src/main/java/id/mfahmifauzy/tuntas/data/sync/SyncScheduler.java)
  uses connected-network constraints, account-specific unique work, `APPEND_OR_REPLACE`, and
  a non-negative initial delay.
- [`SyncOutboxEntity.java`](../../android/app/src/main/java/id/mfahmifauzy/tuntas/data/local/entity/SyncOutboxEntity.java)
  retains `clientUserId`, `workspaceId`, operation UUID/idempotency key and payload; it has no
  credential/token field.
- [`SyncWorkerLeaseRecoveryInstrumentedTest.java`](../../android/app/src/androidTest/java/id/mfahmifauzy/tuntas/data/sync/SyncWorkerLeaseRecoveryInstrumentedTest.java)
  currently reads the target `TuntasApplication` container and `container.getDatabase()`.
  This resolves to the production database name `tuntas_local_cache`; the fixture only assumes
  that its user cache is empty and then inserts/removes test rows. It is not a test-only Room
  database. The tests cover early lease rescheduling and a session switch after claim, but do
  not cover the full required HTTP, expiry-without-user-activity, process-restart, or concurrent
  worker/server-mutation scenarios.
- [`build.gradle.kts`](../../android/app/build.gradle.kts) declares
  `androidx.work:work-testing:2.10.5` as `androidTestImplementation`. The
  `includeSyncRuntimeAcceptance` gate defaults to false and excludes the recovery class from the
  standard Android-test Java compile. MockWebServer `4.12.0` is declared as `testImplementation`
  only, not `androidTestImplementation`. The test client is built from the target app's
  `BuildConfig.API_BASE_URL`; no runtime-injected isolated HTTP server was configured.

The source audit therefore does not justify executing the gated class until the Room,
preferences, worker dependencies and HTTP harness are isolated.

## 3. Emulator and device evidence

Host and AVD checks:

```text
emulator (PATH lookup): not found
SDK emulator: C:\Users\<local-user>\AppData\Local\Android\Sdk\emulator\emulator.exe
emulator.exe -version: Android emulator 37.2.13.0
emulator.exe -list-avds:
  Pixel_10S
  Small_Phone
  TuntasRuntime021A1
Host memory: 8,120,932 KB total; 829,312 KB free before launch
Host C: free: 121,023,500,288 bytes
TuntasRuntime021A1 config: x86_64, Android 37 Google APIs Play Store image,
  configured 2 GB RAM, 10 GB data partition, 4 CPU cores
```

ADB before launch listed TECNO KM7 as `device` and `emulator-5554` as `offline`. The AVD was
started without wiping data:

```powershell
& 'C:\Users\<local-user>\AppData\Local\Android\Sdk\emulator\emulator.exe' `
  -avd TuntasRuntime021A1 -no-window -no-audio -no-snapshot -no-boot-anim `
  -memory 1536 -cores 2 -gpu swiftshader_indirect
```

The emulator log reported hypervisor compatibility OK, but a host-RAM warning (recommended
16,384 MiB; available 7,930 MiB). It also reported that the configured AVD RAM was increased
to 4,096 MB despite the `-memory 1536` override. The log reported `Boot completed in 298512 ms`.
After boot:

```text
adb devices -l:
  151993756V001932 device (TECNO KM7; listed only)
  emulator-5554 device (sdk_gphone64_x86_64)
adb -s emulator-5554 shell getprop sys.boot_completed: 1
adb -s emulator-5554 shell getprop dev.bootcomplete: 1
adb -s emulator-5554 shell getprop ro.build.version.release: 17
adb -s emulator-5554 shell getprop ro.build.version.sdk: 37
AVD guest MemTotal: 4,007,044 kB; MemAvailable: 3,022,628 kB
AVD /data: 10 GB total; 8.8 GB available
```

Environment commands and observations:

| Command | Result |
|---|---|
| `emulator -list-avds` | Failed because `emulator` was not on PATH. |
| `& 'C:\Users\<local-user>\AppData\Local\Android\Sdk\emulator\emulator.exe' -version` | Emulator 37.2.13.0. |
| `& 'C:\Users\<local-user>\AppData\Local\Android\Sdk\emulator\emulator.exe' -list-avds` | Listed `Pixel_10S`, `Small_Phone`, `TuntasRuntime021A1`. |
| `adb devices -l` | Before boot: TECNO `device`; AVD `offline`. After boot: both showed `device`. |
| `adb -s emulator-5554 shell getprop sys.boot_completed` | `1`. |
| `adb -s emulator-5554 shell getprop dev.bootcomplete` | `1`. |
| `adb -s emulator-5554 shell getprop ro.build.version.release` / `ro.build.version.sdk` | `17` / `37`. |
| `adb -s emulator-5554 shell cat /proc/meminfo` | Guest total 4,007,044 kB; available 3,022,628 kB. |
| `adb -s emulator-5554 shell df -h /data` | 10 GB total; 8.8 GB available. |
| `adb -s emulator-5554 install -r <debug APK>` | `Success`, AVD only. |
| `adb -s emulator-5554 shell pm path id.mfahmifauzy.tuntas` | Returned the installed AVD APK path. |
| `adb -s emulator-5554 emu kill` | `OK`; AVD shut down without wipe/reset. |

Debug APK installation was explicitly targeted to the AVD:

```powershell
adb -s emulator-5554 install -r `
  C:\Project\TUNTAS\android\app\build\outputs\apk\debug\app-debug.apk
```

Result: `Success`; `pm path id.mfahmifauzy.tuntas` resolved to the AVD package path. This direct
ADB installation targeted only the AVD. Separately, the later Gradle connected-test task may
have deployed APKs to TECNO, as documented in Section 6. The AVD showed no app `databases`
directory when checked before the connected suite attempt.

## 4. Test execution record

| Category | Command | Result |
|---|---|---|
| Android JVM unit tests | `.\gradlew.bat :app:testDebugUnitTest --rerun-tasks` | **Executed: 32 tests, 0 failures, 0 errors, 0 skipped.** XML files are under `android/app/build/test-results/testDebugUnitTest/`. |
| Debug build | `.\gradlew.bat :app:assembleDebug :app:compileDebugAndroidTestJavaWithJavac -PincludeSyncRuntimeAcceptance=true` | **Build successful.** `assembleDebug` was up-to-date; gated instrumented source compiled. |
| Instrumented-test compilation | Same command above with `-PincludeSyncRuntimeAcceptance=true` | **Compiled only; not runtime evidence.** |
| Connected regression suite | `.\gradlew.bat :app:connectedDebugAndroidTest '-Pandroid.injected.device.serial=emulator-5554'` | **Invalid/incomplete acceptance attempt.** Gradle listed both TECNO KM7 and `TuntasRuntime021A1`; command was stopped after detecting that the serial setting did not restrict devices. The TECNO XML exists and reports 27 tests, 0 failures, 0 errors, 0 skipped. No AVD XML was collected. |
| WorkManager acceptance class | No invocation | **Not executed.** |
| Backend/HTTP harness | No test server was started | **Not executed; request and mutation counts unavailable.** |

The instrumentation XML from the unintended physical-device run is
`android/app/build/outputs/androidTest-results/connected/debug/TECNO KM7 - 15/TEST-151993756V001932.xml`.
It records 27 existing tests and does not include
`SyncWorkerLeaseRecoveryInstrumentedTest`. The unit XML files are actual JVM results, not
connected WorkManager results.

The initial unquoted Gradle serial attempt,
`.\gradlew.bat :app:connectedDebugAndroidTest -Pandroid.injected.device.serial=emulator-5554`,
failed task selection (`Task '.injected.device.serial=emulator-5554' not found`). Quoting the
property fixed CLI parsing but did not make the Android Gradle connected-device task select only
the AVD. The failure and subsequent unexpected device selection are retained here rather than
reported as a test pass.

## 5. Acceptance scenario matrix

| Scenario | Evidence | Verdict |
|---|---|---|
| A. Active lease early rerun; no duplicate claim; delayed wake-up | Instrumented test source compiled only; no `WorkInfo` or worker execution evidence | **BLOCKED** |
| B. Lease expires with no user activity; delayed worker processes or terminally resolves operation | No runtime wait/driver run, outbox observation, or HTTP server | **BLOCKED** |
| C. Account A claim then switch to B; no cross-account request; recovery remains A-scoped | Source has an account-switch fixture but it was not run; no request log/count or account context captured | **BLOCKED** |
| D. Interruption after claim and restart recovery without user action | No process interruption/restart test | **BLOCKED** |
| E. Two workers contend; unique claim and allowed parallel operation behavior | Room DAO regression evidence is not concurrent WorkManager evidence; no WorkManager concurrency run | **BLOCKED** |
| Server idempotency, same UUID replay, mutation count and duplicate request count | No isolated backend, MockWebServer instrumentation dependency, or server mutation observation | **BLOCKED** |

No HTTP response, operation UUID/account/workspace request record, server mutation count, or
duplicate-request count is available. No assertion from Room is substituted for server evidence.

Runtime evidence fields:

| Field | Observation |
|---|---|
| WorkManager `WorkInfo` state | Not observed; A.1 class was not run. |
| Outbox row/state | Not observed; no A.2 Room fixture was queried. |
| Request count / operation UUID / account ID / workspace ID | Unknown; no HTTP harness ran. |
| HTTP response | None captured. |
| Server mutation count / duplicate request count | Unknown; no isolated backend/database was used. |

## 6. Isolation, security and deviation record

- The gated A.1 test class uses the target app Room database, so it was deliberately not run.
- No A.1 runtime test request was directed at any backend. No isolated HTTP server or database
  was started; production backend was not intentionally contacted.
- The requested connected regression invocation unexpectedly included the physical TECNO
  device. The saved XML indicates the 27-test regression suite completed there before the
  Gradle process was stopped. Gradle may have installed the debug/test APKs and UI tests launched
  the target app. This violated the requested device-isolation boundary. The XML shows the tests
  that completed, but there is no before/after Room or session snapshot; this report therefore
  **cannot certify** that no app data/session changed. No further direct ADB commands were run
  against TECNO.
- The inspected test sources use in-memory Room for the DAO suite and test-named databases for
  migration checks; `TokenVaultInstrumentedTest` redirects its preferences filename. UI
  instrumentation launches the target app, however, so the complete device-side storage
  isolation condition is not established by the test source inventory alone.
- No tokens, passwords or credentials were placed in this report. Test logs were not searched
  for credentials.
- This execution made no Java, Gradle, backend or database source change. Documentation changes
  are listed below.

## 7. APK and changed files

Current debug APK:

- Path: `android/app/build/outputs/apk/debug/app-debug.apk`
- Size: 9,119,296 bytes
- Last write UTC: `2026-12-02T10:15:17.1200746Z`
- SHA-256: `9C7729B8DEA9E6466E1102A444261B17238399E73EB9757B1CA0F5C44019351E`
- `assembleDebug` was up-to-date during this run; the hash identifies the APK installed on the
  AVD, not proof of WorkManager runtime execution.

Files changed by this A.2 documentation closeout:

- `docs/reports/PHASE_02D_5A_2_WORKMANAGER_RUNTIME_EXECUTION_REPORT.md`
- `docs/IMPLEMENTATION_STATUS.md`
- `docs/DEVELOPMENT_ROADMAP.md`
- `docs/reports/PHASE_02D_5_FINAL_REPORT.md`

## 8. Required follow-up and verdict

Before retrying runtime acceptance, the test harness must provide a test-only Room database and
test-only preferences to the actual `SyncWorker`, a server endpoint bound only to a local test
environment, an `androidTest`-usable HTTP harness or isolated backend with observable idempotency
and mutation counts, and a connected-test invocation that targets only the AVD. Capture the
test XML/logs and verify app-device state before and after without querying or modifying the
TECNO device.

**Phase 02D.5-A.2: BLOCKED — NOT PASS.** The WorkManager runtime test was not executed, required
scenario evidence is absent, server idempotency is unverified, and no claim is made that
Phase 02D.5-A or Phase 02D.5 is PASS. Do not start Phase 02D.5-B or Phase 02D.6.
