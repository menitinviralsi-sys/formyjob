# TUNTAS Lecturer Demonstration Plan

**Updated:** 2026-12-03

**Demonstration target:** Normal Android debug application
`id.mfahmifauzy.tuntas`

**APK:** `android/app/build/outputs/apk/debug/app-debug.apk`

**APK size:** 9,066,021 bytes

**APK SHA-256:** `7E7374DAF68BDE2928C4FA5B78504A231146BB92869F81830BB3ACB74B3C42BD`

**Build result:** The requested normal debug build passed. The normal debug JVM suite passed 32
tests, 0 failures, 0 errors, 0 skipped. The APK signature verifies.

**Latest execution:** Physical installation is blocked because ADB did not report USB transport
metadata for its single authorized entry. The configured backend health endpoints were
unreachable from the laptop. No credentials were verified, no APK was installed, and no physical
test or video result is claimed. See
[`PHASE_02D_5A_13_LECTURER_DEMO_EXECUTION_REPORT.md`](./PHASE_02D_5A_13_LECTURER_DEMO_EXECUTION_REPORT.md).

**This plan does not claim physical-device PASS results. Every real-device result remains
PENDING until the owner performs and records the test.**

## 1. Project introduction

TUNTAS is a Java/XML Android case and matter follow-through application using:

- Material Design
- MVVM
- Room/SQLite as local UI data
- Retrofit/OkHttp for FastAPI communication
- WorkManager and a sync outbox for synchronization
- Server-authoritative PostgreSQL through the backend

The application is not a static prototype. It contains implemented authentication, workspace,
Matter, Task, FollowUp, personnel, logout, Room cache, conflict UI, and synchronization surfaces.

## 2. Problem being solved

TUNTAS helps users manage matters and associated tasks/follow-ups, preserve context across
workspaces, retain local data when connectivity changes, and synchronize changes back to the
server. It separates Personal and Team Workspaces and requires backend authorization for
workspace and organization operations.

## 3. Main application features

### Implemented and build-verified

- Application launch and authenticated session gate
- Login form and validation
- Public account registration and invitation entry surfaces
- Dashboard identity, active workspace, connectivity, sync/outbox status
- Bottom-navigation routing
- Personal and Team Workspace switching
- Team organization creation
- Matter list, search, create, detail, edit, delete, restore, and timeline
- Task list/create/detail/edit/delete/restore
- FollowUp list/create/detail/edit/delete/restore
- Conflict review and resolution UI
- Profile identity/account status and logout
- Personnel management for eligible organization positions
- Room offline cache and pending outbox presentation

### Backend-dependent

Login, session restoration, workspace reads/switching, organization creation, Matter/Task/FollowUp
online CRUD, personnel invitations, conflict resolution, logout, and synchronization require a
reachable FastAPI backend and valid configured credentials/account state.

The current normal debug API URL is configured in `android/local.properties` and was not changed
for the demo. A reachable laptop/server IP and active backend session are prerequisites.

## 4. Demonstration sequence

Use a short, stable sequence rather than testing every planned feature.

1. Show application launcher and login screen.
2. Run login validation; sign in only if the backend and owner-approved account are confirmed.
3. Show the dashboard and actual workspace/connectivity/outbox state.
4. Navigate between bottom tabs and show Personal/Team selection only where available.
5. Open Matter list, create or open an owner-approved demo Matter, then show detail/timeline.
6. Show a linked Task and FollowUp only if their operations succeed against the actual service.
7. Show profile and logout.

Do not claim CRUD success, offline mutation, or synchronization if the service is unreachable.
If backend services are unavailable, demonstrate only screens and validation actually observed,
show the real error/empty state, and explain that account-backed workflows are blocked.

## 5. Exact screens to record

- Login
- Dashboard
- Workspace selector
- Matter list
- Matter create
- Matter detail
- Matter timeline
- Task create/detail/edit
- FollowUp create/detail
- Profile/logout
- Optional personnel management screen

## 6. Recommended workflow

For a Matter demonstration:

1. Create a Matter using clear, legitimate demo text.
2. Open it immediately.
3. Create a Task with a due date.
4. Change Task status.
5. Add a FollowUp.
6. Return to Matter detail and show progress/list updates.
7. Return to Dashboard and show sync/outbox status.

Use no dummy credentials or data inside source code. Any account and Matter content must come from
an owner-provisioned demo account and actual form entries.

## 7. Known limitations

- Physical installation and all real-device workflows remain unverified. ADB returned a single
  authorized entry without USB transport metadata; no device identity was assumed.
- The configured backend health endpoints were unreachable from the laptop at the latest check;
  no valid demo account was verified.
- WorkManager race/recovery behavior and physical offline/online end-to-end synchronization remain
  pending.
- Live backend availability, valid credentials, server IP reachability, HTTPS/HTTP networking,
  and SMTP delivery are external prerequisites.
- Personnel management, invitations, and organization operations depend on backend authorization
  and server state.
- Conflict resolution is implemented but its real-device E2E behavior is pending.
- Full evidence, approval, notifications, analytics, AdMob, and system-settings features are
  outside the demonstrated core workflow.
- The normal debug APK is not a release-signed presentation build.
- The USB/ADB physical preflight is separately blocked by USB transport evidence and is not needed
  for manual APK installation.

## 8. Manual APK installation procedure

1. Copy `app-debug.apk` to the TECNO KM7 using Windows File Explorer USB file transfer (MTP),
   shared storage, or another owner-approved local transfer method.
2. On the phone, open Files and select `app-debug.apk`.
3. If Android asks, allow installation from that app/source.
4. Confirm install. If Android reports a signing mismatch, stop; do not uninstall the existing
   application or clear its data.
