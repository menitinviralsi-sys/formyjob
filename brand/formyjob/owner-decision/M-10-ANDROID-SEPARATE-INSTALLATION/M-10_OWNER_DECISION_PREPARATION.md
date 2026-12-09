# M-10 — Android Separate-Installation Owner Decision Preparation

| Field | Value |
|---|---|
| Project | FormyJob |
| Decision ID | **M-10 — Android local-data and separate-installation policy** |
| Document type | Owner decision preparation — recommendation only |
| Prepared date | 2026-12-08 |
| Current status | **APPROVED — Option A** |
| R04 implementation | **NOT AUTHORIZED / NOT STARTED** |
| Target application ID | `id.mfahmifauzy.formyjob` |
| Current application ID | `id.mfahmifauzy.tuntas` |
| Owner approval recorded in this document | **APPROVED — 2026-12-08** |

This preparation document is now supplemented by the controlling record
[`M-10_OWNER_DECISION_RECORD.md`](M-10_OWNER_DECISION_RECORD.md). The owner decision is recorded
additively; this preparation remains the rationale and consequence analysis.

> This document prepared the owner decision and remains the rationale and consequence analysis.
> M-10 is now recorded as **APPROVED — Option A** in
> [`M-10_OWNER_DECISION_RECORD.md`](M-10_OWNER_DECISION_RECORD.md). The controlling decision record
> does not approve R04 implementation, source changes, testing, or public release.

## 1. Decision summary

The owner must decide how the FormyJob Android application behaves as a **separate installation**
with application ID `id.mfahmifauzy.formyjob`, while preserving the existing TUNTAS installation and
its private data.

The recommended policy is:

**Option A — clean separate installation with no private-data migration.**

Under this recommendation:

- FormyJob is installed as a new, separate Android application.
- TUNTAS remains installed or remains available as a separate old-version artifact.
- FormyJob private data starts empty.
- The user authenticates normally against the existing backend.
- FormyJob reconstructs its cache through supported API and synchronization flows.
- No Room database file, token, preference, outbox, conflict state, or WorkManager data is copied
  from TUNTAS.
- No TUNTAS app data is cleared, modified, or deleted as part of installation, testing, or rollback.
- Room version 7, database name `tuntas_local_cache`, migrations 1–7, entities, and conflict rules
  remain unchanged in source.
- No account is promoted and no authorization behavior changes.

## 2. Verified current facts

These facts come from the read-only R04 audit. They support the decision but do not decide it.

| Fact | Verified current state |
|---|---|
| Android project | Native Java and XML under `android/` |
| Root project name | `TUNTAS` |
| Current application ID | `id.mfahmifauzy.tuntas` |
| Current namespace | `id.mfahmifauzy.tuntas` |
| Current Java package | `id.mfahmifauzy.tuntas` |
| Current app label | `TUNTAS` |
| Target application ID | `id.mfahmifauzy.formyjob` — approved as target only under M-09 |
| Target namespace | `id.mfahmifauzy.formyjob` |
| Target Java package | `id.mfahmifauzy.formyjob` |
| Target label | `FormyJob` |
| Room database name | `tuntas_local_cache` |
| Room version | `7` |
| Room migrations | `MIGRATION_1_2` through `MIGRATION_6_7` |
| Room entities | `cached_users`, `cached_workspaces`, `cached_matters`, `cached_tasks`, `cached_follow_ups`, `sync_outbox` |
| DAOs | Six DAOs |
| Destructive migration fallback | **Absent** |
| Schema exports | Versions 1–7 under the current package path |
| Version 7 schema identity | `eb82b6f090f46521fe939f8d78808079` |
| Token storage | Encrypted preferences file `tuntas_secure_session` |
| Preferences | `tuntas_app_preferences` |
| Sync work prefix | `tuntas-sync-` |
| Harness application ID suffix | `.syncruntimeharness` |
| Android backup | `allowBackup="false"`; database, token, and root excluded from backup and device transfer |
| R04 source changes so far | **None** |

The current launcher icon is a generic Android robot asset, not an approved FormyJob icon. M-03
remains open.

## 3. Why a separate installation has different data behavior

Android scopes private application data by application ID. Changing the application ID from
`id.mfahmifauzy.tuntas` to `id.mfahmifauzy.formyjob` creates a different installed package.

Consequences:

- The FormyJob package cannot automatically read TUNTAS private files.
- The TUNTAS package cannot automatically read FormyJob private files.
- Room data under `tuntas_local_cache` in TUNTAS remains inside the TUNTAS package sandbox.
- The token vault, preferences, sync outbox, conflict state, and WorkManager database remain
  package-private.
- A clean FormyJob install produces an empty local cache until the user authenticates and the app
  synchronizes through supported API flows.
- PostgreSQL data is shared by account and API identity, not by Android application ID. The package
  change does not delete or migrate server-side data.
- No automatic server-side account transfer is implied.

## 4. The ten required decision points

