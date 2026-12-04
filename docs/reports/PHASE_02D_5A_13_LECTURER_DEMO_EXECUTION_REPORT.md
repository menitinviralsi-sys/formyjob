# Phase 02D.5-A.13 Lecturer Demo Execution Report

**Date:** 2026-12-03  
**Project status:** `Phase 02D.5 IN PROGRESS / BLOCKED — NOT COMPLETE`  
**Scope:** Normal Android `debug` application only. No harness APK, emulator, A.8-A.12 runner,
instrumentation, backend mutation, or database operation was used.

## Result summary

| Item | Result |
|---|---|
| Normal JVM regression tests | **PASS** — 32 tests, 0 failures, 0 errors, 0 skipped |
| Requested normal debug build | **PASS** — `:app:assembleDebug --rerun-tasks --no-configuration-cache --console=plain`, exit 0 |
| APK application ID | `id.mfahmifauzy.tuntas` |
| APK path | `android/app/build/outputs/apk/debug/app-debug.apk` |
| APK size | 9,066,021 bytes |
| APK timestamp | 2026-12-03T07:58:05.2165694Z |
| APK SHA-256 | `7E7374DAF68BDE2928C4FA5B78504A231146BB92869F81830BB3ACB74B3C42BD` |
| APK signature | `apksigner verify --print-certs --verbose` exit 0; V2 debug certificate SHA-256: `02808bd2c499789a9be8d8c8090ec1328320be1583491c4a62d4b0b9ee5d36e7` |
| Physical installation | **BLOCKED** — one authorized ADB entry was listed, but its inventory lacked `usb:` transport metadata. Physical identity could not be established. No device properties were queried and no APK was installed. |
| Backend | Configured health endpoints were unreachable from the laptop during the check. No credentials were supplied or tested. |
| Physical functional tests | **NOT TESTED** — no installation or on-device observation occurred. |
| Screenshot/video evidence | None produced. |

The package identity was checked with Android SDK `aapt`; it is the normal `debug` application,
not the `syncRuntimeHarness` variant. The APK signature verification completed successfully.
Build output included deprecated-API compiler notes and a managed-runtime page-alignment
configuration warning. The build had no errors.

## Application status from source and test evidence

The Java/XML normal application has real launch/session routing, login validation, registration
and invitation entry points, dashboard, bottom navigation, Personal/Team Workspace UI, Matter
list/detail/edit/delete/restore/timeline, Task and FollowUp flows, personnel management, profile
and logout, Room-backed cache/outbox presentation, and conflict review UI. The UI routes are
connected to the existing ViewModel/repository layers; 32 JVM tests passed, including validation,
API mapping, and Matter/Task/FollowUp network contract tests.

This is implementation/build evidence only. None of these screens or workflows was physically
observed in this execution. No broken route was established by the reviewed launch/navigation
paths, but that is not a physical functional-test result.

### Backend and credentials

Unauthenticated live and ready health checks at the configured API endpoint did not return a
response within the check timeout. This establishes that the backend was not reachable from this
laptop at check time; it does not prove that the backend is unavailable from the phone's network.
No valid demonstration account or credential was available to verify. Do not claim successful
login, server CRUD, personnel actions, or synchronization until a reachable backend and
owner-provisioned account have been confirmed.

## Physical deployment decision

The ADB inventory showed a single authorized entry, but did not expose explicit USB transport
metadata. Because the physical target could not be distinguished safely, the process stopped
before querying its manufacturer/model or issuing an install command. No serial was printed or
persisted. No destructive operation, install, instrumentation, harness, or emulator command was
run.

Use the normal APK manually instead:

1. Copy `app-debug.apk` from the path above to the TECNO KM7 using Windows File Explorer and USB
   file transfer (MTP), or another owner-approved local transfer method.
2. On the phone, open the received APK in Files and review Android's install prompt. If required,
   allow this file source to install apps, then confirm **Install**.
3. Open TUNTAS. Do not install any harness APK.
4. If Android refuses an update because of a signing mismatch, stop and report the exact prompt;
   do not uninstall the existing app or clear its data.

## Real-device functional checklist

Every result below is deliberately pending because the APK was not installed or observed on the
phone. Record the actual result and attach the recommended evidence after the owner tests.

