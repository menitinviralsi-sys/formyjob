# TUNTAS Phase 02D.4 — Account Registration, Email OTP & Delegated Role Administration Report

## 1. Executive Summary

Phase 02D.4 implemented public registration with server-side OTP, SMTP abstraction, Super Admin to SPV invitations, scoped SPV to Staff invitations, and Android registration/personnel UI. Existing authentication and Personal Workspace provisioning patterns remain in use.

## 2. Final Verdict

**PASS WITH LIMITATIONS**

Passed:
- PostgreSQL 19 migration and Alembic no-drift.
- 109 backend tests.
- 26 Android unit/MockWebServer tests.
- 15 TECNO connected instrumented tests.
- Clean APK build.
- FastAPI OpenAPI/liveness/readiness host smoke.
- Real OTP verifier is never stored plaintext and real SMTP provider remains configuration-gated.

Limitations:
- SMTP real provider delivery was not tested.
- Direct credentialed Android registration/invitation mutation was not performed.
- No offline mutation outbox or WorkManager sync.

## 3. Registration UI

Login has a `Daftar Akun` entry. RegistrationActivity provides email, send OTP, OTP, password, confirm password, loading/error/cooldown and success states.

## 4. Email OTP architecture

OTP challenges are stored as normalized email plus SHA-256 verifier hash with purpose `REGISTRATION`, status, expiry, resend cooldown and attempt counters. OTP plaintext is sent only to the configured email abstraction and never stored in Room, response or logs.

## 5. Email provider/configuration

SMTP variables are placeholders in `.env.example`: host, port, username, password, from email and TLS. No credential is stored in source. Missing SMTP returns `503 Email service is unavailable`; fake sender is used only for automated tests.

## 6. OTP security

- 8-digit configurable default.
- 5-minute configurable expiry.
- 5 attempts.
- 60-second resend cooldown.
- One-time consume.
- New send invalidates prior pending challenge.
- Purpose and email binding.
- Generic eligible-email response for public request.

## 7. Registration API

- `POST /api/v1/registration/otp/request`
- `POST /api/v1/registration/otp/verify`
- `POST /api/v1/registration/account`

Public registration cannot set global role or SUPER_ADMIN.

## 8. Invitation API

- `POST /api/v1/invitations`
- `GET /api/v1/invitations`
- `POST /api/v1/invitations/{invitation_id}/resend`
- `POST /api/v1/invitations/{invitation_id}/revoke`
- `POST /api/v1/invitations/{invitation_id}/accept`

## 9. Super Admin → SPV workflow

Only SUPER_ADMIN can create SPV invitations. SPV receives global role `ADMIN` and explicit WorkspaceAdminScope on acceptance.

## 10. SPV → Staff workflow

An account with global role `ADMIN` must have active WorkspaceAdminScope in the target workspace. Staff invitation always uses global role `MEMBER`/`PERSONAL` according to account state and workspace role `MEMBER`.

## 11. Existing account invitation flow

Existing accounts accept with bearer identity and email match. No duplicate account or password replacement occurs. New accounts require email OTP and password confirmation.

## 12. Role mapping

- SUPER_ADMIN: Super Admin.
- ADMIN + WorkspaceAdminScope: SPV.
- Workspace MEMBER: Staff.
- PUBLIC registration: PERSONAL.
- Team Workspace owner: OWNER, invariant preserved.

## 13. WorkspaceAdminScope enforcement

Server verifies SUPER_ADMIN or active scoped ADMIN for invitation create/list/resend/revoke. INVITE SPV scope cannot be widened by client.

## 14. Account and Personal Workspace provisioning

Registration creates user and exactly one Personal Workspace transactionally. Existing account acceptance does not create duplicate Personal Workspace.

## 15. Database migration

Revision: `2d4f9a1c7e83`

Down revision: `c6d3f1a2b8e4`

Added:
- `registration_otp_challenges`
- `user_invitations`
- `user_invitation_scopes`

Indexes/constraints enforce pending uniqueness, role/workspace/status lifecycles and restricted foreign keys.

## 16. API security

Public registration cannot set role. JWT/database role state is rechecked. Invitee email must match. Expired/revoked/accepted invitations cannot be reused. SMTP password and OTP verifier secrets remain environment-only.

## 17. Audit logging

Registration, invitation creation/revoke/accept produce append-only ActivityLog entries. Correlation IDs identify OTP/invitation evidence.

## 18. Unit test results

26 Android unit/MockWebServer tests passed.

## 19. Backend integration test results

- 3 focused account/invitation tests passed.
- 109 full backend tests passed.
- PostgreSQL 19.0.

## 20. MockWebServer results

Registration OTP/register and invitation create/list/resend/revoke/accept mappings passed.

## 21. Instrumented Android tests

15 TECNO KM7 instrumented tests passed, including registration/personnel activity package checks.

## 22. Real email verification

Not tested with a real SMTP provider. No real delivery is claimed.

## 23. Android-to-backend test

Host OpenAPI/liveness/readiness passed. Direct credentialed Android-to-backend registration/invitation mutation was not performed.

## 24. Regression suite

Clean Android unit/build and full connected suite passed. Full backend suite, pip check, compileall and Alembic checks passed.

## 25. APK provenance

```text
Path: android/app/build/outputs/apk/debug/app-debug.apk
Size: 8,673,890 bytes
SHA-256: C88D97238642660EA322F721F22E827154722FB2809B9BF5B0B592D7D4991854
```

## 26. Environment configuration

SMTP placeholders and OTP settings are in `.env.example`. `.env.test.local` remains preserved and was not modified.

## 27. Limitations

- Real email delivery unverified.
- Direct device registration/invitation smoke unverified.
- Invitation acceptance Android screen is not separately implemented; backend contract exists.
- No public invitation link/code.

## 28. Technical debt

- Replace app-level fake sender usage with real SMTP provisioning during deployment.
- Add dedicated Personnel list/create/accept screens for complete user interaction.
- OTP/IP rate limiting persistence beyond challenge counters should be hardened later.

## 29. Actual commands

```powershell
gradlew.bat clean test assembleDebug
gradlew.bat connectedDebugAndroidTest
python -m pytest -q
python -m pip check
python -m compileall -q app tests
python -m alembic upgrade head
python -m alembic heads
python -m alembic check
python -m alembic current
docker compose --env-file .env.test.local -f docker-compose.test.yml down
```

## 30. Recommendation

Stop at Phase 02D.4 and wait for external audit. Do not start Phase 02D.5.
