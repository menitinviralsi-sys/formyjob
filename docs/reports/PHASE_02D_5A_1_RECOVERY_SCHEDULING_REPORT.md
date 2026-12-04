# Phase 02D.5-A.1 — PROCESSING Lease Recovery & WorkManager Rescheduling

**Verdict: BLOCKED — NOT PASS**

Phase 02D.5 remains **IN PROGRESS / BLOCKED — NOT COMPLETE**. Phase 02D.5-B and Phase 02D.6
were not started.

## 1. Executive summary

The source trace exposed a path where an early worker rerun can leave an active `PROCESSING`
row without future work scheduled. The path was **not reproduced at runtime**, so this report
does not call it a confirmed bug. A minimal account-scoped delayed-rescheduling change was made
to close the path, while retaining the 10-minute lease, account gate, unique-work name/policy,
and idempotency UUID.

The new WorkManager instrumentation tests compile, but were not executed. The isolated API 37
AVD remained offline in ADB; the connected TECNO device was used only for the existing regression
suite, not for the runtime tests. No controlled backend was running. Consequently, no worker
state, Room outbox state from these new tests, HTTP request count, or server mutation count is
claimed as runtime evidence. Acceptance remains **BLOCKED**.

## 2. Environment

| Item | Observed |
|---|---|
| WorkManager runtime | `androidx.work:work-runtime:2.10.5` |
| WorkManager test support | Test-only `androidx.work:work-testing:2.10.5`; its published POM pins runtime `[2.10.5]` |
| TECNO KM7 | Connected, Android 15/API 35; existing regression suite only |
| Isolated AVD | `TuntasRuntime021A1`, Android 37 image; ADB reported `offline`, `sys.boot_completed` could not be read |
| Test backend / MockWebServer | Not running; no HTTP integration was attempted |
| Test database | No isolated backend database was available; no PostgreSQL instance was used |

The WorkManager acceptance tests are emulator-only and are excluded from normal Android test
compilation unless explicitly enabled with `-PincludeSyncRuntimeAcceptance=true`. This prevents
the tests from modifying the installed app's Room or WorkManager data during ordinary connected
tests.

## 3. Audit and reproduction status

The audit followed [`SyncWorker.java`](../../android/app/src/main/java/id/mfahmifauzy/tuntas/data/sync/SyncWorker.java),
[`SyncScheduler.java`](../../android/app/src/main/java/id/mfahmifauzy/tuntas/data/sync/SyncScheduler.java),
[`SyncOutboxDao.java`](../../android/app/src/main/java/id/mfahmifauzy/tuntas/data/local/dao/SyncOutboxDao.java),
and [`SyncOutboxEntity.java`](../../android/app/src/main/java/id/mfahmifauzy/tuntas/data/local/entity/SyncOutboxEntity.java),
plus their WorkManager and session call sites.

- A claim changes only an account-matching `PENDING`/`RETRY` row to `PROCESSING` and refreshes
  `updatedAt`. The stale recovery query only resets `PROCESSING` rows older than the 10-minute
  cutoff. The claim remains atomic.
- The ready-operation query selects only eligible `PENDING`/`RETRY` rows. Previously, a worker
  finding no ready row returned success without scheduling work for an active `PROCESSING` row.
- The worker also checked the cached account before stale recovery. If the account changed after
  a claim but before the request gate, the worker returned without arranging recovery.
- These observations establish a **static control-flow risk**, not a runtime reproduction.

| Required reproduction point | Result |
|---|---|
| Claim time / lease expiry captured from an actual worker | Not observed |
| Outbox status after an actual process interruption | Not observed |
| WorkManager unique name/state and worker count | Not observed |
| HTTP request count and server mutation count | Not observed |
| Eventual successful sync after process restart | Not observed |

The new instrumentation tests seed synthetic, account-scoped outbox rows and exercise the real
`SyncWorker` through WorkManager's test implementation. They cover an early delayed rerun while a
lease remains active and a session switch after claim. They compiled, but the runtime tests could
not be run in this environment.

## 4. Code change

| File | Change |
|---|---|
| `android/app/src/main/java/id/mfahmifauzy/tuntas/data/local/dao/SyncOutboxDao.java` | Added an account-scoped query for the earliest `updatedAt` among `PROCESSING` rows; no entity or schema change |
| `android/app/src/main/java/id/mfahmifauzy/tuntas/data/sync/SyncWorker.java` | Runs stale recovery before the current-account guard; when no operation is ready or the account check fails after claim, schedules a wake-up for the earliest active lease expiry |
| `android/app/src/main/java/id/mfahmifauzy/tuntas/data/sync/SyncScheduler.java` | Resolves the WorkManager singleton at scheduling time so the test initializer can substitute its test manager; production singleton behavior, account name, constraints, and `APPEND_OR_REPLACE` policy remain unchanged |
| `android/app/build.gradle.kts` | Added matching-version WorkManager test support and an explicit property gate for the destructive-runtime test fixture |
| `android/app/src/androidTest/java/id/mfahmifauzy/tuntas/data/sync/SyncWorkerLeaseRecoveryInstrumentedTest.java` | Added tests for active-lease early rerun/rescheduling and account change after claim |

The delayed work is enqueued only when that account has a `PROCESSING` row. It does not change
an active row's status or timestamp. After expiry, the existing stale-recovery query makes the
row eligible; if there are no processing rows, no delayed work is added. A one-millisecond
minimum handles the boundary where the lease expires between the recovery update and the
follow-up query.

