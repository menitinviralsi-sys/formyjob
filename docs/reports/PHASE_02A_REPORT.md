# IMPLEMENTATION REPORT - TUNTAS PHASE 02A

# DATABASE CONCEPTUAL DESIGN: ERD & DATA DICTIONARY

## Decision supersession addendum

This report is historical to the original Phase 02A design audit.

The following items that were written as recommendations or proposed decisions are superseded by the externally approved decisions in Phase 02A.1:

- D-016 is APPROVED for Team Workspace owner/membership invariants.
- D-017 is APPROVED for SUPER_ADMIN Personal Workspace break-glass access.
- D-018 is APPROVED for offline delete-versus-update conflict resolution.
- D-019 is APPROVED for workspace roles `OWNER`, `ADMIN`, `MEMBER` and explicit ownership; workspace creator is not automatically OWNER.

Sections below that describe these items as recommendations reflect their state at the time of Phase 02A and must be read together with D-016 through D-019 and the Phase 02A.1 report.

## 1. Final status

**PASS WITH LIMITATIONS**

The Phase 02A conceptual and logical database design is complete enough for external audit and an eventual Phase 02B implementation plan. The design preserves D-015 and the approved Personal/Team Workspace model. The remaining limitations are explicitly proposed business decisions and unrelated retention policies.

No database or application implementation occurred.

## 2. Documents inspected

- `README.md`
- `AGENTS.md`
- `docs/PRODUCT_SPECIFICATION.md`
- `docs/ARCHITECTURE.md`
- `docs/DATABASE_DESIGN.md`
- `docs/API_CONTRACT.md`
- `docs/SECURITY_GUIDELINES.md`
- `docs/SYNC_STRATEGY.md`
- `docs/DEVELOPMENT_ROADMAP.md`
- `docs/DECISION_LOG.md`
- `docs/IMPLEMENTATION_STATUS.md`
- `docs/reports/PHASE_01_1_REPORT.md`
- `docs/reports/PHASE_01_2_REPORT.md`

## 3. Entity inventory

MVP entities:

- `users`
- `personal_workspaces`
- `team_workspaces`
- `workspace_members`
- `workspace_admin_scopes`
- `matters`
- `matter_collaborators`
- `tasks`
- `follow_ups`
- `activity_logs`
- `sync_operations`
- `idempotency_records`
- `entity_revisions`

Deferred or conditional:

- `user_profiles`
- separate `account_status` table
- `matter_categories` reference table
- separate `matter_status` table
- `task_checklists` separate from tasks
- invitation records
- dedicated SUPER_ADMIN Personal Workspace access grants

## 4. Conceptual ERD summary

The conceptual ERD is at [ERD_CONCEPTUAL.md](../database/ERD_CONCEPTUAL.md).

It defines:

- one-to-one user-to-Personal Workspace ownership;
- many-to-many user-to-Team Workspace membership;
- Team Workspace owner and administrator scopes;
- mutually exclusive personal/team matter ownership;
- matter collaborators;
- tasks and follow-ups owned through matters;
- append-only activity history;
- user/workspace-scoped synchronization operations.

## 5. Logical ERD summary

The logical ERD is at [ERD_LOGICAL.md](../database/ERD_LOGICAL.md).

It recommends PostgreSQL UUID primary keys, UTC `TIMESTAMPTZ` fields, foreign keys, server revisions, soft-delete metadata, membership status, activity logs, sync operations, idempotency records, and entity revision metadata.

## 6. Data Dictionary coverage

[DATA_DICTIONARY.md](../database/DATA_DICTIONARY.md) provides fields, types, nullability, defaults, foreign keys, constraints, indexes, timestamps, soft-delete behavior, tenant scope, ownership, authorization implications, and examples for all MVP tables.

## 7. Workspace role recommendation

Recommended Team Workspace roles:

- `OWNER`
- `ADMIN`
- `MEMBER`

