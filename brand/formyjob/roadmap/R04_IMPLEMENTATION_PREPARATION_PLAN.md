# R04 — Implementation Preparation Plan

| Field | Value |
|---|---|
| Project | FormyJob |
| Phase | **R04 — Android Identity Migration** |
| Document type | Conditional implementation preparation plan |
| Prepared date | 2026-12-08 |
| Plan status | **PREPARED — NOT AUTHORIZED — NOT EXECUTED** |
| R04 source implementation | **NOT STARTED** |
| M-10 | **APPROVED — Option A** |
| Target application ID | `id.mfahmifauzy.formyjob` |
| Target namespace | `id.mfahmifauzy.formyjob` |
| Target Java package | `id.mfahmifauzy.formyjob` |
| Target label | `FormyJob` |

> This plan is conditional. It does not authorize implementation. No step below may be executed until
> M-10 is recorded and a separate R04 implementation authorization is granted. No build, test,
> installation, data operation, publication, or Git write was performed in preparing this plan.

## 1. Purpose

This plan defines the controlled sequence for changing the Android application identity from TUNTAS
to FormyJob while preserving:

- native Java and XML implementation;
- Material design and MVVM layering;
- Room version 7 and database name `tuntas_local_cache`;
- migrations 1–7 and all entities;
- sync outbox and conflict behavior;
- backend API contracts;
- JWT issuer `TUNTAS` and audience `tuntas-api`;
- workspace roles and SUPER_ADMIN behavior;
- no destructive migration fallback;
- the existing TUNTAS installation and private data.

The plan is written so the required identity change can be verified separately from optional
source-branding clean-up.

## 2. Preconditions

| # | Precondition | Current status |
|---:|---|---|
| 1 | M-10 owner decision recorded | **APPROVED — Option A** |
| 2 | Separate R04 implementation authorization recorded | **NOT GRANTED** |
| 3 | Test scope and controlled device or AVD authorized | **NOT GRANTED** |
| 4 | Pre-R04 source backup and hash manifest approved | **NOT PREPARED** |
| 5 | Room schema export handling approved | **PENDING** |
| 6 | API environment identified for runtime tests, if needed | **NOT DEFINED** |
| 7 | Launcher asset decision under M-03 recorded or placeholder explicitly retained | **PENDING** |
| 8 | Git write scope decided | **NOT AUTHORIZED** |

If any precondition is unresolved, the plan stops before the first source edit.

## 3. Stage 0 — Baseline freeze and backup

### 3.1 Capture the baseline

Before any edit:

1. Confirm the current branch and working-tree state.
2. Confirm no R04 source change exists.
3. Capture SHA-256 hashes for:
   - `android/settings.gradle.kts`;
   - `android/build.gradle.kts`;
   - `android/gradle/wrapper/gradle-wrapper.properties`;
   - `android/app/build.gradle.kts`;
   - `android/app/src/main/AndroidManifest.xml`;
   - every file under `android/app/src/main/java/`;
   - every file under `android/app/src/test/`;
   - every file under `android/app/src/androidTest/`;
   - every file under `android/app/src/syncRuntimeHarness/`;
   - every schema JSON under `android/app/schemas/`;
   - Android resource files affected by label, theme, or icon changes.
4. Record file counts:
   - 113 main Java files;
   - 13 JVM test files / 33 tests;
   - 21 instrumentation files / 14 test classes / 40 tests;
   - zero Kotlin files.
5. Record the Room version 7 identity hash:
   `eb82b6f090f46521fe939f8d78808079`.

### 3.2 Create the backup

- Archive the complete `android/` tree and the relevant root Gradle files.
- Store the archive outside the repository in an approved local backup location.
- Record the archive SHA-256 and a restore instruction file.
- Do not include `.env`, credentials, signing material, or local machine configuration.
- Do not modify or delete any existing backup.

### 3.3 Preserve the old APK and source revision

- Keep the existing TUNTAS APK available as a separate old-version artifact.
- Keep the accepted TUNTAS source revision available for rollback.
- Do not install FormyJob over the TUNTAS package.
- Do not clear TUNTAS app data.

## 4. Stage 1 — Required identity change

### 4.1 Gradle identity

In `android/app/build.gradle.kts`:

| Field | Change |
|---|---|
| `namespace` | `id.mfahmifauzy.tuntas` → `id.mfahmifauzy.formyjob` |
| `applicationId` | `id.mfahmifauzy.tuntas` → `id.mfahmifauzy.formyjob` |

Do not change:

