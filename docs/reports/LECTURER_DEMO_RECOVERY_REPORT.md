# TUNTAS Lecturer Demo Recovery Report

**Date:** 2026-12-03  
**Verdict:** **APK READY — BACKEND BLOCKED**  
**Project phase:** `Phase 02D.5 IN PROGRESS / BLOCKED — NOT COMPLETE`

## Verdict

The normal Java/XML debug APK was built, signed, verified, and copied to the requested
distribution folder. Its compiled API URL targets the laptop's current Wi-Fi IPv4 address.
Android and backend unit suites passed. FastAPI could not start because no runtime
`DATABASE_URL` is configured; the existing PostgreSQL service requires a password that is not
available to this session. Therefore no backend health endpoint returned a response, and no
online Android workflow or physical-device connection can yet be claimed.

No emulator, ADB install, instrumentation, harness, fake account, database reset, migration, or
physical-device test was used.

## Implementasi

### Changes made

| File | Change |
|---|---|
| `android/app/build.gradle.kts` | Debug API URL now accepts Gradle property, environment variable, then local `local.properties`; removed emulator URL fallback. Release uses a separate production URL and refuses to build without HTTPS configuration. |
| `android/app/src/test/java/id/mfahmifauzy/tuntas/PackageConfigurationTest.java` | Added a JVM assertion that the debug API URL has a valid network host and is not localhost, loopback, or emulator-only. |
| `dist/lecturer-demo/TUNTAS-debug.apk` | Created only after build, package, URL, test, signature, size, and hash checks succeeded. |
| `docs/reports/LECTURER_DEMO_RECOVERY_REPORT.md` | Added this evidence-based recovery report. |
| `docs/reports/LECTURER_DEMO_PHYSICAL_TEST_CHECKLIST.md` | Added real-device manual test cases with explicit preconditions, expected/actual results, status, and evidence. |
| `docs/reports/LECTURER_DEMO_INSTALLATION_GUIDE.md` | Added USB MTP instructions, LAN configuration, firewall caveat, and backend startup steps. |
| `docs/IMPLEMENTATION_STATUS.md` | Updated Android/build/backend blockers without advancing the phase. |
| `docs/DEVELOPMENT_ROADMAP.md` | Recorded the recovery result without opening a later phase. |

No backend source or database schema was changed. No source credentials or demo accounts were
created.

## Backend

| Check | Evidence/result |
|---|---|
| PostgreSQL service | Windows service `postgresql-x64-19` reports Running; a process listens on TCP 5432. |
| TUNTAS database connection | **BLOCKED**. Read-only connection attempt to database `tuntas` as `postgres` returned `fe_sendauth: no password supplied`. No password was guessed or retrieved. |
| Runtime configuration | `backend\.env` is absent and process `DATABASE_URL` is absent. `backend\app\core\config.py` requires `DATABASE_URL` during import. |
| FastAPI startup | Attempted `python -m uvicorn app.main:app --host 0.0.0.0 --port 8000`; startup exited with `Invalid backend configuration` because `database_url` is missing. |
| Port 8000 | No listener. |
| Health via localhost | `/api/v1/health/live` and `/api/v1/health/ready`: no HTTP response. |
| Health via LAN | Both endpoints at `<private-ip>:8000`: no HTTP response. |
| IPv4 LAN | Wi-Fi address observed on laptop: `<private-ip>/24`. This is a current network value, not embedded as a source default. |
| Alembic/migrations | No database revision check or migration ran because the authorized application DB connection is unavailable. No schema or data was modified. |
| Firewall | Windows Defender Firewall profiles reported Disabled; Wi-Fi network category reported Public. Since FastAPI was not listening, the failed health checks do not establish a firewall block. No firewall/profile changes were made. Do not expose a server on a Public network. |
| Phone connection | **NOT TESTED**. Laptop endpoint checks cannot prove reachability from the HP. |

The recovery blocker is runtime configuration/database authentication, not an Android URL typo:
the Android debug build has a LAN URL, but no FastAPI service is available at that address.
`backend\.env.test.local` is test-only and was not used for the application.

## Android

### Verification

Executed:

