# TUNTAS Owner Invariant Implementation Specification

## 1. Protected tables and columns

Protected tables:

- `team_workspaces`
- `workspace_members`
- `activity_logs`
- `entity_revisions`

Protected columns:

- `team_workspaces.owner_user_id`
- `team_workspaces.status`
- `team_workspaces.revision`
- `team_workspaces.deleted_at`
- `workspace_members.workspace_id`
- `workspace_members.user_id`
- `workspace_members.workspace_role`
- `workspace_members.status`
- `workspace_members.revision`
- `workspace_members.status_changed_at`
- `workspace_members.status_changed_by`

## 2. Partial unique indexes

```sql
-- Illustrative; do not execute
CREATE UNIQUE INDEX ux_workspace_members_active_user
ON workspace_members (workspace_id, user_id)
WHERE status = 'ACTIVE';

CREATE UNIQUE INDEX ux_workspace_members_active_owner
ON workspace_members (workspace_id)
WHERE status = 'ACTIVE' AND workspace_role = 'OWNER';
```

These indexes enforce no duplicate active membership and no duplicate active owner. They do not prove that `team_workspaces.owner_user_id` matches membership.

## 3. Deferred trigger design

Use deferrable constraint triggers on:

- `team_workspaces.owner_user_id`;
- `team_workspaces.status`;
- `team_workspaces.deleted_at`;
- `workspace_members.workspace_id`;
- `workspace_members.user_id`;
- `workspace_members.workspace_role`;
- `workspace_members.status`;
- `workspace_members.deleted_at` if membership soft deletion exists.

Deferred trigger timing:

- `DEFERRABLE INITIALLY DEFERRED`;
- trigger executes at commit;
- both tables may be changed inside the same transaction;
- no non-deferred trigger should reject the intermediate owner-transfer state.

```text
On affected workspace:
  lock/locate workspace;
  exactly one ACTIVE OWNER membership;
  membership.user_id = team_workspaces.owner_user_id;
```

The trigger rejects violations through a database error and rolls back the whole transaction.

## 4. Workspace creation

Workspace creation is one transaction:

1. Verify creator authorization outside the database trigger.
2. Insert Team Workspace with an explicit owner candidate.
3. Insert active OWNER membership for that candidate.
4. Increment/initialize revisions.
5. Insert audit event.
6. Commit.

The creator is not automatically OWNER.

If owner assignment is not available, create the workspace as pending only if an approved separate lifecycle exists. It must not have ACTIVE status or bypass the owner invariant.

## 5. Owner transfer

Owner transfer is one transaction:

1. `SELECT team_workspaces ... FOR UPDATE`.
2. Lock old and target membership rows.
3. Verify base revisions.
4. Verify transfer actor authorization.
5. Verify target membership ACTIVE.
6. Demote old OWNER to ADMIN or MEMBER according to the approved transfer policy.
7. Promote target member to OWNER.
8. Update `team_workspaces.owner_user_id`.
9. Increment workspace and membership revisions.
10. Append owner transfer audit event.
11. Commit.

Concurrency:

- second transaction waits on workspace lock;
- stale transfer revalidates current owner and target;
- one transfer wins;
- losing transaction receives revision or authorization conflict;
- partial owner state cannot be visible at commit.

## 6. OWNER suspension and revocation

An OWNER membership may not be suspended or revoked while it remains the designated OWNER.
Transfer ownership first in the same transaction; a subsequent status change is allowed only after
the former owner has been demoted and the new owner has been established.

Workspace closure does not bypass this invariant. D-021 requires CLOSED workspaces to retain their
active owner membership and existing membership records.

Membership history remains in `workspace_members` as suspended/revoked/replacement history.

## 7. Workspace closure

Closure transaction requirements:

- lock workspace;
- verify closure authority;
- set workspace CLOSED and closure revision metadata;
- do not suspend or revoke existing memberships;
- preserve audit and conflict evidence;
- increment revision;
- commit atomically.

The owner invariant remains enforced throughout closure and while CLOSED. No closure-context marker
or ownerless-state exception is supported.

CLOSED workspaces:

- reject new matters and operational mutations;
- reject new membership provisioning;
- retain existing membership and matter records;
- permit authorized read access;
- allow backend-authorized reopening;
- preserve immutable closure and reopening audit events.

Reopening does not change or recreate the owner membership.

## 8. Violation reporting

Violations should return a stable database constraint or error code, for example:

- `TUNTAS_TEAM_OWNER_MISSING`
- `TUNTAS_TEAM_OWNER_MISMATCH`
- `TUNTAS_TEAM_OWNER_DUPLICATE`
- `TUNTAS_TEAM_OWNER_REVOKE_WITHOUT_TRANSFER`
- `TUNTAS_TEAM_OWNER_TRANSFER_STALE`

The trigger must not leak sensitive data. The application maps these codes to safe user-facing errors.
