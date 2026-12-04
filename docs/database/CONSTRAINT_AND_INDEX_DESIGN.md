# TUNTAS Constraint and Index Design

## 1. Primary and foreign key strategy

Every proposed table has a UUID primary key or a composite revision primary key where append history requires it.

Foreign keys:

- `personal_workspaces.owner_user_id -> users.id`
- `team_workspaces.owner_user_id -> users.id`
- `workspace_members.workspace_id -> team_workspaces.id`
- `workspace_members.user_id -> users.id`
- `workspace_admin_scopes.admin_user_id -> users.id`
- `workspace_admin_scopes.team_workspace_id -> team_workspaces.id`
- `matters.owner_user_id -> users.id`
- `matters.creator_user_id -> users.id`
- `matters.personal_workspace_id -> personal_workspaces.id`
- `matters.team_workspace_id -> team_workspaces.id`
- `matter_collaborators.matter_id -> matters.id`
- `matter_collaborators.user_id -> users.id`
- `tasks.matter_id -> matters.id`
- `follow_ups.matter_id -> matters.id`
- `follow_ups.task_id -> tasks.id`
- `activity_logs.actor_user_id -> users.id`
- `personal_workspace_access_grants.personal_workspace_id -> personal_workspaces.id`
- `personal_workspace_access_grants.authorized_super_admin_user_id -> users.id`
- `personal_workspace_access_grants.authorizing_user_id -> users.id`
- `sync_operations.client_user_id -> users.id`
- `sync_conflicts.operation_id -> sync_operations.operation_id`
- `idempotency_records.operation_id -> sync_operations.operation_id`
- `entity_revisions.operation_id -> sync_operations.operation_id`
- `entity_revisions.actor_user_id -> users.id`

Polymorphic `workspace_id`, `target_entity_id`, `entity_id`, and `sync workspace_id` references are logical references, not single PostgreSQL foreign keys, because an MVP operation or event may target one of multiple entity types/workspace types.

They must be validated by service transactions and constrained by tenant-aware schema design. Logical references must never permit cross-workspace writes.

## 2. Matter XOR constraint

The primary matter constraint is:

```text
(personal_workspace_id IS NOT NULL AND team_workspace_id IS NULL)
OR
(personal_workspace_id IS NULL AND team_workspace_id IS NOT NULL)
```

This is a direct PostgreSQL `CHECK` and prevents both-null/both-set states.

Additional cross-table rules require a transaction trigger:

- personal matter: `matters.owner_user_id` equals `personal_workspaces.owner_user_id`;
- personal matter: no team membership is sufficient to grant data access;
- team matter: `personal_workspace_id` is null;
- task/follow-up/collaborator access derives the matter scope;
- personal sharing collaborator rows are disallowed.

## 3. Follow-up/task composite integrity

`tasks.id` is unique and is also unique with `matter_id`. The follow-up foreign key should use `(task_id, matter_id) -> tasks(id,matter_id)`.

This prevents a follow-up from assigning a task that belongs to another matter.

Recommended task sequence:

```text
UNIQUE (id, matter_id)
FOREIGN KEY (task_id, matter_id) REFERENCES tasks(id, matter_id)
```

## 4. Team owner invariant

Required invariant:

```text
team_workspaces.owner_user_id = workspace_members.user_id
AND workspace_members.workspace_id = team_workspaces.id
AND workspace_members.status = ACTIVE
AND workspace_members.workspace_role = OWNER
AND exactly one active OWNER membership exists for team_workspaces.id
```

One partial unique index enforces exactly one active OWNER membership:

```text
CREATE UNIQUE INDEX ... ON workspace_members(workspace_id)
WHERE status = 'ACTIVE' AND workspace_role = 'OWNER';
```

It does not enforce the owner reference itself. Phase 02B should use one transaction and, if database enforcement is mandatory, a constraint trigger on both tables.

### Why trigger or transaction is required

A foreign key from `team_workspaces.owner_user_id` to `users.id` protects the user reference but cannot inspect the membership table.

A unique index on `workspace_members` protects duplicate active owner rows but cannot update `team_workspaces.owner_user_id`.