| ID | Feature | Preconditions | Steps | Expected result | Actual result | Status | Evidence |
|---|---|---|---|---|---|---|---|
| A13-01 | Launch | Install normal debug APK | Open TUNTAS from launcher; close/reopen once | Login or valid restored session opens without crash | Not observed | NOT TESTED | Opening and landing screen |
| A13-02 | Login/registration validation | Login screen | Submit empty/invalid fields; open registration and invitation screens without submitting credentials | Inline validation; entry screens open; no false login | Not observed | NOT TESTED | Validation and entry screens |
| A13-03 | Login/session | Reachable backend and owner-provisioned account | Sign in; background/reopen app; sign out later | Authenticated dashboard appears; session state is handled; logout returns to login | Not observed; backend/credentials unverified | BLOCKED | Login result and dashboard |
| A13-04 | Dashboard | Authenticated session | Inspect identity, active workspace, connectivity and outbox indicators | Available local/server state is shown; empty/error/offline state is explicit | Not observed | NOT TESTED | Dashboard |
| A13-05 | Bottom navigation | App open | Visit Dashboard, Matter, Workspace and Profile tabs | Correct screen appears for each tab without crash | Not observed | NOT TESTED | Each tab |
| A13-06 | Personal Workspace | Session and local/server workspace state | Open Workspace; select Personal; refresh if available | Personal workspace is shown/selected, or a clear empty/error state appears | Not observed | NOT TESTED | Workspace screen |
| A13-07 | Team Workspace | Authorized team membership; backend reachable for refresh | Open workspace list and select a Team workspace | Only authorized workspace is shown; active selection is reflected | Not observed; backend not reachable from laptop | BLOCKED | Workspace list and active state |
| A13-08 | Matter CRUD and timeline | Authenticated workspace; backend reachable; valid form values | Create a Matter, open it, edit it, inspect timeline, then test delete/restore only if appropriate | Saves and refreshes truthfully; validation/errors are visible; timeline opens | Not observed; backend not reachable from laptop | BLOCKED | Matter list, detail, timeline and action result |
| A13-09 | Tasks | Existing Matter; backend reachable | Create a Task, inspect/edit it, and test delete/restore only if appropriate | Task is associated with the Matter and state changes are accurately shown | Not observed; backend not reachable from laptop | BLOCKED | Matter detail and Task screens |
| A13-10 | FollowUps | Existing Matter; backend reachable | Create a FollowUp; inspect/edit/reschedule and test delete/restore only if appropriate | FollowUp remains associated with the Matter and errors are visible | Not observed; backend not reachable from laptop | BLOCKED | Matter detail and FollowUp screens |
| A13-11 | Personnel | Authorized organization position; backend reachable | Open personnel management and inspect permitted actions; do not invite real people without consent | Actions match server-authorized role and return clear result/error | Not observed; backend/role unverified | BLOCKED | Personnel screen, with personal data obscured |
| A13-12 | Offline read/mutation | Previously cached data; perform only with owner-approved test data | Disable network; view cached data; if testing a mutation, confirm pending state and restore network afterward | Cached state remains; pending operation is visible and is not falsely reported synced | Not observed | NOT TESTED | Offline indicator and outbox state |
| A13-13 | Synchronization/errors | Reachable backend, valid session and safe test records | Restore network; observe sync; inspect a controlled error only if available | Server acknowledgement/error/conflict is explicit; no silent data loss | Not observed; backend not reachable from laptop | BLOCKED | Sync/outbox result, without secrets |
| A13-14 | Stability/profile/logout | Installed app; authenticated session for profile/logout | Navigate repeatedly; open Profile; log out; reopen app | No crash; profile screen opens; logout clears session and returns to login | Not observed | NOT TESTED | Profile, login return and any crash report |

Do not delete or restore real records solely to complete the checklist. Use only owner-approved
demo data and account state.

## Lecturer video script — target 6-7 minutes

Record in this order only after installation and a reachable backend/account are confirmed.
If a prerequisite fails, show the actual error and narrate it as a limitation; do not simulate
successful data.

| Time | Screen/action | Suggested narration |
|---|---|---|
| 0:00-0:35 | Launcher, then Login | “This is TUNTAS, a Java/XML Android application for managing matters and following their work through. This recording uses the normal debug build.” |
| 0:35-1:10 | Login and validation; sign in only with the owner's valid demo account | “Authentication is required. The app validates input and uses the configured service; I will not show or disclose credentials.” |
| 1:10-1:55 | Dashboard | “The dashboard presents the current account and workspace context, connectivity, and any pending synchronization state.” |
| 1:55-2:40 | Bottom navigation and Workspace | “Users can move between the main areas and select an available Personal or authorized Team Workspace.” |
| 2:40-4:05 | Matter list, create, detail and timeline | “A Matter is the central record. I’ll create or open an owner-approved demo Matter, review its details, and show its timeline.” |
| 4:05-5:25 | Matter detail, Task and FollowUp | “Tasks and FollowUps are linked to the Matter. I’ll show their actual saved state; if the service rejects a change, I’ll leave the error visible.” |
| 5:25-6:05 | Profile and logout | “The profile area provides account context and logout. Logging out returns to the authentication screen.” |
| 6:05-6:45 | Closing/limitations | “This build is verified by JVM tests and APK signing checks. Physical behavior and synchronization are reported only after device observation; unfinished features are not presented as complete.” |

If the backend remains unavailable, do not attempt CRUD as a success demonstration. A short
fallback may show launch, login validation, navigation and explicit unavailable/error states,
then state that account-backed workflows require the backend and valid account. Never claim
offline mutation or synchronization passed without observing it.

## Files and next action

Created:

- `docs/reports/PHASE_02D_5A_13_LECTURER_DEMO_EXECUTION_REPORT.md`

Updated:

- `docs/IMPLEMENTATION_STATUS.md`
- `docs/DEVELOPMENT_ROADMAP.md`
- `docs/reports/TUNTAS_LECTURER_DEMO_PLAN.md`

**Next owner action:** transfer and install the verified normal APK manually on the TECNO KM7,
confirm the backend and approved demo account, then record A13-01 onward with observed results.
The project remains **IN PROGRESS / BLOCKED — NOT COMPLETE**.
