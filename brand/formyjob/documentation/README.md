# FormyJob Documentation

**Status:** INTERNAL DRAFT — OWNER DECISIONS PARTIALLY RECORDED (2026-12-05)  
**Phase:** R03B-DOCS — Documentation Rebranding Preparation and Closure  
**Prepared:** 2026-12-05

> This directory contains internal product documentation for FormyJob. The product name and the
> Concept B visual direction are owner-approved, but the documentation is not published, the tagline
> is not selected, asset usage rights are not confirmed, and no application, website, domain,
> provider, or deployment has been renamed. The TUNTAS technical context remains in force until a
> later approved implementation phase executes the migration.

## 1. Product introduction

FormyJob is the owner-approved product name for a work and case-management platform used by
individuals and teams to record work, organize tasks, keep follow-ups visible, and preserve activity
history in one workspace.

The product is designed for work that must be followed through rather than merely listed: a matter
is created, broken into tasks, tracked through follow-ups, and retained with an auditable timeline.
The Android client works from a local Room cache and synchronizes accepted changes with a FastAPI
backend and PostgreSQL database when connectivity is available.

The product name and Concept B — Productivity & Connection — were approved on 2026-12-05. The
tagline, final logo/icon usage rights, public terminology, and documentation publication remain
pending. See [`OWNER_DECISION_RECORD.md`](./OWNER_DECISION_RECORD.md).

## 2. Product purpose

FormyJob addresses a practical operational problem: work is often lost between a request, its
execution, and the follow-up that proves it was completed. The intended product keeps those pieces
connected:

- a **Matter** provides the case or work context;
- **Tasks** divide the matter into executable steps;
- **Follow-ups** keep promised or scheduled actions visible;
- **Activity history** records what changed and who changed it;
- **Personal and Team Workspaces** keep private work separate from shared work;
- **Offline-first behavior** allows work to continue when the network is unavailable.

## 3. Target users

| User category | Need addressed | Relevant workspace |
|---|---|---|
| Individuals | Keep personal work, tasks, and follow-ups in one private place | Personal Workspace |
| Small teams | Coordinate shared matters without losing ownership or history | Team Workspace |
| Team owners and managers | Assign work, follow progress, and retain accountability | Team Workspace with OWNER, MANAGER, SPV, or STAFF position |
| Administrators | Manage membership and workspace scope with backend authorization | Team Workspace administration |
| Organizations | Use a consistent work-record structure across teams | Multiple Team Workspaces |

The role and permission model is a product design topic, not a guarantee of a commercial plan or
customer segment. No pricing, subscription, or service-level commitment is defined here.

## 4. Confirmed high-level capabilities

The following capabilities are supported by existing repository documentation and source
inspection. They were **not re-tested end-to-end in R03B-DOCS**; the status evidence remains in
[`docs/IMPLEMENTATION_STATUS.md`](../../../docs/IMPLEMENTATION_STATUS.md).

| Capability | Source-level status | Notes |
|---|---|---|
| Account authentication and refresh sessions | Implemented | Email/password login, access and refresh tokens, logout, session rotation |
| Personal Workspace | Implemented | Every account has a private workspace context |
| Team Workspace and membership administration | Implemented | OWNER, ADMIN, and MEMBER workspace roles; owner invariants |
| Organization positions | Implemented | OWNER → MANAGER → SPV → STAFF hierarchy with server-derived permissions |
| Public registration with OTP | Implemented | Email OTP request and verification; live provider delivery not verified |
| Invitations | Implemented | Purpose-bound OTP and invitation acceptance flow |
| Matter lifecycle | Implemented | Create, read, update, soft delete, restore, timeline, revision checks |
| Task management | Implemented | Matter-scoped tasks, assignment rules, status, soft delete/restore |
| Follow-up management | Implemented | Matter-scoped follow-ups, status, rescheduling, overdue filtering |
| Activity history | Implemented | Append-only operational timeline |
| Offline outbox and synchronization | In progress | Room outbox, WorkManager replay, conflict records and resolution |
| Sync conflict resolution | Implemented | Accept Server, Reapply Local, and Manual actions with authorization |
| Android Java/XML client | Implemented with limitations | JVM tests pass; full physical offline/online workflow remains unverified |
| Email delivery through Resend or SMTP | Implemented at source level | Live sender-domain verification and delivery are not established |
| Evidence, formal approval, notifications, analytics, AdMob | Not implemented or planned | Do not present these as completed features |

## 5. High-level architecture

```text
Android client (Java / XML / MVVM)
  Room local cache and sync outbox
  Retrofit API client
  WorkManager synchronization
        |
        | HTTPS JSON under /api/v1
        v
FastAPI backend (Python)
  Routers, schemas, services, repositories, models
  Authentication and backend authorization
        |
        v
PostgreSQL (SQLAlchemy 2.x / Alembic)
```

Key boundaries:

- Room is the Android UI-facing local source of truth.
- PostgreSQL is authoritative for identity, authorization, shared records, and synchronization.
- Android never connects directly to PostgreSQL.
- Offline mutations remain in the outbox until the server acknowledges them.
- The backend revalidates identity, workspace scope, membership, and matter permission on every
  protected operation.

## 6. Technology overview

| Area | Technology | Status in this phase |
|---|---|---|
| Android | Java, XML, Material Components, MVVM, LiveData, Room, Retrofit/OkHttp, WorkManager | Existing source; no changes |
| Backend | Python 3.11+, FastAPI, SQLAlchemy 2.x, Pydantic 2, Alembic | Existing source; no changes |
| Database | PostgreSQL, UUID keys, UTC timestamps, migrations | Schema unchanged; no migration in R03B-DOCS |
| API | REST under `/api/v1` | Contract preserved |
| Email | Resend HTTPS or SMTP, selected by environment | Sender branding not deployed |
| Brand | FormyJob name and Concept B approved; assets and tagline not final | Asset usage rights and tagline pending |

