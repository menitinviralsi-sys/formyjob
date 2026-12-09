# R04 — Readiness Report

| Field | Value |
|---|---|
| Project | FormyJob |
| Phase | **R04 — Android Identity Readiness** |
| Document type | Consolidated readiness report |
| Report date | 2026-12-08 |
| Mode | Read-only audit and documentation |
| Authoritative plan | [`docs/rebranding/PHASE_R02_1_CORRECTED_PLAN.md`](../../../docs/rebranding/PHASE_R02_1_CORRECTED_PLAN.md) |
| R04 source implementation | **NOT STARTED** |
| M-10 | **APPROVED — Option A** |
| Builds or tests run for R04 | **NONE** |
| Final verdict | **R04 READINESS — OWNER DECISION REQUIRED** |

## 1. Executive summary

The Android baseline was audited read-only. It is structurally ready for a controlled identity
migration from TUNTAS to FormyJob:

- Native Java and XML, Material design, and MVVM layering are present.
- Room version 7, six entities, six DAOs, and migrations 1–7 are intact.
- Database name `tuntas_local_cache` is preserved in source.
- No destructive migration fallback exists.
- The target identity is unambiguous.
- The rename surface is enumerable and mostly mechanical.
- The separate-installation data boundary is understood.

The baseline is **not** ready for implementation until the owner records M-10 and separately
authorizes R04 and its test scope. The launcher asset remains under M-03, and no build or test
evidence exists for the target identity.

## 2. Current Android baseline

| Item | Current value |
|---|---|
| Canonical project | `android/` |
| Module | `:app` |
| Root project name | `TUNTAS` |
| Application ID | `id.mfahmifauzy.tuntas` |
| Namespace | `id.mfahmifauzy.tuntas` |
| Java package | `id.mfahmifauzy.tuntas` |
| App label | `TUNTAS` |
| application class | `TuntasApplication` |
| Main source files | **113 Java files** |
| Kotlin files | **0** |
| JVM tests | **13 files / 33 tests** |
| Instrumentation files | **21 files / 14 test classes / 40 tests** |
| AGP | `9.4.1` |
| Gradle | `9.6.0` |
| compileSdk / targetSdk | `37` / `37` |
| minSdk | `24` |
| Java compatibility | `11` |
| Room version | `7` |
| Room database name | `tuntas_local_cache` |
| Room migrations | `1–7` |
| Destructive fallback | **Absent** |
| Schema exports | Versions 1–7 |
| Version 7 identity hash | `eb82b6f090f46521fe939f8d78808079` |
| Backup | Disabled; database, token, and root excluded from extraction |
| Current test execution evidence | **NOT TESTED in this audit** |

## 3. Exact target identity

| Identity | Current | Target |
|---|---|---|
| Application ID | `id.mfahmifauzy.tuntas` | **`id.mfahmifauzy.formyjob`** |
| Namespace | `id.mfahmifauzy.tuntas` | **`id.mfahmifauzy.formyjob`** |
| Java package | `id.mfahmifauzy.tuntas` | **`id.mfahmifauzy.formyjob`** |
| App label | `TUNTAS` | **`FormyJob`** |

The target application ID creates a separate installation. It is not an in-place update of TUNTAS.
No private TUNTAS data transfers automatically.

## 4. Source package inventory

The main source tree contains 113 Java files in 21 packages:

| Area | Files |
|---|---:|
| Root application and activity | 2 |
| Core common, network, security, UI | 12 |
| Local Room database, DAOs, entities | 14 |
| Remote API and DTOs | 32 |
| Repositories | 8 |
| Sync | 6 |
| Domain use cases | 3 |
| Feature UI | 36 |
| **Total** | **113** |

The feature packages are `auth`, `dashboard`, `followup`, `matter`, `personnel`, `profile`, `sync`,
`task`, and `workspace`. No Kotlin, Compose, or WebView replacement is present.

## 5. Room schema and migration inventory

