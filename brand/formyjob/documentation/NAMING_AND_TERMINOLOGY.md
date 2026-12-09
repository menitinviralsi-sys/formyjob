# FormyJob Naming and Terminology Map

**Status:** INTERNAL DRAFT — OWNER DECISIONS PARTIALLY RECORDED (2026-12-05)  
**Phase:** R03B-DOCS — Documentation Rebranding Preparation and Closure

## 1. Purpose and reading rules

This document maps the previous TUNTAS name to the proposed FormyJob name. It does **not** perform a
rename. It separates product branding from technical identities so that a visual rebrand cannot
accidentally break installed applications, authentication, database history, or API compatibility.

Status labels used below:

| Label | Meaning |
|---|---|
| **CURRENT** | Observed in the repository at the time of this documentation phase |
| **APPROVED** | Approved by the owner on 2026-12-05 for the stated documentation/design scope |
| **APPROVED TARGET** | Approved as a design target only; not applied to source |
| **PROPOSED** | Recommended target, not approved or applied |
| **REVISION REQUIRED** | Not approved; a replacement must be selected or revised |
| **MUST REMAIN** | Compatibility or security identifier that must not change during branding |
| **PENDING** | Requires a separate owner decision and, where applicable, a later migration phase |

The migration authority is the
[R02.1 corrected plan](../../../docs/rebranding/PHASE_R02_1_CORRECTED_PLAN.md). Where this document
and an older plan disagree, R02.1 controls.

## 2. Product and public naming

| Layer | Current value | Proposed value | Status | Notes |
|---|---|---|---|---|
| Product display name | TUNTAS | FormyJob | **APPROVED** (M-01) | Owner approved the name on 2026-12-05; trademark clearance is still pending |
| Previous product name in historical material | TUNTAS | Retain as historical context | MUST REMAIN | Do not rewrite historical reports to imply FormyJob always existed |
| Public tagline | “Every Matter. Followed Through.” | Five alternatives in [`TAGLINE_OPTIONS.md`](./TAGLINE_OPTIONS.md) | **REVISION REQUIRED** (M-04) | No tagline is selected or approved |
| Short product description | TUNTAS case/matter management copy | FormyJob work and business management description | PENDING (M-04/M-05) | See [`PRODUCT_OVERVIEW.md`](./PRODUCT_OVERVIEW.md) |
| Public website title and metadata | TUNTAS landing page | FormyJob title, description, canonical and social metadata | PENDING | R03C or later; no website change in R03B-DOCS |
| Email sender display name | TUNTAS sender text in existing source | `FormyJob <no-reply@verified-domain>` | PENDING (M-16) | Requires verified Resend sender domain and live delivery test |
| Email subjects and body copy | TUNTAS account/invitation text | FormyJob account/invitation text | PENDING (M-16) | Source copy change belongs to a later approved implementation step |
| Visual identity | Concept B — Productivity & Connection | FormyJob logo, icon, favicon, social image | **APPROVED CONCEPT** (M-02/O-01); **ASSET RIGHTS PENDING** (M-03) | Concept approval does not approve every asset or usage right |

## 3. Android application identity

Android identity contains three distinct values. They must not be treated as one rename.

