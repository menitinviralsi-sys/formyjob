# TUNTAS Phase 02D.4.1 Report

## 1. Executive Summary
Phase 02D.4.1 adds OTP verifier hardening, purpose separation, invitation-specific verification,
persistent identifier limits, Android invitation acceptance UI, and an Alembic hardening revision.

## 2. Final Verdict
**IMPLEMENTED WITH LIMITATIONS.** Backend unit evidence, Android unit evidence, Android compilation,
Android debug APK build, and Alembic migration graph verification passed. PostgreSQL/connected-device
execution was not available in this session.

## 3. Sebelum/sesudah OTP verifier
Before: registration OTP verifier used plain SHA-256. After: verifier is HMAC-SHA-256 keyed by
`OTP_VERIFIER_PEPPER` and bound to challenge ID, normalized email, purpose, and OTP.

## 4. HMAC key management
`OTP_VERIFIER_PEPPER` is environment-only configuration and is not stored in source or PostgreSQL.
Production settings fail validation when it is missing or shorter than 32 characters.

## 5. Pending legacy challenge invalidation
Alembic revision `a1b2c3d4e5f6` invalidates pending legacy registration challenges during upgrade.
Legacy SHA-256 verifiers are not converted because the original OTP is unavailable.

## 6. OTP purpose separation
Challenge purpose is constrained to `REGISTRATION` or `INVITATION_ACCEPTANCE`.
Each purpose is selected by the backend endpoint and cannot be submitted as a client-controlled value.

## 7. Persistent rate limiting
The migration adds PostgreSQL `otp_identifier_limits` rows with hashed EMAIL/IP identifiers,
separate REQUEST/VERIFY counters, windows, and lockout timestamps. Counters are transaction-locked.

## 8. Trusted proxy configuration
`TRUSTED_PROXY_IPS` configuration is used to decide whether `X-Forwarded-For` is accepted.
Untrusted peers continue to use the direct source address.

## 9. Registration flow
The public registration endpoint remains PERSONAL-only and uses purpose `REGISTRATION`.

## 10. Invitation acceptance flow
Invitation OTP request/verify endpoints use purpose `INVITATION_ACCEPTANCE`.
New invitees receive a short-lived grant, available-invitation listing, and transactional acceptance.

## 11. Existing account flow
Existing accounts require authenticated identity and are matched to the invitation email.
Acceptance does not replace passwords or provision duplicate accounts.

## 12. New SPV flow
SPV creation remains SUPER_ADMIN-authorized; acceptance applies the invitation workspace scope
and uses the server-defined ADMIN role for a new account.

## 13. New Staff flow
Staff acceptance creates workspace MEMBER membership and Personal Workspace data without
WorkspaceAdminScope or client-controlled global role elevation.

## 14. Role dan scope enforcement
SPV/Staff role and workspace scope remain server-derived. Existing invitation model constraints
and authorization checks remain in force.

## 15. Android Invitation Acceptance UI
The canonical Java/XML app contains a dedicated invitation acceptance activity and login entry.

## 16. Super Admin UI
The existing personnel management UI retains SPV/Staff creation, resend, revoke, and scope selection.

## 17. SPV UI
The existing personnel UI exposes scope-filtered workspace choices and Staff invitation controls
for scoped ADMIN accounts.

## 18. SMTP configuration dan keterbatasan delivery
SMTP remains configuration-gated through the existing abstraction. Real delivery was not configured
or tested. No OTP or credential was added to source or reports.

## 19. Database migration jika ada
Migration `a1b2c3d4e5f6` adds purpose/key columns, rate-limit storage, verification grants,
constraints, and indexes. It does not delete invitation or audit history.

## 20. Backend security tests
Backend unit suite passed 15 tests, including HMAC binding and production pepper fail-safe validation.
Three PostgreSQL account/invitation integration cases were skipped because the test database URL
was not configured.

## 21. Android tests
Android `testDebugUnitTest` passed. The debug APK build passed.

## 22. Instrumented TECNO tests
No TECNO KM7 device was available for connected tests in this session.

## 23. Regression tests
No complete backend/PostgreSQL suite was executed. Available backend unit and Android unit/build
regression checks passed.

## 24. OpenAPI, Alembic, dan PostgreSQL verification
Alembic head/current history resolved to `a1b2c3d4e5f6`. PostgreSQL and OpenAPI runtime smoke
were not executed because the test database/service was unavailable.

## 25. APK evidence
- Path: `android/app/build/outputs/apk/debug/app-debug.apk`
- Timestamp: `2026-12-01T10:35:41.2325443+07:00`
- Size: `9,743,451` bytes
- SHA-256: `124287C72466AD07E211FEAB68AE15DF50A4F8EBFEB8963A821AE95530A96204`

## 26. Perintah yang benar-benar dijalankan
- `cd backend; .\.venv\Scripts\python.exe -m compileall -q app tests`
- `cd backend; .\.venv\Scripts\python.exe -m pytest tests/unit -q`
- `cd backend; .\.venv\Scripts\python.exe -m pytest tests/unit/test_config.py tests/integration/test_account_registration_and_invitations.py -q`
- `cd backend; .\.venv\Scripts\python.exe -m alembic heads`
- `cd backend; .\.venv\Scripts\python.exe -m alembic history -r 2d4f9a1c7e83:head`
- `cd android; .\gradlew.bat :app:compileDebugJavaWithJavac`
- `cd android; .\gradlew.bat :app:testDebugUnitTest`
- `cd android; .\gradlew.bat :app:assembleDebug`

## 27. Limitations
No real SMTP delivery, PostgreSQL migration application, OpenAPI runtime smoke, direct
credentialed Android flow, or connected TECNO test was executed.

## 28. Technical debt
- PostgreSQL atomic insert-on-conflict for parallel identifier-limit rows should be hardened.
- Invitation accept Android existing-account inbox needs a dedicated navigation entry.
- Add a full email list UI for multiple pending invitations instead of selecting the first result.
- Complete instrumented and direct-backend security tests.

## 29. Rekomendasi berikutnya
Perform external audit only after isolated PostgreSQL migration/test execution, real SMTP
provisioning validation, connected instrumented tests, and direct Super Admin → SPV → Staff evidence.