| Item | Verified value |
|---|---|
| Database class | `TuntasDatabase` |
| Database name | `tuntas_local_cache` |
| Version | `7` |
| Entities | `cached_users`, `cached_workspaces`, `cached_matters`, `cached_tasks`, `cached_follow_ups`, `sync_outbox` |
| DAOs | `UserDao`, `WorkspaceDao`, `MatterDao`, `TaskDao`, `FollowUpDao`, `SyncOutboxDao` |
| Migrations | `MIGRATION_1_2`, `MIGRATION_2_3`, `MIGRATION_3_4`, `MIGRATION_4_5`, `MIGRATION_5_6`, `MIGRATION_6_7` |
| Destructive fallback | **Absent** |
| Schema exports | `1.json`–`7.json` |
| Export path | `android/app/schemas/id.mfahmifauzy.tuntas.data.local.TuntasDatabase/` |
| Version 7 identity | `eb82b6f090f46521fe939f8d78808079` |

The migration tests cover `1 → 2`, `2 → 3`, `3 → 4`, the `4 → 7` chain, missing-route failure, and
DAO/constraint behavior. They exercise migration objects directly and do not depend on
`MigrationTestHelper` schema assets.

## 6. Required tests

R04 must execute, under an authorized test scope:

| Test area | Requirement |
|---|---|
| JVM unit tests | All 33 existing tests executed; the identity assertion updated for the target package |
| Debug build | Successful build with the target application ID and label |
| Room migration tests | 1–7 chain and missing-route safety |
| Room DAO/entity tests | Constraints, transactions, outbox, conflict fields |
| UI instrumentation | Main activity, matter, task, follow-up, registration/personnel |
| Token vault | Session isolation and storage |
| Harness isolation | Managed and physical preflight checks |
| Sync runtime | Outbox, retry, conflict, lease recovery under the gated scope |
| Clean install | Separate package, empty private data, normal login |
| Coexistence | TUNTAS and FormyJob installed together |
| Cache reconstruction | Supported API flows populate the new cache |
| Rollback | Old APK/source restores without TUNTAS data loss |

The 10 lease-recovery tests are excluded by default and require
`-PincludeSyncRuntimeAcceptance=true` plus separate authorization. No test was run for this report.

## 7. M-10 recorded owner decision

The M-10 record is controlling. The following table shows its exact disposition; backup detail and
controlled testing remain separate R04 gates. The detailed record is in
[`../owner-decision/M-10-ANDROID-SEPARATE-INSTALLATION/M-10_OWNER_DECISION_RECORD.md`](../owner-decision/M-10-ANDROID-SEPARATE-INSTALLATION/M-10_OWNER_DECISION_RECORD.md).

| # | Decision | Recommendation | Status |
|---:|---|---|---|
| 1 | Separate FormyJob installation | Approve | **APPROVED — DECIDED** |
| 2 | Coexistence with TUNTAS | Approve | **APPROVED — DECIDED** |
| 3 | No automatic private-data transfer | Approve | **APPROVED — NOT ALLOWED** |
| 4 | Normal backend authentication | Approve | **APPROVED — DECIDED** |
| 5 | Cache reconstruction through API flows | Approve | **APPROVED — DECIDED** |
| 6 | Preserve TUNTAS installation and data | Approve | **APPROVED — REQUIRED** |
| 7 | Room v7 and migrations 1–7 | Approve | **APPROVED — REQUIRED** |
| 8 | Backup and rollback behavior | Approve | **PENDING SEPARATE R04 DETAIL** |
| 9 | Controlled-device testing | Approve | **PENDING SEPARATE R04 AUTHORIZATION** |
| 10 | No account promotion or authorization changes | Approve | **APPROVED — REQUIRED** |

M-10 does not authorize source implementation. A separate R04 authorization is required.

## 8. Data-loss risks

