# FormyJob Technical Compatibility

**Status:** INTERNAL CONTRACT — OWNER DECISIONS PARTIALLY RECORDED (2026-12-05)  
**Phase:** R03B-DOCS — Documentation Rebranding Preparation and Closure  
**Authoritative migration reference:** [Phase R02.1 corrected plan](../../../docs/rebranding/PHASE_R02_1_CORRECTED_PLAN.md)

## 1. Purpose

This document records the technical invariants that a FormyJob rebrand must preserve. It is a
compatibility contract for later implementation phases, not authorization to change source,
database objects, authentication behavior, or infrastructure.

The rebrand changes product presentation. It must not change what the application does, what data
means, who is authorized, or how offline synchronization reaches a consistent server state.

## 2. Existing architecture

```text
Android Java/XML UI
  -> ViewModel / use case
  -> Repository
  -> Room local data source or Retrofit API client
  -> FastAPI /api/v1
  -> PostgreSQL
```

| Layer | Existing implementation | Branding boundary |
|---|---|---|
| Android UI | Java, XML, Material Components, MVVM, LiveData | Display strings and assets may change in a later phase; behavior must not |
| Android local data | Room v7, `tuntas_local_cache`, migrations 1–7 | Database name, version, entities, and migration history must remain |
| Android synchronization | Outbox, WorkManager, Retrofit, idempotency, conflict state | Operation and conflict contracts must remain |
| Backend | Python 3.11+, FastAPI, SQLAlchemy 2.x, Pydantic, Alembic | Display metadata may change; behavior and routes must not |
| Database | PostgreSQL, UUID keys, UTC timestamps, revisions | No schema or data rename for branding |
| API | REST/JSON under `/api/v1` | Paths, methods, schemas, errors, and authorization must remain |
| Email | Resend HTTPS or SMTP selected by environment | Delivery logic and OTP purpose separation must remain |
| Providers | Render, Supabase, Resend, GitHub | Credentials and configuration are outside this phase |

## 3. Verified current compatibility values

These values were observed in the repository during R03B and rechecked during R03B-DOCS. They are
recorded so later work can detect accidental drift. This inspection did not run a database migration
or a deployment.

| Item | Observed value | Source |
|---|---|---|
| Android application ID | `id.mfahmifauzy.tuntas` | `android/app/build.gradle.kts` |
| Android namespace | `id.mfahmifauzy.tuntas` | `android/app/build.gradle.kts` |
| Android app label | `TUNTAS` | `android/app/src/main/res/values/strings.xml` |
| Android root project name | `TUNTAS` | `android/settings.gradle.kts` |
| Android API property | `TUNTAS_API_BASE_URL` | `android/app/build.gradle.kts` |
| Room database name | `tuntas_local_cache` | `TuntasDatabase.java` |
| Room version | `7` | `TuntasDatabase.java` |
| Room migration history | 1–7 | Android source and schema history |
| Backend package | `app` | `backend/app/` |
| Backend display default | `FormyJob API` observed | `backend/app/core/config.py` (pre-existing source state) |
| Backend OpenAPI description | FormyJob description observed | `backend/app/main.py` (pre-existing source state) |
| API prefix | `/api/v1` | `backend/app/api/router.py` |
| JWT issuer | `TUNTAS` — retain approved (M-11) | `backend/app/core/config.py` |
| JWT audience | `tuntas-api` — retain approved (M-11) | `backend/app/core/config.py` |
| Alembic head | `c3e4f5a6b7c8` | `backend/alembic/versions/` |
| Alembic revision count | 9 | `backend/alembic/versions/` |
| API version | `0.1.0` | `backend/app/main.py` |

The observed backend display value is recorded, not endorsed or deployed. It predates this
documentation phase; see [`VALIDATION_REPORT.md`](./VALIDATION_REPORT.md) for the scope note.

The Android application identity is the current source value, not the approved target. On 2026-12-05
the owner approved `id.mfahmifauzy.formyjob` and label `FormyJob` as **targets only** (M-09). No
identity change has been applied, and the separate-installation/data policy remains pending (M-10).