Workspace role is separate from global role.

The recommended model stores:

- `team_workspaces.owner_user_id`;
- an active `workspace_members` row with `workspace_role = OWNER`;
- scoped global ADMIN authority in `workspace_admin_scopes`.

This duplication is justified by direct owner lookup and the membership invariant. Phase 02B must maintain both fields atomically.

## 8. Workspace ownership recommendation

Exactly one owner per Team Workspace is recommended.

Owner transfer must be an atomic operation:

1. assign the new user's active membership role to `OWNER`;
2. update `team_workspaces.owner_user_id`;
3. demote or preserve the previous owner according to approved owner-transfer policy;
4. append an immutable activity event.

Owner revocation or suspension should require an explicit owner-transfer or workspace closure policy.

## 9. SUPER_ADMIN Personal Workspace access recommendation

SUPER_ADMIN should not automatically gain access to private Personal Workspace content.

Exceptional access should require:

- explicit authorized purpose;
- backend support authorization;
- narrow scope;
- audit event recording actor, target, purpose, time, and correlation ID.

A dedicated access-grant table is proposed as conditional. It should not be implemented until external approval.

## 10. Membership lifecycle

Recommended membership states:

- `ACTIVE`
- `SUSPENDED`
- `REVOKED`

Allowed transitions:

- provision -> `ACTIVE`;
- `ACTIVE -> SUSPENDED`;
- `SUSPENDED -> ACTIVE`;
- `ACTIVE -> REVOKED`;
- `SUSPENDED -> REVOKED`.

Status changes must record actor and timestamp. Revocation must not delete personal data or user accounts.

No invitation table is required for MVP.

## 11. Matter ownership strategy

Recommended approach: one `matters` table with:

- nullable `personal_workspace_id`;
- nullable `team_workspace_id`;
- XOR `CHECK` exactly one workspace foreign key is set.

Also enforce that:

- personal matters use the personal workspace owner;
- team matters do not use a personal workspace;
- creator and owner are separate fields;
- team collaborators require team membership;
- personal sharing remains forbidden in MVP.

This approach preserves one matter lifecycle and minimizes duplicate table logic.

## 12. Tenant-isolation strategy

The server must always query through the authenticated identity and tenant scope.

For personal matters:

- require owner identity or approved exceptional SUPER_ADMIN access.

For team matters:

- require active workspace membership;
- require workspace role if an operation is administrative;
- require matter-level permission if the operation is collaborator-restricted.

Tasks, follow-ups, matter collaborators, and activity references must inherit the parent matter's workspace. Cross-workspace joins or writes are prohibited.

## 13. UUID and UTC strategy

Recommended:

- UUID primary and foreign keys;
- PostgreSQL `uuid` representation;
- client-generated UUID for offline creates;
- server validates UUID uniqueness and ownership;
- server-generated UUID as fallback for server-created records;
- `TIMESTAMPTZ` for all UTC timestamps;
- server timestamps as authoritative created/updated/acknowledged values;
- client timestamps retained only as operation metadata;
- monotonically managed `revision` values.

## 14. Soft-delete and retention design

Technical requirements:

- soft-delete fields on operational entities where appropriate;
- `deleted_at` and `deleted_by`;
- tombstones for synchronization;
- server acknowledgement before deleting sync operation records;
- append-only audit history;
- referential integrity compatible with soft deletion;
- permanent deletion only through an approved retention process.

Retention duration is not invented.

## 15. Audit-history design

The `activity_logs` design captures:

- actor;
- workspace scope;
- target entity type and UUID;
- action type;
- prior/result state;
- minimal metadata;
- source;
- correlation/request UUID;
- UTC occurrence time.

Events include workspace creation, membership and role changes, matter/task/follow-up updates, assignment, revocation, and exceptional administrative access.

Audit records are append-only and must not store credentials or sensitive payloads.

## 16. Offline-first data model