| Risk | Severity | Required control |
|---|---:|---|
| TUNTAS uninstalled or cleared during testing | **Critical** | Preserve TUNTAS; never clear app data |
| FormyJob mistaken for an in-place update | **High** | Separate application ID and explicit clean-install messaging |
| Session tokens expected to transfer | **High** | Normal authentication; no token copy |
| Room version or migration changed during rename | **Critical** | Preserve version 7, migrations 1–7, entities, and no destructive fallback |
| Historical schema exports deleted | **High** | Preserve old export path; add new path only |
| Class/theme rename breaks manifest | **Medium** | Separate optional branding pass; compile and test |
| Gradle property rename breaks builds | **Medium** | Keep old keys as compatibility inputs |
| Harness assertions fail after package rename | **Medium** | Update base ID and harness class |
| Test suite claimed passed without execution | **High** | Record actual command output and artifacts |
| Unapproved icon shipped | **High** | Keep placeholder until M-03 approval |

## 9. Dependencies

| Dependency | Current state |
|---|---|
| M-10 decision | **APPROVED — Option A** |
| R04 implementation authorization | **NOT GRANTED** |
| Test scope authorization | **NOT GRANTED** |
| Controlled device or AVD | Not named for R04 |
| Pre-R04 backup | Not prepared |
| Room schema export handling | Pending approval |
| API environment for runtime tests | Not defined |
| M-03 launcher asset | **OPEN**; placeholder retained |
| Git write scope | **NOT AUTHORIZED** |
| Backend/API/JWT/role changes | **Not required and not authorized** |

## 10. Rollback requirements

- Keep the TUNTAS APK and FormyJob APK separate.
- Do not install FormyJob over the TUNTAS package.
- Do not clear TUNTAS private data.
- Do not delete `tuntas_local_cache`.
- Do not change Room version or migrations during rollback.
- Restore the old source revision through a reviewed revert or backup.
- Keep backend, PostgreSQL, JWT, roles, and synchronization configuration unchanged.
- Record failed evidence without rewriting historical reports.

## 11. Readiness assessment

| Area | Readiness | Note |
|---|---|---|
| Native Java/XML architecture | **READY** | No Kotlin or Compose dependency |
| MVVM and layer separation | **READY** | UI, use case, repository, and data sources separated |
| Room v7 baseline | **READY** | Entities, DAOs, migrations, and no destructive fallback |
| Identity rename surface | **READY** | Enumerable and mostly mechanical |
| Test baseline | **PARTIAL** | Tests exist but no R04 execution evidence |
| Separate-installation policy | **DECIDED** | M-10 approved; no automatic private-data transfer |
| Implementation authorization | **BLOCKED** | Not granted |
| Test authorization | **BLOCKED** | Not granted |
| Launcher asset | **BLOCKED FOR RELEASE** | M-03 open; placeholder only |
| Runtime environment | **NOT DEFINED** | Device/AVD and API environment need approval |
| Git/publication | **NOT AUTHORIZED** | No writes or publication |

## 12. Operations not performed

- No Android source, Gradle, manifest, resource, package, namespace, label, Room, migration, or test
  file was modified.
- No package tree was moved.
- No build, unit test, instrumentation test, installation, or device operation was run.
- No Android data was cleared, copied, or transferred.
- No backend, PostgreSQL, Supabase, Alembic, API, JWT, role, or synchronization change was made.
- No `.env`, credential, token, or provider secret was read.
- No Git commit, push, pull, branch change, remote addition, or repository rename was made.
- No website, DNS, TLS, hosting, publication, or deployment change was made.
- No dependency or tool was installed.

## 13. Final verdict

**R04 READINESS — OWNER DECISION REQUIRED.**

R04 source implementation is **NOT STARTED**. M-10 is **APPROVED — Option A**. The Android baseline remains
unchanged at `id.mfahmifauzy.tuntas` / `TUNTAS`.

The owner must separately authorize R04 before any implementation step. The decision
checklist is in [`R04_OWNER_DECISION_CHECKLIST.md`](./R04_OWNER_DECISION_CHECKLIST.md). The conditional
sequence is in [`R04_IMPLEMENTATION_PREPARATION_PLAN.md`](./R04_IMPLEMENTATION_PREPARATION_PLAN.md).
