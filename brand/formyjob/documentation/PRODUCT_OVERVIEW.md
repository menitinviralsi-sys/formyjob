# FormyJob Product Overview

**Status:** INTERNAL DRAFT — OWNER DECISIONS PARTIALLY RECORDED (2026-12-05)  
**Phase:** R03B-DOCS — Documentation Rebranding Preparation and Closure  
**Product name:** FormyJob (APPROVED 2026-12-05)  
**Visual direction:** Concept B — Productivity & Connection (APPROVED 2026-12-05; asset rights pending)  
**Previous product display name:** TUNTAS

## 1. Document purpose

This overview describes the product represented by the owner-approved FormyJob name. It separates
capabilities that exist in the repository from capabilities that are planned or only proposed, so
that branding work does not imply that unimplemented features are available.

The evidence basis is the existing project documentation and source tree, especially
[`docs/PRODUCT_SPECIFICATION.md`](../../../docs/PRODUCT_SPECIFICATION.md),
[`docs/ARCHITECTURE.md`](../../../docs/ARCHITECTURE.md),
[`docs/API_CONTRACT.md`](../../../docs/API_CONTRACT.md), and
[`docs/IMPLEMENTATION_STATUS.md`](../../../docs/IMPLEMENTATION_STATUS.md). R03B-DOCS did not rerun the
application test suites; see [`VALIDATION_REPORT.md`](./VALIDATION_REPORT.md) for the checks that
were actually performed.

## 2. Product vision

FormyJob is intended to be a dependable place to organize work and prove that it was followed
through. The product vision is:

> A work and case-management platform where individuals and teams can record a matter, execute its
> tasks, keep follow-ups visible, and preserve a trustworthy activity history — even when the
> network is unreliable.

The vision emphasizes continuity and accountability rather than raw task volume. It does not imply
a specific commercial model, customer count, release date, or service-level agreement.

## 3. Product positioning

FormyJob is positioned as a **case, matter, and follow-through management platform** for individuals
and teams. It is more structured than a personal to-do list because it keeps a matter context,
task execution, follow-up state, and activity history together. It is not an accounting, ERP,
payroll, or general document-management system.

| Positioning question | Proposed answer |
|---|---|
| Primary job | Keep work and follow-up from being lost between request and completion |
| Primary units | Matter, Task, Follow-up, Activity history |
| Primary contexts | Personal Workspace and Team Workspace |
| Primary differentiator | Offline-first Android client with server-authoritative authorization and synchronization |
| Primary users | Individuals, operational teams, team owners, managers, supervisors, and staff |
| Not positioned as | Accounting, ERP, payroll, chat, or a generic file drive |

This positioning is consistent with the existing product specification. It is not a new feature
commitment.

## 4. Personal Workspace

Every account has one private Personal Workspace context. Personal matters belong to that workspace
and its owner.

Key principles:

- Personal matters are private by default.
- Joining or switching a Team Workspace never removes access to the Personal Workspace.
- Team membership does not expose personal matters to the team.
- A Personal Workspace is not a Team Workspace with a different label; it has a distinct ownership
  and tenancy model.
- Break-glass access to private Personal Workspace content is not implicit, including for
  SUPER_ADMIN. Any exceptional access requires an explicit, time-limited, audited grant under the
  approved security design.

The FormyJob name does not change these rules.

## 5. Team Workspace

A Team Workspace is a shared tenant for team matters and membership.

Key principles:

- A Team Workspace has exactly one owner and an active OWNER membership invariant.
- Workspace roles are OWNER, ADMIN, and MEMBER.
- Organization positions are OWNER, MANAGER, SPV, and STAFF; they are separate from the global
  account role and from the workspace membership role.
- Team matters belong to exactly one Team Workspace.
- Workspace membership alone does not grant access to every matter; matter-level authorization is
  also required.
- Suspended or revoked membership removes team access without deleting the user's Personal
  Workspace or personal matters.
- A CLOSED workspace retains its data and audit history but rejects new operational mutations.
- Workspace UUIDs are tenant context, never authorization credentials.