Room stores a local projection and a pending sync outbox. PostgreSQL stores authoritative entities and server sync operations.

The design supports:

- client-generated UUID;
- pending operation UUID;
- base revision;
- request hash;
- server status and acknowledgement;
- result revision;
- tombstones;
- retryable and blocked/conflicted states.

Room and PostgreSQL need not use identical schemas.

Delete-versus-update conflict policy is unresolved. The proposed policy is explicit confirmation, with audit preservation and no silent server overwrite.

## 17. Indexing recommendations

Recommended main indexes:

- user email and account status;
- personal workspace owner;
- Team Workspace owner/status;
- active memberships by workspace/user/status/role;
- active global ADMIN scopes;
- matters by personal/team workspace, status, due date, owner;
- tasks by matter, assignee, status, due date;
- follow-ups by matter/task, owner, status, due date;
- activity logs by workspace/time, actor/time, target/time;
- sync operations by user/status/time and workspace/status;
- idempotency operation/user uniqueness;
- entity revision lookup by entity/revision.

Partial unique indexes may enforce active membership uniqueness and exactly-one-active owner membership.

## 18. Proposed business decisions requiring external approval

- D-016: workspace owner and membership invariant.
- D-017: SUPER_ADMIN exceptional Personal Workspace access.
- D-018: delete-versus-update offline conflict policy.
- Workspace role enum and owner-transfer policy.
- Initial membership provisioning mechanism.
- Workspace deletion scope and retention policy.

No proposed decision is marked as an approved implementation fact.

## 19. Open technical decisions

- Exact PostgreSQL enum versus check constraint representation.
- Partial unique constraints for active owner/membership.
- Dedicated SUPER_ADMIN access grants versus audit-only support access.
- Revision granularity and atomic updates.
- Entity revision table versus revision column plus sync operation history.
- Idempotency retention duration.
- Permanent deletion and audit archive policy.
- Matter category representation.

These do not require application implementation in Phase 02A.

## 20. Phase 02B readiness verdict

**READY FOR PLANNED SCHEMA IMPLEMENTATION AFTER EXTERNAL APPROVAL OF PROPOSALS**

Phase 02B may proceed only after external audit approves D-016 through D-018 and the remaining technical decisions relevant to migration design.

Before implementation:

- approve owner uniqueness;
- approve SUPER_ADMIN Personal Workspace access;
- approve conflict resolution;
- confirm retention remains later policy;
- convert the logical model to Alembic migrations;
- add SQLAlchemy 2.x mappings only in Phase 02B.

## 21. Files created or modified

Created:

- `docs/database/ERD_CONCEPTUAL.md`
- `docs/database/ERD_LOGICAL.md`
- `docs/database/DATA_DICTIONARY.md`
- `docs/reports/PHASE_02A_REPORT.md`

Modified:

- `docs/DATABASE_DESIGN.md`
- `docs/ARCHITECTURE.md`
- `docs/API_CONTRACT.md`
- `docs/SECURITY_GUIDELINES.md`
- `docs/DEVELOPMENT_ROADMAP.md`
- `docs/IMPLEMENTATION_STATUS.md`
- `docs/DECISION_LOG.md`

Historical reports were preserved.

## 22. Explicit confirmation

No PostgreSQL database or table was created.

No SQL migration or SQLAlchemy model was created.

No FastAPI endpoint or backend dependency was created.

No authentication or authorization code was created.

No Android source, Room, Retrofit, or WorkManager implementation was changed.

No legacy project was moved or deleted.

## 23. Known limitations

- Workspace role enum names are recommended but not externally approved as final schema enums.
- Global ADMIN scope for workspaces not yet existing may need a separate scoped-policy model.
- SUPER_ADMIN exceptional Personal Workspace access remains proposed.
- Delete-versus-update conflict resolution remains open.
- Retention durations remain open.
- Evidence and approval entities are deferred from this MVP design.
