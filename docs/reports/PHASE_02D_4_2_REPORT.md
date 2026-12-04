# TUNTAS Phase 02D.4.2 Report

## 1. Executive Summary
Phase 02D.4.2 implements the approved OWNER → MANAGER → SPV → STAFF organization hierarchy,
owner self-registration, reporting fields, and backward-compatible organization migration.

## 2. Final Verdict
**IMPLEMENTED WITH LIMITATIONS.** Backend compile, backend unit tests, Android compile/unit tests,
Android APK build, and Alembic graph verification passed. Isolated PostgreSQL 19 migration/runtime
tests could not run because Docker Desktop's Linux engine was unavailable.

## 3. D-026/D-027/D-028
- D-026: authenticated verified users can create a Team Workspace and become its OWNER.
- D-027: invitation hierarchy is OWNER → MANAGER → SPV → STAFF.
- D-028: global role, organization position, workspace access role, and reporting are separate.

## 4. Final role architecture
Organization positions are stored on workspace membership. Workspace access remains OWNER/ADMIN/MEMBER.
Legacy memberships are marked `LEGACY` by migration instead of guessed reassignment.

## 5. Global vs organization vs workspace role
Global roles remain SUPER_ADMIN/ADMIN/MEMBER/PERSONAL. Hierarchy positions are workspace-specific.
Manager and SPV do not receive a broad platform ADMIN role solely because of their position.

## 6. Owner self-registration
POST `/api/v1/workspaces` now derives owner identity from the authenticated account.
A supplied owner ID that differs from the authenticated account is rejected.

## 7. Organization creation
The existing atomic Team Workspace owner service creates workspace, active OWNER membership,
revision, audit, and idempotency evidence in one transaction. Android provides "Daftarkan Perusahaan".

## 8. Owner → Manager
Only an active workspace OWNER may create a MANAGER invitation.
Acceptance creates ADMIN workspace access, MANAGER position, and OWNER reporting supervisor.

## 9. Manager → SPV
Only an active MANAGER may create an SPV invitation.
Acceptance creates SPV position and reporting under the inviting Manager.

## 10. SPV → Staff
Only an active SPV may create a STAFF invitation.
Acceptance creates MEMBER workspace access and reporting under the inviting SPV.

## 11. Reporting relationship model
`workspace_members.organization_position` and `workspace_members.reports_to_user_id` represent
organization position and direct supervisor. Migration constraints reject invalid reporting shapes.

## 12. Permission matrix
The backend invitation service validates active organization position, workspace, and direct
supervisor before creation or acceptance. Staff and legacy/non-positioned accounts cannot invite.

## 13. Existing membership migration strategy
Existing OWNER memberships are backfilled to OWNER. All other existing memberships are marked
LEGACY rather than guessed as MANAGER/SPV/STAFF. Their old workspace access is preserved.
Legacy pending SPV/STAFF invitations are mapped conservatively and documented.

## 14. Invitation acceptance flow
Existing accounts require authenticated identity and matching email.
New accounts use invitation-purpose OTP and grant, create one Personal Workspace, and accept
membership atomically. Password replacement for existing users is not performed.

## 15. OTP HMAC security
Phase 02D.4.1 HMAC-SHA-256 challenge binding and purpose separation remain in place.

## 16. Persistent rate limiting and concurrency
Persistent hashed identifier limits remain implemented. Atomic insert-on-conflict hardening
is still a technical limitation because PostgreSQL concurrency verification was unavailable.

## 17. PostgreSQL migration execution
Migration `b2c3d4e5f6a7` is present and Alembic graph resolves it as head.
Docker Desktop's Linux engine was unavailable, so no PostgreSQL migration or constraint test ran.

## 18. Alembic verification
`alembic heads` and `alembic history -r a1b2c3d4e5f6:head` resolved head
`b2c3d4e5f6a7`.

## 19. Backend tests
Backend compile passed. Backend unit suite passed 15 tests.
PostgreSQL integration tests were unavailable due to Docker daemon failure.

## 20. Android tests
Android Java compile and `testDebugUnitTest` passed.

## 21. Instrumented tests
No TECNO connected test was run.

## 22. SMTP limitations
No real SMTP provider was configured or tested. Fake-sender behavior remains limited to test use.

## 23. APK evidence
- Path: `android/app/build/outputs/apk/debug/app-debug.apk`
- Timestamp: `2026-12-01T11:11:55.5006970+07:00`
- Size: `9,743,511` bytes
- SHA-256: `E78137059EAB844166CC4E611C283499A370BFF04BE4682C6263E1AF813C1305`

## 24. Actual commands
- `cd backend; .\.venv\Scripts\python.exe -m compileall -q app alembic tests`
- `cd backend; .\.venv\Scripts\python.exe -m pytest tests/unit -q`
- `cd backend; .\.venv\Scripts\python.exe -m alembic heads`
- `cd backend; .\.venv\Scripts\python.exe -m alembic history -r a1b2c3d4e5f6:head`
- `cd android; .\gradlew.bat :app:compileDebugJavaWithJavac`
- `cd android; .\gradlew.bat :app:testDebugUnitTest`
- `cd android; .\gradlew.bat :app:assembleDebug`
- `cd backend; docker compose --env-file .env.test.local -f docker-compose.test.yml up -d postgres-test`

## 25. Technical debt
- Atomic PostgreSQL rate-limit insert-on-conflict still needs concurrency validation.
- Android organization tree should use a dedicated server-returned tree response.
- Android personnel spinner should consume server organization-position permission state directly.

## 26. Limitations
PostgreSQL 19 migration, constraint, owner/reporting invariant, concurrency, direct backend flow,
real SMTP delivery, and TECNO instrumentation are not claimed verified.

## 27. Recommendation
Before external audit, start Docker Desktop or an equivalent isolated PostgreSQL 19 service,
apply migration `b2c3d4e5f6a7`, run the integration suite, and perform connected Android testing.