### 4.1 Separate FormyJob installation

| Field | Detail |
|---|---|
| Decision needed | Accept that FormyJob is installed under `id.mfahmifauzy.formyjob`, not as an in-place update of TUNTAS. |
| Recommendation | **APPROVE** the separate installation. |
| Rationale | This is the approved M-09 target and the correct Android behavior for a distinct product identity. An application ID cannot be changed in place while preserving private app data. |
| If not approved | R04 package migration cannot proceed as planned; the target identity would need reconsideration. |
| Owner decision | **APPROVED — Option A** |

### 4.2 Coexistence with the TUNTAS installation

| Field | Detail |
|---|---|
| Decision needed | Accept that TUNTAS and FormyJob may be installed at the same time as two separate apps. |
| Recommendation | **APPROVE** coexistence. |
| Rationale | Separate application IDs allow both apps to remain installed. This supports comparison, rollback, and continued use of the old app during validation. |
| If not approved | The owner would need to define an uninstall or replacement policy, which risks TUNTAS private-data loss and is not recommended. |
| Owner decision | **APPROVED — Option A** |

### 4.3 No automatic transfer of private app data

| Field | Detail |
|---|---|
| Decision needed | Accept that TUNTAS Room data, tokens, preferences, outbox state, conflicts, and WorkManager data do not automatically transfer to FormyJob. |
| Recommendation | **APPROVE** no automatic transfer. |
| Rationale | Automatic cross-package private-data transfer is not provided by Android and would require a separate, explicitly designed export/import feature. Such a feature is outside R04 and would add data-loss and security risk. |
| If not approved | A separate migration feature must be designed, threat-modelled, implemented, tested, and approved before R04 can use it. That is not part of the current plan. |
| Owner decision | **APPROVED — Option A** |

### 4.4 Normal backend authentication for FormyJob

| Field | Detail |
|---|---|
| Decision needed | Accept that FormyJob uses the existing backend authentication flow and does not receive a copied TUNTAS session. |
| Recommendation | **APPROVE** normal authentication. |
| Rationale | Backend identity is account-based. The app should log in, register, or accept an invitation through the existing API. Copying tokens between packages is unsafe and unnecessary. |
| If not approved | The owner would need to define an alternative authentication process, which would change security boundaries and is not recommended. |
| Owner decision | **APPROVED — Option A** |

### 4.5 Cache reconstruction through supported API flows

| Field | Detail |
|---|---|
| Decision needed | Accept that FormyJob rebuilds its local cache after login through supported API and synchronization flows. |
| Recommendation | **APPROVE** cache reconstruction. |
| Rationale | This preserves the existing repository, API, and synchronization architecture. It avoids a private database copy and keeps server-side authorization and revision rules in control. |
| If not approved | The alternative is a local export/import feature, which is outside the approved R04 scope and requires separate design and approval. |
| Owner decision | **APPROVED — Option A** |

### 4.6 Preservation of the original TUNTAS installation and data

| Field | Detail |
|---|---|
| Decision needed | Accept that TUNTAS app data must not be cleared, modified, transferred, or deleted during FormyJob installation, testing, or rollback. |
| Recommendation | **APPROVE** preservation. |
| Rationale | TUNTAS private data may contain the only local copy of cached work. Uninstalling TUNTAS or clearing its data would destroy it. The old installation is the primary rollback path. |
| If not approved | Any destructive action must be separately authorized with a verified backup and a documented restore test. |
| Owner decision | **APPROVED — Option A** |

### 4.7 Room version 7 and migrations 1–7 requirements

| Field | Detail |
|---|---|
| Decision needed | Confirm that Room version 7, database name `tuntas_local_cache`, migrations 1–7, all entities, and all data rules remain unchanged. |
| Recommendation | **APPROVE** preservation. |
| Rationale | The package rename does not require a Room schema change. Changing the version, merging migrations, or enabling destructive fallback would create unnecessary data-loss risk and break historical evidence. |
| If not approved | A separate database change proposal, migration plan, and rollback evidence would be required. |
| Owner decision | **APPROVED — Option A** |

### 4.8 Backup and rollback behavior

| Field | Detail |
|---|---|
| Decision needed | Approve the backup and rollback policy for R04. |
| Recommendation | **APPROVE** source backup plus old-APK retention; no destructive rollback. |
| Rationale | Before R04, archive the accepted TUNTAS source and record hashes. Keep the TUNTAS APK and FormyJob APK separate. If FormyJob fails, restore the old source revision or continue using TUNTAS. Do not clear TUNTAS data, delete `tuntas_local_cache`, change Room version, or run destructive database operations as rollback. |
| If not approved | R04 must not begin without an alternative recovery plan. |
| Owner decision | **APPROVED — separate R04 detail pending** |

### 4.9 Controlled-device testing requirements

