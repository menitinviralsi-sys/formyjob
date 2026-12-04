# TUNTAS Phase 02D.1 — Android Foundation, Authentication and Workspace

## 1. Executive Summary

Implemented the first functional Java/XML Android application for TUNTAS in the canonical
`android/app` module. The application provides real login, refresh/logout session handling,
secure token storage, Room user/workspace caching, live workspace switching, dashboard/profile
screens, and a Material navigation shell.

## 2. Final Verdict

**PASS WITH LIMITATIONS — Android foundation, unit/network tests, Room tests, and a physical-device
launcher build passed.**

Matter, Task, FollowUp UI, outbox sync, WorkManager, notifications, evidence, and AdMob remain
outside this phase.

## 3. Actual Android project structure

- root project: `android/`
- canonical module: `android/app/`
- package: `id.mfahmifauzy.tuntas`
- Java source: `android/app/src/main/java`
- XML layouts/resources: `android/app/src/main/res`
- unit tests: `android/app/src/test`
- instrumented tests: `android/app/src/androidTest`
- Room schema export: `android/app/schemas`

The root legacy `app/` project was not modified.

## 4. Java/XML verification

No `.kt`, Kotlin source, Compose, or ComposeView was found in `android/app/src`. The launcher,
login, dashboard, workspace, and profile screens use Java and XML layouts.

## 5. Gradle and dependencies

- AGP: 9.4.1
- Gradle: 9.6.0
- Java launcher: 24.0.1
- minimum SDK: 24
- compile/target SDK: 37
- AppCompat
- Material Components
- ConstraintLayout
- Lifecycle ViewModel/LiveData
- Room runtime/compiler
- Retrofit/Gson
- OkHttp/logging interceptor
- AndroidX Security Crypto
- RecyclerView and SwipeRefreshLayout

Dependency graph verification:

```text
:app:dependencies --configuration debugRuntimeClasspath
BUILD SUCCESSFUL
```

## 6. MVVM architecture

- `core/common`: application container, preferences, resource state
- `core/network`: Retrofit/OkHttp, auth interceptor, refresh authenticator
- `core/security`: encrypted token vault
- `data/local`: Room database/entities/DAO
- `data/remote`: Retrofit API and DTO
- `data/repository`: session/workspace repository
- `domain/usecase`: login, restore, logout
- `feature/auth`, `dashboard`, `workspace`, `profile`: ViewModels and UI

The UI does not access Retrofit, Room, or SQL directly.

## 7. Retrofit/OkHttp

Retrofit calls actual backend endpoints:

- `POST auth/login`
- `POST auth/refresh`
- `POST auth/logout`
- `GET auth/me`
- `GET workspaces`
- `GET workspaces/{workspace_id}`

The access token is attached to authenticated requests. Refresh uses a separate Retrofit/OkHttp
client and a synchronized authenticator. Replay/invalid refresh clears the local session.

## 8. API endpoint integrations

DTO fields match actual Pydantic response schemas. Workspace `workspace_type/status/role/revision`
and user `global_role/account_status/last_login_at` come from server responses.

## 9. Secure token storage

`TokenVault` uses AndroidX Security Crypto `EncryptedSharedPreferences` with Android Keystore
AES256-GCM-backed key protection. Access/refresh values are replaced atomically and cleared on
logout.

## 10. Refresh/authenticator implementation

Concurrent refresh uses a synchronized lock. A stale access token that has already been replaced
does not overwrite a newer token. Refresh rejection clears the secure session.

## 11. Room schema and DAOs

Room database version 1 contains:

- `cached_users`
- `cached_workspaces`

Schema export JSON exists under `android/app/schemas`. Logout clears user/workspace caches.
Tokens are not stored in Room.

## 12. Offline read behavior

The repository reads LiveData from Room. Network refresh updates user/workspace cache
transactionally. Workspace IDs from cache are presentation context only and are revalidated
through backend responses when online.