## 4. PostgreSQL and Alembic constraints

### 4.1 Schema preservation

- Do not rename, recreate, add, or drop PostgreSQL tables or columns for branding.
- Do not change UUID primary keys, UTC timestamp semantics, foreign keys, indexes, constraints, or
  server defaults for branding.
- Do not create a branding-only Alembic revision.
- Do not run `alembic downgrade` as a branding rollback.
- Do not run a remote migration without the existing backup, connection, starting-revision, and
  explicit-approval gates.

### 4.2 Migration history preservation

- The source graph must continue to report a single head at `c3e4f5a6b7c8` until an unrelated,
  approved feature changes it.
- Existing revision IDs, file names, dependency links, and migration content must not be rewritten
  to hide TUNTAS history.
- A database at an older revision must be upgraded through the normal chain, not through a
  rebrand-specific shortcut.
- A fresh database and an existing database must reach the same schema through the same migrations.

### 4.3 Data preservation

- Existing accounts, workspaces, matters, tasks, follow-ups, activity history, invitations, sync
  operations, conflicts, and idempotency records remain valid.
- PostgreSQL remains authoritative for shared records and authorization.
- Rebranding must not imply a data export, import, re-key, or tenant remapping.

## 5. Room and Android local-state constraints

### 5.1 Non-negotiable local database rules

- Room database name remains `tuntas_local_cache`.
- Room version remains `7`.
- Migrations `MIGRATION_1_2`, `MIGRATION_2_3`, `MIGRATION_3_4`, `MIGRATION_4_5`, `MIGRATION_5_6`,
  and `MIGRATION_6_7` remain present and must not be merged, renumbered, or deleted.
- No `fallbackToDestructiveMigration()` or equivalent destructive fallback may be introduced.
- Existing entities, fields, constraints, and data rules remain unchanged.
- No local database, token vault, sync outbox, conflict record, or preference may be deleted as
  part of branding.
- Historical Room schema exports remain as evidence. A future package rename may add a new export
  path, but it must not replace or rewrite the old history.

### 5.2 Application identity

The target `applicationId` `id.mfahmifauzy.formyjob` is approved as a design target (M-09, 2026-12-05)
but is **not applied**. Changing the application ID from `id.mfahmifauzy.tuntas` has these
consequences:

| Consequence | Implication |
|---|---|
| Separate install identity | Android treats FormyJob as a different app |
| Coexistence | TUNTAS and FormyJob builds can be installed side by side |
| No automatic private-data transfer | Room cache, token vault, outbox, conflict state, and preferences do not move automatically |
| New authentication | The FormyJob installation may require a fresh login |
| Server data continuity | PostgreSQL records remain keyed by account/API identity, not by Android package |
| Rollback | Keep the TUNTAS APK and data intact; do not uninstall or clear it as a rollback shortcut |

### 5.3 Package and class rename risk

Renaming the Java package or `Tuntas*` classes affects:

- manifest class references;
- generated `R` and `BuildConfig` imports;
- Room database class references and schema export paths;
- unit, instrumentation, and migration test packages;
- WorkManager and sync harness references;
- signing/install identity when the application ID also changes.

A package rename must be a dedicated, reviewed Android phase with fresh builds and device tests. It
must not be mixed into a documentation or visual-asset phase.

## 6. API compatibility

The following must remain stable during the initial rebrand:

- `/api/v1` prefix.
- Route paths and HTTP methods.
- Pydantic request and response schemas.
- JSON field names and value vocabularies.
- Status codes and error response shapes.
- Pagination, filtering, sorting, and idempotency behavior.
- Authentication and authorization dependencies.

The proposed domain `api.formyjob.my.id` is a deployment target, not an API contract change. If the
host changes, Android must receive the new base URL through an approved build/configuration change;
the path remains `/api/v1/`.

## 7. JWT and authentication compatibility

The owner approved keeping the current JWT identity on 2026-12-05 (M-11):

