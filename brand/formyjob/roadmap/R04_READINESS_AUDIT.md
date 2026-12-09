# R04 — Android Readiness Audit

| Field | Value |
|---|---|
| Project | FormyJob |
| Phase | **R04 — Android Identity Readiness** |
| Document type | Read-only readiness audit |
| Audit date | 2026-12-08 |
| Mode | **READ-ONLY INSPECTION — NO BUILDS, NO TESTS, NO SOURCE CHANGES** |
| Authoritative plan | [`docs/rebranding/PHASE_R02_1_CORRECTED_PLAN.md`](../../../docs/rebranding/PHASE_R02_1_CORRECTED_PLAN.md) |
| R04 source implementation | **NOT STARTED** |
| M-10 | **APPROVED — Option A** |
| Readiness verdict | **R04 READINESS — OWNER DECISION REQUIRED** |

## 1. Scope and method

This audit inspected the canonical Android project under `android/` to establish the current baseline
and the exact changes R04 would require. The audit was strictly read-only:

- No Android source, Gradle, manifest, resource, test, schema, or package file was modified.
- No package was renamed.
- No application ID, namespace, or label was changed.
- No Room version, migration, entity, DAO, or database name was changed.
- No build, unit test, instrumentation test, installation, or device operation was run.
- No backend, database, API, JWT, role, or synchronization configuration was changed.
- No Git operation was performed.
- No `.env`, credential, token, or provider secret was read.

Observations are based on direct file inspection and SHA-256 measurement. Historical test claims are
recorded as historical only; this audit does not claim that any test passed.

## 2. Current Android baseline

| Item | Current value |
|---|---|
| Canonical project | `android/` |
| Application module | `:app` |
| Root project name | `TUNTAS` |
| Language | Java and XML |
| Kotlin source files | **0** |
| Compose | **Not used** |
| WebView replacement | **Not used** |
| Android Gradle Plugin | `9.4.1` |
| Gradle wrapper | `9.6.0` |
| compileSdk | `37` |
| targetSdk | `37` |
| minSdk | `24` |
| Java source/target compatibility | `Java 11` |
| versionCode | `1` |
| versionName | `1.0` |
| namespace | `id.mfahmifauzy.tuntas` |
| applicationId | `id.mfahmifauzy.tuntas` |
| Java package root | `id.mfahmifauzy.tuntas` |
| App label | `TUNTAS` |
| Application class | `id.mfahmifauzy.tuntas.TuntasApplication` |
| Theme | `Theme.TUNTAS` |
| Launcher icon | Adaptive icon using the current generic foreground; not an approved FormyJob asset |
| Backup | `allowBackup="false"`, `fullBackupContent="false"` |
| Cleartext | Disabled by default; debug-only overrides exist |
| Network security config | System trust anchors; debug user certificates allowed |
| Instrumentation runner | `androidx.test.runner.AndroidJUnitRunner` |

Key file hashes:

