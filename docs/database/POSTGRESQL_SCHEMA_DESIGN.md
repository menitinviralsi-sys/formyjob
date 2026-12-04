# TUNTAS PostgreSQL Schema Design

This document converts the approved conceptual and logical design into proposed PostgreSQL structures. It is design-only and must not be executed until a reviewed Alembic migration is approved.

## 1. PostgreSQL conventions

- Primary and foreign identifiers use `UUID`.
- Mutable server entities use `BIGINT revision NOT NULL DEFAULT 1`.
- UTC timestamps use `TIMESTAMPTZ`.
- Server timestamps are authoritative; client event timestamps are metadata only.
- Soft deletion uses `deleted_at`, `deleted_by`, and a revision transition.
- Deletion lifecycle states are represented by tombstone fields, revision history, and audit events; there is no separate persisted deletion-status column. Restore clears the current tombstone and creates a new revision. Permanent deletion is a separate retention operation, not a row state.
- Enums may use PostgreSQL enum types or constrained VARCHAR values. Phase 02B recommends constrained VARCHAR values for migration evolution, but exact choice must be finalized in schema implementation.
- `gen_random_uuid()` may be used when PostgreSQL exposes it without a separate extension; for offline creates, Android supplies the UUID and PostgreSQL validates uniqueness.
- `created_at` and `server ack` fields are populated by server/database mechanisms. Android never supplies the authoritative server timestamp.

## 2. Core entity list

1. `users`
2. `personal_workspaces`
3. `team_workspaces`
4. `workspace_members`
5. `workspace_admin_scopes`
6. `matters`
7. `matter_collaborators`
8. `tasks`
9. `follow_ups`
10. `activity_logs`
11. `personal_workspace_access_grants`
12. `sync_operations`
13. `sync_conflicts`
14. `idempotency_records`
15. `entity_revisions`

Optional and deferred entities are not proposed for initial tables unless noted.

## 3. users

```sql
-- Design excerpt; do not execute
CREATE TABLE users (
    id UUID PRIMARY KEY,
    email VARCHAR(320) NOT NULL UNIQUE,
    global_role VARCHAR(32) NOT NULL
        CHECK (global_role IN ('SUPER_ADMIN', 'ADMIN', 'MEMBER', 'PERSONAL')),
    account_status VARCHAR(32) NOT NULL DEFAULT 'ACTIVE'
        CHECK (account_status IN ('ACTIVE', 'SUSPENDED', 'DEACTIVATED')),
    last_login_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    revision BIGINT NOT NULL DEFAULT 1 CHECK (revision >= 1),
    deleted_at TIMESTAMPTZ,
    deleted_by UUID REFERENCES users(id)
);
```

Important invariants:

- `deleted_by` must not imply account deletion if the value is null.
- Global role is never a Team Workspace authorization rule.
- Email uniqueness remains a server identity decision.

## 4. personal_workspaces

```sql
CREATE TABLE personal_workspaces (
    id UUID PRIMARY KEY,
    owner_user_id UUID NOT NULL UNIQUE REFERENCES users(id),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    revision BIGINT NOT NULL DEFAULT 1 CHECK (revision >= 1),
    deleted_at TIMESTAMPTZ,
    deleted_by UUID REFERENCES users(id)
);
```

Required constraints:

- `UNIQUE(owner_user_id)` ensures one workspace for a user and one owner for a workspace.
- A Personal Workspace belongs to exactly one owner.
- Deleting or revoking Team membership cannot affect this table.

## 5. team_workspaces

```sql
CREATE TABLE team_workspaces (
    id UUID PRIMARY KEY,
    name VARCHAR(200) NOT NULL CHECK (char_length(name) > 0),
    owner_user_id UUID NOT NULL REFERENCES users(id),
    status VARCHAR(32) NOT NULL DEFAULT 'ACTIVE'
        CHECK (status IN ('ACTIVE', 'SUSPENDED', 'CLOSED')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    revision BIGINT NOT NULL DEFAULT 1 CHECK (revision >= 1),
    deleted_at TIMESTAMPTZ,
    deleted_by UUID REFERENCES users(id)
);
```