## 6. User roles and authorization concepts

The product separates several authorization inputs that must not be conflated:

| Concept | Examples | What it controls |
|---|---|---|
| Global account role | SUPER_ADMIN, ADMIN, MEMBER, PERSONAL | Platform-level capabilities and administrative scope |
| Workspace membership role | OWNER, ADMIN, MEMBER | Administration of a specific Team Workspace |
| Organization position | OWNER, MANAGER, SPV, STAFF | Invitation and reporting relationships inside a workspace |
| Matter-level access | Owner, collaborator, viewer/editor rights | Access to a specific matter and its tasks/follow-ups |
| Break-glass grant | Explicit, time-limited Personal Workspace access | Exceptional SUPER_ADMIN support access, audited and narrow |

Backend authorization is authoritative. Android menu visibility and local role labels are
presentation aids and are not security controls.

The rebrand must not change role names, authorization behavior, SUPER_ADMIN provisioning,
or workspace invariants merely to make the product name consistent.

## 7. Main product capabilities

### 7.1 Implemented in the existing source

The following areas are represented in the existing backend and/or Android source and are described
as implemented in project documentation. They are listed here as product capabilities, not as a
fresh R03B-DOCS test result.

| Capability | Product behavior | Evidence boundary |
|---|---|---|
| Authentication | Email/password login, access and refresh tokens, session rotation, logout | Existing source and tests; live deployment not verified |
| Personal Workspace | Private matter context for each account | Existing source and tests |
| Team Workspace | Shared workspace, membership administration, ownership invariants | Existing source and tests |
| Organization hierarchy | OWNER → MANAGER → SPV → STAFF positions and invitation permissions | Existing source and tests |
| Registration | Email OTP request and verification; account creation | Existing source and tests; live email not verified |
| Invitations | Purpose-bound OTP, invitation listing, acceptance, membership creation | Existing source and tests; live email not verified |
| Matter management | Create, read, update, soft delete, restore, timeline, revision conflict handling | Existing source and tests |
| Task management | Matter-scoped tasks, assignee rules, status, soft delete/restore | Existing source and tests |
| Follow-up management | Matter-scoped follow-ups, status, rescheduling, overdue views | Existing source and tests |
| Activity history | Append-only operational timeline | Existing source and tests |
| Offline cache | Room v7 local cache for user, workspace, matter, task, follow-up, and outbox data | Existing source; full physical workflow not verified |
| Synchronization | Outbox, WorkManager replay, idempotency, conflict records, explicit resolution | In progress; concurrency and full offline/online E2E remain unverified |
| Email sender abstraction | Resend HTTPS or SMTP selected by configuration | Source-level; verified sender domain and live delivery not established |

### 7.2 Planned, partial, or deferred

These items must not be advertised as completed in FormyJob branding:

| Capability | Status | Constraint |
|---|---|---|
| Full offline/online synchronization proof | In progress | Physical-device WorkManager concurrency and full E2E remain unverified |
| Evidence and attachments | Planned / Phase 2 | Storage, malware, quota, and retention policies are not finalized |
| Formal review and approval workflow | Planned / Phase 2 | Review states are reserved in the product model but not delivered as a complete feature |
| Notifications and reminders | Planned / Phase 2 | No complete delivery infrastructure |
| Analytics and reports | Planned / Phase 2 | No completed reporting surface |
| System settings administration | Future | Not implemented |
| AdMob App Open Ads | Not started | Requires separate approval; no SDK integration is authorized by branding work |
| Public web application | Not established | The repository contains a static landing page, not a deployed authenticated web client |
| Custom domains and production hosting | Not verified | `formyjob.my.id`, `app.formyjob.my.id`, and `api.formyjob.my.id` are targets only |

## 8. Offline-first principles

The Android client follows a local-first model:

1. Read data from Room for the UI.
2. Apply supported mutations locally and enqueue them in the sync outbox.
3. Keep the operation visible as pending until the server acknowledges it.
4. Use WorkManager to replay operations with authentication and retry handling.
5. Detect revision and permission conflicts; never silently overwrite server state.
6. Retain the original conflicting operation as history.
7. Require explicit resolution for conflicts.
8. Revalidate identity, workspace membership, and matter permission on the server.

The rebrand must not simplify, bypass, or rename these behavioral contracts.

## 9. Cloud synchronization

PostgreSQL is authoritative for shared and protected data. The API is the only path from Android to
the server database.

| Concern | Current design |
|---|---|
| Operation identity | Stable client operation UUID and idempotency record |
| Revision control | Server revisions and `base_revision` checks |
| Conflict states | Sync operation state separate from conflict resolution state |
| Resolution actions | Accept Server, Reapply Local, and Manual (where allowed) |
| Retry | Capped backoff with authentication-aware behavior |
| Outbox removal | Only after validated server acknowledgement |
| Cross-workspace movement | Forbidden; operations remain bound to their original scope |

The technical detail is in
[`TECHNICAL_COMPATIBILITY.md`](./TECHNICAL_COMPATIBILITY.md) and
[`docs/SYNC_STRATEGY.md`](../../../docs/SYNC_STRATEGY.md).

## 10. Security and authorization principles

- Authenticate every protected operation; no demo bypass.
- Enforce authorization on the backend for every protected operation.
- Treat the workspace UUID as context, not as a credential.
- Keep personal and team tenancy separate.
- Audit administrative and exceptional access.
- Validate input and return controlled errors.
- Store credentials only in provider secret storage, never in source or documentation.
- Use HTTPS for deployed clients and APIs.
- Keep JWT issuer `TUNTAS` and audience `tuntas-api` unchanged during the initial rebrand.
- Do not expose OTP values, passwords, tokens, database URLs, or API keys in logs, documentation, or
  UI.
- Do not claim security verification from a source inspection alone.

## 11. Branding implications

The name change affects product presentation, not the product's data model. The owner decisions of
2026-12-05 changed the approval state as follows:

| Decision area | Status after 2026-12-05 |
|---|---|
| Product name | FormyJob approved (M-01) |
| Visual direction | Concept B approved (M-02 / O-01); final asset usage rights pending (M-03) |
| Tagline and public copy | Revision required (M-04); five options pending selection; public terminology pending (M-05) |
| Android application identity | Target approved (M-09), not applied; clean-install/data policy pending (M-10) |
| Backend display metadata and email copy | Display metadata unchanged; email sender pending (M-16) |
| JWT issuer and audience | Approved to keep `TUNTAS` / `tuntas-api` (M-11) |
| Web scope | Static landing page only approved (M-13); DNS and hosting pending (M-12, M-14) |
| Repository and provider display names | Pending (M-17, M-18) |
| Historical report and evidence handling | General policy pending (M-07); the R03B/R03B-DOCS separation is resolved (M-08) |

Approval of the name and visual direction does not authorize implementation. The current application
source, website, backend, database, domains, and providers remain unchanged. See
[`OWNER_DECISION_RECORD.md`](./OWNER_DECISION_RECORD.md) and
[`OWNER_APPROVAL_CHECKLIST.md`](./OWNER_APPROVAL_CHECKLIST.md).

## 12. Related documents

- [Documentation package introduction](./README.md)
- [Naming and terminology](./NAMING_AND_TERMINOLOGY.md)
- [Technical compatibility](./TECHNICAL_COMPATIBILITY.md)
- [Deployment and domain notes](./DEPLOYMENT_AND_DOMAIN_NOTES.md)
- [Documentation migration map](./DOCUMENTATION_MIGRATION_MAP.md)
- [Owner decision record](./OWNER_DECISION_RECORD.md)
- [Owner approval checklist](./OWNER_APPROVAL_CHECKLIST.md)
- [Tagline options](./TAGLINE_OPTIONS.md)
- [R02.1 corrected migration plan](../../../docs/rebranding/PHASE_R02_1_CORRECTED_PLAN.md)
