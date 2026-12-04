# Phase 02D.5-A — WorkManager Runtime Acceptance Report

**Status: BLOCKED — NOT PASS**

Phase 02D.5 remains **IN PROGRESS / BLOCKED — NOT COMPLETE**. This report does not authorize
Phase 02D.5-B or Phase 02D.6.

## 1. Executive summary

The implementation audit and available Android regression checks were completed. The Android
unit suite, debug build, instrumented-source compilation, and connected tests passed. The
connected suite exercised Room/outbox and UI instrumentation, but did not execute `SyncWorker`
through WorkManager or send a mutation to a test backend.

No controlled test backend or isolated PostgreSQL test container was running during this
acceptance run. `androidx.work:work-testing` is not configured, and the existing MockWebServer
dependency is JVM-test-only. Accordingly, no requested runtime response/retry, process
interruption, account-switch, authentication-recovery, request-count, or server-state scenario
is claimed as passed. During the connected run, an existing `TokenVaultInstrumentedTest` used
the target application's context and cleared its encrypted session preferences. It did not read
credentials. The test has since been changed to use a target-context wrapper with a separate preferences file;
the instrumentation package context could not initialize encrypted storage in the first
attempt. Any session previously stored there was cleared and could not be restored, so the app
may require login again. Outbox assertions use an in-memory Room database; migration tests use
separately named test databases. No application Room database or backend data was changed.

The code trace identified an unverified recovery risk: a worker interrupted after claiming an
operation may be re-executed before its 10-minute lease expires, find no ready operation, and
finish without scheduling work at the lease-expiry time. This was not reproduced at runtime and
is not recorded as a confirmed defect; it remains an acceptance blocker requiring controlled
reproduction.

## 2. Environment

| Item | Observed |
|---|---|
| Android device | TECNO KM7, Android 15 / API 35, connected |
| Android verification | `clean test assembleDebug compileDebugAndroidTestJavaWithJavac`; `connectedDebugAndroidTest` |
| Docker | Client/server available; no running containers observed |
| Isolated test backend | Not running; no listener on port 8000 |
| Isolated PostgreSQL | Not running on the test port 5433; the existing listener on 5432 was not used |
| WorkManager test support | No `androidx.work:work-testing` dependency |
| MockWebServer | Configured as `testImplementation`, not `androidTestImplementation` |
| App data | Target app's encrypted token preferences were cleared by the original token-vault test; no credentials were read. Test isolation was corrected afterward. |

No test account was provisioned and no database or backend state was changed for this run.

## 3. Implementation audit

- **Scheduling:** `SyncScheduler` requires `NetworkType.CONNECTED` and appends account-specific
  unique work using `APPEND_OR_REPLACE`. Work is keyed by `client_user_id`.
- **Retry:** `SyncWorker` stores retry state in Room and schedules delayed unique work itself.
  It does not use `Result.retry()` or WorkManager's native backoff policy. The inspected policy
  retries HTTP 408, HTTP 429, HTTP 5xx, and `IOException`; it allows up to eight automatic
  retries, uses exponential delay with ±20% jitter, caps delay at six hours, and parses
  `Retry-After` seconds or an HTTP date.
- **Response mapping:** a 401 blocks eligible operations for that account as `BLOCKED_AUTH`;
  a valid revision-conflict 409 becomes `CONFLICT`; other 409 responses and 403/permanent
  client errors become `FAILED`; retryable server responses remain queued as `RETRY`.
- **Authentication:** the API client has a refresh authenticator. If refresh fails, it clears
  the token vault; a resulting 401 is handled by the worker as `BLOCKED_AUTH`. Successful
  session restoration unblocks only the authenticated account's operations.
- **Lease and atomic claim:** `PROCESSING` recovery only resets rows older than the 10-minute
  lease. The conditional Room update claims only `PENDING`/`RETRY`, preventing a second claim
  of the same active row.
- **Account/workspace and credentials:** operations are queried and transitioned by
  `clientUserId`; they retain `workspaceId` and do not have a credential/token field. The
  operation UUID is also the Room idempotency key and is sent in mutation request payloads.
  Parent operations must be `SYNCED` before dependent operations become ready.
- **Session gate:** sync requests take the read lock; login/logout take the write lock. The
  worker checks the current user again while holding the sync lock before replay.

