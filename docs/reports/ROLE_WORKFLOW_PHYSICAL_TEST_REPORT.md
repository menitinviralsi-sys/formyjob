# TUNTAS Role Workflow and Physical Test Report

**Date:** 2026-12-03  
**Verdict:** **BLOCKED — database-backed role-chain and physical-device verification could not run.**

## Scope and implementation

The requested role sequence is OWNER → MANAGER → SPV → STAFF. The server derives global role,
workspace access role, organization position, and reporting supervisor independently:

| Position | Invited by | Global role | Workspace role | Reports to |
|---|---|---|---|---|
| OWNER | Self-registration | Existing account role | OWNER | — |
| MANAGER | OWNER | MEMBER | ADMIN | OWNER |
| SPV | MANAGER | MEMBER | ADMIN | MANAGER |
| STAFF | SPV | MEMBER | MEMBER | SPV |

Two defects were found and corrected:

1. Workspace ADMIN members could reach the atomic owner-transfer service through the broad
   membership-administration guard. The locked service transaction now also requires the actor
   to be the current workspace OWNER. The API reports an authorization denial; a regression test
   attempts manager self-promotion and transfer to another member. The owner-only rule was
   explicitly approved for this task and recorded as D-032.
2. New invitees verified OTP to obtain a short-lived grant, but acceptance attempted to verify the
   now-consumed OTP challenge again. Acceptance now validates and consumes the email-bound,
   invitation-purpose grant atomically with account and membership creation. An unrelated
   authenticated identity is rejected. The Java/XML client sends the grant, not the OTP, in the
   acceptance request.

The acceptance request change is limited to removing the redundant OTP field; the approved
invitation, identity, authorization, and one-use grant rules remain in force. No database schema,
migration, or production synchronization behavior was changed.

## Verification results

| Check | Result | Evidence |
|---|---|---|
| Backend compileall | PASS | `python -m compileall -q app tests` |
| Backend unit tests | PASS | 18 passed; one non-failing Starlette/httpx deprecation warning |
| Android JVM tests | PASS | `:app:testDebugUnitTest`; 33 tests passed |
| Normal Android debug build | PASS | `:app:assembleDebug`; no harness variant used |
| PostgreSQL role and ownership integration tests | BLOCKED | Seven tests skipped because `TUNTAS_TEST_DATABASE_URL` is unset; isolated localhost port 5433 is not listening |
| FastAPI startup/health and real OTP delivery | BLOCKED | No authorized application `DATABASE_URL`/password or verified OTP mailbox configuration |
| Account provisioning | NOT TESTED | No Owner/Manager/SPV/Staff demo accounts were created |
| USB MTP APK transfer | PASS | File Explorer showed `TUNTAS-debug.apk` in the device's internal shared storage `Download` folder (8.64 MB); the owner confirmed this is the intended TECNO KM7 |
| Installation and app launch | OWNER-CONFIRMED | The owner reported successful installation and launch; this was not independently observed and no screenshot was captured |
| Role workflow on device | NOT TESTED | No login, invitation, role-specific, or backend workflow was exercised on the phone |
| Screenshots/video | NOT TESTED | None produced |

The integration test source now covers the full invitation acceptance chain, server-assigned
roles, reporting relationships, Manager/SPV workspace scopes, disallowed invitation levels,
owner-only transfer, and rejection of an unrelated authenticated identity. These cases are not
claimed as passing because the PostgreSQL fixture was unavailable.

## APK evidence

- Variant: normal `debug`
- Package: `id.mfahmifauzy.tuntas` (version 1.0, code 1)
- Build output: `android/app/build/outputs/apk/debug/app-debug.apk`
- Distribution copy: `dist/lecturer-demo/TUNTAS-debug.apk`
- Size: **9,066,021 bytes**
- Timestamp (UTC): **2026-12-03T08:54:05.4922980Z**
- SHA-256: **692DAD46D5AE0559E433ADFCADE373A9B1A488153D3B47149ABDCCB229860B7C**
- Signing: APK signature verified; V2 debug certificate SHA-256
  `02808bd2c499789a9be8d8c8090ec1328320be1583491c4a62d4b0b9ee5d36e7`
- Compiled debug API base URL: `http://<private-ip>:8000/api/v1/`

Non-blocking build/tool warnings included uncertain managed-runtime page alignment for SDK 37,
deprecated API use in `DashboardFragment`, and a JDK restricted-method warning from `apksigner`.

## Workflow status

| Workflow | Source status | Runtime status |
|---|---|---|
| Owner creates Team Workspace | Implemented | NOT TESTED |
| Owner invites and provisions Manager | Implemented; acceptance grant defect corrected | NOT TESTED |
| Manager invites and provisions SPV | Implemented; unauthorized invitation levels rejected in source | NOT TESTED |
| SPV invites and provisions Staff | Implemented; Staff invitation authority denied in source | NOT TESTED |
| Manager promotes self or another member to OWNER | Rejected; only current workspace OWNER may transfer | NOT TESTED against PostgreSQL |
| Login, personnel UI, and role-specific controls | Implemented surfaces; server remains authoritative | NOT TESTED on device |
| Normal APK install and launch | — | Owner-confirmed; not independently observed |
| Actual role workflow | — | NOT TESTED |

No evidence supports marking any physical or database-backed workflow PASS. The last laptop
backend check found no FastAPI listener because application database credentials were not
configured; a successful laptop-side build does not establish phone-to-backend connectivity.

## Required next actions

1. Configure an authorized development/test `DATABASE_URL` and local JWT secret in
   `backend/.env`; do not send credentials in chat. Configure the isolated PostgreSQL 19 test
   target separately as `TUNTAS_TEST_DATABASE_URL` and start it on the expected localhost port
   5433 before rerunning integration tests. Never target production/shared data.
2. Configure an authorized OTP test mailbox/provider locally. Start FastAPI only after the
   development database identity and configuration are verified; apply only genuinely unapplied
   Alembic revisions.
3. Configure the authorized development/test database and OTP provider, then provision the four
   accounts only through the official OTP/invitation flow. On the TECNO KM7, test login and the
   role-specific screens with those accounts, record screenshots/video, and verify persisted
   backend results. The owner has reported that the normal APK was installed and launched, but no
   role workflow has been tested.

## Status

**Phase 02D.5 IN PROGRESS / BLOCKED — NOT COMPLETE.** No later roadmap phase was opened.