A deferred composite constraint cannot hold a membership role/status invariant across two tables without a composite foreign key into membership that introduces circular creation dependencies.

The safest practical design is:

1. create/update workspace and membership in one transaction;
2. use the partial unique index;
3. add a constraint trigger on workspace and membership owner changes;
4. reject final-owner revoke/suspend unless ownership is transferred atomically first; closure retains the active owner;
5. append an owner or membership audit event in the same transaction.

The trigger must run only after or in a valid transaction state and must not create a circular validation error during workspace creation/transfer. Exact trigger timing should be finalized in migration engineering.

### Owner transfer transaction sequence

1. lock workspace row;
2. verify actor can transfer ownership;
3. verify new owner is active member;
4. update old membership OWNER -> ADMIN or MEMBER;
5. update new membership to OWNER;
6. update `team_workspaces.owner_user_id`;
7. increment both revision fields;
8. insert audit event;
9. commit atomically.

No step outside this sequence is accepted as owner transfer.

## 5. Membership constraints

Membership status values:

- ACTIVE
- SUSPENDED
- REVOKED

Valid revocation:

- status REVOKED;
- revoked_at set;
- revoked_by set.

Recommended partial unique index:

```text
CREATE UNIQUE INDEX uq_workspace_members_active_user
ON workspace_members(workspace_id, user_id)
WHERE status = 'ACTIVE';
```

One active membership and no duplicate active membership for the same user/workspace are therefore enforced.

Revocation must not delete the membership record or Personal Workspace.

## 6. Workspace admin scope constraints

Active scope uniqueness:

```text
CREATE UNIQUE INDEX uq_workspace_admin_scope_active
ON workspace_admin_scopes(admin_user_id, team_workspace_id)
WHERE status = 'ACTIVE';
```

Cross-table role validation should verify:

- `admin_user_id` has global role ADMIN or SUPER_ADMIN;
- global SUPER_ADMIN is unrestricted only for Team Workspace operations, not Personal Workspace data;
- global ADMIN has active scope for the target workspace.

The scope table is MVP because D-015 requires ADMIN to remain scoped.

## 7. Break-glass grant constraints

Grant status values:

- ACTIVE
- EXPIRED
- REVOKED

Required CHECKs:

- expiry > grant start;
- revoked status includes revoked_at and revoked_by;
- purpose is non-empty;
- active grant is not in the past or future outside valid start/expiry.

Backend validation on every access must also verify:

- authorized actor UUID;
- authorized global role SUPER_ADMIN;
- authorizer role and purpose;
- target workspace;
- resource scope;
- grant status;
- UTC current time;
- revocation state.

Recommended partial unique index:

```text
CREATE UNIQUE INDEX uq_active_break_glass_grant
ON personal_workspace_access_grants(
    authorized_super_admin_user_id,
    personal_workspace_id,
    resource_scope
)
WHERE status = 'ACTIVE';
```

This reduces duplicate active grants but does not replace backend scope checks.

## 8. Matter collaborator constraints

Active matter collaborator uniqueness:

```text
CREATE UNIQUE INDEX uq_matter_collaborator_active
ON matter_collaborators(matter_id, user_id)
WHERE status = 'ACTIVE';
```

Team matter collaborator invariants:

- matter team_workspace_id is not null;
- collaborator user has active workspace_members row;
- membership workspace_id equals matter.team_workspace_id;
- personal matter collaborator sharing is disallowed.

This can be enforced with a constraint trigger or a guarded service transaction. A simple foreign key cannot inspect membership.

## 9. Task and follow-up integrity

Tasks inherit scope through `matter_id`.

Recommended:

- `UNIQUE(id, matter_id)` on tasks;
- composite foreign key from follow-ups `(task_id, matter_id)` to `tasks(id,matter_id)`;
- follow-up owner must be authorized in the matter scope;
- task assignee must belong to the team matter scope or own the personal matter according to policy.

No task or follow-up should contain an independent team_workspace_id or personal_workspace_id. This prevents cross-workspace mismatch.

## 10. Activity log immutability

Recommended application role permissions:

- INSERT allowed;
- UPDATE denied;
- DELETE denied;

There should be no normal activity log edit/delete service.

Indexes:

