# TUNTAS Logical ERD

## Logical scope

The logical model recommends PostgreSQL tables and constraints for implementation in Phase 02B. It does not create SQL or migrations.

```mermaid
erDiagram
    users ||--|| personal_workspaces : owns
    users ||--o{ team_workspaces : designates_owner
    users ||--o{ workspace_members : enrolls
    team_workspaces ||--o{ workspace_members : contains
    users ||--o{ workspace_admin_scopes : receives
    team_workspaces ||--o{ workspace_admin_scopes : scoped
    users ||--o{ matters : owns_personal
    personal_workspaces ||--o{ matters : contains_personal
    team_workspaces ||--o{ matters : contains_team
    matters ||--o{ matter_collaborators : grants
    users ||--o{ matter_collaborators : receives
    matters ||--o{ tasks : contains
    users ||--o{ tasks : assigned
    matters ||--o{ follow_ups : contains
    tasks o|--o{ follow_ups : optionally_related
    users ||--o{ follow_ups : owns
    users ||--o{ activity_logs : acts
    users ||--o{ sync_operations : owns
    sync_operations o|--|| idempotency_records : has
    sync_operations o|--o{ entity_revisions : verifies
    sync_operations o|--o| sync_conflicts : detects
    users o|--o{ sync_conflicts : resolves
    personal_workspaces o|--o{ personal_workspace_access_grants : has
    users o|--o{ personal_workspace_access_grants : receives
    users o|--o{ personal_workspace_access_grants : authorizes

    users {
        uuid id PK
        varchar email UK
        enum global_role
        enum account_status
        timestamptz created_at
        timestamptz updated_at
        bigint revision
        timestamptz deleted_at
        uuid deleted_by
    }
    personal_workspaces {
        uuid id PK
        uuid owner_user_id UK,FK
        timestamptz created_at
        timestamptz updated_at
        bigint revision
        timestamptz deleted_at
        uuid deleted_by
    }
    team_workspaces {
        uuid id PK
        varchar name
        uuid owner_user_id FK
        enum status
        timestamptz created_at
        timestamptz updated_at
        bigint revision
        timestamptz deleted_at
        uuid deleted_by
    }
    workspace_members {
        uuid id PK
        uuid workspace_id FK
        uuid user_id FK
        enum workspace_role
        enum status
        timestamptz provisioned_at
        timestamptz status_changed_at
        uuid status_changed_by
        timestamptz revoked_at
        uuid revoked_by
        timestamptz created_at
        timestamptz updated_at
        bigint revision
    }
    workspace_admin_scopes {
        uuid id PK
        uuid admin_user_id FK
        uuid team_workspace_id FK
        enum status
        timestamptz granted_at
        timestamptz revoked_at
        uuid granted_by
        timestamptz created_at
        timestamptz updated_at
    }
    matters {
        uuid id PK
        uuid owner_user_id FK
        uuid creator_user_id FK
        uuid personal_workspace_id FK
        uuid team_workspace_id FK
        enum category
        enum priority
        enum status
        varchar title
        text description
        timestamptz due_at
        bigint revision
        timestamptz created_at
        timestamptz updated_at
        timestamptz deleted_at
        uuid deleted_by
    }
    matter_collaborators {
        uuid id PK
        uuid matter_id FK
        uuid user_id FK
        enum access_role
        enum status
        timestamptz created_at
        timestamptz updated_at
        timestamptz revoked_at
        uuid revoked_by
    }
    tasks {
        uuid id PK
        uuid matter_id FK
        uuid assignee_user_id FK
        enum status
        bigint revision
        timestamptz due_at
        timestamptz created_at
        timestamptz updated_at
        timestamptz deleted_at
        uuid deleted_by
    }
    follow_ups {
        uuid id PK
        uuid matter_id FK
        uuid task_id FK
        uuid owner_user_id FK
        enum status
        bigint revision
        timestamptz due_at
        timestamptz created_at
        timestamptz updated_at
        timestamptz deleted_at
        uuid deleted_by
    }
    activity_logs {
        uuid id PK
        uuid actor_user_id FK
        uuid workspace_id
        varchar target_entity_type
        uuid target_entity_id
        varchar action_type
        jsonb metadata
        varchar source
        uuid correlation_id
        timestamptz occurred_at
    }
    sync_operations {
        uuid operation_id PK
        uuid retry_of_operation_id FK
        uuid client_user_id FK
        uuid workspace_id
        varchar entity_type
        uuid entity_id
        varchar operation_type
        enum status
        bigint base_revision
        bigint result_revision
        timestamptz attempted_at
        timestamptz acknowledged_at
        integer attempt_count
        timestamptz claimed_at
        varchar claimed_by
        timestamptz next_attempt_at
        varchar blocked_reason_code
        varchar blocked_description
    }
    idempotency_records {
        uuid operation_id PK,FK
        uuid client_user_id FK
        uuid target_entity_id
        varchar request_hash
        enum result_status
        timestamptz created_at
        timestamptz expires_at
    }
    entity_revisions {
        uuid entity_id
        varchar entity_type
        bigint revision PK
        uuid operation_id FK
        uuid actor_user_id FK
        varchar action_type
        jsonb payload_snapshot
        timestamptz changed_at
    }
    personal_workspace_access_grants {
        uuid id PK
        uuid personal_workspace_id FK
        uuid authorized_super_admin_user_id FK
        uuid authorizing_user_id FK
        varchar purpose
        varchar resource_scope
        enum status
        timestamptz granted_at
        timestamptz expires_at
        timestamptz revoked_at
        uuid revoked_by
        uuid correlation_id
        timestamptz created_at
        timestamptz updated_at
    }
    sync_conflicts {
        uuid id PK
        uuid operation_id UK,FK
        uuid entity_id
        varchar entity_type
        bigint base_revision
        bigint server_revision
        jsonb deletion_tombstone
        jsonb update_payload
        enum resolution_status
        uuid resolved_by
        timestamptz resolved_at
        bigint resolved_revision
        uuid correlation_id
        timestamptz created_at
        timestamptz updated_at
    }
```