| File | Bytes | SHA-256 |
|---|---:|---|
| `android/settings.gradle.kts` | 344 | `f25f91303879375f8bad13ce4058f25c7201ba196ba37721347d98f89beeb62b` |
| `android/build.gradle.kts` | 77 | `e67f8b10b3bc2c6ca2ab00b61743d416bfe263e59a3eff32f3341d049456cac7` |
| `android/gradle/wrapper/gradle-wrapper.properties` | 378 | `38b0095bdb2bf9e5063efaee513e900e422b23ca87ab290609b4314218692ccb` |
| `android/app/build.gradle.kts` | 8,979 | `038bd16e29561497952da2c3206a0657bbb9f5674bee511aac291aa2f1d5d161` |
| `android/app/src/main/AndroidManifest.xml` | 3,675 | `b6ca5749f0ca017216771f9751e678963f1f0ba597630f409a49bb7e203f7f39` |
| `android/app/src/main/java/id/mfahmifauzy/tuntas/TuntasApplication.java` | 651 | `b18828ce38ce81b0df53948be7598b32393db5342c7ccdb9ccb10c3d3c431c41` |
| `android/app/src/main/java/id/mfahmifauzy/tuntas/data/local/TuntasDatabase.java` | 14,232 | `e45198c14a2bca5eae7a59260b9a1f4045dc4fe0fbad32f5718471cee5fd7e7a` |
| `android/app/src/main/java/id/mfahmifauzy/tuntas/core/security/TokenVault.java` | 2,904 | `96d6999a30be37675de735128b2d6f8bdd3247f19c2abebbbcbc1d60ee0e0f3f` |
| `android/app/src/main/java/id/mfahmifauzy/tuntas/core/common/AppPreferences.java` | 1,333 | `5bcefdb8937d182c40770c45dfaf2302be8be8bf56a3efcf09e2a969b16b3463` |
| `android/app/src/main/java/id/mfahmifauzy/tuntas/data/sync/SyncScheduler.java` | 1,982 | `b95998b6e2a25aeb44d5171525dc662bb1a53c82d36880421ad557826e7976ae` |
| `android/app/src/main/res/values/strings.xml` | 6,441 | `9361eb6b2925ef9138f1b329c4e561de80e26adec6a7080c2c43fa42ea8fe605` |
| `android/app/src/main/res/values/themes.xml` | 995 | `4efddb0a0828fde8cae020ec1d5a7c4847b61dbe8b867c723deb0d0978988308` |
| `android/app/src/main/res/xml/data_extraction_rules.xml` | 552 | `1b5680d52a77f0d81d87307aaf85b8148795842b2c09b7167d72699d4c27f7b7` |
| `android/app/src/main/res/xml/network_security_config.xml` | 477 | `3b1dc3ba281659769c7a7c593e4e64c527c0b0fcdf256991789a0a8a87b8d7f4` |
| `android/app/src/syncRuntimeHarness/AndroidManifest.xml` | 978 | `6d4b97c444682743f709f88216d4c5c7ddb367c8ec577b1c7eac25463f3af22e` |
| `android/app/schemas/id.mfahmifauzy.tuntas.data.local.TuntasDatabase/7.json` | 26,238 | `b1ef03bd4ffc97fc94780646ac22a13b48444ffa800d2c58595cba861244414b` |
| `android/app/src/test/java/id/mfahmifauzy/tuntas/PackageConfigurationTest.java` | 1,942 | `676d51d78e4a7a9f0e19adf10dfbe3e09c59d85058653f5c8635d1e52271e32b` |

## 3. Source package inventory

Main Java source: **113 files**, zero Kotlin files.

| Package | Java files |
|---|---:|
| `id.mfahmifauzy.tuntas` | 2 |
| `core/common` | 5 |
| `core/network` | 5 |
| `core/security` | 1 |
| `core/ui` | 1 |
| `data/local` | 1 |
| `data/local/dao` | 6 |
| `data/local/entity` | 7 |
| `data/remote/api` | 1 |
| `data/remote/dto` | 31 |
| `data/repository` | 8 |
| `data/sync` | 6 |
| `domain/usecase` | 3 |
| `feature/auth` | 6 |
| `feature/dashboard` | 2 |
| `feature/followup` | 6 |
| `feature/matter` | 8 |
| `feature/personnel` | 2 |
| `feature/profile` | 2 |
| `feature/sync` | 2 |
| `feature/task` | 5 |
| `feature/workspace` | 3 |
| **Total** | **113** |

The source tree is layered as required: feature UI, ViewModel/use-case, repository, remote API/DTO,
and local Room data sources remain separate. No Compose, Kotlin, or WebView replacement is present.

## 4. Room schema and migration inventory

