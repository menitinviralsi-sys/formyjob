# IMPLEMENTATION REPORT - TUNTAS PHASE 02B

# POSTGRESQL SCHEMA ENGINEERING

## 1. Final status

**PASS WITH LIMITATIONS**

The approved database design has been converted into a detailed PostgreSQL schema specification, constraint/index strategy, and traceability matrix. No critical ownership or tenant invariant is without a proposed enforcement mechanism.

Limitations are implementation-sensitive technical choices: enum representation, constraint-trigger timing, SQLAlchemy mapping details, and migration/index tuning. No retention duration or evidence/notification scope is invented.

No PostgreSQL database or migration was executed.

## 2. Executive summary

Phase 02B defines the relational schema needed for:

- identity and global role;
- Personal and Team Workspace tenancy;
- controlled membership governance;
- owner consistency;
- matter ownership XOR;
- tasks and follow-ups;
- break-glass Personal Workspace access;
- append-only activity history;
- offline sync operations;
- idempotency and revision tracking;
- delete-versus-update conflicts;
- soft-delete tombstones.

The design separates global role, workspace membership role, workspace scope, and matter-level access.

## 3. Documents read

- `docs/PRODUCT_SPECIFICATION.md`
- `docs/ARCHITECTURE.md`
- `docs/DATABASE_DESIGN.md`
- `docs/DECISION_LOG.md`
- `docs/SECURITY_GUIDELINES.md`
- `docs/SYNC_STRATEGY.md`
- `docs/API_CONTRACT.md`
- `docs/DEVELOPMENT_ROADMAP.md`
- `docs/IMPLEMENTATION_STATUS.md`
- `docs/database/ERD_CONCEPTUAL.md`
- `docs/database/ERD_LOGICAL.md`
- `docs/database/DATA_DICTIONARY.md`
- `docs/reports/PHASE_02A_REPORT.md`
- `docs/reports/PHASE_02A.1_REPORT.md`

The approved D-015 through D-019 decisions were treated as authoritative.

## 4. Files created and modified

Created:

- `docs/database/POSTGRESQL_SCHEMA_DESIGN.md`
- `docs/database/CONSTRAINT_AND_INDEX_DESIGN.md`
- `docs/database/SCHEMA_TRACEABILITY.md`
- `docs/reports/PHASE_02B_REPORT.md`

Modified:

- `docs/DATABASE_DESIGN.md`
- `docs/database/ERD_LOGICAL.md`
- `docs/database/DATA_DICTIONARY.md`
- `docs/DEVELOPMENT_ROADMAP.md`
- `docs/IMPLEMENTATION_STATUS.md`

Historical reports were preserved.

## 5. Tables and responsibilities

| Table | Responsibility |
|---|---|
| users | Account identity, global role, account status |
| personal_workspaces | Private one-to-one user ownership |
| team_workspaces | Independent Team Workspace tenant and owner reference |
| workspace_members | Membership, workspace role, lifecycle and history |
| workspace_admin_scopes | Explicit global-ADMIN scope for Team Workspaces |
| matters | Personal/team matter root and lifecycle |
| matter_collaborators | Matter-specific access independent of workspace role |
| tasks | Checklist and assigned work under a matter |
| follow_ups | Follow-through scheduling/completion under matter/task scope |
| activity_logs | Append-only operational and administrative audit |
| personal_workspace_access_grants | Time-limited break-glass access |
| sync_operations | Offline operation processing and acknowledgement |
| sync_conflicts | Delete-versus-update evidence and resolution |
| idempotency_records | Retry safety and replay result |
| entity_revisions | Server revision history for synchronized entities |

## 6. Important columns and types

Core conventions:

- UUID primary and foreign keys.
- `TIMESTAMPTZ` for UTC server timestamps.
- `BIGINT` revision fields for mutable entities.
- CHECK constraints for status and role values.
- `deleted_at/deleted_by` on operational entities.
- JSONB metadata and conflict payload evidence.
- `operation_id` as client-generated UUID.

The exact use of PostgreSQL enums versus constrained VARCHAR values remains an open implementation choice.

## 7. Primary key and foreign key design

Every main entity has a UUID primary key.

Entity revisions use a composite primary key of `(entity_type, entity_id, revision)`.

Direct foreign keys protect Personal/Team Workspace ownership and matter/task relationships.

Logical cross-type references such as `sync_operations.workspace_id` and `activity_logs.workspace_id` are not represented by a foreign key to a single polymorphic table. Their validity must be enforced by backend transactions and, if needed, triggers.

Cross-table owner/membership and collaborator membership integrity require guarded transactions and likely constraint triggers.

## 8. CHECK, UNIQUE, and partial unique constraints

Important constraints:

- matter XOR exactly-one-workspace CHECK;
- priority/status/role CHECK constraints;
- one Personal Workspace per owner via `UNIQUE(owner_user_id)`;
- one active membership per user/workspace via partial unique index;
- one active OWNER membership per workspace via partial unique index;
- one active break-glass grant per super-admin/workspace/scope where chosen;
- one active matter collaborator per matter/user;
- revoked status metadata checks;
- sync acknowledgement requires result revision and acknowledged timestamp;
- break-glass expiry must be after grant start;
- follow-up task must belong to the same matter via composite FK.

## 9. Index strategy

Indexes are designed for:

- workspace switching;
- active membership lookup;
- scoped global ADMIN lookup;
- matter dashboard and due-date queries;
- task and follow-up status queries;
- activity timeline;
- sync outbox retry;
- conflict lookup;
- break-glass active grant lookup;
- entity revision lookup.

No index is currently proposed solely to improve cardinality or appear comprehensive. Composite and partial indexes match the documented access patterns.

## 10. Owner invariant enforcement design

