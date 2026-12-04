# Phase 02D.4.2.1 — Organization Permission UI Integration Report

## Result

**Implemented and verified with limitations.** Android personnel access and invitation choices
now use workspace organization-position permissions supplied by the backend, instead of assuming
that a global `MEMBER` role cannot manage personnel. Global role and organization position remain
separate. Backend authorization is still authoritative for all protected operations.

This is a corrective integration milestone. It does not claim that the full role chain or live
backend journey has been end-to-end tested, and it does not start offline synchronization Phase
02D.5.

## Cause and change

The Android profile/personnel UI previously gated personnel management on global roles such as
`SUPER_ADMIN` and `ADMIN`. Organization `MANAGER` and `SPV` users commonly have global role
`MEMBER`, so the UI hid or rejected the very workflows needed to invite an SPV or STAFF member.
This did not replace backend authorization, but it prevented authorized organization roles from
reaching their supported workflows.

The Android client now reads the workspace's organization position and the backend's
`organization-position` permission response. The personnel screen checks server-returned
permissions before exposing the allowed invitation choices and presents loading/error states.
The backend remains responsible for validating every invitation and membership operation.

## Files changed

- `android/app/src/main/java/id/mfahmifauzy/tuntas/data/local/entity/CachedWorkspaceEntity.java`
- `android/app/src/main/java/id/mfahmifauzy/tuntas/data/local/TuntasDatabase.java`
- `android/app/src/main/java/id/mfahmifauzy/tuntas/data/remote/dto/OrganizationPositionDto.java`
- `android/app/src/main/java/id/mfahmifauzy/tuntas/data/remote/dto/WorkspaceDetailDto.java`
- `android/app/src/main/java/id/mfahmifauzy/tuntas/data/remote/api/TuntasApi.java`
- `android/app/src/main/java/id/mfahmifauzy/tuntas/data/repository/WorkspaceRepository.java`
- `android/app/src/main/java/id/mfahmifauzy/tuntas/data/repository/SessionRepository.java`
- `android/app/src/main/java/id/mfahmifauzy/tuntas/feature/profile/ProfileViewModel.java`
- `android/app/src/main/java/id/mfahmifauzy/tuntas/feature/profile/ProfileFragment.java`
- `android/app/src/main/java/id/mfahmifauzy/tuntas/feature/personnel/PersonnelManagementActivity.java`
- `android/app/src/main/res/layout/activity_personnel_management.xml`
- `android/app/schemas/id.mfahmifauzy.tuntas.data.local.TuntasDatabase/4.json`
- `android/app/src/test/java/id/mfahmifauzy/tuntas/TuntasApiNetworkTest.java`
- `android/app/src/androidTest/java/id/mfahmifauzy/tuntas/TuntasRoomInstrumentedTest.java`
- `android/app/src/androidTest/java/id/mfahmifauzy/tuntas/TuntasWorkspacePositionMigrationTest.java`
- `android/README.md`
- `docs/API_CONTRACT.md`
- `docs/IMPLEMENTATION_STATUS.md`
- `docs/DEVELOPMENT_ROADMAP.md`

No backend source or PostgreSQL migration was changed.

## Storage and permission strategy

Room is version 4. Migration 3→4 adds the nullable `organizationPosition` column to cached
workspaces; it preserves existing rows and does not use destructive fallback migration. Workspace
permission data is obtained from the API and used only to drive Android presentation. The
`GET /api/v1/workspaces/{workspace_id}/organization-position` endpoint and backend authorization
remain authoritative for each operation. No permission is inferred from a client-supplied global
role.

## Verification evidence

### Android

Executed from `android`:

```text
.\gradlew.bat clean test assembleDebug connectedDebugAndroidTest
```

Result: **BUILD SUCCESSFUL**.

- Unit tests: 27 passed, 0 failed.
- Instrumented tests: 16 passed, 0 failed, 0 skipped on TECNO KM7 / Android 15.
- The connected suite includes the Room 3→4 workspace-position migration test.
- `assembleDebug` completed and produced the APK listed below.

### Backend and API contract smoke

- Backend unit tests: 15 passed; 96 PostgreSQL integration tests skipped because the isolated
  `TUNTAS_TEST_DATABASE_URL` / PostgreSQL test service was unavailable.
- `compileall`: passed.
- `pip check`: passed.
- `alembic heads`: one head, `b2c3d4e5f6a7`.
- OpenAPI smoke: 32 paths loaded and the organization-position endpoint was present.

OpenAPI loading did not verify a database connection. No claim is made that PostgreSQL migration,
role-chain, or real SMTP flows passed.

### APK evidence

- Path: `android/app/build/outputs/apk/debug/app-debug.apk`
- Size: 8,690,645 bytes
- Timestamp: `2026-12-01T14:50:15.2891401+07:00`
- SHA-256: `648BE1B6ECB9FBC6DED5C749A13391D26A2A6601C4D234C3612A103FCAF13D84`

No before/after screenshot was captured for this permission-integration correction. The prior
system-bar inset screenshots and evidence are in
`docs/reports/PHASE_02D_4_2_UI_FIX_REPORT.md`.

## Limitations and remaining work

- PostgreSQL integration, migration upgrade/downgrade, and concurrency tests need the isolated
  PostgreSQL 19 test service. Do not point them at a shared or user database.
- OWNER → MANAGER → SPV → STAFF live invitation and login flows have not been run end-to-end.
- SMTP-backed registration/invitation delivery has not been configured or verified.
- Offline mutations, sync outbox, WorkManager, retry/backoff, idempotent replay, conflict
  detection/resolution, tombstones, and revision-aware synchronization are **not implemented**.
- Dashboard/profile completion, evidence/attachments, approvals, notifications, analytics,
  AdMob, and final release/security QA remain roadmap work.
- This milestone does not establish that TUNTAS is fully demo-ready.

## Next milestone

Proceed to offline mutation synchronization in dependency order: approve/record the concrete
transport contract, implement the durable Room outbox and authenticated replay, then add reliable
WorkManager retry/acknowledgement and conflict visibility. Keep server authorization and
workspace isolation authoritative and add focused tests before claiming the milestone complete.
