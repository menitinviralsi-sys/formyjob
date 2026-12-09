# R04 — Android Native Identity Migration Report

| Field | Value |
|---|---|
| Project | FormyJob |
| Phase | **R04 — Android Identity Migration** |
| Report date | 2026-12-09 |
| Implementation verdict | **R04 IMPLEMENTATION COMPLETE WITH PHYSICAL AND TEST LIMITATIONS RECORDED** |
| Application ID | `id.mfahmifauzy.formyjob` |
| Namespace | `id.mfahmifauzy.formyjob` |
| Java package root | `id.mfahmifauzy.formyjob` |
| Application label | `FormyJob` |
| R04 implementation authorization | **APPROVED** |
| R05 or publication | **NOT STARTED / NOT AUTHORIZED** |

## 1. Implementation summary

The canonical Android application identity was migrated to the FormyJob package identity without
changing the native Java/XML architecture or backend behavior.

Preserved:

- Native Java and XML application.
- Material Design, MVVM, Retrofit, Room and WorkManager.
- Room database name `tuntas_local_cache`.
- Room database version 7.
- Migrations 1–7.
- Existing entities, DAOs, indexes, outbox and conflict state.
- `/api/v1`, JWT issuer `TUNTAS`, JWT audience `tuntas-api`, authorization and synchronization.
- `TUNTAS_*` API base URL compatibility properties.
- The legacy root `app/` project unchanged.

## 2. Exact identity

| Identity | Result |
|---|---|
| Application ID | `id.mfahmifauzy.formyjob` |
| Namespace | `id.mfahmifauzy.formyjob` |
| Java package root | `id.mfahmifauzy.formyjob` |
| Main application label | `FormyJob` |
| Sync harness application ID | `id.mfahmifauzy.formyjob.syncruntimeharness` |
| Sync harness label | `FormyJob Sync Harness` |

APK package inspection confirmed:

```text
package='id.mfahmifauzy.formyjob'
application-label='FormyJob'
```

## 3. Main files modified

| Area | Change |
|---|---|
| `android/app/build.gradle.kts` | Namespace and application ID set to FormyJob; dedicated sync-runtime preflights remain gated outside normal instrumentation |
| `android/app/src/main/res/values/strings.xml` | Application label changed to `FormyJob` |
| `android/app/src/main/java/` | 113 Java files moved under `id/mfahmifauzy/formyjob` and package/import references updated |
| `android/app/src/test/java/` | 13 Java test files moved and package/import references updated |
| `android/app/src/androidTest/java/` | 21 Java instrumentation/helper files moved and package/import references updated |
| `android/app/src/syncRuntimeHarness/` | Harness manifest/application package moved to `id/mfahmifauzy/formyjob`; harness label changed |
| Active server-error copy | Visible `Server TUNTAS` references changed to `Server FormyJob` |

No duplicate Java class was found after the package movement. Active Android source and runtime
configuration contain no `id.mfahmifauzy.tuntas` package reference.

## 4. Test and class inventory

| Inventory | Result |
|---|---|
| Main Java source | 113 files |
| JVM test Java | 13 files / 33 tests |
| Instrumentation Java | 21 files |
| Kotlin source | 0 |
| Room entities | 6 |
| Room DAOs | 6 |
| Room database version | 7 |

## 5. Room preservation

| Item | Result |
|---|---|
| Database name | `tuntas_local_cache` |
| Database version | 7 |
| Migrations | `MIGRATION_1_2`, `MIGRATION_2_3`, `MIGRATION_3_4`, `MIGRATION_4_5`, `MIGRATION_5_6`, `MIGRATION_6_7` |
| Destructive fallback | **Absent** |
| Historical schema directory | Preserved: `android/app/schemas/id.mfahmifauzy.tuntas.data.local.TuntasDatabase/` |
| New package schema directory | `android/app/schemas/id.mfahmifauzy.formyjob.data.local.TuntasDatabase/7.json` |

The historical and new Room 7 JSON exports have exactly equal SHA-256:

`b1ef03bd4ffc97fc94780646ac22a13b48444ffa800d2c58595cba861244414b`

This confirms the package-path change did not alter the generated version 7 schema identity:

`eb82b6f090f46521fe939f8d78808079`

No `fallbackToDestructiveMigration()` or `fallbackToDestructiveMigrationFrom()` reference exists
in the Android project source.

## 6. Build and test results

### 6.1 Offline debug build

Command:

```text
cd C:\Project\TUNTAS\android
.\gradlew.bat --offline :app:assembleDebug --rerun-tasks --no-daemon --console=plain
```

Result: **BUILD SUCCESSFUL**.

### 6.2 JVM unit tests

Command:

```text
.\gradlew.bat --offline :app:testDebugUnitTest --rerun-tasks --no-daemon --console=plain
```

Result: **33 tests passed, 0 failures, 0 errors, 0 skipped** across 13 suites.

