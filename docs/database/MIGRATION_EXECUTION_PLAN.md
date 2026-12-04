# TUNTAS Migration Execution Plan

This plan is not migration code and must not be executed in this phase.

## 1. Migration dependency order

1. PostgreSQL prerequisite and extension package.
2. Database roles and migration/runtime privilege boundaries.
3. UTC/revision conventions and shared constraints.
4. `users`.
5. `personal_workspaces`.
6. `team_workspaces`.
7. `workspace_members`.
8. `workspace_admin_scopes`.
9. `matters`.
10. `matter_collaborators`.
11. `tasks`.
12. `follow_ups`.
13. `activity_logs`.
14. `personal_workspace_access_grants`.
15. `entity_revisions`.
16. `sync_operations`.
17. `idempotency_records`.
18. `sync_conflicts`.
19. Partial and composite indexes.
20. Deferred constraint triggers and audit triggers.
21. Runtime role grants.
22. Validation data checks.

Reason:

- personal/team workspaces require users;
- membership requires users and team workspaces;
- matters require workspaces and users;
- tasks require matters;
- follow-ups require matters/tasks;
- sync conflicts require sync operations;
- idempotency requires sync operations;
- triggers are last so referenced tables exist.

## 2. Migration grouping

Recommended migration sequence:

### Migration 001 - Prerequisites

- extension checks;
- migration/runtime role creation;
- shared schema conventions.

### Migration 002 - Identity and workspaces

- users;
- personal_workspaces;
- team_workspaces.

### Migration 003 - Membership

- workspace_members;
- workspace_admin_scopes;
- partial unique indexes.

### Migration 004 - Matter core

- matters XOR CHECK;
- matter_collaborators;
- tasks;
- follow-ups/composite FK.

### Migration 005 - Audit and break-glass

- activity_logs;
- append-only trigger;
- personal_workspace_access_grants.

### Migration 006 - Revision and sync

- entity_revisions;
- sync_operations;
- `sync_operations.retry_of_operation_id` self-reference for D-023 retry operations;
- idempotency_records;
- sync_conflicts.

### Migration 007 - Enforcement

- owner deferred triggers;
- tenant/collaborator trigger checks;
- sync acknowledgement guard;
- remaining indexes;
- runtime grants.

## 3. Rollback strategy

Each migration is independently reversible.

Rollback must:

- remove application grants first;
- drop triggers before tables;
- drop indexes with table-safe DDL;
- remove child tables before parents;
- preserve audit and revision evidence;
- never use `DROP TABLE ... CASCADE` as an ordinary rollback.

Recommended rollback order:

1. runtime role grants and trigger protections;
2. sync conflicts/idempotency/entity revisions;
3. break-glass/activity logs;
4. follow-ups/tasks/collaborators/matters;
5. workspace admin scopes/memberships;
6. team/personal workspaces;
7. users;
8. prerequisites/roles.

Audit tables are preserved by the normal rollback unless explicit retention approval exists.

## 4. Deferred constraints

Deferred constraint triggers are introduced after base owner tables exist.

The owner trigger migration must execute in a transaction that can update workspace and membership in one owner transfer operation.

No migration backfill may leave an active Team Workspace temporarily ownerless. Backfill must:

1. lock source data;
2. assign an explicit owner;
3. create an active OWNER membership;
4. set owner reference;
5. write audit/revision history.

## 5. Backfill policy

Backfill is prohibited for automatic creator-as-owner.

If legacy workspace ownership is unknown:

- mark it suspended/pending owner assignment;
- do not infer a user;
- require explicit provisioning;
- preserve original data in audit/backfill metadata.

## 6. Migration verification gates

Before next migration:

- table and FK exist;
- CHECK constraints enforce intended states;
- partial indexes exist;
- owner invariant trigger is active;
- runtime role cannot mutate audit logs;
- sync acknowledgement guard is present;
- no orphan matter/task/follow-up tenant reference exists.

No gate is a database test claim until executed in Phase 02C.

## 7. Finalized implementation contract

- Status values use constrained VARCHAR.
- Revision storage uses mutable revision columns plus append-only entity revision history.
- Owner enforcement uses partial indexes and deferred cross-table triggers.
- Activity logs use role privileges and trigger protection.
- Idempotency uses global operation UUID and replay scope `(operation_id, client_user_id)`.
- JSONB payloads are versioned and secret-free.
- Foreign keys for evidence use RESTRICT/NO ACTION.
- Migration rollback does not use DROP CASCADE for history-bearing evidence.

## 8. Operational policy classification

| Policy | Initial schema | Rationale |
|---|---|---|
| Workspace closure lifecycle | APPROVED AND REQUIRED BEFORE INITIAL SCHEMA | D-021 requires retained data/memberships/audit and backend reopen while owner invariant remains valid |
| Audit/permanent deletion retention | SAFE TO DEFER | Core schema can retain audit without a final duration |
| Break-glass authorizer scope | REQUIRED BEFORE FEATURE IMPLEMENTATION | Grant table may exist, but protected access requires approved scope |
| JSONB fixed size limit | SAFE TO DEFER | No operational measurements justify an arbitrary limit |
| Permanent deletion procedure | REQUIRED BEFORE PERMANENT-DELETION FEATURE | Soft deletion and tombstones are sufficient for initial schema |

Team Workspace closure/reopening is implemented as a status and audit transition without a membership or data deletion migration. A closure migration must preserve owner/membership invariant and existing matter/tombstone records.