- `(workspace_id, occurred_at DESC)`
- `(actor_user_id, occurred_at DESC)`
- `(target_entity_type, target_entity_id, occurred_at DESC)`
- `(correlation_id)`

Workspace_id is logical and may refer to personal or team workspace. It should not be treated as authorization itself.

## 11. Sync operation constraints

`sync_operations.operation_id` is the global operation primary key.

Uniqueness scope:

- one operation ID globally;
- replay scope `(operation_id, client_user_id)`;
- request hash mismatch must be a retry/error, never a duplicate success.

Acknowledgement CHECK:

- result revision is present;
- acknowledged_at is present;
- sync conflict resolution is complete.

Revision must be monotonic:

- operation base_revision <= server revision;
- result_revision > base_revision or > prior server revision for an applied mutation;
- conflict resolution creates a new result_revision.

## 12. Sync conflict constraints

`sync_conflicts.operation_id` is unique.

Resolved conflict:

- resolved_by set;
- resolved_at set;
- resolved_revision set.

An unresolved conflict has resolution_status PENDING or PROCESSING.

Acknowledgement is prohibited until:

- conflict resolution_status = RESOLVED;
- operation status = CONFLICTED while conflict resolution is not RESOLVED;
- resolved_revision is recorded.

REJECTED conflict does not become ACKNOWLEDGED.

## 13. Idempotency constraints

Recommended:

- `idempotency_records.operation_id` primary key;
- `UNIQUE(client_user_id, operation_id)` even if redundant;
- request hash stored for replay validation;
- result status and payload hash stored for exact retry semantics;
- expiry cleanup separate from acknowledged operation history.

The server must not delete an acknowledged operation before client/server retry semantics are safe. Permanent cleanup is retention-policy dependent.

## 14. Soft-delete constraints

Entities with tombstones:

- users
- personal_workspaces
- team_workspaces
- matters
- tasks
- follow_ups

Deletion tombstone metadata must include:

- deleted_at
- deleted_by
- revision increment

These are tombstone fields, not a separate persisted deletion-status column. Restore clears the current tombstone and records a new revision/audit event. Permanent deletion is a separate approved retention operation. The entity deletion lifecycle remains independent of sync operation status.

Audit and conflict records must preserve enough data for resolution and are not deleted as normal operation evidence.

## 15. Recommended composite indexes

Tenant and matter:

- matters `(personal_workspace_id, status, due_at)`
- matters `(team_workspace_id, status, due_at)`
- matters `(owner_user_id, status, due_at)`
- tasks `(matter_id, status, sequence_number)`
- tasks `(assignee_user_id, status, due_at)`
- followups `(matter_id, status, due_at)`
- followups `(owner_user_id, status, due_at)`

Membership and authorization:

- workspace_members `(workspace_id, status, workspace_role)`
- workspace_members `(user_id, status)`
- workspace_admin_scopes `(admin_user_id, status)`
- workspace_admin_scopes `(team_workspace_id, status)`
- matter_collaborators `(matter_id, status, access_role)`
- matter_collaborators `(user_id, status)`

Sync:

- sync_operations `(client_user_id, status, attempted_at)`
- sync_operations `(workspace_id, status)`
- sync_operations `(status, next_attempt_at)` for retry scheduling
- sync_operations `(status, claimed_at)` for processing lease recovery
- sync_operations `(entity_type, entity_id, result_revision)`
- sync_operations `(retry_of_operation_id)`
- idempotency_records `(target_entity_id)`
- idempotency_records `(expires_at)`
- entity_revisions `(entity_type, entity_id, revision DESC)`

Break-glass:

- personal workspace grants `(authorized_super_admin_user_id, personal_workspace_id, status, expires_at)`
- grants `(personal_workspace_id, status, expires_at)`

Activity:

- activity_logs `(workspace_id, occurred_at DESC)`
- activity_logs `(actor_user_id, occurred_at DESC)`
- activity_logs `(target_entity_type, target_entity_id, occurred_at DESC)`
- activity_logs `(correlation_id)`

Indexes are justified by workspace switching, matter lists, overdue follow-ups, authorization lookup, sync retry, audit timelines, and conflict resolution.
