# TUNTAS Physical Device Test Report

**Date:** 2026-12-03  
**Device:** TECNO KM7 / Android 15 / API 35 (serial omitted)  
**Status:** **INSTALL/SCREEN SMOKE TEST PASS; REMOTE-CONNECTED TESTS BLOCKED BY STAGING SECURITY GATE**

## Verified on device

- Normal debug APK package `id.mfahmifauzy.tuntas`, version 1.0/code 1 was installed in place
  using the ADB hardware selector. No uninstall, app-data clear, reset, emulator, or harness was
  used.
- Declared launcher opened `LoginActivity`.
- Login and registration screens were displayed and captured. No login, registration, or OTP
  submission was made.
- Back navigation returned to login.

Evidence:

- [Login screen](./evidence/physical_demo/launch-20261203-162140.png)
- [Registration screen](./evidence/physical_demo/registration-20261203-162231.png)
- [Full direct-device deployment report](./TUNTAS_DIRECT_DEVICE_E2E_REPORT.md)

## Current test results

| Test | Result | Observation |
|---|---|---|
| Install normal debug APK | PASS | `adb -d install -r` succeeded; installed package/version verified |
| Launch application | PASS | Android opened LoginActivity |
| Login form display | PASS — display only | Screenshot and visible UI hierarchy captured |
| Registration form display | PASS — display only | Screenshot and visible UI hierarchy captured |
| Login submission / session restoration | BLOCKED | No authorized staging account/backend |
| Dashboard and authenticated navigation | BLOCKED | No authenticated session |
| Personal/Team Workspace | BLOCKED | No authenticated stage |
| Matter, Task, FollowUp, personnel | BLOCKED | No authenticated stage/data |
| Profile/logout/account switching | NOT TESTED | No authenticated session |
| Remote HTTPS backend connection from phone | BLOCKED | No endpoint exists; selected Neon Free cannot satisfy required database isolation |
| Offline mutation / WorkManager replay / conflicts | NOT TESTED | No authenticated baseline or staging server |
| Four-role physical workflow | BLOCKED | Test accounts and OTP service absent |

The laptop and phone had local Wi-Fi addresses in the same subnet during the prior direct-device
check, but this is not evidence of internet staging reachability. No phone-to-stage request was
made. The installed APK was not rebuilt with a remote staging endpoint.

## Build reference

The installed normal APK was `android/app/build/outputs/apk/debug/app-debug.apk`, package
`id.mfahmifauzy.tuntas`, version 1.0/code 1, SHA-256
`692DAD46D5AE0559E433ADFCADE373A9B1A488153D3B47149ABDCCB229860B7C`. This is not a staging-
configured artifact.

## Next action

Select a compliant free PostgreSQL/OTP setup (or explicitly authorize a different cost/security
approach) and provision staging only after its network isolation is verified. Then build the
normal debug APK with `TUNTAS_API_BASE_URL` set to that HTTPS endpoint, reinstall in place, and
repeat physical checks. Do not mark later tests PASS until observed.