5. Open TUNTAS normally.
6. Do not use the harness APK; install only `app-debug.apk`.

ADB was used only to inspect the device inventory. No APK installation, application launch,
device-property query, or destructive command was executed.

## 9. Real-device testing checklist

The prioritized A.13 checklist in
[`PHASE_02D_5A_13_LECTURER_DEMO_EXECUTION_REPORT.md`](./PHASE_02D_5A_13_LECTURER_DEMO_EXECUTION_REPORT.md)
records preconditions, steps, expected/actual results, status, and evidence for each requested
feature. No physical test has been performed; statuses must remain NOT TESTED or BLOCKED until
the owner records an actual observation. The detailed D-series checklist below remains supplemental.

| ID | Test | Preconditions | Steps | Expected | Actual | Status |
|---|---|---|---|---|---|---|
| D-01 | Launch | APK installed | Open TUNTAS | Login or restored authenticated main screen appears | Pending | PENDING |
| D-02 | Login validation | App on login screen | Submit invalid/empty values | Field errors appear; no navigation | Pending | PENDING |
| D-03 | Login success | Live backend and valid account | Enter account and submit | Login screen exits to dashboard | Pending | PENDING |
| D-04 | Dashboard | Authenticated session | Open dashboard | User identity, workspace, connectivity, sync data render | Pending | PENDING |
| D-05 | Bottom navigation | Authenticated session | Open each bottom tab | Dashboard/Matter/Workspace/Profile switch correctly | Pending | PENDING |
| D-06 | Personal workspace | Authenticated session | Open workspace view | Personal workspace appears or cached state is clearly shown | Pending | PENDING |
| D-07 | Team workspace | Eligible team membership | Select team workspace | Active workspace changes without cross-workspace loss | Pending | PENDING |
| D-08 | Matter list | Workspace available | Pull refresh/search | List or explicit empty/error/offline state appears | Pending | PENDING |
| D-09 | Matter create | Valid workspace/backend | Enter title/category and save | Matter appears and detail opens | Pending | PENDING |
| D-10 | Matter edit | Existing owned Matter | Edit title/status and save | Updated Matter and revision appear | Pending | PENDING |
| D-11 | Matter delete/restore | Existing owned Matter | Delete, confirm, then restore | Delete/restore behavior matches server/cache | Pending | PENDING |
| D-12 | Matter timeline | Existing Matter | Open timeline | Historical timeline or explicit empty/error state | Pending | PENDING |
| D-13 | Task create | Existing owned Matter | Add title/status/due date and save | Task appears under Matter | Pending | PENDING |
| D-14 | Task edit/delete/restore | Existing Task | Use edit, delete, restore controls | Local/server state updates without crash | Pending | PENDING |
| D-15 | FollowUp create | Existing Matter | Enter note/status/due date and save | FollowUp appears under Matter | Pending | PENDING |
| D-16 | FollowUp edit/delete/restore | Existing FollowUp | Use edit/delete/restore | State updates or explicit error appears | Pending | PENDING |
| D-17 | Offline reads | Previously cached data | Disable network, reopen app/list | Room cache remains visible and offline state is clear | Pending | PENDING |
| D-18 | Offline mutation | Backend unavailable | Create/edit a supported entity | Mutation remains offline/pending rather than silently failing | Pending | PENDING |
| D-19 | Synchronization | Backend restored | Reconnect and retry/schedule sync | Pending operation is acknowledged or remains visible as failed/conflict | Pending | PENDING |
| D-20 | Conflict UI | A conflict exists | Open Review Conflicts | Available actions are shown and server state is preserved | Pending | PENDING |
| D-21 | Personnel | Authorized team role | Open personnel management | Eligible workspace/types render and server validates actions | Pending | PENDING |
| D-22 | Logout | Authenticated session | Use Profile logout | Session clears and login opens | Pending | PENDING |
| D-23 | Stability | Complete core workflow | Rotate, leave/reopen, navigate quickly | No crash or orphan state | Pending | PENDING |

## 10. Testing evidence required

Before calling a demonstration item verified, the owner should record:

- screen capture or 1080p video;
- outcome for the exact checklist row;
- backend availability;
- account role/workspace used;
- network state;
- any error text;
- APK package and version;
- any retained application/session state.

No source existence, successful build, or JVM test will be converted into a physical PASS.

## 11. Video recording sequence

Recommended duration: **6-7 minutes** (within the requested 5-8 minute target).

1. 0:00-0:35: app identity and launch.
2. 0:35-1:10: login validation; authenticate only with an owner-provisioned account.
3. 1:10-1:55: dashboard and actual status indicators.
4. 1:55-2:40: bottom navigation and available workspace.
5. 2:40-4:05: Matter list, create/open, detail and timeline.
6. 4:05-5:25: linked Task and FollowUp, only if backend operations actually succeed.
7. 5:25-6:05: profile and logout.
8. 6:05-6:45: truthful limitations and closing.

Suggested narration and the per-feature real-device checklist are in
[`PHASE_02D_5A_13_LECTURER_DEMO_EXECUTION_REPORT.md`](./PHASE_02D_5A_13_LECTURER_DEMO_EXECUTION_REPORT.md).

## 12. Demo decision order

Prepare a 4-minute fallback if the backend or a workflow fails:

- launch
- login validation
- dashboard with an available account
- workspace/navigation
- Matter list/detail with cached data
- logout

Do not attempt to demonstrate unverified WorkManager race/recovery, conflict E2E, or SMTP delivery
inside the short lecturer recording.