| Identity | Current value | Proposed value | Status | Consequences |
|---|---|---|---|---|
| Application ID | `id.mfahmifauzy.tuntas` | `id.mfahmifauzy.formyjob` | **APPROVED TARGET** (M-09), not applied | Changing it creates a separate installed application; it is not an in-place update |
| Namespace | `id.mfahmifauzy.tuntas` | `id.mfahmifauzy.formyjob` | **APPROVED TARGET** (M-09), not applied | Must match the Java package and generated R/BuildConfig references |
| Java package | `id.mfahmifauzy.tuntas` | `id.mfahmifauzy.formyjob` | **APPROVED TARGET** (M-09), not applied | Requires a coordinated source/test/import migration |
| Launcher label | `TUNTAS` (`app_name`) | `FormyJob` | **APPROVED TARGET** (M-09), not applied | Planned for a later Android phase; current label remains TUNTAS |
| Gradle root project name | `TUNTAS` | `FormyJob` | PENDING | Build metadata only |
| Gradle API property | `TUNTAS_API_BASE_URL` | `FORMYJOB_API_BASE_URL` with a temporary compatibility alias | PENDING | Old name must remain usable until documented removal |
| Gradle production API property | `TUNTAS_PRODUCTION_API_BASE_URL` | `FORMYJOB_PRODUCTION_API_BASE_URL` with alias | PENDING | Release build behavior must remain HTTPS-only |
| Gradle staging flag | `tuntasStagingBuild` | `formyJobStagingBuild` or approved equivalent | PENDING | Build scripts and documentation must migrate together |
| Java class prefix | `TuntasApplication`, `TuntasDatabase`, `TuntasApi`, `TuntasApiClient` | `FormyJob*` equivalents | PENDING | Do not rename classes without a package and migration plan |
| Room database name | `tuntas_local_cache` | Keep `tuntas_local_cache` | MUST REMAIN | Local installed-data compatibility; renaming requires a separate approved local-state migration |
| Room database version | `7` | Keep `7` | MUST REMAIN | No version bump for branding |
| Room migrations | `MIGRATION_1_2` through `MIGRATION_6_7` | Keep 1–7 | MUST REMAIN | No merge, renumber, or destructive fallback |
| Room schema export history | `android/app/schemas/id.mfahmifauzy.tuntas.data.local.TuntasDatabase/` | Preserve historical exports; optionally add a future FormyJob export path | MUST REMAIN (history) | Historical schema evidence must not be deleted or rewritten |
| Secure session preference filename | `tuntas_secure_session.xml` | Keep until a migration exists | MUST REMAIN | Renaming can hide existing session state |

### 3.1 Separate-installation warning

Changing `applicationId` from `id.mfahmifauzy.tuntas` to `id.mfahmifauzy.formyjob` means Android
treats FormyJob as a different application. The consequences are:

- TUNTAS and FormyJob can coexist as separate installations.
- FormyJob does not automatically receive TUNTAS private app data.
- The TUNTAS Room cache, token vault, outbox, conflict state, and preferences remain owned by the
  TUNTAS installation unless a separate migration feature is designed, implemented, and tested.
- Server-side PostgreSQL data is keyed by account and API identity, not by the Android package, so a
  package change does not by itself move or delete server records.
- A clean installation and re-authentication may be required; this must not be represented as
  automatic data migration.

No application ID change is performed in R03B-DOCS. M-09 approves the target only; the current
application ID, namespace, Java package, and label remain unchanged.

## 4. Backend service identity

| Layer | Current value | Proposed value | Status | Notes |
|---|---|---|---|---|
| FastAPI package | `app` | Keep `app` | MUST REMAIN | Render start command and imports depend on `app.main:app` |
| Backend display name default | `FormyJob API` observed in source | `FormyJob API` | CURRENT, deployment unverified | This source value predates R03B-DOCS; R03B-DOCS did not change it |
| OpenAPI description | FormyJob backend description observed in source | FormyJob backend description | CURRENT, deployment unverified | Confirm at deployment time |
| Backend README heading | FormyJob observed | FormyJob | CURRENT | Existing source documentation; not created by R03B-DOCS |
| Python distribution name | `tuntas-backend` | `formyjob-backend` | PENDING | Package metadata only; runtime package `app` stays |
| Backend docstrings | Some TUNTAS references may remain | FormyJob where brand-only | PENDING | Must not alter behavior |
| Backend service name (Render) | `tuntas-api-staging` in deployment documentation | `formyjob-api-staging` or approved equivalent | PENDING | Provider dashboard change; no live service verified |
| Backend environment `APP_NAME` | Existing deployment value unknown | `FormyJob API` if owner approves | PENDING | Do not assume a live environment was updated |

The current source already contains some FormyJob backend display metadata. This documentation phase
records that state but does not claim that it was approved, deployed, or tested as part of
R03B-DOCS.

## 5. Database and migration identifiers

| Identifier | Current value | Rebrand action | Status |
|---|---|---|---|
| PostgreSQL database platform | PostgreSQL | No change | MUST REMAIN |
| Table names | `users`, `personal_workspaces`, `team_workspaces`, `workspace_members`, `matters`, `tasks`, `follow_ups`, `activity_logs`, etc. | No rename | MUST REMAIN |
| Column names | Existing snake_case names | No rename | MUST REMAIN |
| Constraint and diagnostic names | Examples include `TUNTAS_TEAM_OWNER_MISSING` and `TUNTAS_ACTIVITY_LOG_APPEND_ONLY` | No rename during initial branding | MUST REMAIN |
| Alembic revision IDs | Including head `c3e4f5a6b7c8` | No rewrite or renumber | MUST REMAIN |
| Alembic migration files | Nine existing revisions | No edit for branding | MUST REMAIN |
| Test database name | `TUNTAS_TEST` | Keep unless a separate test-environment rename is approved | MUST REMAIN for current test tooling |
| Test database user | `tuntas_test` | Keep unless separately approved | MUST REMAIN for current test tooling |
| Supabase database/project identity | Not recorded in source | Display-name change only if owner approves | PENDING |