| Item | Verified value |
|---|---|
| Database class | `id.mfahmifauzy.tuntas.data.local.TuntasDatabase` |
| Database name | `tuntas_local_cache` |
| Database version | `7` |
| Schema export | Enabled |
| Entities | `CachedUserEntity`, `CachedWorkspaceEntity`, `CachedMatterEntity`, `CachedTaskEntity`, `CachedFollowUpEntity`, `SyncOutboxEntity` |
| Tables | `cached_users`, `cached_workspaces`, `cached_matters`, `cached_tasks`, `cached_follow_ups`, `sync_outbox` |
| DAOs | `UserDao`, `WorkspaceDao`, `MatterDao`, `TaskDao`, `FollowUpDao`, `SyncOutboxDao` |
| Migrations | `MIGRATION_1_2`, `MIGRATION_2_3`, `MIGRATION_3_4`, `MIGRATION_4_5`, `MIGRATION_5_6`, `MIGRATION_6_7` |
| Destructive fallback | **Absent** |
| `fallbackToDestructiveMigration()` | **Not present** |
| Schema export path | `android/app/schemas/id.mfahmifauzy.tuntas.data.local.TuntasDatabase/` |
| Schema exports | Versions `1.json` through `7.json` |
| Version 7 identity hash | `eb82b6f090f46521fe939f8d78808079` |
| Outbox indexes | Idempotency key, client/workspace/status, entity, dependency, retry, retry schedule |
| Outbox conflict fields | Resolution payload and server conflict ID are present at version 7 |

The database builder explicitly adds migrations 1–7 and has no destructive fallback. The source
comment states that production must never use destructive fallback migrations to prevent user data
loss when a migration route is missing.

### 4.1 Persistence surfaces

| Surface | Current name | Scope |
|---|---|---|
| Room database | `tuntas_local_cache` | App-private database |
| Encrypted session token file | `tuntas_secure_session` | App-private shared preferences |
| Application preferences | `tuntas_app_preferences` | App-private shared preferences |
| Sync unique-work prefix | `tuntas-sync-` | App-private WorkManager database |
| Harness application ID suffix | `.syncruntimeharness` | Separate harness build variant |

Android scopes all of these by application ID. A new application ID creates new private storage; it
does not read the TUNTAS copies.

## 5. Test inventory

### 5.1 JVM unit tests

| Item | Count |
|---|---:|
| Test files | 13 |
| `@Test` methods | 33 |

Classes: `FollowUpNetworkTest`, `LoginInputValidatorTest`, `MatterDtoMapperTest`,
`MatterNetworkTest`, `MatterValidationTest`, `PackageConfigurationTest`, `RegistrationNetworkTest`,
`TaskAndFollowUpDtoTest`, `TaskFollowUpValidationTest`, `TaskNetworkTest`, `TuntasApiNetworkTest`,
`SyncRepositoryTest`, and `FollowUpUiTextTest`.

### 5.2 Instrumentation tests

| Item | Count |
|---|---:|
| Java files under `androidTest` | 21 |
| Test classes | 14 |
| `@Test` methods | 40 |
| Helper/non-test classes | 4 |

Test classes and method counts:

| Test class | `@Test` methods |
|---|---:|
| `MainActivityInstrumentedTest` | 1 |
| `MatterUiInstrumentedTest` | 2 |
| `RegistrationPersonnelUiInstrumentedTest` | 2 |
| `TaskFollowUpUiInstrumentedTest` | 2 |
| `TokenVaultInstrumentedTest` | 1 |
| `TuntasMatterRoomMigrationTest` | 2 |
| `TuntasRoomInstrumentedTest` | 13 |
| `TuntasSyncOutboxMigrationTest` | 1 |
| `TuntasTaskFollowUpRoomMigrationTest` | 2 |
| `TuntasWorkspacePositionMigrationTest` | 1 |
| `SyncRuntimeHarnessIsolationPreflightInstrumentedTest` | 1 |
| `SyncRuntimeIsolationPreflightInstrumentedTest` | 1 |
| `SyncRuntimePhysicalIsolationPreflightInstrumentedTest` | 1 |
| `SyncWorkerLeaseRecoveryInstrumentedTest` | 10 |
| **Total** | **40** |