The following are unchanged: 10-minute lease duration, retry/backoff/`Retry-After`, request and
response contracts, backend, PostgreSQL schema, Room entities/schema/migrations, DAO claim
semantics, account/workspace authorization, session gate, outbox credentials (none are stored),
operation UUID/idempotency key, conflict handling, and business behavior outside recovery
scheduling.

## 5. Runtime matrix

| Scenario | Evidence | Result |
|---|---|---|
| A. Interrupted after claim, before request | No process-stop/restart; no actual claim trace | **BLOCKED** |
| B. Interrupted during HTTP request | No controlled HTTP server or process interruption | **BLOCKED** |
| C. Worker rerun before lease expiry | Instrumentation test source covers an early WorkManager test-driver rerun; compiled only | **BLOCKED — NOT EXECUTED** |
| D. Lease expiry with no user activity | No real 10-minute wait or delayed-worker execution; test driver was not run | **BLOCKED** |
| E. App close/reopen recovery | No process restart test | **BLOCKED** |
| F. Account switch after claim | Instrumentation test source covers this gate and delayed recovery; compiled only | **BLOCKED — NOT EXECUTED** |
| G. Two workers contend for one operation | No WorkManager runtime concurrency test | **BLOCKED** |
| H. Successful recovery without duplicate mutation | No controlled backend, request count, or server mutation state | **BLOCKED** |

The existing connected Room suite still exercises DAO-level lease recovery, atomic claim,
account scoping, and dependency readiness. Those assertions are Room tests and are not counted
as WorkManager runtime passes.

## 6. Commands and actual results

| Command | Actual result |
|---|---|
| `.\gradlew.bat :app:testDebugUnitTest :app:compileDebugAndroidTestJavaWithJavac` (initial run began before the new test dependency was in Gradle's configured graph) | **Failed** to resolve `androidx.work.testing` symbols; corrected by rerunning after the dependency declaration |
| `.\gradlew.bat :app:testDebugUnitTest :app:compileDebugAndroidTestJavaWithJavac` (after dependency update) | **BUILD SUCCESSFUL**; instrumented sources compiled |
| `.\gradlew.bat :app:testDebugUnitTest --rerun-tasks` | **BUILD SUCCESSFUL**; XML results: 32 tests, 0 failures, 0 errors, 0 skipped |
| `.\gradlew.bat :app:compileDebugAndroidTestJavaWithJavac -PincludeSyncRuntimeAcceptance=true` (first attempt) | **Failed** during Gradle script configuration because the initial Android source-set `exclude` form was invalid; replaced with a `JavaCompile` task filter |
| `.\gradlew.bat :app:compileDebugAndroidTestJavaWithJavac -PincludeSyncRuntimeAcceptance=true` | **BUILD SUCCESSFUL**; explicit recovery-test source compilation |
| `.\gradlew.bat :app:assembleDebug` | **BUILD SUCCESSFUL** |
| `.\gradlew.bat connectedDebugAndroidTest` (first run, before the runtime-only source gate was added) | Gradle exited successfully, but the XML recorded 29 tests and 2 `AssumptionViolatedException` failures because the emulator-only test class was discovered on TECNO; this was not treated as a pass |
| `.\gradlew.bat connectedDebugAndroidTest` (after adding the source gate) | **BUILD SUCCESSFUL**; connected XML: 27 tests, 0 failures, 0 errors, 0 skipped on TECNO KM7 / Android 15. Runtime-only tests were excluded |
| `.\gradlew.bat :app:assembleDebug` (final build) | **BUILD SUCCESSFUL** |
| `emulator.exe -avd TuntasRuntime021A1 -no-window -no-audio -no-snapshot -no-boot-anim` and retry with `-memory 2048 -cores 2 -gpu swiftshader_indirect` | Both launches failed to produce an ADB-ready emulator; the isolated device remained `offline` |
| `adb devices -l`; `adb -s emulator-5554 shell getprop sys.boot_completed`; `adb -s emulator-5554 reconnect offline` | TECNO was connected; emulator remained `offline`, and the boot property was unavailable |

The instrumented WorkManager tests were **compiled only**, not executed. The connected pass is
regression evidence for the existing suite, not evidence for the new recovery behavior.

## 7. APK

- Path: `android/app/build/outputs/apk/debug/app-debug.apk`
- Size: 9,119,296 bytes
- SHA-256: `9C7729B8DEA9E6466E1102A444261B17238399E73EB9757B1CA0F5C44019351E`
- Last-write UTC reported by Windows: `2026-12-02T10:15:17.1200746Z`

## 8. Security, data integrity, and remaining blockers

- No credentials or tokens were read, written to the outbox, or logged by the new tests.
- No request was made to an uncontrolled or production backend. No backend mutation count is
  available.
- The new test fixtures were not executed on TECNO. Existing connected Room tests use isolated
  databases; the token-vault test uses its test-only preferences filename.
- Room schema version remains 7; there is no migration or schema-file change.
- No backend/API contract, database, synchronization conflict, permission, or idempotency
  change was made.
- WorkManager runtime evidence is still required for process interruption, stale-lease recovery
  without user activity, account switching, worker concurrency, and no-duplicate server mutation.

**Phase verdict remains BLOCKED.** Do not start Phase 02D.5-B or Phase 02D.6, and do not mark
Phase 02D.5 complete.