### 6.3 Instrumentation test compilation

Command:

```text
.\gradlew.bat --offline :app:assembleDebugAndroidTest --rerun-tasks --no-daemon --console=plain
```

Result: **BUILD SUCCESSFUL**.

### 6.4 Connected instrumentation suite

Command:

```text
.\gradlew.bat --offline :app:connectedDebugAndroidTest --rerun-tasks --no-daemon --console=plain
```

Device: TECNO KM7 / Android 15 / serial `151993756V001932`.

Result: **27 tests passed, 0 failures, 0 errors, 0 skipped**.

The three sync-runtime isolation preflight classes are not part of the normal package-migration
suite and remain gated behind `includeSyncRuntimeAcceptance=true`. They require the dedicated
harness/managed-device scope and were not executed as runtime-acceptance tests.

### 6.5 Sync harness variant

Command:

```text
.\gradlew.bat --offline :app:assembleSyncRuntimeHarness --rerun-tasks --no-daemon --console=plain
```

Result: **BUILD SUCCESSFUL**.

APK package inspection confirmed:

```text
package='id.mfahmifauzy.formyjob.syncruntimeharness'
application-label='FormyJob Sync Harness'
```

## 7. APK evidence

| Artifact | SHA-256 |
|---|---|
| `android/app/build/outputs/apk/debug/app-debug.apk` | `13038134769c0a4b226dfad205d66b34388d32b013eef82fed93c48f6d1be8dc` |
| `android/app/build/outputs/apk/androidTest/debug/app-debug-androidTest.apk` | `bdf79abc817a2bd00cea9333da1efbe46797974738732d9722302527a8a0376a` |
| `android/app/build/outputs/apk/syncRuntimeHarness/app-syncRuntimeHarness.apk` | `9b82fce90d5c3c207fb5200f529792779f77ffdd9b866220051d102252f7e6b1` |
| `android/app/build/outputs/apk/androidTest/syncRuntimeHarness/app-syncRuntimeHarness-androidTest.apk` | `f2e728e7cbe5d5da4033581d61b3c9b8075a9473dbad60a0fb0311d09d2567f7` |

## 8. Coexistence and TUNTAS preservation

Before and after package installation checks showed TUNTAS remained installed:

```text
package:id.mfahmifauzy.tuntas
package:id.mfahmifauzy.formyjob
```

FormyJob was installed under a separate application ID and launched through the existing launcher
activity. No TUNTAS package was uninstalled or cleared.

No TUNTAS private app data, Room database, token, preference, outbox or WorkManager state was
inspected, copied, modified or cleared.

Backend authentication and cache reconstruction were not runtime-verified because no live backend
configuration or credentials were used.

## 9. Backend and authorization preservation

No backend, PostgreSQL, Alembic, API contract, JWT issuer/audience, role, workspace or
synchronization behavior was modified.

Preserved values:

- API prefix `/api/v1`
- JWT issuer `TUNTAS`
- JWT audience `tuntas-api`
- `TUNTAS_API_BASE_URL`
- `TUNTAS_PRODUCTION_API_BASE_URL`
- SUPER_ADMIN and workspace authorization
- Offline outbox and conflict-resolution behavior

## 10. Backup evidence

Pre-implementation backup:

```text
C:\Project\TUNTAS-backups\R04-pre-implementation\20261209T001029\R04-pre-implementation.zip
```

Backup SHA-256:

`881bec74a28efcc642d2ea1273b1f51d331f0e2b73245070b9429a0bd32da821`

Extracted backup verification: **0 mismatches**.

Excluded from backup:

- `local.properties`
- `.gradle`
- build output
- keystores
- signing material
- caches

## 11. Git state

No Git add, commit, push, pull, branch, remote or release operation was performed.

The repository entered the task with an unborn `main` branch and staged initial project files.
The R04 source changes were made outside Git staging operations. The staged-state details are
recorded by the repository itself and were not rewritten.

## 12. Operations not performed

- No TUNTAS uninstall or `pm clear`.
- No TUNTAS private-data inspection or transfer.
- No Room database deletion or destructive migration fallback.
- No Room version or entity/DAO/migration change.
- No backend, PostgreSQL or Alembic change.
- No JWT issuer/audience or authorization change.
- No API contract or provider change.
- No website or `github-pages-release/` change.
- No DNS, TLS, deployment or publication operation.
- No new emulator or system image download.
- No R05 work started.

## 13. Remaining work and next gate

- Live backend authentication and cache reconstruction remain NOT TESTED without authorized runtime
  configuration and credentials.
- Dedicated sync-runtime lease-recovery tests remain separate gated work.
- Full historical TUNTAS data transfer remains prohibited.
- The launcher resource remains the existing placeholder; final M-03 approved artwork remains
  separate.
- Git staging, commit and publication remain not authorized.
- R04 implementation is complete for source migration and available build/test evidence; public
  release and R05 remain blocked.