- compileSdk, targetSdk, or minSdk;
- Java compatibility;
- Room version;
- Room schema location;
- dependencies;
- API base URL behavior;
- harness suffix or test-build gating unless separately required by the package change.

The harness application ID becomes `id.mfahmifauzy.formyjob.syncruntimeharness` through the existing
`.syncruntimeharness` suffix.

### 4.2 Java package tree

Move the source trees mechanically:

| Current path | Target path |
|---|---|
| `android/app/src/main/java/id/mfahmifauzy/tuntas/` | `android/app/src/main/java/id/mfahmifauzy/formyjob/` |
| `android/app/src/test/java/id/mfahmifauzy/tuntas/` | `android/app/src/test/java/id/mfahmifauzy/formyjob/` |
| `android/app/src/androidTest/java/id/mfahmifauzy/tuntas/` | `android/app/src/androidTest/java/id/mfahmifauzy/formyjob/` |
| `android/app/src/syncRuntimeHarness/java/id/mfahmifauzy/tuntas/` | `android/app/src/syncRuntimeHarness/java/id/mfahmifauzy/formyjob/` |

Update:

- every `package id.mfahmifauzy.tuntas...` declaration;
- every `import id.mfahmifauzy.tuntas...` statement;
- fully qualified class names in Java code and tests;
- manifest component references;
- harness application class reference;
- any string or constant containing the base application ID.

### 4.3 Manifest and label

In `android/app/src/main/AndroidManifest.xml`:

- Keep `android:name` consistent with the chosen application class.
- Keep the launcher activity and all existing activities.
- Keep backup and network-security settings unchanged.
- Keep permissions unchanged.
- Change the label through `@string/app_name`.

In `android/app/src/main/res/values/strings.xml`:

- Change `app_name` from `TUNTAS` to `FormyJob`.
- Do not change UI copy, feature labels, validation messages, or API-related text unless separately
  approved.

### 4.4 Theme and resources

- If class/theme branding is deferred, keep `Theme.TUNTAS` unchanged and ensure the manifest still
  resolves it.
- If theme branding is approved in the same scope, rename the theme style and all references in a
  separate commit-like change after the required identity change compiles.
- Do not replace the launcher icon unless M-03 approval is recorded.
- Do not change colors, layouts, or Material component behavior as part of the identity migration.

## 5. Stage 2 — Optional source-branding pass

This stage is optional and requires a separate decision. It is not required to create the separate
installation.

Candidate names:

| Current | Candidate | Constraint |
|---|---|---|
| `TuntasApplication` | `FormyJobApplication` | Manifest `android:name` must match |
| `TuntasDatabase` | `FormyJobDatabase` | Room version, name, entities, and migrations must not change |
| `TuntasApi` | `FormyJobApi` | Retrofit interface and API contract must not change |
| `TuntasApiClient` | `FormyJobApiClient` | Authentication behavior must not change |
| `Theme.TUNTAS` | `Theme.FormyJob` | Theme attributes and visual behavior must not change |
| `TUNTAS_API_BASE_URL` | `FORMYJOB_API_BASE_URL` alias | Keep old key as a compatibility input during R04 |
| `TUNTAS_PRODUCTION_API_BASE_URL` | `FORMYJOB_PRODUCTION_API_BASE_URL` alias | Keep old key as a compatibility input during R04 |

Rules for this stage:

- Do not combine it with a Room version change.
- Do not change persistence file names unless the owner explicitly approves a rename.
- Do not rename API endpoints, JSON fields, JWT claims, roles, or database tables.
- Do not remove the old Gradle property keys in the same change.
- Re-run the full authorized test scope after the rename.

## 6. Stage 3 — Room schema export handling

### 6.1 Preserve history

Keep the existing directory unchanged:

`android/app/schemas/id.mfahmifauzy.tuntas.data.local.TuntasDatabase/`

Versions `1.json` through `7.json` remain historical evidence. Do not delete, rewrite, merge, or
renumber them.

### 6.2 Generate the new path

After the package and optional class rename:

- Let Room generate the new export path under `android/app/schemas/`.
- Confirm the generated version remains `7`.
- Confirm the version 7 identity hash remains
  `eb82b6f090f46521fe939f8d78808079`.
- Confirm no entity, column, index, or migration SQL changed.
- Retain both the historical and new schema directories.
- Document the package-path-only change in the R04 implementation report.

If the identity hash changes, stop. Do not accept the change without a separate database review.

### 6.3 Migration tests

Confirm the existing migration tests still exercise:

