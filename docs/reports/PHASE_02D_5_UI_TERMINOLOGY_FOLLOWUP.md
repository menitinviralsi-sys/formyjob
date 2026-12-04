# Phase 02D.5 — Follow-up UI Terminology

## Status

The Android presentation terminology is updated and verified. Phase 02D.5 remains
**IN PROGRESS / BLOCKED — NOT COMPLETE**. WorkManager runtime and physical offline/online
end-to-end verification remain acceptance blockers. Phase 02D.6 was not started.

## Audit performed

Searched Android `app/src/main` Java/XML for FollowUp/Follow-up variants, including
resource values, layout text/hints/titles/content descriptions, feature Java UI messages,
and notification-related code. Reviewed the Follow-up create/edit/detail layouts, list item,
Matter detail section, string resources, Follow-up feature activities/adapter/ViewModel,
Matter detail call sites, and `docs/UI_UX_GUIDELINES.md`.

Also checked technical references in `TuntasApi.java`, `FollowUpRepository.java`,
`FollowUpDao.java`, `CachedFollowUpEntity.java`, `TuntasDatabase.java`, and `SyncWorker.java`
to keep their internal names and contracts unchanged. No `NotificationCompat`,
`NotificationManager`, or `notify(...)` usage was found in Android main Java sources.

## Files changed

- `android/app/src/main/res/values/strings.xml`
- `android/app/src/main/res/layout/activity_matter_detail.xml`
- `android/app/src/main/res/layout/activity_follow_up_create.xml`
- `android/app/src/main/res/layout/activity_follow_up_edit.xml`
- `android/app/src/main/res/layout/activity_follow_up_detail.xml`
- `android/app/src/main/java/id/mfahmifauzy/tuntas/feature/matter/MatterDetailActivity.java`
- `android/app/src/main/java/id/mfahmifauzy/tuntas/feature/followup/FollowUpAdapter.java`
- `android/app/src/main/java/id/mfahmifauzy/tuntas/feature/followup/FollowUpCreateActivity.java`
- `android/app/src/main/java/id/mfahmifauzy/tuntas/feature/followup/FollowUpDetailActivity.java`
- `android/app/src/main/java/id/mfahmifauzy/tuntas/feature/followup/FollowUpEditActivity.java`
- `android/app/src/main/java/id/mfahmifauzy/tuntas/feature/followup/FollowUpListViewModel.java`
- `android/app/src/main/java/id/mfahmifauzy/tuntas/feature/followup/FollowUpUiText.java`
- `android/app/src/test/java/id/mfahmifauzy/tuntas/feature/followup/FollowUpUiTextTest.java`
- `docs/UI_UX_GUIDELINES.md`

This report is also newly added at
`docs/reports/PHASE_02D_5_UI_TERMINOLOGY_FOLLOWUP.md`.

## Labels updated

- The Matter detail section and its empty state now say **Tindak Lanjut**.
- Create, detail, and edit toolbars now say **Buat Tindak Lanjut**, **Detail Tindak Lanjut**,
  and **Edit Tindak Lanjut**.
- The note hint, save action, edit/delete buttons, delete confirmation, cache/empty/error
  states, validation messages, and owner-denied message now use **Tindak Lanjut**.
- Follow-up list items with a missing note display the localized label.
- Error messages originating from the existing repository are normalized in the UI layer so
  `FollowUp`, `Follow-up`, and common spaced variants display as **Tindak Lanjut**. Repository
  messages and behavior themselves were not changed.
- UI terminology guidelines now use **Tindak Lanjut**.

## Residual terminology scan

- Android `src/main` layout attributes (`text`, `hint`, `contentDescription`, toolbar title):
  **0 raw FollowUp/Follow-up matches**.
- Android feature UI string literals: the only FollowUp/Follow-up matches are the
  non-displayed source terms in `FollowUpUiText.java`, used to translate repository error
  messages.
- Android string resource values contain the approved display term **Tindak Lanjut**.
  Resource keys, Java symbols, API paths, Room table/column names, DAO queries, and
  synchronization entity types retain their technical `FollowUp`/`follow_up` identifiers.
- Packaged APK string-pool inspection confirms the display labels include Tindak Lanjut,
  Pekerjaan, and Tugas, with no FollowUp/Follow-up label string.

## Regression verification

Executed from `android/`:

```text
.\gradlew.bat clean test assembleDebug compileDebugAndroidTestJavaWithJavac
```

- Result: **BUILD SUCCESSFUL**.
- Unit tests: **32 passed, 0 failures, 0 errors, 0 skipped**.
- Debug APK assembly: successful.
- Instrumented test Java compilation: successful.

Connected tests were available and run with:

```text
.\gradlew.bat connectedDebugAndroidTest
```

- Result: **BUILD SUCCESSFUL**.
- **27 passed, 0 failures, 0 errors, 0 skipped** on TECNO KM7, Android 15 (API 35).

## Debug APK

- Path: `android/app/build/outputs/apk/debug/app-debug.apk`
- Size: 9,064,009 bytes
- Modified (UTC): 2026-12-02T07:08:58.9067147Z
- SHA-256: `5C36DE29B7B0EB57A93AA69CF6271D72654CF1DCDA39EF3E82222383C1A6431F`

## Scope and behavior confirmation

Only UI strings, UI-layer error-message terminology formatting, the related terminology test,
and UI guidelines changed. No intentional navigation, CRUD, layout, or business behavior
change was made. Matter remains **Pekerjaan** and Task remains **Tugas**.

No backend source, API endpoint/schema, database table/column, Room entity/migration,
DAO/repository behavior, WorkManager, outbox, idempotency, synchronization, conflict
resolution, permission, or authorization logic was changed. No user data was changed.
Phase 02D.5 remains **IN PROGRESS / BLOCKED — NOT COMPLETE**; Phase 02D.6 was not started.