## 13. Login/session lifecycle

Login validates inputs, calls login, persists tokens, calls `/auth/me`, calls `/workspaces`,
caches both datasets, and selects Personal or previous active workspace.

Startup checks secure session; online restore refreshes identity/workspaces. Offline startup uses
cached read data and shows an offline state.

## 14. Workspace switching

Workspace selection comes only from server-fetched workspace results. Selection is persisted as
local preference and backend detail refresh is attempted when online.

## 15. UI screen inventory

- Login
- Dashboard
- Workspace
- Profile

No Matter, Task, or FollowUp UI was implemented.

## 16. Material Design implementation

The app uses a navy/white/blue Indonesian Material theme with card surfaces, toolbar,
bottom navigation, text fields, password visibility, progress indicator, and loading/error states.

## 17. Unit and network tests

Unit suite: **8 passed**:

- package/configuration: 2
- login validation: 2
- MockWebServer login/me/workspace/refresh/401: 4

The MockWebServer suite verifies login, `/auth/me`, workspace mapping, unauthorized handling,
and concurrent refresh response handling.

## 18. Room tests

Instrumented Room suite:

- cache user insert/clear
- workspace insert/replace and lookup

## 19. Instrumented test results

Connected-device suite: **4 passed**, zero failures.

Device:

- TECNO KM7
- Android 15
- serial captured in test report

Tests:

- launcher and package
- TokenVault save/replace/access-only/clear
- Room user cache
- Room workspace cache

## 20. Actual backend HTTP integration

A real PostgreSQL/FastAPI test server produced:

```text
login=200
me_status=200
workspace_count=1
live=alive
ready=ready
logout=204
role=PERSONAL
```

No credential or token was printed or stored in source/report.

## 21. APK

```text
android/app/build/outputs/apk/debug/app-debug.apk
Size: 8,532,190 bytes
```

The APK was installed and launched on the physical device. The top activity was LoginActivity
after the app cache was cleared.

## 22. Files created/modified

Key additions include:

- `TuntasApplication`
- `AppContainer`
- Retrofit/OkHttp/authenticator
- TokenVault
- Room entities/DAO/database
- Session/workspace repositories
- login and shell ViewModels
- Login/Dashboard/Workspace/Profile XML and Java
- unit, network, and Room instrumented tests

Major documentation updates:

- `android/README.md`
- `README.md`
- `docs/ARCHITECTURE.md`
- `docs/IMPLEMENTATION_STATUS.md`
- `docs/DEVELOPMENT_ROADMAP.md`

No historical backend migration or legacy root `app/` project was modified.

## 23. Remaining limitations

- no Matter/Task/FollowUp Android UI;
- no sync outbox/WorkManager;
- no Matter/Task/FollowUp mutation UI;
- no notification delivery;
- no AdMob;
- no production account provisioning in app;
- no server login UI test with real credentials on device (real HTTP smoke used TestClient/HTTP outside device).

## 24. Security review

- access/refresh tokens are encrypted at rest;
- logout clears local credentials/cache;
- authorization header is not attached to login/refresh;
- BASIC logging is enabled only for debug and does not add headers/bodies;
- release cleartext is disabled;
- JWT role claims are not cached as authorization proof;
- cached membership is never treated as server authorization.

## 25. Actual commands executed

```text
gradlew.bat test
gradlew.bat clean test
gradlew.bat clean test assembleDebug
gradlew.bat connectedDebugAndroidTest
gradlew.bat :app:dependencies --configuration debugRuntimeClasspath
adb install -r app-debug.apk
adb shell am start -n id.mfahmifauzy.tuntas/.MainActivity
```

Docker test container/server cleanup removed port 5433 and port 8000 listeners.

## Recommendation

Next approved phase should implement Android Matter UI only after external audit, reusing the
existing session/workspace cache and backend contracts.

Stop after Phase 02D.1. Do not add AdMob or subsequent feature modules.