## 7. Current rebranding status

| Item | Status |
|---|---|
| R01 repository audit | Complete, read-only |
| R02 migration plan | Complete, planning-only |
| R02.1 corrected plan | Complete, authoritative for migration constraints |
| R03A brand assets | Concept B approved as visual direction; final asset use and rights pending M-03 |
| R03B-DOCS documentation package | Owner decisions recorded; internal drafts; publication pending M-06 |
| Product name | **APPROVED** — FormyJob (M-01, 2026-12-05) |
| Visual concept | **APPROVED** — Concept B (M-02 / O-01, 2026-12-05) |
| Tagline | **REVISION REQUIRED** — five alternatives pending selection (M-04) |
| Android target identity | **APPROVED AS TARGET ONLY** — not applied (M-09); local-data policy pending M-10 |
| JWT issuer/audience | **APPROVED TO KEEP** — `TUNTAS` / `tuntas-api` (M-11) |
| Web scope | **APPROVED — STATIC LANDING PAGE ONLY** (M-13); DNS/hosting/TLS pending |
| Application source rebranding | Not performed in this phase |
| Android application ID change | Not performed; target only |
| Backend/API behavior change | None in this phase |
| Domain, DNS, TLS, Render, Supabase, Resend changes | None in this phase |
| Production deployment | Not claimed |

The earlier repository document at
[`docs/rebranding/PHASE_R03B_IMPLEMENTATION_REPORT.md`](../../../docs/rebranding/PHASE_R03B_IMPLEMENTATION_REPORT.md)
is retained unchanged as the historical R03B backend-branding record. The phase-identity conflict is
resolved by naming this documentation phase **R03B-DOCS**; the historical report was not edited.

## 8. Documents in this directory

| Document | Purpose |
|---|---|
| [`PRODUCT_OVERVIEW.md`](./PRODUCT_OVERVIEW.md) | Product vision, positioning, workspaces, roles, capabilities, and principles |
| [`NAMING_AND_TERMINOLOGY.md`](./NAMING_AND_TERMINOLOGY.md) | Old and new names mapped by product, Android, backend, database, API, and repository layer |
| [`TECHNICAL_COMPATIBILITY.md`](./TECHNICAL_COMPATIBILITY.md) | Migration constraints and the identifiers that must not change |
| [`DEPLOYMENT_AND_DOMAIN_NOTES.md`](./DEPLOYMENT_AND_DOMAIN_NOTES.md) | Proposed domain and hosting topology, verification gates, and rollback |
| [`DOCUMENTATION_MIGRATION_MAP.md`](./DOCUMENTATION_MIGRATION_MAP.md) | File-by-file documentation migration plan; original files remain unedited |
| [`OWNER_APPROVAL_CHECKLIST.md`](./OWNER_APPROVAL_CHECKLIST.md) | Mandatory and optional owner decisions with current status |
| [`OWNER_DECISION_RECORD.md`](./OWNER_DECISION_RECORD.md) | Decisions recorded on 2026-12-05, technical consequences, and implementation boundaries |
| [`TAGLINE_OPTIONS.md`](./TAGLINE_OPTIONS.md) | Five tagline alternatives, all pending owner selection |
| [`VALIDATION_REPORT.md`](./VALIDATION_REPORT.md) | Actual checks performed on this documentation package |
| [`../PHASE_R03B_DOCS_IMPLEMENTATION_REPORT.md`](../PHASE_R03B_DOCS_IMPLEMENTATION_REPORT.md) | R03B-DOCS preparation implementation report |
| [`../PHASE_R03B_DOCS_CLOSURE_REPORT.md`](../PHASE_R03B_DOCS_CLOSURE_REPORT.md) | R03B-DOCS closure report and final verdict |

## 9. Related source documents

- [Phase R01 audit](../../../docs/rebranding/PHASE_R01_AUDIT_REPORT.md)
- [Phase R02 migration plan](../../../docs/rebranding/PHASE_R02_MIGRATION_PLAN.md)
- [Phase R02.1 corrected plan](../../../docs/rebranding/PHASE_R02_1_CORRECTED_PLAN.md)
- [Phase R03A brand implementation report](../PHASE_R03A_IMPLEMENTATION_REPORT.md)
- [Brand guidelines](../BRAND_GUIDELINES.md)
- [Brand decisions](../BRAND_DECISIONS.md)
- [Brand asset manifest](../BRAND_ASSET_MANIFEST.md)
- [Architecture](../../../docs/ARCHITECTURE.md)
- [API contract](../../../docs/API_CONTRACT.md)
- [Database design](../../../docs/DATABASE_DESIGN.md)
- [Security guidelines](../../../docs/SECURITY_GUIDELINES.md)
- [Synchronization strategy](../../../docs/SYNC_STRATEGY.md)
- [Deployment readiness](../../../docs/deployment/DEPLOYMENT_READINESS.md)

## 10. Approval boundary

The recorded owner decisions do not authorize:

- copying proposed assets into Android, web, or backend source;
- changing the Android application ID, namespace, Java package, or app label;
- renaming backend modules, database objects, environment variables, or API routes;
- changing JWT issuer, audience, secrets, or authentication behavior;
- creating DNS records, choosing a host, or configuring a custom domain;
- changing Render, Supabase, Resend, GitHub, or hosting settings;
- publishing this documentation or replacing canonical documents;
- committing or pushing the documentation;
- describing FormyJob as deployed or publicly available.

Those actions require the remaining decisions recorded in
[`OWNER_APPROVAL_CHECKLIST.md`](./OWNER_APPROVAL_CHECKLIST.md).