A visual rebrand must not create an Alembic migration. No database object is renamed by this
documentation phase.

## 6. API and authentication identifiers

| Identifier | Current value | Rebrand action | Status |
|---|---|---|---|
| API prefix | `/api/v1` | No change | MUST REMAIN |
| Route paths | `/api/v1/auth/*`, `/workspaces/*`, `/matters/*`, `/tasks/*`, `/follow-ups/*`, `/sync/*`, `/registration/*`, `/invitations/*` | No change | MUST REMAIN |
| Request/response schemas | Existing Pydantic schemas | No change for branding | MUST REMAIN |
| HTTP methods and status codes | Existing contract | No change | MUST REMAIN |
| JWT issuer | `TUNTAS` | Keep `TUNTAS` | **APPROVED — KEEP** (M-11); MUST REMAIN |
| JWT audience | `tuntas-api` | Keep `tuntas-api` | **APPROVED — KEEP** (M-11); MUST REMAIN |
| Token claim semantics | Access/refresh session behavior | No change | MUST REMAIN |
| OTP purpose separation | Registration and invitation purposes | No change | MUST REMAIN |
| Error response format | Existing FastAPI contract | No change | MUST REMAIN |

The owner approved keeping the JWT issuer `TUNTAS` and audience `tuntas-api` on 2026-12-05 (M-11).
A future change remains a security and session migration, not a copy edit, and would require a new
explicit owner decision, token compatibility plan, and regression evidence.

## 7. Environment variables and operational names

| Name | Current | Proposed | Status | Reason |
|---|---|---|---|---|
| `APP_NAME` | Product display value | `FormyJob API` if approved | PENDING | Display only; deployment value must be confirmed |
| `JWT_ISSUER` | `TUNTAS` | Keep | **APPROVED — KEEP** (M-11); MUST REMAIN | Existing token compatibility |
| `JWT_AUDIENCE` | `tuntas-api` | Keep | **APPROVED — KEEP** (M-11); MUST REMAIN | Existing token compatibility |
| `TUNTAS_BOOTSTRAP_SUPER_ADMIN_EMAIL` | TUNTAS-prefixed | Keep or add approved alias | MUST REMAIN until alias exists | Provisioning interface |
| `TUNTAS_BOOTSTRAP_SUPER_ADMIN_PASSWORD` | TUNTAS-prefixed | Keep or add approved alias | MUST REMAIN until alias exists | Provisioning interface; value never in source |
| `TUNTAS_TEST_DATABASE_URL` | TUNTAS-prefixed | Keep for current test tooling or migrate with alias | MUST REMAIN for now | Test isolation contract |
| Backup asset label | `tuntas-staging` | `formyjob-staging` | PENDING | Operational artifact naming; must coordinate with retention and restore filters |
| GitHub Actions secret names | Provider-neutral names such as `SUPABASE_BACKUP_DATABASE_URL` | Keep | MUST REMAIN | Secret migration is separate and risky |
| Render service name | `tuntas-api-staging` in docs | `formyjob-api-staging` | PENDING | Provider dashboard action |
| Backup destination release tag | `db-backups` | Keep | MUST REMAIN | Provider-neutral workflow identifier |

No environment value, secret, or populated `.env` is reproduced in this document.

## 8. Repository, folder, and provider identity

| Item | Current | Proposed | Status | Notes |
|---|---|---|---|---|
| Local project directory | `C:\Project\TUNTAS` | Owner-approved FormyJob path | PENDING | Do not rename the root in this phase |
| Application repository (documented) | `menitinviralsi-sys/tuntas` | Possible FormyJob repository name | PENDING | Remote rename/redirect affects clones and provider linkage |
| Source package directory | `github-source-release/` | Keep until release packaging policy changes | PENDING | Not an application contract |
| Public landing page repository | `menitinviralsi-sys/menitinviralsi-sys.github.io` | Separate decision | PENDING | Do not combine with the application repository |
| Existing public landing page URL | `https://menitinviralsi-sys.github.io/` | `https://app.formyjob.my.id/` target | PENDING | Domain is not verified or deployed |
| Primary root domain | None verified | `formyjob.my.id` | PENDING (M-12) | Ownership/DNS not verified |
| Web target | None verified | `app.formyjob.my.id` | **APPROVED SCOPE — STATIC ONLY** (M-13); hosting/TLS pending (M-12/M-14) | No authenticated web application; no DNS or hosting change |
| API target | None verified | `api.formyjob.my.id` | PENDING (M-14) | Render custom domain/TLS not configured |
| Render service | `tuntas-api-staging` in docs | `formyjob-api-staging` | PENDING | No live service verified |
| Supabase project display name | Not recorded | FormyJob display name if approved | PENDING | Do not change database identity |
| Resend sender domain | Pending verification | Verified FormyJob sender domain | PENDING | Do not send live OTP before verification |