### Unverified interruption/lease recovery risk

After a worker claims an operation, the row becomes `PROCESSING`. If the process is interrupted
and WorkManager runs the work again before the lease becomes stale, recovery leaves that row
untouched. `getNextReady` selects only `PENDING`/`RETRY`; when it returns no operation, the worker
returns success and does not schedule another run for the remaining lease interval. A similar
path exists if the account changes after claim but before the request. This trace is a risk
hypothesis, not runtime evidence; no code change was made without a controlled reproduction.

## 4. Runtime test matrix

“PASS (Room only)” means the named Room assertion ran on TECNO against an in-memory database.
It does not mean WorkManager or a backend request ran.

| Scenario | Runtime evidence and observed state | Result |
|---|---|---|
| A1. No internet, operation retained | No WorkManager worker/outbox mutation was exercised | **BLOCKED** |
| A2. Network failure then network recovery and successful replay | No controlled backend or request-count/server-state evidence | **BLOCKED** |
| B1. HTTP 401 and `BLOCKED_AUTH` | Response not injected; no network execution | **BLOCKED** |
| B2. HTTP 403 and permanent failure | Response not injected; no network execution | **BLOCKED** |
| B3. HTTP 409 conflict/permanent mapping | Response not injected; no server conflict state inspected | **BLOCKED** |
| B4. HTTP 429 with `Retry-After` | Header parsing/backoff not runtime-tested | **BLOCKED** |
| B5. HTTP 500, 502, 503 | Responses and retries not runtime-tested | **BLOCKED** |
| B6. Timeout and connection reset | No controlled network-failure test | **BLOCKED** |
| C1. Interruption during request and recovery | No process-stop/restart test; potential lease scheduling risk above remains unverified | **BLOCKED** |
| C2. Interruption after claim but before send | No runtime interruption test or same-UUID request evidence | **BLOCKED** |
| D1. Active lease is not taken over | `processingRecoveryOnlyRequeuesExpiredLeases` passed; fresh `PROCESSING` row remained `PROCESSING` | **PASS (Room only)** |
| D2. Stale lease is recoverable | Same test confirmed only expired row returned to `PENDING` | **PASS (Room only)** |
| D3. Duplicate claims are prevented | `concurrentClaimAllowsOnlyOneWorkerToProcessOperation` passed; first claim affected one row, second affected zero | **PASS (Room only)** |
| D4. Two WorkManager workers and different-operation concurrency | No concurrent WorkManager runtime execution | **BLOCKED** |
| E1. Account switch during an in-flight operation | No two-account runtime or credential-context test | **BLOCKED** |
| E2. Account/workspace/operation UUID scoping | DAO scoping and matching-account unblock assertions passed; no server request was observed | **PASS (Room only) / runtime BLOCKED** |
| F1. Expired token, refresh, 401 blocking, and same-account resume | No controlled auth server/runtime token refresh test | **BLOCKED** |
| F2. Membership revocation / HTTP 403 | No runtime test | **BLOCKED** |
| Idempotency and duplicate-mutation prevention | Room duplicate-key constraint test passed; no repeated request, server idempotency row, or mutation count was inspected | **PASS (Room only) / runtime BLOCKED** |

No scenario was recorded as **FAIL** because no WorkManager runtime scenario was executed.
This must not be interpreted as evidence that the blocked scenarios pass.

## 5. Executed tests and scope

| Command/check | Actual result | What it establishes |
|---|---|---|
| `.\gradlew.bat clean test assembleDebug compileDebugAndroidTestJavaWithJavac` | **BUILD SUCCESSFUL**; 32 JVM tests passed, 0 failed, 0 skipped | Unit tests, debug APK build, Android test-source compilation |
| Intermediate `connectedDebugAndroidTest` after trying instrumentation-package storage | **FAILED**; 1 of 27 tests failed because `TokenVaultInstrumentedTest` could not initialize encrypted storage in that context | Test-context approach was discarded; no WorkManager runtime test failed |
| `.\gradlew.bat connectedDebugAndroidTest` | **BUILD SUCCESSFUL**; 27 tests passed, 0 failed, 0 skipped on TECNO KM7 | Connected Room, migration, UI/package, and token-vault tests; not WorkManager runtime |
| `TuntasRoomInstrumentedTest` subset within connected suite | 13 tests passed, including atomic claim, stale lease, account-scoped unblock, dependency readiness, and duplicate idempotency key | Room behavior on-device using `Room.inMemoryDatabaseBuilder` |
| Backend integration suite recorded in the existing Phase 02D.5 report | Previously 117 total backend tests passed, including 99 PostgreSQL integration tests | Historical backend regression evidence only; not rerun here and not Android Worker runtime |