- JWT issuer remains `TUNTAS`.
- JWT audience remains `tuntas-api`.
- Do not rotate `JWT_SECRET_KEY` or `OTP_VERIFIER_PEPPER` for branding.
- Do not invalidate access or refresh sessions merely to make the product name consistent.
- Do not change token subject, expiry, type, or refresh-session rotation behavior for branding.
- Do not change OTP purpose separation or challenge-bound verification semantics.
- Do not change login limits, lockout behavior, or client-IP handling as part of a name change.

A future issuer/audience migration is a separate security migration with an explicit token
compatibility or forced re-authentication plan.

## 8. Workspace and authorization invariants

The rebrand must preserve:

- one Personal Workspace per account;
- private Personal Workspace ownership and isolation;
- multiple Team Workspace memberships where authorized;
- exactly one owner and active OWNER membership per Team Workspace;
- OWNER, ADMIN, and MEMBER workspace roles;
- OWNER, MANAGER, SPV, and STAFF organization positions;
- separate global account role, workspace role, organization position, and matter-level access;
- SUPER_ADMIN authorization boundaries and audited break-glass access;
- workspace closure and reopening behavior;
- rejection of cross-workspace references and unauthorized UUID access.

Renaming a role, menu, module, or database table for visual consistency would change an authorization
contract. Do not do it without a separate approved design and migration.

## 9. Offline-first and synchronization invariants

The rebrand must preserve:

- Room as the UI-facing local source of truth.
- PostgreSQL as the authority for shared data, identity, permissions, and server revisions.
- Outbox retention until validated server acknowledgement.
- Stable client operation UUIDs and idempotency records.
- `base_revision` validation and explicit conflict detection.
- Separate sync-operation and conflict-resolution states.
- No silent last-write-wins merge.
- Accept Server, Reapply Local, and Manual resolution semantics.
- Authentication-aware retry and permanent-failure handling.
- Workspace isolation for outbox operations and conflict records.
- No direct PostgreSQL access from Android.

Changing a package name, class name, domain, or visible label must not alter these behaviors.

## 10. Separate-installation and upgrade implications

The approved R02.1 strategy is a separate FormyJob application identity, not an in-place TUNTAS
upgrade. M-09 approves the target identity; M-10 and the R04 preconditions are still pending. The
following rules apply to any later implementation:

1. Keep the old TUNTAS APK and source revision available.
2. Build FormyJob with `id.mfahmifauzy.formyjob` only after approval.
3. Install it as a separate app; do not assume it replaces TUNTAS.
4. Do not claim that TUNTAS local data migrated automatically.
5. Do not clear TUNTAS app data as part of FormyJob testing.
6. Authenticate through the backend and resynchronize cache data through approved API flows.
7. Verify Room version 7 and migrations 1–7 on the FormyJob build.
8. Verify rollback by reinstalling the old TUNTAS build only if its data and sessions remain intact.
9. Do not delete server data to reverse an APK or package problem.

A clean install is acceptable for initial validation only if it is described as a clean install, not
as a migration.

## 11. DO NOT CHANGE DURING BRANDING MIGRATION

The following identifiers and behaviors are explicitly protected. This section is a stop list, not
a suggestion.

### Database and migrations

- PostgreSQL table names.
- PostgreSQL column names.
- PostgreSQL constraints, indexes, and diagnostic names.
- Alembic revision IDs, file names, order, and content.
- Alembic head `c3e4f5a6b7c8` (unless an unrelated approved feature deliberately advances it).
- Existing database data and account/workspace identifiers.

### API and authentication

- `/api/v1` prefix.
- Existing route paths, methods, schemas, status codes, and error formats.
- JWT issuer `TUNTAS`.
- JWT audience `tuntas-api`.
- JWT signing secret and OTP pepper values.
- Refresh-session rotation, logout, and replay behavior.
- OTP purpose separation and verification semantics.
- Client-IP trust behavior and rate-limit contracts.

### Android local state