## 9. Terms that must remain unchanged

The following domain and technical terms are **not** brand tokens and must not be replaced with
FormyJob during the rebrand:

- Matter
- Task
- Follow-up / FollowUp
- Personal Workspace
- Team Workspace
- OWNER, MANAGER, SPV, STAFF
- SUPER_ADMIN, ADMIN, MEMBER, PERSONAL
- OWNER, ADMIN, MEMBER workspace roles
- `PENDING`, `IN_PROGRESS`, `COMPLETED`, `CANCELLED`
- `CONFLICTED`, `ACKNOWLEDGED`, `RESOLVED`, `REJECTED`
- `/api/v1`
- `app.main:app`
- `tuntas_local_cache`
- `TUNTAS` JWT issuer and `tuntas-api` JWT audience
- Existing PostgreSQL table, column, constraint, and Alembic revision identifiers
- Existing provider-neutral secret names
- Existing Room version 7 and migrations 1–7

These terms may appear alongside FormyJob copy, but they must not be renamed merely for visual
consistency.

## 10. Terms requiring owner approval

| Term or decision | Status | Why approval is required | Default recommendation |
|---|---|---|---|
| “FormyJob” as the formal product name | **APPROVED** (M-01) | Trademark/availability and public identity | Name approved; trademark clearance still pending |
| Visual concept | **APPROVED** — Concept B (M-02/O-01) | Brand direction | Use as design direction; asset rights under M-03 |
| Tagline and product description | **REVISION REQUIRED** (M-04) | Public positioning and claims | Select from [`TAGLINE_OPTIONS.md`](./TAGLINE_OPTIONS.md); none is final |
| Public terminology | PENDING (M-05) | User-facing consistency | Keep Matter/Task/Follow-up until approved |
| Android application ID `id.mfahmifauzy.formyjob` | **APPROVED TARGET** (M-09) | Creates a separate installation | Policy and migration remain pending (M-10/R04) |
| Java package and class renames | PENDING | High-risk source migration | Defer to R04 with tests |
| Gradle property rename | PENDING | Build scripts and local configuration depend on old names | Add aliases before removal |
| Backend distribution name | PENDING (O-03) | Packaging/release metadata | Low risk; defer to implementation |
| Email sender display name | PENDING (M-16) | User-visible and provider-verified | Change only after domain verification |
| JWT issuer/audience change | **APPROVED — KEEP** (M-11) | Invalidates or rejects existing tokens | Do not change in initial rebrand |
| Database identifier rename | PENDING (MUST NOT CHANGE) | Risks schema/history and data compatibility | Do not change |
| Repository rename | PENDING (M-18) | Affects clones, links, and provider integration | Separate owner decision |
| Render/Supabase/Resend display names | PENDING (M-17) | Provider dashboards and external identity | Separate owner-approved provider step |
| Backup asset label | PENDING (O-04) | Retention and restore workflows depend on names | Coordinate with backup owner |

## 11. Related documents

- [Product overview](./PRODUCT_OVERVIEW.md)
- [Technical compatibility](./TECHNICAL_COMPATIBILITY.md)
- [Deployment and domain notes](./DEPLOYMENT_AND_DOMAIN_NOTES.md)
- [Documentation migration map](./DOCUMENTATION_MIGRATION_MAP.md)
- [Owner decision record](./OWNER_DECISION_RECORD.md)
- [Owner approval checklist](./OWNER_APPROVAL_CHECKLIST.md)
- [Tagline options](./TAGLINE_OPTIONS.md)
- [Closure report](../PHASE_R03B_DOCS_CLOSURE_REPORT.md)
- [R02.1 corrected plan](../../../docs/rebranding/PHASE_R02_1_CORRECTED_PLAN.md)