## 6. Pass, fail, and blocked summary

- **PASS:** Android unit suite, debug build, instrumented-source compilation, 27 connected tests,
  active-lease protection at Room DAO level, stale-lease recovery at Room DAO level, atomic Room
  claim, and Room account-scoped unblock assertions.
- **FAIL:** One intermediate connected test attempt failed at
  `TokenVaultInstrumentedTest.saveReplaceAndClearTokens` because the instrumentation-package
  context could not initialize encrypted storage. The test was corrected to use an isolated
  preference filename and the final connected run passed 27/27. No WorkManager runtime scenario
  was executed or marked failed.
- **BLOCKED:** Network recovery; all requested HTTP status/retry cases; timeout/reset; process
  interruption and recovery; simultaneous WorkManager workers; runtime active/stale lease
  behavior; account switching during request; token refresh/401/403 recovery; and server-side
  request count/idempotency evidence.

## 7. Defects and fixes

No confirmed synchronization runtime defect was reproduced, and no production code was changed.
The interruption rescheduling risk in Section 3 is open and requires controlled reproduction
before deciding whether a minimal fix is warranted.

A test-isolation defect was confirmed: `TokenVaultInstrumentedTest` used the target application
context, so its `clear()` call removed the app's encrypted session preferences. An initial
attempt to use the instrumentation package context failed because encrypted storage could not
be initialized there. The final test uses a target-context wrapper that redirects the preference
filename to a test-only name; the corrected connected suite passed. The session cleared by the
earlier connected run was not recoverable by the test; any prior session may need to be
re-established by logging in on the device.

## 8. Data integrity and security verification

- Room tests confirmed exclusive claim, stale-only recovery, duplicate idempotency-key rejection,
  dependency gating, and account-scoped auth unblocking.
- The connected test's initial version cleared target-app encrypted token preferences. The test
  was corrected to redirect to a test-only preference filename; no credentials were read or
  copied.
- Static inspection found no credential/token column in `SyncOutboxEntity`; credentials are
  handled through `TokenVault`.
- **Not verified at runtime:** no server mutation count/state, credential context during account
  switching, log/token exposure under a worker request, or cross-workspace request behavior.
- No Room schema, migration, API/backend contract, outbox implementation, or synchronization
  behavior was modified during this acceptance run.

## 9. Files changed

- `android/app/src/androidTest/java/id/mfahmifauzy/tuntas/TokenVaultInstrumentedTest.java` —
  isolate test preferences from the target app's encrypted session.
- `docs/reports/PHASE_02D_5A_WORKMANAGER_RUNTIME_REPORT.md`
- `docs/reports/PHASE_02D_5_FINAL_REPORT.md`
- `docs/IMPLEMENTATION_STATUS.md`
- `docs/DEVELOPMENT_ROADMAP.md`

Only the Android instrumentation test and documentation changed; production Android, backend,
API, database, Room schema/migrations, and synchronization code did not change.

## 10. APK

The debug APK was rebuilt by the requested command:

- Path: `android/app/build/outputs/apk/debug/app-debug.apk`
- Size: 9,064,009 bytes
- Build timestamp: `2026-12-02 09:26:55 UTC`
- SHA-256: `5C36DE29B7B0EB57A93AA69CF6271D72654CF1DCDA39EF3E82222383C1A6431F`

## 11. Remaining acceptance blockers

Phase 02D.5-A cannot be marked PASS until the runtime criteria are exercised with an isolated,
observable backend and Room state: retry and network recovery; process interruption and recovery;
active and stale lease behavior under real workers; worker concurrency; account switching and
authentication recovery; and server-side idempotency/request-count evidence. The potential
interruption/lease rescheduling risk must also be resolved by evidence. Phase 02D.5 remains
**IN PROGRESS / BLOCKED — NOT COMPLETE**. Phase 02D.5-B and Phase 02D.6 have not started.