- `1 → 2`
- `2 → 3`
- `3 → 4`
- `4 → 5`
- `5 → 6`
- `6 → 7`
- missing-route failure without destructive fallback
- outbox and conflict fields at version 7

The tests use the migration objects directly. They must remain valid after the package rename.

## 7. Stage 4 — Tests and harness updates

### 7.1 Identity assertions

Update and re-run:

| Surface | Required update |
|---|---|
| `PackageConfigurationTest` | Assert `id.mfahmifauzy.formyjob` |
| Main activity tests | Assert the new package name |
| Matter, registration/personnel, task/follow-up UI tests | Assert the new package name and update activity class names |
| Harness isolation test | Replace `BASE_APPLICATION_ID`, harness suffix, and harness application class |
| Sync fixtures and sessions | Update package-name checks and target/test package expectations |

### 7.2 Harness manifest and source

- Move the harness Java package.
- Update `SyncRuntimeHarnessApplication` package and manifest `android:name`.
- Update `tools:replace` and component removal entries.
- Keep the production `MainActivity` removed from the harness variant.
- Keep the WorkManager initializer removal.
- Keep the harness instrumentation-only.

### 7.3 Do not weaken tests

- Do not delete a failing test to make the suite pass.
- Do not relax an assertion solely to accommodate the rename.
- Do not convert a blocked or unexecuted test into a pass.
- Do not claim a test passed without captured execution evidence.

## 8. Stage 5 — Build and test matrix

The following commands are planned, not executed. Run them only under an authorized test scope.

| # | Command | Purpose | Expected baseline |
|---:|---|---|---|
| 1 | `android\gradlew.bat :app:testDebugUnitTest` | JVM unit tests | 33 tests expected; updated identity assertion |
| 2 | `android\gradlew.bat :app:assembleDebug` | Debug build | Build succeeds; package identity verified |
| 3 | `android\gradlew.bat :app:connectedDebugAndroidTest` | Default instrumentation suite | 30 default tests, including migration and UI checks |
| 4 | `android\gradlew.bat :app:connectedDebugAndroidTest -PincludeSyncRuntimeAcceptance=true` | Gated lease-recovery suite | 10 additional tests; requires separate authorization |
| 5 | Sync runtime harness build and test | Harness isolation and runtime checks | Requires explicit harness scope and device/AVD |
| 6 | APK identity inspection | Verify `id.mfahmifauzy.formyjob` and label `FormyJob` | No TUNTAS package overwrite |
| 7 | Clean install and coexistence check | Verify both apps coexist | TUNTAS data remains intact |

Test counts are expectations from the current baseline, not guarantees. Actual results must be
recorded from the executed run.

### 8.1 Required test coverage

- Application ID and namespace assertions.
- Package and import integrity.
- Room migration 1–7.
- Room entity and DAO constraints.
- Sync outbox creation, retry, and conflict behavior.
- Authentication and session storage.
- Token vault isolation.
- Main activity and feature navigation.
- Matter, task, and follow-up UI flows.
- Clean install.
- Coexistence with TUNTAS.
- Cache reconstruction through API flows.
- Rollback to the old APK/source without data loss.

### 8.2 Test evidence

For each executed test, record:

- command;
- date and time;
- device or AVD identity;
- build variant;
- pass, fail, skipped, or blocked status;
- artifact path;
- relevant log or XML result;
- known limitations.

No test claim may be made from source inspection alone.

## 9. Stage 6 — Runtime validation

### 9.1 Clean install

1. Install the FormyJob APK with application ID `id.mfahmifauzy.formyjob`.
2. Confirm it is a separate package from TUNTAS.
3. Confirm the label is `FormyJob`.
4. Confirm TUNTAS remains installed and its data is untouched.
5. Launch FormyJob and authenticate normally.
6. Confirm the local cache is initially empty or reconstructed through API flows.
7. Confirm no TUNTAS token, preference, or database file is read.

### 9.2 Cache reconstruction

- Authenticate through the backend.
- Fetch the account, workspaces, matters, tasks, and follow-ups through supported API calls.
- Confirm the Room cache is populated by the app’s repository and sync paths.
- Confirm the sync outbox and conflict state start clean for the new installation.
- Do not copy a TUNTAS database file as a shortcut.

### 9.3 Coexistence and rollback

- Confirm TUNTAS still launches and retains its data.
- Confirm FormyJob does not overwrite TUNTAS.
- Confirm uninstalling FormyJob does not affect TUNTAS.
- Confirm rollback can return to the TUNTAS APK/source without clearing TUNTAS data.

## 10. Stage 7 — Acceptance criteria