The 10 `SyncWorkerLeaseRecoveryInstrumentedTest` methods are excluded from the default
`AndroidTestJavaWithJavac` compilation unless the Gradle property
`includeSyncRuntimeAcceptance=true` is set. The remaining 30 methods are in the default source set.

Migration coverage:

| Migration | Evidence |
|---|---|
| `1 → 2` | `TuntasMatterRoomMigrationTest` |
| `2 → 3` | `TuntasTaskFollowUpRoomMigrationTest` |
| `3 → 4` | `TuntasWorkspacePositionMigrationTest` |
| `4 → 7` | `TuntasSyncOutboxMigrationTest` applies migrations 4–5, 5–6, and 6–7 |
| Missing-route behavior | Tests assert failure without silent destructive fallback |
| DAO and constraint behavior | `TuntasRoomInstrumentedTest` |

### 5.3 Test execution status

**No test was run during this audit.** Historical reports claim 33 JVM tests and earlier connected
device suites, but those claims are not new execution evidence. The current R04 test status is
**NOT TESTED**.

### 5.4 Hard-coded identity assertions

These surfaces must be updated during R04 and re-run:

| File | Current assertion or reference |
|---|---|
| `android/app/src/test/java/id/mfahmifauzy/tuntas/PackageConfigurationTest.java` | `assertEquals("id.mfahmifauzy.tuntas", BuildConfig.APPLICATION_ID)` |
| `android/app/src/androidTest/java/id/mfahmifauzy/tuntas/MainActivityInstrumentedTest.java` | `assertEquals("id.mfahmifauzy.tuntas", context.getPackageName())` |
| `android/app/src/androidTest/java/id/mfahmifauzy/tuntas/MatterUiInstrumentedTest.java` | Package assertion and explicit activity class name |
| `android/app/src/androidTest/java/id/mfahmifauzy/tuntas/RegistrationPersonnelUiInstrumentedTest.java` | Package assertions |
| `android/app/src/androidTest/java/id/mfahmifauzy/tuntas/TaskFollowUpUiInstrumentedTest.java` | Package assertions |
| `android/app/src/androidTest/java/id/mfahmifauzy/tuntas/data/sync/SyncRuntimeHarnessIsolationPreflightInstrumentedTest.java` | `BASE_APPLICATION_ID = "id.mfahmifauzy.tuntas"`, harness suffix, and harness application class |
| Sync runtime fixtures and sessions | Package-name checks using target/context package values |

## 6. Sync runtime harness

| Item | Current state |
|---|---|
| Source set | `android/app/src/syncRuntimeHarness` |
| Build type | `syncRuntimeHarness` |
| Base build type | `debug` |
| applicationId suffix | `.syncruntimeharness` |
| Test build type selection | `syncRuntimeHarnessTestBuild` Gradle property |
| Harness application class | `id.mfahmifauzy.tuntas.harness.SyncRuntimeHarnessApplication` |
| Harness manifest | Replaces `android:name`, removes production `MainActivity`, merges the AndroidX Startup provider, and removes the WorkManager initializer |
| Runtime preflight filters | Managed isolation, physical isolation, and harness isolation classes |
| Lease recovery tests | Excluded unless `includeSyncRuntimeAcceptance=true` |

R04 must update the harness package, application class, base application ID constant, and all
package-name assertions. The harness remains instrumentation-only and must not expose production UI.

## 7. Target identity

| Identity | Current | Target |
|---|---|---|
| Application ID | `id.mfahmifauzy.tuntas` | **`id.mfahmifauzy.formyjob`** |
| Namespace | `id.mfahmifauzy.tuntas` | **`id.mfahmifauzy.formyjob`** |
| Java package | `id.mfahmifauzy.tuntas` | **`id.mfahmifauzy.formyjob`** |
| App label | `TUNTAS` | **`FormyJob`** |

