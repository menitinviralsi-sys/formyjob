# TUNTAS Conceptual ERD

## Conceptual scope

This ERD is a database-design deliverable for MVP. It is not an implemented schema.

```mermaid
erDiagram
    USER ||--|| PERSONAL_WORKSPACE : owns
    USER ||--o{ TEAM_MEMBERSHIP : has
    TEAM_WORKSPACE ||--o{ TEAM_MEMBERSHIP : contains
    TEAM_WORKSPACE ||--o{ TEAM_ADMIN_SCOPE : grants_admin_scope
    USER ||--o{ TEAM_ADMIN_SCOPE : receives_admin_scope
    USER ||--o{ MATTER : personally_owns
    PERSONAL_WORKSPACE ||--o{ MATTER : contains_personal
    TEAM_WORKSPACE ||--o{ MATTER : contains_team
    MATTER ||--o{ MATTER_COLLABORATOR : has
    USER ||--o{ MATTER_COLLABORATOR : participates
    MATTER ||--o{ TASK : contains
    MATTER ||--o{ FOLLOW_UP : schedules
    TASK ||--o{ FOLLOW_UP : may_reference
    USER ||--o{ ACTIVITY_LOG : acts_as
    USER ||--o{ SYNC_OPERATION : owns
    MATTER ||--o{ SYNC_OPERATION : updates
    MATTER ||--o{ ACTIVITY_LOG : target
    TEAM_WORKSPACE ||--o{ ACTIVITY_LOG : scoped_by
    PERSONAL_WORKSPACE ||--o{ PERSONAL_WORKSPACE_ACCESS_GRANT : grants
    USER ||--o{ PERSONAL_WORKSPACE_ACCESS_GRANT : authorized_actor
    USER ||--o{ PERSONAL_WORKSPACE_ACCESS_GRANT : authorizing_actor
    SYNC_OPERATION ||--o| SYNC_CONFLICT : detects
    USER ||--o{ SYNC_CONFLICT : resolves

    USER {
        UUID user_id PK
        enum global_role
        enum account_status
    }
    PERSONAL_WORKSPACE {
        UUID personal_workspace_id PK
        UUID owner_user_id UK
    }
    TEAM_WORKSPACE {
        UUID team_workspace_id PK
        UUID owner_user_id
        enum status
    }
    TEAM_MEMBERSHIP {
        UUID membership_id PK
        UUID team_workspace_id
        UUID user_id
        enum workspace_role
        enum status
    }
    TEAM_ADMIN_SCOPE {
        UUID scope_id PK
        UUID user_id
        UUID team_workspace_id
    }
    MATTER {
        UUID matter_id PK
        UUID owner_user_id
        UUID personal_workspace_id
        UUID team_workspace_id
        enum matter_type
        enum status
    }
    MATTER_COLLABORATOR {
        UUID collaborator_id PK
        UUID matter_id
        UUID user_id
        enum access_role
        enum status
    }
    TASK {
        UUID id PK
        UUID matter_id
        UUID assignee_user_id
        enum status
    }
    FOLLOW_UP {
        UUID id PK
        UUID matter_id
        UUID task_id
        UUID owner_user_id
        enum status
    }
    ACTIVITY_LOG {
        UUID activity_id PK
        UUID actor_user_id
        UUID workspace_id
        UUID target_entity_id
        enum action_type
    }
    SYNC_OPERATION {
        UUID operation_id PK
        UUID client_user_id
        UUID workspace_id
        enum status
    }
    PERSONAL_WORKSPACE_ACCESS_GRANT {
        UUID grant_id PK
        UUID personal_workspace_id
        UUID authorized_super_admin_user_id
        UUID authorizing_user_id
        enum status
        timestamptz expires_at
    }
    SYNC_CONFLICT {
        UUID conflict_id PK
        UUID operation_id UK
        UUID entity_id
        bigint base_revision
        enum resolution_status
        timestamptz resolved_at
        UUID resolved_by
    }
```

## Cardinality rules

1. One user owns exactly one personal workspace.
2. A personal workspace is owned by exactly one user.
3. A user may have zero or many active team memberships.
4. A team workspace may have one or many memberships.
5. A team workspace has exactly one designated owner, represented by both `owner_user_id` and an active `OWNER` membership.
6. A team workspace may have zero or many explicit global-ADMIN administration scopes.
7. A matter belongs to exactly one personal workspace or exactly one team workspace, never both.
8. A personal matter also has exactly one owner user.
9. A team matter may have one owner user and many matter collaborators.
10. A matter has zero or many tasks and follow-ups.
11. A follow-up may refer optionally to one task, but must always belong to the same matter scope.
12. Activity logs are append-only and may target matters, memberships, tasks, follow-ups, or workspaces.
13. Sync operations belong to an authenticated user and inherit one personal or team workspace scope.