The owner reference is valid as a foreign key but does not enforce the active OWNER membership invariant. Cross-table enforcement is defined in the constraint section.

Workspace closure invariant:

- status transitions to `CLOSED` through an audited backend-controlled transaction;
- existing data and memberships are retained;
- owner reference and active OWNER membership remain valid;
- matter creation and operational mutations are rejected by backend authorization;
- reopening requires authorized backend administration;
- closure/reopening increment revision and add immutable audit events.

## 6. workspace_members

```sql
CREATE TABLE workspace_members (
    id UUID PRIMARY KEY,
    workspace_id UUID NOT NULL REFERENCES team_workspaces(id),
    user_id UUID NOT NULL REFERENCES users(id),
    workspace_role VARCHAR(32) NOT NULL DEFAULT 'MEMBER'
        CHECK (workspace_role IN ('OWNER', 'ADMIN', 'MEMBER')),
    status VARCHAR(32) NOT NULL DEFAULT 'ACTIVE'
        CHECK (status IN ('ACTIVE', 'SUSPENDED', 'REVOKED')),
    provisioned_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    status_changed_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    status_changed_by UUID NOT NULL REFERENCES users(id),
    revoked_at TIMESTAMPTZ,
    revoked_by UUID REFERENCES users(id),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    revision BIGINT NOT NULL DEFAULT 1 CHECK (revision >= 1),
    CHECK (
        (status = 'REVOKED' AND revoked_at IS NOT NULL AND revoked_by IS NOT NULL)
        OR (status <> 'REVOKED')
    )
);
```

Recommended partial unique indexes:

- one active membership: unique `(workspace_id, user_id) WHERE status = 'ACTIVE'`;
- one active owner: unique `(workspace_id) WHERE status = 'ACTIVE' AND workspace_role = 'OWNER'`.

Suspended membership is not active and cannot participate in Team Workspace authorization.

## 7. workspace_admin_scopes

```sql
CREATE TABLE workspace_admin_scopes (
    id UUID PRIMARY KEY,
    admin_user_id UUID NOT NULL REFERENCES users(id),
    team_workspace_id UUID NOT NULL REFERENCES team_workspaces(id),
    status VARCHAR(32) NOT NULL DEFAULT 'ACTIVE'
        CHECK (status IN ('ACTIVE', 'REVOKED')),
    granted_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    granted_by UUID NOT NULL REFERENCES users(id),
    revoked_at TIMESTAMPTZ,
    revoked_by UUID REFERENCES users(id),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    CHECK (
        (status = 'REVOKED' AND revoked_at IS NOT NULL AND revoked_by IS NOT NULL)
        OR (status = 'ACTIVE')
    )
);
```

Recommended partial unique index: unique `(admin_user_id, team_workspace_id) WHERE status = 'ACTIVE'`.

Database enforcement must verify that `admin_user_id` has global role `ADMIN` or SUPER_ADMIN in a trigger or backend transaction. Global SUPER_ADMIN does not require a scope row for administrative Team Workspace operations.

## 8. matters

```sql
CREATE TABLE matters (
    id UUID PRIMARY KEY,
    owner_user_id UUID NOT NULL REFERENCES users(id),
    creator_user_id UUID NOT NULL REFERENCES users(id),
    personal_workspace_id UUID REFERENCES personal_workspaces(id),
    team_workspace_id UUID REFERENCES team_workspaces(id),
    category VARCHAR(64) NOT NULL,
    priority VARCHAR(32) NOT NULL DEFAULT 'MEDIUM'
        CHECK (priority IN ('LOW', 'MEDIUM', 'HIGH', 'CRITICAL')),
    status VARCHAR(32) NOT NULL DEFAULT 'DRAFT'
        CHECK (status IN ('DRAFT','OPEN','IN_PROGRESS','COMPLETED','REOPENED','CANCELLED')),
    title VARCHAR(200) NOT NULL CHECK (char_length(title) > 0),
    description TEXT,
    due_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    revision BIGINT NOT NULL DEFAULT 1 CHECK (revision >= 1),
    deleted_at TIMESTAMPTZ,
    deleted_by UUID REFERENCES users(id),
    CHECK (
        (personal_workspace_id IS NOT NULL AND team_workspace_id IS NULL)
        OR
        (personal_workspace_id IS NULL AND team_workspace_id IS NOT NULL)
    )
);
```

