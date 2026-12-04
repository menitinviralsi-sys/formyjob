# TUNTAS Phase 02D.3 — Task & FollowUp Android UI Report

## 1. Executive Summary

Implemented Task and FollowUp management in the canonical Java/XML Android project. Task and FollowUp UI is integrated into Matter Detail and uses Retrofit/OkHttp for server operations and Room version 3 for workspace/matter-scoped offline reads.

## 2. Final Verdict

**PASS WITH LIMITATIONS**

Passed:
- 23 unit tests.
- 13 TECNO KM7 connected instrumented tests.
- Room 2→3 migration and missing-migration safety.
- Clean Android build and APK generation.
- 6 focused PostgreSQL Task/FollowUp backend tests.
- 106 backend regression tests.
- Alembic head/check/current and pip/compile tooling.
- FastAPI liveness/readiness/OpenAPI host smoke.

Limitations:
- No credentialed Android-device Task/FollowUp mutation was performed.
- Direct host HTTP smoke did not authenticate and mutate Task/FollowUp.
- Offline mutations and WorkManager synchronization remain excluded.
- Deleted-item discovery is limited by the backend normal-list contract.

## 3. Task features

- Task list in Matter Detail.
- Create Task.
- Task detail.
- Edit Task and status changes.
- Soft-delete and restore.
- `base_revision` and operation UUID payloads.
- Loading, empty, error, success and offline states.

## 4. FollowUp features

- FollowUp list in Matter Detail.
- Create FollowUp.
- FollowUp detail.
- Edit/reschedule/status changes.
- Soft-delete and restore.
- Server-provided `previous_due_at` and `completed_at`.
- Same-Matter Task relation.
- No owner reassignment UI or payload.

## 5. Added and changed files

Added:
- Task/FollowUp DTOs, entities, DAOs and repositories.
- Task/FollowUp ViewModels and adapters.
- Task/FollowUp create/detail/edit activities.
- Task/FollowUp layouts and item layouts.
- Room migration 2→3.
- Task/FollowUp unit, network and instrumented tests.

Changed:
- `TuntasDatabase.java`
- `TuntasApi.java`
- `AppContainer.java`
- Matter Detail activity/layout
- Android manifest
- implementation documentation.

## 6. Backend endpoints and actual schema

Task endpoints:
- `POST /api/v1/matters/{matter_id}/tasks`
- `GET /api/v1/matters/{matter_id}/tasks`
- `GET /api/v1/tasks/{task_id}`
- `PATCH /api/v1/tasks/{task_id}`
- `DELETE /api/v1/tasks/{task_id}?operation_id=...`
- `POST /api/v1/tasks/{task_id}/restore?operation_id=...`

Task fields: `operation_id`, `title`, `description`, `assignee_user_id`, `status`, `sequence_number`, `due_at`, `base_revision`.

FollowUp endpoints:
- `POST /api/v1/matters/{matter_id}/follow-ups`
- `GET /api/v1/matters/{matter_id}/follow-ups`
- `GET /api/v1/follow-ups/{follow_up_id}`
- `PATCH /api/v1/follow-ups/{follow_up_id}`
- `DELETE /api/v1/follow-ups/{follow_up_id}?operation_id=...`
- `POST /api/v1/follow-ups/{follow_up_id}/restore?operation_id=...`

FollowUp fields: `operation_id`, `task_id`, `owner_user_id`, `note`, `status`, `due_at`, `base_revision`, `previous_due_at`, `completed_at`.

## 7. Permission and business rules

- Task/FollowUp mutations require Matter-owner authority.
- Matter collaborators remain read-only.
- Personal Task assignee is Matter owner or null.
- Team Task assignee must be an active member of the same Team Workspace.
- FollowUp owner follows Matter owner.
- FollowUp Task relation must belong to the same Matter.
- Backend authorization remains authoritative.

## 8. Assignee handling