R04 implementation may be reported complete only when all applicable criteria are met:

| # | Criterion | Required evidence |
|---:|---|---|
| 1 | Application ID is `id.mfahmifauzy.formyjob` | APK/package inspection |
| 2 | Namespace is `id.mfahmifauzy.formyjob` | Gradle file and build output |
| 3 | Java package root is `id.mfahmifauzy.formyjob` | Source tree and compilation |
| 4 | Label is `FormyJob` | Resource and installed-app inspection |
| 5 | TUNTAS and FormyJob coexist | Device inspection |
| 6 | TUNTAS data is intact | Before/after check without reading private content |
| 7 | FormyJob authenticates normally | Runtime evidence |
| 8 | Cache reconstructs through API flows | Runtime evidence |
| 9 | Room version remains 7 | Source and schema inspection |
| 10 | Database name remains `tuntas_local_cache` | Source inspection |
| 11 | Migrations 1–7 remain present | Source inspection and migration tests |
| 12 | No destructive fallback | Source inspection |
| 13 | Version 7 identity hash unchanged | Schema comparison |
| 14 | Sync outbox and conflict behavior unchanged | Tests and source diff |
| 15 | JVM tests pass | Executed test evidence |
| 16 | Instrumentation tests pass | Executed test evidence |
| 17 | Rollback works without TUNTAS data loss | Runtime evidence |
| 18 | No backend, database, API, JWT, role, or sync change | Diff review |
| 19 | No publication or deployment | Git and provider inspection |
| 20 | Evidence is recorded without rewriting historical reports | Report review |

## 11. Stage 8 — Reporting

The R04 implementation report must include:

- current and target identity values;
- exact files changed;
- before/after hashes for preserved files;
- Room schema comparison;
- test commands and actual results;
- device/AVD identity;
- clean-install and coexistence evidence;
- rollback evidence;
- unresolved limitations;
- confirmation that backend, database, API, JWT, roles, and sync behavior were not changed;
- confirmation that TUNTAS data was not cleared or transferred;
- Git state;
- publication state.

## 12. Prohibited operations

During R04, do not:

- change the backend, PostgreSQL, Supabase, Alembic, API contract, JWT issuer/audience, workspace
  roles, or SUPER_ADMIN behavior;
- enable destructive Room migration fallback;
- change Room version, database name, entities, DAOs, or migrations 1–7;
- copy or delete TUNTAS private data;
- clear TUNTAS app data;
- install FormyJob over the TUNTAS package;
- publish, deploy, or change DNS, TLS, or hosting;
- read or expose `.env`, credentials, tokens, or provider secrets;
- commit, push, pull, change branches, add remotes, or rename the repository without separate
  authorization;
- claim a test passed without execution evidence;
- claim production readiness from a debug build alone.

## 13. Stop conditions

Stop and request owner direction if:

- the M-10 controlling decision record is missing or inconsistent;
- R04 implementation authorization is absent;
- the test scope or device is not authorized;
- the baseline source or backup hash does not match;
- the Room version 7 identity hash changes;
- a migration test fails;
- a package or manifest reference cannot be resolved;
- the TUNTAS installation or data would be placed at risk;
- a backend, API, JWT, role, or sync change appears necessary;
- a secret or credential would need to be read;
- publication, deployment, DNS, TLS, or Git writes would be required;
- an unapproved asset would need to be copied into the app.

## 14. Execution order

| Order | Stage | Can start only after |
|---:|---|---|
| 1 | Baseline freeze and backup | R04 authorization and backup approval |
| 2 | Required identity change | Baseline verified |
| 3 | Compile and JVM tests | Identity change complete |
| 4 | Room schema export verification | Identity change complete |
| 5 | Test and harness updates | Identity change compiles |
| 6 | Instrumentation tests | Test scope and device authorized |
| 7 | Clean install and coexistence | Build and tests pass |
| 8 | Cache reconstruction and sync checks | Backend test environment available |
| 9 | Rollback verification | Clean install evidence captured |
| 10 | R04 report | All applicable evidence captured |

## 15. Plan status

**R04 IMPLEMENTATION PREPARATION — COMPLETE.**

**R04 SOURCE IMPLEMENTATION — NOT STARTED.**

**M-10 — APPROVED — Option A.**

**R04 IMPLEMENTATION AUTHORIZATION — NOT GRANTED.**

The readiness audit is in [`R04_READINESS_AUDIT.md`](./R04_READINESS_AUDIT.md). The consolidated
readiness report is in [`R04_READINESS_REPORT.md`](./R04_READINESS_REPORT.md).
