# M-10 — Android Separate-Installation Owner Decision Record

| Field | Value |
|---|---|
| Project | FormyJob |
| Decision ID | **M-10 — Android local-data and separate-installation policy** |
| Decision | **Option A — APPROVED** |
| Decision status | **APPROVED** |
| Decision date | 2026-12-08 |
| R04 implementation | **NOT AUTHORIZED / NOT STARTED** |
| Document type | Additive owner decision record |

This record records the project owner's explicit M-10 decision. It does not approve R04 source
implementation, testing, publication, or deployment.

## 1. Exact approved owner decision

> M-10 Option A disetujui: FormyJob merupakan instalasi Android terpisah tanpa transfer otomatis data
> privat dari TUNTAS.

The approved scope has the following implications:

1. FormyJob and TUNTAS are separate Android installations with separate application identities.
2. TUNTAS private data must remain preserved.
3. TUNTAS must not be uninstalled, cleared, modified, or instructed to be removed as part of this
   decision.
4. No Tuntas Room database, private application data, token, preference, outbox, conflict state,
   WorkManager state, or other local private data is automatically transferred to FormyJob.
5. FormyJob uses normal authentication against the existing backend.
6. FormyJob local cache is reconstructed through supported API and synchronization flows.
7. Locally stored TUNTAS data that is not available through the backend is not guaranteed to appear
   in FormyJob.
8. This decision does not authorize migration or recovery of TUNTAS-only local data.
9. This decision does not authorize changes to backend, PostgreSQL, Alembic, API contracts,
   authentication, authorization, roles, workspaces, or synchronization behavior.

## 2. Preservation requirements

The following preservation constraints remain mandatory:

- TUNTAS Room database name remains `tuntas_local_cache`.
- TUNTAS Room database version remains `7`.
- Room migrations `MIGRATION_1_2` through `MIGRATION_6_7`, covering migrations 1–7, remain intact.
- No destructive Room migration fallback may be enabled.
- Existing TUNTAS local data and behavior must not be deleted or damaged.
- TUNTAS source is not changed as part of M-10 decision recording.
- The documented FormyJob target remains:
  - Application ID: `id.mfahmifauzy.formyjob`
  - Namespace: `id.mfahmifauzy.formyjob`
  - Java package: `id.mfahmifauzy.formyjob`
  - Application label: `FormyJob`
- Recording M-10 does not apply the target identity to Android source.

## 3. Backend and authorization preservation

No backend or authorization change is approved by M-10. The existing implementation must preserve:

- PostgreSQL schema and data.
- Alembic migration history and source head `c3e4f5a6b7c8`.
- `/api/v1` API routes and current contracts.
- JWT issuer `TUNTAS`.
- JWT audience `tuntas-api`.
- Backend authentication and authorization.
- SUPER_ADMIN and all workspace role rules.
- Personal and Team Workspace permissions.
- Sync outbox, offline queue, synchronization, conflict, and resolution behavior.
- Existing provider credentials and configuration boundaries.

No account promotion or SUPER_ADMIN grant is implied by this decision.

## 4. R04 gate consequences

| Gate | Status after M-10 |
|---|---|
| M-10 owner decision | **APPROVED — Option A** |
| Separate-installation data policy | **DECIDED** |
| Automatic private-data transfer from TUNTAS | **NOT ALLOWED** |
| TUNTAS data preservation | **REQUIRED** |
| Room v7 preservation | **REQUIRED** |
| Migrations 1–7 preservation | **REQUIRED** |
| Backend and authorization preservation | **REQUIRED** |
| R04 readiness review dependent on M-10 | **MAY BE UPDATED** |
| R04 source implementation | **NOT AUTHORIZED** |
| R04 implementation start | **BLOCKED — SEPARATE OWNER AUTHORIZATION REQUIRED** |

M-10 resolves the separate-installation policy, but it does not clear every R04 prerequisite. Build,
test, controlled-device, schema-export, backup, launcher, Git, and implementation authorization gates
remain separate and unresolved where the existing R04 documents record them.

## 5. Updated documents

- [`../../roadmap/R04_READINESS_AUDIT.md`](../../roadmap/R04_READINESS_AUDIT.md)
- [`../../roadmap/R04_OWNER_DECISION_CHECKLIST.md`](../../roadmap/R04_OWNER_DECISION_CHECKLIST.md)
- [`../../roadmap/R04_IMPLEMENTATION_PREPARATION_PLAN.md`](../../roadmap/R04_IMPLEMENTATION_PREPARATION_PLAN.md)
- [`../../roadmap/R04_READINESS_REPORT.md`](../../roadmap/R04_READINESS_REPORT.md)
- [`M-10_OWNER_DECISION_PREPARATION.md`](M-10_OWNER_DECISION_PREPARATION.md)

## 6. Historical documents preserved

The R03C records and QA reports are unchanged. The canonical website, [the release mirror](../../../../github-pages-release/)
and all Android/backend/database source remain unchanged by this decision record.

The M-10 preparation document remains as the pre-decision analysis. This decision record is
additive and is the controlling record for M-10.
