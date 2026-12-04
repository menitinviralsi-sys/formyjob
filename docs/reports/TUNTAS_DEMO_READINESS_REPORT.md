# TUNTAS Demo Readiness Report

**Prepared:** 2026-12-03

**Scope:** Normal Android application readiness for a lecturer demonstration tomorrow.

**Harness freeze:** Existing A.10-A.12 harness infrastructure was preserved and not expanded.

## 1. Actual application implementation status

The canonical normal Android application is implemented in Java/XML and contains real repository,
Room, Retrofit, MVVM, authentication, synchronization, conflict, and UI layers.

It is **buildable**, but full real-device functionality is **pending physical verification**.

No main-source TODO/FIXME/placeholder/mock/fake implementation text was found in the audited
Java/XML source. This does not prove runtime success or backend availability.

## 2. Implemented screens and surfaces

| Area | Actual status |
|---|---|
| Launcher/Main navigation | Implemented |
| Login | Implemented; backend/session dependent |
| Registration | Implemented; OTP/backend/provider dependent |
| Invitation acceptance | Implemented; backend and invitation state dependent |
| Dashboard | Implemented with live Room/outbox/profile/workspace observers |
| Personal/Team Workspaces | Implemented; server/cache dependent |
| Matter list/create/detail/edit/delete/restore/timeline | Implemented |
| Task list/create/detail/edit/delete/restore | Implemented |
| FollowUp list/create/detail/edit/delete/restore | Implemented |
| Personnel management/invitations | Implemented; eligible server role and invitation state dependent |
| Conflict review/resolution | Implemented; unresolved conflicts require server state |
| Profile/logout | Implemented; logout backend/session dependent |

## 3. Functional assessment

### Strongest physical demo candidates

- Application launch
- Login form validation
- Cached dashboard/navigation
- Workspace list and selection
- Matter list/detail and Matter CRUD
- Task and FollowUp list/detail/create/edit/delete/restore
- Profile/logout

These workflows require source/build evidence and real-device/server evidence before PASS status.

### Backend-dependent features

- Login/session restoration
- Workspace refresh/create
- Matter, Task, and FollowUp server CRUD
- Conflict resolution
- Personnel invitations
- Synchronization acknowledgement/retry/conflict handling

## 4. Known incomplete or unverified areas

- Physical launch and login were not performed in this preparation.
- WorkManager runtime and offline/online E2E remain unverified.
- Live Room/outbox data on the device is pending.
- Conflict E2E is pending.
- Real SMTP OTP delivery and credentialed role-chain E2E are not established for this demo.
- No evidence, approval, notification, analytics, system-settings, or AdMob demo was identified.
- USB/ADB transport remains separately blocked and is not needed for manual APK transfer.

## 5. Build verification

Executed:

- `:app:testDebugUnitTest --rerun-tasks --no-configuration-cache`
- 32 tests, 0 failures, 0 errors, 0 skipped
- exit 0

- `:app:assembleDebug --rerun-tasks --no-configuration-cache`
- BUILD SUCCESSFUL
- exit 0

Normal debug package identity:

- `id.mfahmifauzy.tuntas`
- version 1.0 / versionCode 1
- build output metadata variant: `debug`

APK:

- `C:\Project\TUNTAS\android\app\build\outputs\apk\debug\app-debug.apk`
- size 9,066,021 bytes
- timestamp 2026-12-03T07:29:05.0664264Z
- SHA-256 `7E7374DAF68BDE2928C4FA5B78504A231146BB92869F81830BB3ACB74B3C42BD`

## 6. Immediate lecturer recommendation

Use a demonstration account and reachable backend. Prioritize login, dashboard, workspace,
Matter, Task, and FollowUp. Keep conflict, personnel, offline mutation, and synchronization as
optional slides or short confirmations only after real-device verification.

Manual APK installation does not require ADB.

## 7. Recommended next action

1. Transfer and install `app-debug.apk` manually.
2. Verify backend and network reachability before the recording.
3. Execute D-01 through D-23 in the lecturer plan.
4. Record actual PASS/FAIL/BLOCKED values.
5. Avoid claiming any untested synchronization workflow is complete.