- Room database name `tuntas_local_cache`.
- Room version `7`.
- Room migrations 1–7.
- Existing Room entities, fields, and data rules.
- Existing schema export history.
- Token vault, outbox, conflict, and preference data.
- No destructive migration fallback.

### Authorization and synchronization

- Personal/Team Workspace tenancy rules.
- OWNER/ADMIN/MEMBER workspace roles.
- OWNER/MANAGER/SPV/STAFF organization positions.
- SUPER_ADMIN and break-glass boundaries.
- Matter-level collaborator access.
- Outbox, idempotency, revision, and conflict resolution behavior.
- Workspace isolation and cross-workspace rejection.

### Runtime and deployment contracts

- Backend package `app` and entry point `app.main:app`.
- Render start command and health path.
- Existing environment variable compatibility names.
- Existing provider-neutral secret names.
- Existing database credentials and secret boundaries.
- Existing backup asset/retention contract until an approved operational migration.
- Legacy root `app/` project boundary.

## 12. Risks of renaming internal identifiers

| Risk | Severity | Why it matters | Control |
|---|---:|---|---|
| PostgreSQL schema drift | Critical | Breaks migrations, data, and API queries | No schema rename; no branding migration |
| Room data loss | Critical | Destructive fallback or database rename can erase local state | Preserve name, version, migrations; no fallback |
| JWT session invalidation | High | Existing clients lose authentication | Preserve issuer/audience and keys |
| Android package confusion | High | Separate install identity and signing implications | Dedicated R04 plan and clean-install test |
| API contract drift | High | Android and integrations break | Preserve paths, schemas, and semantics |
| Authorization regression | Critical | Cross-tenant or private-data exposure | Preserve roles, membership, and tests |
| Sync data corruption | Critical | Duplicate or lost operations, silent overwrite | Preserve idempotency and conflict contracts |
| Environment misconfiguration | High | Service fails to start or loses compatibility | Alias old names before removal; verify provider values |
| Provider/domain cutover failure | Medium | TLS or DNS outage | Stage, verify, retain rollback target |
| Historical evidence loss | Medium | Audit trail becomes misleading | Keep old reports and assets; add new documents |

## 13. Validation expectations for later phases

A later implementation must produce executable evidence, not just a source diff:

| Area | Minimum evidence |
|---|---|
| Backend | Unit suite, full isolated PostgreSQL suite, Alembic current/head check, OpenAPI route/schema comparison |
| Android | JVM suite, Room migration 1–7 tests, clean install, coexistence with TUNTAS, offline/online workflow, conflict resolution |
| Web | Local responsive/accessibility checks and metadata checks before publication |
| Domain | DNS resolution, TLS certificate validation, HTTPS health checks, API authentication |
| Authorization | SUPER_ADMIN, workspace, invitation, and cross-tenant regression tests |
| Sync | Outbox, retry, idempotency, conflict, and reconnect scenarios |
| Secrets | Source and documentation scan; no credential in build output or logs |

R03B-DOCS did not execute these application suites. Its validation is limited to the documentation
package; see [`VALIDATION_REPORT.md`](./VALIDATION_REPORT.md).

## 14. Related documents

- [Product overview](./PRODUCT_OVERVIEW.md)
- [Naming and terminology](./NAMING_AND_TERMINOLOGY.md)
- [Deployment and domain notes](./DEPLOYMENT_AND_DOMAIN_NOTES.md)
- [Owner decision record](./OWNER_DECISION_RECORD.md)
- [Owner approval checklist](./OWNER_APPROVAL_CHECKLIST.md)
- [Tagline options](./TAGLINE_OPTIONS.md)
- [Closure report](../PHASE_R03B_DOCS_CLOSURE_REPORT.md)
- [R02.1 corrected plan](../../../docs/rebranding/PHASE_R02_1_CORRECTED_PLAN.md)
- [Architecture](../../../docs/ARCHITECTURE.md)
- [Synchronization strategy](../../../docs/SYNC_STRATEGY.md)
- [Security guidelines](../../../docs/SECURITY_GUIDELINES.md)