| Field | Detail |
|---|---|
| Decision needed | Authorize controlled-device or managed-emulator testing for R04 and define the test scope. |
| Recommendation | **APPROVE** controlled testing on a named device or managed AVD, with builds and tests separately authorized. |
| Rationale | Package, manifest, Room, and sync behavior cannot be accepted from source inspection alone. Required checks include clean install, coexistence, authentication, cache reconstruction, Room migration behavior, sync outbox, conflict handling, and rollback. |
| If not approved | R04 can only produce unverified source changes and cannot claim installation or runtime acceptance. |
| Owner decision | **PENDING — separate R04 test authorization** |

### 4.10 No automatic account promotion or authorization changes

| Field | Detail |
|---|---|
| Decision needed | Confirm that the Android package change does not promote accounts, grant SUPER_ADMIN, change workspace roles, or alter backend authorization. |
| Recommendation | **APPROVE** no account or authorization change. |
| Rationale | Branding and package identity must not affect authorization. Backend role and permission decisions remain server-side. No demo or test account may be promoted automatically. |
| If not approved | A separate security and authorization proposal would be required. It is outside R04. |
| Owner decision | **APPROVED — no promotion or authorization change** |

## 5. Options considered

| Option | Description | Recommendation |
|---|---|---|
| **A — Clean separate installation** | New application ID, empty private data, normal login, cache reconstruction through API flows, TUNTAS preserved | **RECOMMENDED** |
| B — Local export/import feature | Build a one-time export from TUNTAS and import into FormyJob | Not recommended for R04; high complexity, new security surface, separate design required |
| C — Defer package change | Keep `id.mfahmifauzy.tuntas` and postpone FormyJob Android identity | Not recommended; conflicts with approved M-09 target and delays R04 |

Option A is the only option that preserves the approved architecture, avoids new data-transfer
mechanisms, and keeps the existing Room and synchronization rules intact.

## 6. What M-10 does not decide

M-10 does not:

- authorize R04 source implementation, builds, or tests;
- authorize Git commits, pushes, or repository changes;
- authorize publication, deployment, DNS, TLS, hosting, or provider changes;
- approve the final launcher icon or other brand assets under M-03;
- approve trademark or name clearance;
- approve a backend, PostgreSQL, Supabase, Alembic, API, JWT, role, or synchronization change;
- approve account promotion or SUPER_ADMIN provisioning;
- approve production readiness or public release;
- authorize deletion or transfer of TUNTAS private data.

A separate R04 implementation authorization is still required after M-10.

## 7. Impact of the approved M-10 decision

Since M-10 is approved:

- FormyJob is an approved separate-installation policy, not an in-place TUNTAS update.
- Automatic private-data transfer is prohibited.
- TUNTAS private data remains preserved.
- Room v7 and migrations 1–7 remain mandatory preservation constraints.
- R04 source implementation remains **NOT AUTHORIZED** until a separate explicit owner decision.
- The Android application ID, namespace, Java package, and label remain unchanged until R04 is
  separately authorized.
- No package tree, manifest, Gradle, test, or Room schema path change may begin.
- No build or device test may be run under an R04 scope.
- The canonical website remains exactly as accepted.

## 8. Owner decision wording

The exact approved wording is recorded in
[`M-10_OWNER_DECISION_RECORD.md`](M-10_OWNER_DECISION_RECORD.md). This preparation document
does not replace or amend that record.

## 9. Decision record

| Field | Entry |
|---|---|
| M-10 status | **APPROVED — Option A** |
| Owner decision | **RECORDED** |
| Decision date | 2026-12-08 |
| Decision source | Explicit owner decision supplied to this documentation phase |
| R04 implementation authorization | **NOT GRANTED** |
| Agent recommendation | **Option A — clean separate installation, no private-data migration** |

## 10. Related records

- [`../../documentation/OWNER_APPROVAL_CHECKLIST.md`](../../documentation/OWNER_APPROVAL_CHECKLIST.md)
- [`../../PHASE_R03C_2_6_GATE_STATUS.md`](../../PHASE_R03C_2_6_GATE_STATUS.md)
- [`../../roadmap/R04_READINESS_AUDIT.md`](../../roadmap/R04_READINESS_AUDIT.md)
- [`../../roadmap/R04_OWNER_DECISION_CHECKLIST.md`](../../roadmap/R04_OWNER_DECISION_CHECKLIST.md)
- [`../../roadmap/R04_IMPLEMENTATION_PREPARATION_PLAN.md`](../../roadmap/R04_IMPLEMENTATION_PREPARATION_PLAN.md)
- [`../../roadmap/R04_READINESS_REPORT.md`](../../roadmap/R04_READINESS_REPORT.md)
- [`../../../../docs/rebranding/PHASE_R02_1_CORRECTED_PLAN.md`](../../../../docs/rebranding/PHASE_R02_1_CORRECTED_PLAN.md)

## 11. Preparation status

**M-10 APPROVED — OPTION A RECORDED.**

No source change, build, test, installation, data operation, publication, or Git write was performed
in preparing this document.