Personal Matter offers no assignee or the current owner.
Team Matter reads active workspace members only when `/api/v1/workspaces/{workspace_id}/members` is authorized. Membership lookup is administrator-authorized and ordinary member UIs should not assume they can retrieve it. The server remains the authority for assignee validation.

## 9. Task status handling

Exposed statuses: `OPEN`, `IN_PROGRESS`, `COMPLETED`, `CANCELLED`.

## 10. FollowUp status handling

Exposed statuses: `PENDING`, `COMPLETED`, `POSTPONED`, `CANCELLED`.

## 11. Reschedule and previous due date

The app sends `due_at` and displays `previous_due_at` returned by the server. No local `previous_due_at` is fabricated.

## 12. Due date and timezone handling

Task and FollowUp due dates must include a timezone suffix (`Z` or `+/-HH:MM`).

## 13. Overdue/upcoming handling

No local overdue/upcoming decision is implemented. Backend list parameters remain the server-authoritative source.

## 14. Room schema version 3

Room version: 3. Exported schema: `android/app/schemas/id.mfahmifauzy.tuntas.data.local.TuntasDatabase/3.json`.

## 15. Migration 2→3

`MIGRATION_2_3` adds `cached_tasks` and `cached_follow_ups`, indexes, and preserves v2 cached tables.

## 16. Missing migration safety

No destructive migration fallback call exists. Missing 2→3 migration fails safely and data remains intact.

## 17. Workspace and Matter isolation

Queries include workspace and Matter identity. Detail queries validate workspace, Matter and entity ID.

## 18. Delete/restore discovery

Normal list endpoints exclude soft-deleted entities. No deleted-item discovery endpoint is present, so restore is available only for an already-known/cached detail or a restored server record. The report does not claim an unsupported deleted-list workflow.

## 19. Offline behavior

Task/FollowUp reads use Room. Mutations are disabled offline. No outbox or WorkManager sync is included.

## 20. Error handling

Handled 401, 403, 404, 409, 422, 5xx and network timeout/cache states.

## 21. Unit test results

**23 passed** in the final clean unit suite.

## 22. MockWebServer results

Task/FollowUp create, list, detail, update, delete and restore request contracts passed. Existing Matter/API and error mapping tests passed.

## 23. Room test results

Instrumented migration 2→3 passed, including v2 data preservation and missing-migration safety.

## 24. UI instrumented test results

TECNO suite: **13 passed, 0 failures, 0 errors**.

## 25. TECNO physical device results

- TECNO KM7, Android 15, serial `151993756V001932`.
- APK installed successfully.
- Launcher launch via Android launcher intent succeeded.
- Direct non-exported LoginActivity shell launch was denied because it is not exported.
- No credentialed device login or mutation was claimed.

## 26. Android-to-backend smoke

PostgreSQL 19.0 and FastAPI were started for host smoke:
- OpenAPI: 200.
- `/api/v1/health/live`: 200.
- `/api/v1/health/ready`: 200.
- OpenAPI included Task and FollowUp routes.

No credentialed device mutation was performed.

## 27. TokenVault review

TokenVault and secure backup exclusions remain unchanged.

## 28. APK provenance

```text
Path: android/app/build/outputs/apk/debug/app-debug.apk
Size: 8,651,750 bytes
```

## 29. Actual commands

```powershell
gradlew.bat test
gradlew.bat clean test assembleDebug
gradlew.bat connectedDebugAndroidTest
gradlew.bat :app:dependencies --configuration debugRuntimeClasspath
python -m pytest -q tests/integration/test_task_api.py tests/integration/test_follow_up_api.py
python -m pytest -q
python -m pip check
python -m compileall -q app tests
python -m alembic heads
python -m alembic check
python -m alembic current
```

## 30. Limitations and technical debt

- Offline mutation outbox/WorkManager sync remain future scope.
- No notification, evidence, approval or AdMob implementation.
- Member names are not in `MembershipResponse`; only UUID identity is available.
- Instrumented UI tests do not replace authenticated end-to-end device navigation.

## 31. Recommendation

Stop at Phase 02D.3 and await external audit. Do not start Phase 02D.4.