Cross-table check for personal ownership cannot be guaranteed by a CHECK alone. A transactional service plus constraint trigger should verify:

- for personal matter, `owner_user_id = personal_workspace.owner_user_id`;
- team matter cannot set `personal_workspace_id`;
- team matter owner belongs to the workspace according to the approved owner/collaborator policy.

## 9. matter_collaborators

```sql
CREATE TABLE matter_collaborators (
    id UUID PRIMARY KEY,
    matter_id UUID NOT NULL REFERENCES matters(id),
    user_id UUID NOT NULL REFERENCES users(id),
    access_role VARCHAR(32) NOT NULL DEFAULT 'VIEWER'
        CHECK (access_role IN ('OWNER', 'EDITOR', 'VIEWER')),
    status VARCHAR(32) NOT NULL DEFAULT 'ACTIVE'
        CHECK (status IN ('ACTIVE', 'SUSPENDED', 'REVOKED')),
    granted_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    granted_by UUID NOT NULL REFERENCES users(id),
    revoked_at TIMESTAMPTZ,
    revoked_by UUID REFERENCES users(id),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
```

Partial unique index: one active collaborator per `(matter_id, user_id)`.

For team matters, a constraint trigger or transactional authorization must verify that `user_id` has active membership in the matter's team workspace. Personal matter sharing remains prohibited in MVP.

## 10. tasks

```sql
CREATE TABLE tasks (
    id UUID PRIMARY KEY,
    matter_id UUID NOT NULL REFERENCES matters(id),
    assignee_user_id UUID REFERENCES users(id),
    title VARCHAR(200) NOT NULL CHECK (char_length(title) > 0),
    description TEXT,
    status VARCHAR(32) NOT NULL DEFAULT 'OPEN'
        CHECK (status IN ('OPEN','IN_PROGRESS','COMPLETED','CANCELLED')),
    sequence_number INTEGER CHECK (sequence_number >= 0),
    due_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    revision BIGINT NOT NULL DEFAULT 1 CHECK (revision >= 1),
    deleted_at TIMESTAMPTZ,
    deleted_by UUID REFERENCES users(id),
    UNIQUE (id, matter_id)
);
```

Tasks do not contain a redundant workspace column. Scope is derived from `matter_id`.

## 11. follow_ups

```sql
CREATE TABLE follow_ups (
    id UUID PRIMARY KEY,
    matter_id UUID NOT NULL REFERENCES matters(id),
    task_id UUID,
    owner_user_id UUID NOT NULL REFERENCES users(id),
    note TEXT,
    status VARCHAR(32) NOT NULL DEFAULT 'PENDING'
        CHECK (status IN ('PENDING','COMPLETED','POSTPONED','CANCELLED')),
    due_at TIMESTAMPTZ NOT NULL,
    previous_due_at TIMESTAMPTZ,
    completed_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    revision BIGINT NOT NULL DEFAULT 1 CHECK (revision >= 1),
    deleted_at TIMESTAMPTZ,
    deleted_by UUID REFERENCES users(id)
);
```

`task_id` must reference a task belonging to the same matter. Use composite foreign key `(task_id, matter_id)` referencing `tasks(id, matter_id)`, with `tasks UNIQUE(id,matter_id)`.

## 12. activity_logs

```sql
CREATE TABLE activity_logs (
    id UUID PRIMARY KEY,
    actor_user_id UUID NOT NULL REFERENCES users(id),
    workspace_id UUID,
    target_entity_type VARCHAR(100) NOT NULL,
    target_entity_id UUID NOT NULL,
    action_type VARCHAR(100) NOT NULL,
    previous_state JSONB,
    resulting_state JSONB,
    metadata JSONB,
    source VARCHAR(32) NOT NULL DEFAULT 'API',
    correlation_id UUID,
    occurred_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
```

No update or delete API is normal. PostgreSQL permissions should deny UPDATE/DELETE for application roles, and retention jobs must use approved separate controls.

## 13. personal_workspace_access_grants