## Matter XOR design recommendation

Use one `matters` table with nullable `personal_workspace_id` and `team_workspace_id`, plus a strict `CHECK`:

- exactly one of the two workspace foreign keys must be non-null.
- personal matters must additionally have `owner_user_id` equal to `personal_workspaces.owner_user_id`.
- team matters must not reference `personal_workspace_id`.

This is preferred over a separate personal_matter/team_matter table because:

- one lifecycle, task, follow-up, activity, and revision model can be shared;
- tenant checks remain explicit;
- PostgreSQL foreign keys protect both workspace references;
- SQLAlchemy can map optional one-to-one workspace associations;
- cross-workspace data is prevented by server queries and database constraints.

The exact XOR constraint is approved as a PostgreSQL design requirement but is not implemented in this phase.

## Team ownership recommendation

- Store `team_workspaces.owner_user_id` as the designated owner reference.
- Require an active `workspace_members` row with `workspace_role = OWNER` for the same user/workspace.
- Enforce uniqueness for active owner membership, for example by a partial unique constraint on owner role/status in Phase 02B.
- The creator of a Team Workspace is not automatically OWNER. The creator may receive explicit OWNER, ADMIN, or MEMBER assignment according to the authorized creation transaction.
- Prevent owner revocation/suspension unless ownership is first transferred. Workspace closure preserves the active OWNER membership and does not bypass this invariant.
- Transfer ownership is performed explicitly and atomically: new owner membership becomes OWNER and previous owner becomes ADMIN or MEMBER.
- An owner can also be an administrator when policy permits, but workspace role is one row per membership, not multiple separate role columns.

Recommended workspace role enum: `OWNER`, `ADMIN`, `MEMBER`.

Workspace owner and `workspace_members` role are intentionally duplicated for fast ownership lookup and referential clarity. Phase 02B must define the synchronization invariant and enforce it atomically.

## Admin scope representation

Do not treat global `ADMIN` as workspace `ADMIN`.

Create `workspace_admin_scopes` to authorize a global ADMIN for explicit Team Workspaces. Scope rows are active/revocable and auditable. The table is MVP because D-015 requires scoped administration.

## SUPER_ADMIN Personal Workspace access

Approved: SUPER_ADMIN does not receive implicit access to private Personal Workspace content.

Use `personal_workspace_access_grants` as the smallest defensible MVP model. Every access is revalidated against the active grant, target, scope, authorization, UTC validity, and revocation state. A Personal Workspace UUID or global SUPER_ADMIN role alone is not authorization.

## Delete-versus-update conflict recommendation

Use `sync_conflicts` as a separate record from `sync_operations`.

The operation status may be `CONFLICTED` or `FAILED`; resolution is tracked exclusively by `sync_conflicts.resolution_status`. A tombstone and update payload are preserved. Resolution is backend-authorized and creates `resolved_revision`; only then may the sync operation become `ACKNOWLEDGED`.
