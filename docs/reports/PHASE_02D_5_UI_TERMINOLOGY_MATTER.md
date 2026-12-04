# Phase 02D.5 — Matter UI Terminology

## Status

Terminology changes to the Android UI are implemented and verified. This report does not
start Phase 02D.6 and does not change the overall Phase 02D.5 status.

## Changed files

- `android/app/src/main/res/values/strings.xml`
- `android/app/src/main/res/layout/activity_matter_detail.xml`
- `android/app/src/main/res/layout/activity_task_create.xml`
- `android/app/src/main/res/layout/activity_task_edit.xml`
- `android/app/src/main/res/layout/activity_task_detail.xml`
- `android/app/src/main/java/id/mfahmifauzy/tuntas/feature/matter/MatterDetailActivity.java`
- `android/app/src/main/java/id/mfahmifauzy/tuntas/feature/matter/MatterCreateActivity.java`
- `android/app/src/main/java/id/mfahmifauzy/tuntas/feature/matter/MatterEditActivity.java`
- `android/app/src/main/java/id/mfahmifauzy/tuntas/feature/matter/MatterDetailViewModel.java`
- `android/app/src/main/java/id/mfahmifauzy/tuntas/feature/matter/MatterViewModel.java`
- `android/app/src/main/java/id/mfahmifauzy/tuntas/feature/task/TaskListViewModel.java`
- `android/app/src/main/java/id/mfahmifauzy/tuntas/feature/task/TaskCreateActivity.java`
- `android/app/src/main/java/id/mfahmifauzy/tuntas/feature/task/TaskEditActivity.java`
- `android/app/src/main/java/id/mfahmifauzy/tuntas/feature/task/TaskDetailActivity.java`
- `android/app/src/main/java/id/mfahmifauzy/tuntas/feature/followup/FollowUpAdapter.java`
- `android/app/src/main/java/id/mfahmifauzy/tuntas/feature/followup/FollowUpCreateActivity.java`
- `android/app/src/main/java/id/mfahmifauzy/tuntas/feature/followup/FollowUpEditActivity.java`
- `android/app/src/main/java/id/mfahmifauzy/tuntas/feature/followup/FollowUpDetailActivity.java`
- `docs/UI_UX_GUIDELINES.md`

## Terminology applied

- Matter-facing navigation, list, search, create/edit, detail, delete confirmation, offline,
  empty, validation, and error labels use **Pekerjaan**.
- Embedded Task labels and Task create/edit/detail screens use **Tugas**. Follow-up references
  to Task are also labeled **Tugas**.
- Existing resources were updated or added for screen labels, hints, descriptions, and dialogs;
  layout and interaction behavior were not intentionally changed.

## Residual terminology scan

- Search of Android `app/src/main` Java/XML for `Perkara|perkara`: **0 matches**.
- Search of Android Java/XML files finds `Perkara` only in non-UI test fixtures:
  `MatterNetworkTest.java` (mock API error body) and `MatterDtoMapperTest.java` (sample
  payload/title). These are test data and were not changed.
- The Task UI resources and screen literals no longer use `Task`; visible labels use **Tugas**.
- `MatterRepository.java` and `TaskRepository.java` retain existing `Matter`/`Task` error
  strings in the data layer. Those files were not changed because repository changes were
  explicitly prohibited; if propagated as exception messages, those rare errors may still
  expose the technical English entity name.
- The app-wide English tagline `Every Matter. Followed Through.` remains unchanged because it
  is global brand copy, not a Matter-module Indonesian label.

## Verification

Executed from `android/`:

- `:app:testDebugUnitTest` — **31 tests passed, 0 failures, 0 errors, 0 skipped**.
- `:app:assembleDebug` — **BUILD SUCCESSFUL**.
- `:app:compileDebugAndroidTestSources` — **BUILD SUCCESSFUL**.
- `:app:connectedDebugAndroidTest` — **27 tests passed, 0 failures, 0 errors, 0 skipped** on
  TECNO KM7, Android 15 (API 35).

## Debug APK

- Path: `android/app/build/outputs/apk/debug/app-debug.apk`
- Size: 10,124,983 bytes
- Modified (UTC): 2026-12-02T06:48:10.0033373Z
- SHA-256: `13B057D566CB787E676F7EDFF30A1B5F972C372EB448CEDD35D61B7F3839B2BF`

## Scope confirmation

No backend source, API contract, database schema or migration, Room entity or migration,
repository/DAO behavior, outbox, idempotency, synchronization, permission, or authorization
logic was changed. No user data was changed. Phase 02D.6 was not started.

## Deviation

The user clarified that Task UI terminology should also read **Tugas**. That clarification was
applied to Task and Follow-up screen labels. Existing repository error strings and global
English branding were left unchanged to respect the explicit repository and module-scope
constraints; see the residual scan above.
