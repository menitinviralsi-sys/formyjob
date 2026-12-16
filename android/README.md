# TUNTAS Android

This directory contains the canonical Java/XML Android project for TUNTAS.

- Module: `app`
- Package: `id.mfahmifauzy.formyjob`
- Language: Java
- UI: Android XML layouts
- Design: Material Components
- Architecture: MVVM

Build independently from this directory:

```powershell
cd android
.\gradlew.bat test
.\gradlew.bat assembleDebug
```

The root `app/` directory is a separate legacy Kotlin/Compose project. It must remain unchanged and must not be combined with this project.

## Phase 02D.3 and 02D.4 implementation

The reconciled canonical application includes Matter, Task and FollowUp Android management:

- Java/XML MVVM login, dashboard, workspace, profile, and Matter management screens
- Matter List, Create Matter, Matter Detail, Edit Matter, Soft Delete, Restore, and Timeline views
- Retrofit/OkHttp authentication, workspace, and Matter endpoints
- Room cached user, workspace, Matter, Task, FollowUp, and sync outbox data (currently version 7)
- Workspace-isolated local Matter caching and LiveData observation
- Concurrency control via `base_revision` and 409 conflict notifications
- Task and FollowUp create/detail/edit, status, soft-delete and restore flows
- Room version 3 Task/FollowUp cache and explicit `MIGRATION_2_3`
- Room version 4 cached organization position and explicit `MIGRATION_3_4`
- Workspace/Matter-isolated Task and FollowUp caches
- Material Indonesian UI
- Unit, MockWebServer, Room migration 1->2, and physical-device instrumented tests

Notifications, AdMob, and direct PostgreSQL access from Android are not included.

## Phase 02D.4 account registration and administration

- Public registration with email OTP request/verify/account endpoints.
- Password confirmation and password visibility UI.
- OTP/password are not stored in Room or preferences.
- SUPER_ADMIN/SPV personnel invitation UI.
- Staff invitations use server-provided scope; no public workspace discovery or arbitrary role payload.
- SMTP uses environment configuration and fails closed if it is unavailable.
- Real provider delivery is not claimed until SMTP credentials are tested.

## Phase 02D.4.2 organization hierarchy

- Authenticated users can register a Team Workspace organization and become OWNER.
- OWNER, MANAGER, SPV and STAFF menus are permission-oriented and must be backed by server state.
- Personnel invitation UI supports MANAGER, SPV and STAFF target positions.
- Staff has no personnel administration menu.
- Profile visibility and invitation choices use the server-provided organization position and
  invitation permission response; invitation creation still receives backend authorization.
- Existing Room workspace rows are preserved when the nullable organization-position field is
  added by `MIGRATION_3_4`.

## Phase 02D.5 offline synchronization — in progress

- Room outbox migrations 4→5→6→7 retain pending operations, conflict identity, and durable
  resolution requests.
- Matter, Task, and FollowUp create/update/delete/restore mutations are optimistically applied and
  enqueued in the same Room transaction.
- A unique network-constrained WorkManager worker replays authenticated operations in dependency
  order, maps local entity IDs to server IDs, validates typed acknowledgements, and persists
  revision conflicts without auto-merging.
- Retries use capped exponential backoff, jitter and bounded `Retry-After`. Authentication-blocked
  operations resume only after the same account is verified.
- The dashboard displays pending/retry/auth/conflict/failure counts and supports user-triggered
  retry. Logout clears account-unscoped domain caches but retains the account-owned outbox.
- Conflict list/detail and comparison screens are wired to authenticated server endpoints.
  Accept Server, Reapply Local, and Manual actions appear only when the server reports them;
  actions require confirmation and the exact operation/body are retained for safe retry.

The backend has additive migration `c3e4f5a6b7c8`, conflict persistence, scoped list/detail
endpoints, audited resolution, and resolution through existing mutation services. This phase is
still in progress. The isolated PostgreSQL 19 suite passed 99 integration tests; Alembic reports
head `c3e4f5a6b7c8` with no schema drift. The Phase 02E.1 repository check reran the Android JVM
suite: **33/33 passed**. Older connected suite evidence records 27 passing checks on TECNO KM7
Android 15, but that suite was not rerun in Phase 02E.1. WorkManager-specific concurrency and
credentialed offline/online end-to-end verification remain untested.

## API base URL

Set `TUNTAS_API_BASE_URL` in ignored `android/local.properties`, for example:

```properties
TUNTAS_API_BASE_URL=http://<LAN_HOST>:8000/api/v1/
```

The emulator can use `http://10.0.2.2:8000/api/v1/`. A physical device uses the Windows host LAN
address. Release builds require HTTPS; cleartext is enabled only in debug.

Do not store database credentials or tokens in `local.properties`, source code, logs, Room, or `BuildConfig`.

## Brand resources

The launcher uses FormyJob adaptive foreground/background vectors, a monochrome
icon, and density-specific legacy icons. Its app label remains `FormyJob`.
Theme typography uses the bundled Plus Jakarta Sans variable font under the
SIL Open Font License.

## Build results

The Phase 02E.1 repository check executed
`testDebugUnitTest --rerun-tasks --no-daemon`: **33 tests passed, 0 failed, 0 skipped**, across 13
suites. The run also compiled the debug Java sources. Coverage includes Matter, Task, FollowUp,
registration, organization-position MockWebServer behavior, invitation DTOs, sync retry identity,
and validation.

Earlier connected-device suites passed on a TECNO KM7 running Android 15 and covered Room
migration, outbox, account/workspace isolation, conflict persistence, and transaction rollback.
They were not rerun in Phase 02E.1 and do not prove the full offline/online workflow or all
WorkManager interruption/concurrency scenarios.

Generated APKs and `android/app/build/` are intentionally excluded from the repository source
package. Build artifacts must be produced locally and must not be committed.

## Toolchain and verification

- AGP: 9.4.1
- Gradle wrapper: 9.6.0
- Java launcher used for verification: 24.0.1
- Minimum SDK: 24
- Compile/target SDK: 37
- Phase 02E.1 JVM tests: 33 passed, 0 failed, 0 skipped
- Connected-device suite: not rerun in Phase 02E.1

## Release signing readiness

Release signing is **not yet available**. The `release` build type has no
`signingConfig`/`signingConfigs`, and the existing GitHub Actions workflow only builds and
uploads a debug APK artifact. Debug signing must not be used for public releases, and no
signing key or release workflow has been created without owner approval.

Before a public release can be published, the owner must provision the release keystore and
the proposed secret names (values only in the secret store, never in source):
`ANDROID_KEYSTORE_BASE64`, `ANDROID_KEYSTORE_PASSWORD`, `ANDROID_KEY_ALIAS`,
`ANDROID_KEY_PASSWORD`, plus the HTTPS production build variable
`TUNTAS_PRODUCTION_API_BASE_URL`.

The public website distributes Android APK releases through Supabase Storage bucket
`android-releases` and metadata in Supabase PostgreSQL table `public.app_releases`
(active release only). GitHub Releases is no longer the website download source. No
signed release APK has been uploaded or published yet, so the website status is
`Belum tersedia`. Procedure and verification steps are in
`../docs/deployment/ANDROID_APK_SUPABASE_RUNBOOK.md`, and the Phase 4.4 implementation
report is in `../docs/web/PHASE_4_4_ANDROID_APK_SUPABASE_REPORT.md`.
