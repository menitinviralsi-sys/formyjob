# Phase 02D.5 — Offline Mutation Synchronization Progress

**Status: IN PROGRESS — NOT COMPLETE**

## Implemented

- Room v6 durable outbox, using additive migrations 4→5→6; no destructive migration fallback.
- Matter, Task, and FollowUp create/update/delete/restore mutations apply optimistically and enqueue
  their operation in the same Room transaction.
- Authenticated WorkManager replay is network-constrained and unique per account. It replays
  existing REST mutations, resolves local-to-server IDs from acknowledged outbox records, and
  validates response entity context and typed delete acknowledgements.
- Processing recovery, retry cap, exponential backoff with jitter, bounded `Retry-After`, and
  retained revision-conflict snapshots are implemented.
- `401` operations become account-bound `BLOCKED_AUTH` and resume after the same account has been
  verified. A session gate prevents login/logout token changes during an in-flight sync request.
- Account changes and logout clear the account-unscoped Matter/Task/FollowUp caches but retain
  each operation under its original `clientUserId`; credentials are never placed in the outbox.
- Dashboard status includes pending, retrying, authentication-blocked, failed, and conflict counts.
  Users can reissue known permanent failures; exhausted but ambiguous outcomes replay with the
  original idempotency UUID to avoid duplicate creates.
- Backend Matter, Task, and FollowUp DELETE operations require `base_revision`, return a typed
  acknowledgement, and return a structured conflict response for stale revisions.

## Files changed

Android changes are in `android/app/build.gradle.kts`, Room database/DAO/entities/schema under
`android/app/src/main/java/id/mfahmifauzy/tuntas/data/local/` and `android/app/schemas/`,
`data/sync/`, `data/repository/`, `core/common/AppContainer.java`, and the dashboard Java/XML.
Focused Android unit and instrumented tests were added or updated under `android/app/src/test/`
and `android/app/src/androidTest/`.

Backend contract changes are in the sync schema, EntityRevision/idempotency and Matter/Task/
FollowUp services, their API routers, and the related integration tests. The backend migration
head remains `b2c3d4e5f6a7`; this batch adds no backend migration.

Documentation was updated in `docs/IMPLEMENTATION_STATUS.md`, `docs/DEVELOPMENT_ROADMAP.md`,
`android/README.md`, and `docs/reports/PHASE_02D_5_SYNC_CONTRACT.md`.

## Verification actually run

- Android: `gradlew.bat clean test assembleDebug compileDebugAndroidTestJavaWithJavac` — **BUILD
  SUCCESSFUL**; 30 JVM unit tests passed; instrumented test sources compiled.
- Backend: project virtualenv `pytest -q` — **15 passed, 96 skipped**, one non-failing
  Starlette/httpx deprecation warning. The skipped integration tests require
  `TUNTAS_TEST_DATABASE_URL`.
- Backend `pip check` — no broken requirements.
- Backend `compileall -q app tests` — successful.
- OpenAPI smoke — 32 paths loaded; Matter, Task, and FollowUp DELETE operations expose
  `base_revision`.
- `alembic heads` — one head: `b2c3d4e5f6a7`. No database upgrade/downgrade was run in this batch.
- ADB was not found and no connected device was available. The new instrumented Room migration,
  outbox, and sync tests were **not executed** on TECNO KM7 or an emulator.

## APK evidence

- Path: `android/app/build/outputs/apk/debug/app-debug.apk`
- Size: 9,018,545 bytes
- Last write (UTC): 2026-12-01T09:10:00.7489698Z
- SHA-256: `4D505BB373FD3F855EF2E6D349F97AA805F76CEC52C78B125C3B899FB4B4130A`

## Limitations and remaining work

- Revision conflicts are persisted in the Android outbox and displayed as a dashboard summary,
  but are not yet written to backend `sync_conflicts`. There is no backend-authorized, audited
  conflict-resolution endpoint or UI action. No automatic merge is performed.
- The sync worker has compile/unit coverage but no executed MockWebServer/connected-device replay
  suite. Account switching, offline network transitions, retry timing, and Room migration still
  need runtime instrumented verification.
- PostgreSQL integration and Alembic migration-cycle tests were skipped because the isolated
  test database URL was unavailable. The 15 passing backend tests are unit tests, not PostgreSQL
  evidence.
- Credentialed Android/API registration, organization role-chain, offline mutation, conflict,
  and restore end-to-end flows have not been run. The TECNO device screenshot/runtime checks are
  unavailable in this environment.
- Additional dependency/race cases across concurrent parent and child mutations need broader
  integration coverage. Evidence/attachments, approval/collaboration, notifications, analytics,
  AdMob, and complete profile/account settings remain planned roadmap work.

## Decisions and deviations

- To prevent cross-account cache exposure, logout and account switching clear Room domain caches
  because those rows are not individually account-scoped. The account-owned outbox is retained.
  This may require a network refresh before previously cached data is visible after re-login.
- A user retry of a known permanent rejection receives a new operation UUID and retry reference.
  An operation that exhausted retries with an ambiguous server outcome retains its original UUID
  so a committed create cannot be duplicated by manual retry.
- The requested completion bar is not claimed: Phase 02D.5 remains open until conflict resolution,
  PostgreSQL and connected-device verification, and full online/offline end-to-end tests are done.