```sql
CREATE TABLE personal_workspace_access_grants (
    id UUID PRIMARY KEY,
    personal_workspace_id UUID NOT NULL REFERENCES personal_workspaces(id),
    authorized_super_admin_user_id UUID NOT NULL REFERENCES users(id),
    authorizing_user_id UUID NOT NULL REFERENCES users(id),
    purpose VARCHAR(500) NOT NULL CHECK (char_length(purpose) > 0),
    resource_scope VARCHAR(500) NOT NULL,
    status VARCHAR(32) NOT NULL DEFAULT 'ACTIVE'
        CHECK (status IN ('ACTIVE','EXPIRED','REVOKED')),
    granted_at TIMESTAMPTZ NOT NULL,
    expires_at TIMESTAMPTZ NOT NULL,
    revoked_at TIMESTAMPTZ,
    revoked_by UUID REFERENCES users(id),
    correlation_id UUID,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    CHECK (expires_at > granted_at),
    CHECK (
        (status = 'REVOKED' AND revoked_at IS NOT NULL AND revoked_by IS NOT NULL)
        OR (status <> 'REVOKED')
    )
);
```

Recommended partial unique index: one active grant per `(authorized_super_admin_user_id, personal_workspace_id, resource_scope)`.

Cross-table role checks require that `authorized_super_admin_user_id` has global role SUPER_ADMIN and authorizer is authorized. A constraint trigger or service guard is recommended.

## 14. sync_operations

```sql
CREATE TABLE sync_operations (
    operation_id UUID PRIMARY KEY,
    retry_of_operation_id UUID REFERENCES sync_operations(operation_id),
    client_user_id UUID NOT NULL REFERENCES users(id),
    workspace_id UUID NOT NULL,
    entity_type VARCHAR(100) NOT NULL,
    entity_id UUID NOT NULL,
    operation_type VARCHAR(30) NOT NULL
        CHECK (operation_type IN ('CREATE','UPDATE','DELETE','RESTORE')),
    status VARCHAR(32) NOT NULL DEFAULT 'PENDING'
        CHECK (status IN ('PENDING','PROCESSING','ACKNOWLEDGED','CONFLICTED','FAILED','BLOCKED')),
    base_revision BIGINT CHECK (base_revision >= 1),
    result_revision BIGINT CHECK (result_revision >= 1),
    request_hash VARCHAR(64),
    attempted_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    acknowledged_at TIMESTAMPTZ,
    error_code VARCHAR(100),
    attempt_count INTEGER NOT NULL DEFAULT 0 CHECK (attempt_count >= 0),
    claimed_at TIMESTAMPTZ,
    claimed_by VARCHAR(100),
    next_attempt_at TIMESTAMPTZ,
    blocked_reason_code VARCHAR(100),
    blocked_description VARCHAR(500),
    blocked_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    CHECK (
        (status = 'BLOCKED' AND blocked_at IS NOT NULL
            AND blocked_reason_code IS NOT NULL AND blocked_description IS NOT NULL)
        OR status <> 'BLOCKED'
    ),
    CHECK (
        (status = 'ACKNOWLEDGED' AND acknowledged_at IS NOT NULL AND result_revision IS NOT NULL)
        OR (status <> 'ACKNOWLEDGED')
    )
);
```

`workspace_id` should be a logical FK into personal/team workspace. PostgreSQL cannot cleanly reference two parent tables. Tenant consistency is enforced by workspace-type discriminators and application/trigger validation.

## 15. sync_conflicts

```sql
CREATE TABLE sync_conflicts (
    id UUID PRIMARY KEY,
    operation_id UUID NOT NULL UNIQUE REFERENCES sync_operations(operation_id),
    entity_type VARCHAR(100) NOT NULL,
    entity_id UUID NOT NULL,
    base_revision BIGINT NOT NULL,
    server_revision BIGINT NOT NULL,
    deletion_tombstone JSONB,
    update_payload JSONB,
    resolution_status VARCHAR(32) NOT NULL DEFAULT 'PENDING'
        CHECK (resolution_status IN ('PENDING','PROCESSING','RESOLVED','REJECTED')),
    resolved_by UUID REFERENCES users(id),
    resolved_at TIMESTAMPTZ,
    resolved_revision BIGINT,
    correlation_id UUID,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    CHECK (
        (resolution_status = 'RESOLVED'
            AND resolved_by IS NOT NULL
            AND resolved_at IS NOT NULL
            AND resolved_revision IS NOT NULL)
        OR
        (resolution_status <> 'RESOLVED')
    )
);
```