The target application ID creates a separate installation. It is not an in-place update of TUNTAS.
The target identity does not change the backend API, PostgreSQL data, JWT issuer/audience, workspace
roles, or synchronization rules.

## 8. Required change surface

### 8.1 Required for the approved identity

| Surface | Required action |
|---|---|
| `android/app/build.gradle.kts` | Change `namespace` and `applicationId` |
| `android/settings.gradle.kts` | Decide root project name branding; not part of the application identity |
| Main Java tree | Move `android/app/src/main/java/id/mfahmifauzy/tuntas/` to `.../formyjob/` |
| Test Java tree | Move `android/app/src/test/java/id/mfahmifauzy/tuntas/` to `.../formyjob/` |
| Instrumentation tree | Move `android/app/src/androidTest/java/id/mfahmifauzy/tuntas/` to `.../formyjob/` |
| Harness tree | Move `android/app/src/syncRuntimeHarness/java/id/mfahmifauzy/tuntas/` to `.../formyjob/` |
| Package declarations and imports | Update every Java file, including tests and harness helpers |
| `AndroidManifest.xml` | Update the application class reference and any fully qualified component names |
| Harness manifest | Update `android:name` and component references |
| `strings.xml` | Change `app_name` to `FormyJob` |
| Room schema export path | Preserve historical path; generate and validate the new package/class path |
| Test assertions | Replace hard-coded TUNTAS application IDs and package references |
| Harness constants | Replace base application ID and harness application class |
| Installed app label | Verify `FormyJob` on the installed app; keep the current placeholder icon until M-03 approval |

### 8.2 Source-branding surfaces requiring a separate scope decision

These are not required to produce a separate installation. They are listed so they are not changed
accidentally or left ambiguous:

| Surface | Current value | Readiness note |
|---|---|---|
| Application class | `TuntasApplication` | Rename optional; manifest must match either way |
| Database class | `TuntasDatabase` | Rename optional; Room version and schema must not change |
| API interface | `TuntasApi` | Rename optional; API contract must not change |
| API client | `TuntasApiClient` | Rename optional |
| Theme | `Theme.TUNTAS` | Rename optional; theme behavior must not change |
| Dialog/theme names | TUNTAS-prefixed | Rename optional |
| Gradle API property keys | `TUNTAS_API_BASE_URL`, `TUNTAS_PRODUCTION_API_BASE_URL` | Recommend retaining old keys as compatibility inputs; adding `FORMYJOB_*` aliases is a separate decision |
| Persistence file names | `tuntas_secure_session`, `tuntas_app_preferences`, `tuntas-sync-` | No rename required for separate installation; any rename must be explicit |
| Root project name | `TUNTAS` | Branding-only; not part of the Android install identity |

The audit recommends treating class, theme, property, and persistence-name renames as a separate
branding pass after the required package/identity migration compiles and passes tests. This reduces
the number of simultaneous variables without changing the approved target identity.

## 9. Separate-installation data boundary

| Data | TUNTAS installation | FormyJob installation |
|---|---|---|
| Room database | `tuntas_local_cache` in TUNTAS sandbox | New empty `tuntas_local_cache` in FormyJob sandbox |
| Session tokens | `tuntas_secure_session` in TUNTAS sandbox | New empty vault; normal login required |
| Preferences | `tuntas_app_preferences` in TUNTAS sandbox | New empty preferences |
| Sync outbox | TUNTAS outbox remains | New empty outbox |
| Conflict state | TUNTAS state remains | New empty state |
| WorkManager data | TUNTAS work remains | New WorkManager database |
| Server data | Shared by account and API identity | Shared by account and API identity |

No automatic private-data transfer exists. No server-side account transfer is implied. Preserving
TUNTAS data is mandatory during R04 testing and rollback.