```powershell
.\gradlew.bat -PTUNTAS_API_BASE_URL=http://<private-ip>:8000/api/v1/ :app:testDebugUnitTest :app:assembleDebug --rerun-tasks --no-configuration-cache --console=plain
```

- Android JVM tests: **33 passed, 0 failed, 0 errors, 0 skipped**.
- Backend unit tests: **18 passed**, one Starlette/httpx deprecation warning.
- Normal `:app:assembleDebug`: **BUILD SUCCESSFUL**, exit 0.
- The normal Java build reported `compileDebugKotlin NO-SOURCE`; no harness APK was built.
- Build notices: deprecated API use and an existing managed-runtime page-alignment notice.
- Android manifest includes `INTERNET`; debug HTTP is enabled only for the debug build, while the
  main/release network policy denies cleartext.
- Compiled `BuildConfig.API_BASE_URL` verified as `http://<private-ip>:8000/api/v1/`.
- `aapt` package identity: `id.mfahmifauzy.tuntas`, version 1.0, versionCode 1.
- `apksigner verify --print-certs --verbose`: exit 0; V2 debug certificate SHA-256
  `02808bd2c499789a9be8d8c8090ec1328320be1583491c4a62d4b0b9ee5d36e7`.

### Distribution artifact

- Path: `C:\Project\TUNTAS\dist\lecturer-demo\TUNTAS-debug.apk`
- Size: **9,066,021 bytes**
- Timestamp UTC: **2026-12-03T08:23:16.5583906Z**
- SHA-256: **`7E7374DAF68BDE2928C4FA5B78504A231146BB92869F81830BB3ACB74B3C42BD`**
- The distribution copy's size and SHA-256 matched the verified normal debug output.

Debug API URL overrides may be supplied with `-PTUNTAS_API_BASE_URL=...` or the environment
variable `TUNTAS_API_BASE_URL`. Release is separate and requires
`TUNTAS_PRODUCTION_API_BASE_URL` with HTTPS; the LAN URL is not used as a release default.

## Koneksi HP

| Connection scope | Status |
|---|---|
| Laptop → PostgreSQL TCP listener | Listener observed on 5432; database authentication/readiness **BLOCKED** for missing password. |
| Laptop → FastAPI localhost | **BLOCKED**; FastAPI could not start and health endpoints returned no response. |
| Laptop → FastAPI LAN address | **BLOCKED**; no listener on port 8000. |
| TECNO KM7 → FastAPI | **NOT TESTED**; no APK installation or HP-side network observation occurred. |
| MTP/APK install | **NOT TESTED**; APK is ready for manual transfer. |

The APK being configured for a LAN URL is not evidence that the HP can reach that URL. Offline
sync and physical feature behavior remain unverified.

## Checklist demonstrasi

The detailed checklist with PASS / FAIL / BLOCKED / NOT TESTED status is
[`LECTURER_DEMO_PHYSICAL_TEST_CHECKLIST.md`](./LECTURER_DEMO_PHYSICAL_TEST_CHECKLIST.md).
At this checkpoint, every physical UI workflow is **NOT TESTED**; online login, Team Workspace,
Matter/Task/FollowUp CRUD, and personnel operations are **BLOCKED** until backend/database
configuration and an authorized account are available. No screenshot or video was produced.

## Tindakan pengguna berikutnya

1. Securely provision the existing authorized TUNTAS PostgreSQL connection in local
   `backend\.env` (`DATABASE_URL`) plus a development `JWT_SECRET_KEY`; do not send secrets in
   chat or commit them. Do not use the test database configuration.
2. On a trusted Wi-Fi only, make the network Private and enable a narrowly scoped Private-profile
   firewall rule for TCP 8000 from `LocalSubnet`; the exact command is in the installation guide.
3. Start FastAPI using the command in the guide, confirm both health endpoints from localhost and
   the laptop LAN IPv4, then use an existing authorized demo account (or provision one through
   the approved mechanism).
4. Transfer `TUNTAS-debug.apk` by USB MTP and complete the physical checklist. Do not report HP
   connectivity or feature PASS until observed.

## Status akhir proyek

`Phase 02D.5 IN PROGRESS / BLOCKED — NOT COMPLETE`

No Phase 02D.5-B or Phase 02D.6 work was started.
