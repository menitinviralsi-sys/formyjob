# TUNTAS Direct Device Deployment and E2E Report

**Date:** 2026-12-03  
**Verdict:** **NORMAL APK INSTALLED; LOGIN/REGISTRATION SCREENS VERIFIED; BUSINESS E2E BLOCKED**

## Summary

The normal Java/XML `debug` APK was built, identity-checked, and installed directly from the
laptop to the attached TECNO using `adb -d install -r`. The installation updated the existing
package in place; no uninstall or app-data-clear command was run. The declared launcher
`MainActivity` opened the login screen. The login and registration screens were captured and their
visible UI hierarchy was read. No credentials, OTP, registration, login, or business-data
mutation was submitted.

The app is currently back on its login screen. Dashboard and authenticated features could not be
tested because FastAPI has no listener and the required authorized local database configuration
is absent. The role and synchronization workflows therefore remain unverified.

## Device and deployment evidence

| Item | Result |
|---|---|
| ADB executable | `C:\Users\<local-user>\AppData\Local\Android\Sdk\platform-tools\adb.exe`, Android Debug Bridge 1.0.41 |
| Inventory | One ADB device entry, state `device`; raw serial was not printed or persisted |
| Hardware selector | `adb -d get-state` returned `device` |
| Manufacturer | TECNO |
| Model / device / product | `TECNO KM7` / `TECNO-KM7` / `KM7-OP` |
| Android | Release 15, SDK API 35 |
| Boot | `sys.boot_completed=1` |
| Wi-Fi addresses | Laptop `<private-ip>/24`; phone `<private-ip>` |
| Build task | `:app:assembleDebug --no-configuration-cache --console=plain` — BUILD SUCCESSFUL |
| Install command | `adb -d install -r android\app\build\outputs\apk\debug\app-debug.apk` — Success |
| Installed package | `id.mfahmifauzy.tuntas` |
| Installed version | `versionName=1.0`, `versionCode=1` |
| Data handling | In-place `-r` update; no uninstall, clear-data, reset, or harness install |

### APK identity

- Variant: normal `debug` (`:app:assembleDebug`); no emulator or harness variant was used.
- APK: `android\app\build\outputs\apk\debug\app-debug.apk`
- Size: **9,066,021 bytes**
- Last write: **2026-12-03 15:54:05 +07:00**
- SHA-256: `692DAD46D5AE0559E433ADFCADE373A9B1A488153D3B47149ABDCCB229860B7C`
- Signature verification: passed; V2 debug certificate SHA-256
  `02808bd2c499789a9be8d8c8090ec1328320be1583491c4a62d4b0b9ee5d36e7`
- The distribution APK hash matched the built APK hash.
- Build emitted a non-blocking managed-runtime page-alignment warning and a Java deprecated-API
  note. No build error occurred.

## Physical UI evidence

1. `adb -d shell am start -W -n id.mfahmifauzy.tuntas/id.mfahmifauzy.tuntas.MainActivity`
   returned `Status: ok`; Android routed to
   `id.mfahmifauzy.tuntas/.feature.auth.LoginActivity`.
2. The login screen was captured. A compressed UI hierarchy dump to `/dev/stdout` exposed the
   labels `TUNTAS`, `Email`, `Password`, `Ingat sesi pada perangkat ini`, `Masuk`,
   `Daftar Akun`, and `Terima Undangan`. No hierarchy file was written to device storage.
3. The visible `Daftar Akun` control was tapped using its observed UI bounds. Android opened
   `RegistrationActivity`; the registration screenshot and hierarchy showed `Email`, `Kirim OTP`,
   `Kode OTP`, `Password`, `Konfirmasi Password`, and `Daftar Akun`. No OTP was requested and no
   registration was submitted.
4. Back navigation returned to `LoginActivity`.
5. A recent `AndroidRuntime:E` logcat buffer query found zero matching fatal-exception/process
   lines. Raw logcat output was not persisted.

Screenshots:

- Login screen (raw evidence excluded from repository)
- Registration screen (raw evidence excluded from repository)

## Backend status

| Check | Result |
|---|---|
| PostgreSQL Windows service | Running; database authentication/readiness not verified |
| `backend\.env` | Absent |
| Process environment | `DATABASE_URL`, `TUNTAS_TEST_DATABASE_URL`, `JWT_SECRET_KEY`, `SMTP_HOST`, and `SMTP_USERNAME` are unset |
| Port 8000 | No listener |
| Laptop localhost health | No HTTP response from `/api/v1/health/live` or `/api/v1/health/ready` |
| Laptop LAN health | No HTTP response from `<private-ip>:8000` for either endpoint |
| Phone-to-backend | Not established. The phone is on `<private-ip>/24`, ping received no reply, and the attempted Android `toybox wget` probe returned exit 127. There is also no server listening on port 8000. |
| Database changes | None; no migration or database write was attempted |

Because authorized database and OTP configuration are missing, FastAPI was not started and no
credentials were guessed. A laptop-side result is not used as evidence of phone-to-backend access.
The app itself was not submitted with login or registration data.

## Feature test results

`PASS` below means the named screen/action was actually observed, not that its backend workflow
works. All workflow outcomes are based on the physical device; no screen is marked tested without
the screenshot or UI output above.

| Feature | Result | Actual observation |
|---|---|---|
| Application launch | PASS | Launcher resolved to LoginActivity; `am start` returned `Status: ok`; screenshot captured |
| Login screen | PASS — screen only | Email/password form rendered; no credentials submitted |
| Registration screen | PASS — screen only | Registration form rendered; no OTP request or submission |
| Dashboard | BLOCKED | No authorized demo account/backend |
| Authenticated navigation | BLOCKED | Login not performed |
| Personal Workspace | BLOCKED | Requires authenticated session |
| Team Workspace | BLOCKED | Requires authenticated session and backend |
| Pekerjaan (Matter) | BLOCKED | No authenticated workspace/backend |
| Tugas (Task) | BLOCKED | No authenticated Matter/backend |
| Tindak Lanjut (FollowUp) | BLOCKED | No authenticated Matter/backend |
| Personel | BLOCKED | No authenticated organization/backend |
| Profil and logout | BLOCKED | No authenticated session |
| OWNER → MANAGER → SPV → STAFF | BLOCKED | No development/test database, OTP service, or role accounts |
| Offline mutations and WorkManager replay | NOT TESTED | No authenticated baseline; no mutation or worker scenario was started |
| Retry, interruption, duplicate prevention, conflict resolution | NOT TESTED | Requires backend-connected controlled data and an authenticated session |

## Files and changes

- Created this report.
- Created the two screenshots listed above under `docs/reports/evidence/physical_demo/`.
- No application source, API contract, Room schema, database, or harness file was changed.
- No A.8–A.12 harness sequence, emulator, instrumentation test, or harness APK was used.
- No new MTP transfer was performed during this direct deployment; no pre-existing transferred
  file was deleted.

## Remaining blockers and next action

1. Configure an authorized development `DATABASE_URL` and `JWT_SECRET_KEY` locally in
   `backend\.env`; configure the authorized OTP delivery provider. Do not send secrets in chat or
   target production/shared data.
2. Start the development FastAPI service bound to `0.0.0.0` only on a trusted Private LAN, then
   verify liveness/readiness on localhost, the laptop LAN address, and from the phone separately.
   Do not weaken or disable the firewall; review a narrow Private-profile rule only if evidence
   shows it is needed.
3. Use an authorized account and official OTP/invitation flow to test login, workspace screens,
   role permissions, and business workflows. Only after basic authenticated behavior is verified,
   proceed with controlled synchronization tests and record server-side evidence.

**Project status: Phase 02D.5 IN PROGRESS / BLOCKED — NOT COMPLETE.** Phase 02D.5-B and Phase
02D.6 remain unopened.