## 10. Data-loss and compatibility risks

| Risk | Severity | Control |
|---|---:|---|
| Owner or tester uninstalls TUNTAS and loses its private cache | **Critical** | Preserve TUNTAS; do not clear app data; document explicitly |
| FormyJob is mistaken for an in-place update | **High** | Separate application ID and APK names; state clean-install behavior |
| Old session tokens are expected to carry over | **High** | Normal backend authentication; no token copy |
| Room migration is “simplified” during rename | **Critical** | Preserve version 7, migrations 1–7, entities, and no destructive fallback |
| Historical schema exports are deleted or overwritten | **High** | Preserve old export path; add new path only with evidence |
| Class/theme rename breaks manifest or tests | **Medium** | Sequence rename after identity change; compile and test |
| Gradle property rename breaks configured builds | **Medium** | Keep old keys as compatibility inputs; add aliases only if approved |
| Harness package assertions fail after rename | **Medium** | Update base ID, suffix, application class, and package checks |
| Test suite is claimed passed without execution | **High** | Run only under authorized test scope and record real evidence |
| Launcher icon is published without M-03 approval | **High** | Keep current placeholder; do not claim final asset approval |
| Backend/API/JWT is changed to “match” branding | **Critical** | No backend, API contract, JWT, role, or sync change in R04 |

## 11. Dependencies

R04 implementation depends on:

1. M-10 owner decision recorded.
2. Separate R04 implementation authorization.
3. Approval of the source backup and rollback plan.
4. Approval of the Room schema export handling.
5. A controlled Android test device or managed AVD.
6. An authorized test scope for builds and tests.
7. A defined API environment for any runtime test that needs one.
8. Confirmation that M-03 asset work remains separate from the package migration.

R04 does not depend on:

- public website publication;
- DNS, TLS, or hosting changes;
- a backend rename;
- a database migration;
- a JWT issuer/audience change;
- account promotion.

## 12. Rollback requirements

If R04 fails validation:

- Keep the TUNTAS APK and FormyJob APK separate.
- Do not install FormyJob over the TUNTAS package.
- Do not clear TUNTAS private data.
- Do not delete `tuntas_local_cache`.
- Do not change Room version or migrations during rollback.
- Restore the old source revision through a reviewed revert or backup, not through destructive data
  operations.
- Keep backend, PostgreSQL, JWT, roles, and synchronization configuration unchanged.
- Record the failed test evidence without rewriting historical reports.

## 13. Audit conclusion

The Android baseline is structurally ready for a controlled R04 identity migration:

- Native Java/XML and Material architecture is present.
- Room v7, six entities, six DAOs, migrations 1–7, and no destructive fallback are intact.
- The target application ID, namespace, package, and label are unambiguous.
- The rename surface is enumerable and mostly mechanical.
- The separate-installation data boundary is understood.

The baseline is **not** implementation-ready without owner decisions:

- M-10 is approved as Option A; no automatic private-data transfer is allowed.
- R04 implementation and test scopes are not authorized.
- The Room schema export handling needs approval.
- The test device and API environment need authorization.
- The launcher asset remains under M-03.
- No build or test evidence exists for the target identity.

## 14. Readiness verdict

**R04 READINESS — OWNER DECISION REQUIRED.**

R04 source implementation remains **NOT STARTED**. No Android source, Gradle, manifest, package,
namespace, label, Room, migration, data, or configuration change was made during this audit.

The detailed decision checklist is in
[`R04_OWNER_DECISION_CHECKLIST.md`](./R04_OWNER_DECISION_CHECKLIST.md). The conditional implementation
sequence is in [`R04_IMPLEMENTATION_PREPARATION_PLAN.md`](./R04_IMPLEMENTATION_PREPARATION_PLAN.md).
The consolidated report is in [`R04_READINESS_REPORT.md`](./R04_READINESS_REPORT.md).