## 16. idempotency_records

```sql
CREATE TABLE idempotency_records (
    operation_id UUID PRIMARY KEY REFERENCES sync_operations(operation_id),
    client_user_id UUID NOT NULL REFERENCES users(id),
    target_entity_id UUID NOT NULL,
    request_hash VARCHAR(64) NOT NULL,
    result_status VARCHAR(32) NOT NULL
        CHECK (result_status IN ('APPLIED','ACKNOWLEDGED','CONFLICTED','BLOCKED')),
    result_payload_hash VARCHAR(64),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    expires_at TIMESTAMPTZ
);
```

Uniqueness is `operation_id` globally plus `(client_user_id, operation_id)` as the replay scope. Request hash mismatch for an existing operation should be rejected; it must not return an existing result.

## 17. entity_revisions

```sql
CREATE TABLE entity_revisions (
    entity_type VARCHAR(100) NOT NULL,
    entity_id UUID NOT NULL,
    revision BIGINT NOT NULL CHECK (revision >= 1),
    operation_id UUID NOT NULL REFERENCES sync_operations(operation_id),
    actor_user_id UUID NOT NULL REFERENCES users(id),
    action_type VARCHAR(100) NOT NULL,
    payload_snapshot JSONB,
    changed_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (entity_type, entity_id, revision)
);
```

## 18. Sync state machine

### Sync operation transitions

| Initial status | Allowed next status | Authorized actor/process | Conditions | Revision effect | Ack effect |
|---|---|---|---|---|---|
| PENDING | PROCESSING | Sync worker/backend | Valid operation and authenticated client | No change | Not acknowledged |
| PENDING | FAILED | Sync worker/backend | Permanent validation or authorization failure | No change | Not acknowledged |
| PENDING | BLOCKED | Sync worker/backend | Policy or permission blocks processing | No change | Not acknowledged |
| PROCESSING | ACKNOWLEDGED | Sync transaction | Mutation applied and no conflict | Increment to result_revision | Acknowledged |
| PROCESSING | CONFLICTED | Sync transaction | Base revision mismatch or delete/update conflict | Preserve prior and server revisions | Not acknowledged |
| PROCESSING | FAILED | Sync worker/backend | Retryable or permanent processing failure | No result revision | Not acknowledged |
| CONFLICTED | PROCESSING | Authorized conflict resolver/backend | Explicit authorized resolution request | No entity increment until resolution | Not acknowledged |
| CONFLICTED | FAILED | Backend policy | Resolution rejected or cannot proceed | No automatic increment | Not acknowledged |
| CONFLICTED | ACKNOWLEDGED | Sync worker/backend | Conflict resolution is RESOLVED; mutation/revision persisted; idempotency recorded | Increment/record authoritative revision once | Acknowledged |
| FAILED | PENDING | Sync worker or user retry | Retry is safe and idempotency key unchanged | No revision unless reapplied | Not acknowledged |
| BLOCKED | NEW PENDING RETRY | Authorized retry transaction | New UUID, revalidation complete, separate idempotency record, retry reference stored | No change to old operation | Not acknowledged |

### Conflict resolution transitions

| Initial status | Allowed next status | Actor/process | Conditions | Revision effect |
|---|---|---|---|---|
| PENDING | PROCESSING | Authorized backend resolver | Actor has matter/workspace permission | None until resolution |
| PROCESSING | RESOLVED | Authorized backend resolution transaction | Tombstone/update decision is accepted | New authoritative entity revision |
| PROCESSING | REJECTED | Authorized backend resolver | Resolution cannot be approved | No entity revision |
| PENDING | REJECTED | Authorized backend resolver | Conflict invalid or authorization denied | No entity revision |

Conflict resolution status and sync operation status are separate. `ACKNOWLEDGED` is prohibited for unresolved conflict operations.