The safest practical design uses a partial unique index plus transactional enforcement and optional constraint trigger.

Partial unique index:

- one active OWNER membership per `workspace_id`.

Transaction enforcement:

- lock Team Workspace;
- verify creator/transfer actor;
- verify new active member;
- update old membership;
- update new membership;
- update workspace owner;
- increment revisions;
- append audit event;
- commit atomically.

Constraint-trigger or equivalent database guard:

- verifies owner reference matches active OWNER membership;
- rejects orphaned workspace owner changes;
- rejects owner revoke/suspend without transfer or closure;
- validates no duplicate active owner.

A partial index alone is insufficient to synchronize `team_workspaces.owner_user_id` and `workspace_members`.

## 11. Break-glass grant enforcement design

`personal_workspace_access_grants` stores:

- target Personal Workspace;
- authorized SUPER_ADMIN;
- authorizing actor;
- purpose;
- resource scope;
- grant and expiry UTC timestamps;
- revoke data;
- status;
- correlation ID.

Every access must revalidate the active grant, target, scope, actor role, authorizer, time validity, and revocation status.

Grant-only authorization does not permit permanent access. Expiry and revocation are enforced by the backend and grant status.

Audit logs preserve grant creation, access, revocation, and expiry decisions.

## 12. Matter XOR and tenant isolation design

Matter XOR is implemented conceptually with exactly-one-workspace CHECK.

Personal matter additional invariant:

- `owner_user_id` equals Personal Workspace owner.

Team matter additional invariant:

- team workspace only;
- no personal workspace reference.

Task and follow-up tables derive scope through matter FK.

Matter collaborators must belong to the same Team Workspace for team matters.

Cross-workspace references are rejected by transaction or trigger logic.

## 13. Sync state machine

Sync operation states:

- PENDING
- PROCESSING
- ACKNOWLEDGED
- CONFLICTED
- FAILED
- RESOLVED
- BLOCKED

Conflict resolution states:

- PENDING
- PROCESSING
- RESOLVED
- REJECTED

Entity deletion status remains separate.

An unresolved conflict cannot become ACKNOWLEDGED.

Resolution produces `resolved_revision`; after server persistence, the sync operation may transition directly from CONFLICTED to ACKNOWLEDGED. RESOLVED is exclusively a conflict-resolution state.

## 14. Tombstone, revision, and idempotency design

Operational entities use soft delete:

- deleted_at
- deleted_by
- revision increment

Deleted entities become tombstones for synchronization. Audit and conflict evidence are preserved.

Entity revisions are appended and monotonic. The operation base revision and server result revision are recorded separately.

Idempotency uses client operation UUID and canonical request hash.

A repeated operation with the same UUID and same hash returns the original safe result. A hash mismatch for the same operation ID is rejected.

## 15. D-015 to D-019 traceability

Traceability is documented in [SCHEMA_TRACEABILITY.md](../database/SCHEMA_TRACEABILITY.md).

Key mappings:

- D-015: `workspace_members`, `workspace_admin_scopes`, membership status and backend authorization.
- D-016: owner reference, owner membership, partial unique index, trigger/transaction.
- D-017: `personal_workspace_access_grants`, audit and runtime validation.
- D-018: `sync_operations`, `sync_conflicts`, revisions and idempotency.
- D-019: separate global/workspace role columns and explicit owner assignment.

## 16. Validation performed

Validation evidence:

- all designed main entities have primary keys;
- direct foreign key targets were reviewed;
- Matter XOR is documented in schema and constraint design;
- owner consistency uses both partial unique index and cross-table transaction/trigger;
- break-glass grant is time-limited and backend-revalidated;
- global and workspace roles are separate;
- tasks/follow-ups derive scope from matter;
- conflict resolution cannot acknowledge unresolved operations;
- idempotency uniqueness scope is explicit;
- audit records are append-only by design;
- soft delete does not remove conflict or audit evidence.

No PostgreSQL database was available for SQL execution in this phase, and no migration test was claimed.

## 17. Risks and limitations

- PostgreSQL enum versus VARCHAR constraint requires implementation decision.
- Constraint trigger timing must be tested in Phase 02C migration work.
- Polymorphic logical foreign keys require application/trigger validation.
- Owner transfer transaction must be carefully locked and retried.
- Break-glass authorizer policy may require future approval workflow entity.
- Indexes must be validated against real query plans.
- Permanent deletion and retention scheduling remain open.
- Evidence/attachment entities remain deferred.

## 18. Technical decisions requiring approval

- Enum type versus constrained VARCHAR.
- Constraint trigger design and migration order.
- Partial index implementation details.
- Whether entity_revisions table or column-plus-history is the final implementation.
- Idempotency record retention period.
- JSONB payload size and storage policy.
- Workspace closure lifecycle is approved by D-021 and remains required for initial-schema design.
- Audit retention policy.

These are technical or later lifecycle decisions; they do not change D-015 to D-019.

## 19. Confirmation of phase restrictions

The following were not performed:

- PostgreSQL database creation;
- SQL table creation;
- Alembic migration creation;
- SQLAlchemy model creation;
- FastAPI endpoint creation;
- authentication/authorization implementation;
- owner transfer implementation;
- break-glass implementation;
- sync worker implementation;
- Android source modification;
- Room, Retrofit, or WorkManager implementation;
- legacy project move or deletion.

The DDL in this phase is descriptive design only.

## 20. Recommendation for Phase 02C

Phase 02C should be a migration implementation and validation phase only after external audit of this report.

Before Phase 02C:

1. approve enum versus VARCHAR choice;
2. approve constraint-trigger implementation strategy;
3. approve owner-transfer transaction algorithm;
4. approve break-glass grant lifecycle;
5. approve sync conflict state transitions;
6. approve migration and rollback sequence.

No Phase 02C work was started.
