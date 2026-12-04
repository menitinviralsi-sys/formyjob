# TUNTAS Schema Enforcement Review

This document hardens the Phase 02B PostgreSQL design. It defines database and backend enforcement boundaries and does not execute SQL.

## 1. Owner invariant

The following invariant is mandatory:

1. A Team Workspace has exactly one owner.
2. `team_workspaces.owner_user_id` identifies that owner.
3. The owner has an `ACTIVE` row in `workspace_members` for the same workspace.
4. That membership row has `workspace_role = 'OWNER'`.
5. No workspace can have two active OWNER memberships.
6. The final owner cannot be revoked or suspended without an explicit transfer or workspace closure.

### Partial unique index

```sql
-- Illustrative only; do not execute
CREATE UNIQUE INDEX ux_workspace_members_one_active_owner
ON workspace_members (workspace_id)
WHERE status = 'ACTIVE' AND workspace_role = 'OWNER';

CREATE UNIQUE INDEX ux_workspace_members_active_user
ON workspace_members (workspace_id, user_id)
WHERE status = 'ACTIVE';
```

The first index prohibits duplicate active OWNER membership. The second prevents duplicate active membership for the same user/workspace.

The partial indexes do not compare `team_workspaces.owner_user_id` with `workspace_members.user_id`. That cross-table consistency requires an additional database mechanism.

## 2. Cross-table constraint trigger

Recommended mechanism:

- deferred constraint triggers on `team_workspaces` and `workspace_members`;
- trigger checks run at transaction commit;
- trigger functions lock or verify the complete owner/membership pair;
- ordinary direct updates also pass through the invariant check.

Illustrative trigger:

```sql
-- Illustrative pseudocode only
CREATE CONSTRAINT TRIGGER tr_team_owner_workspace
AFTER INSERT OR UPDATE OF owner_user_id, status, deleted_at
ON team_workspaces
DEFERRABLE INITIALLY DEFERRED
FOR EACH ROW
EXECUTE FUNCTION assert_team_workspace_owner();

CREATE CONSTRAINT TRIGGER tr_team_owner_membership
AFTER INSERT OR UPDATE OF workspace_id, user_id, workspace_role, status
ON workspace_members
DEFERRABLE INITIALLY DEFERRED
FOR EACH ROW
EXECUTE FUNCTION assert_team_workspace_owner();
```

Illustrative validation:

```text
FOR each affected Team Workspace:
  SELECT owner_user_id FROM team_workspaces
  WHERE id = affected_workspace_id FOR SHARE;

  SELECT count(*)
  FROM workspace_members
  WHERE workspace_id = affected_workspace_id
    AND status = 'ACTIVE'
    AND workspace_role = 'OWNER';

  SELECT count(*)
  FROM workspace_members
  WHERE workspace_id = affected_workspace_id
    AND user_id = team_workspaces.owner_user_id
    AND status = 'ACTIVE'
    AND workspace_role = 'OWNER';

  Require exactly one ACTIVE OWNER membership matching owner_user_id,
  regardless of workspace status.
```

Deferred timing is preferred because workspace creation and owner transfer may update two tables. Non-deferred triggers would reject the intermediate state of an owner transfer.

A trigger must not run a normal application authorization check. Authorization belongs to FastAPI, while PostgreSQL guarantees invariant integrity.

## 3. Concurrent transaction behavior

Workspace creation:

1. Begin transaction.
2. Lock or insert workspace row.
3. Insert active OWNER membership.
4. Set/confirm `owner_user_id`.
5. Insert revisions and audit event.
6. Commit.
7. Deferred triggers verify final state.

Owner transfer:

1. Begin transaction.
2. Lock Team Workspace row with `SELECT ... FOR UPDATE`.
3. Lock both membership rows.
4. Verify transfer actor and target active membership.
5. Update old membership OWNER -> ADMIN or MEMBER.
6. Update new membership role -> OWNER.
7. Update `team_workspaces.owner_user_id`.
8. Increment workspace and membership revisions.
9. Append immutable audit event.
10. Commit. Deferred trigger verifies the final owner pair.

Concurrent competing transfers:

- the second transaction waits on the workspace-row lock;
- after the first commit, it revalidates current owner and target;
- stale revisions or concurrent operations are rejected or conflict through revision checks;
- it cannot create a two-owner state.

Concurrent owner suspension/revoke:

- membership update attempts workspace owner change;
- trigger sees no matching active OWNER membership;
- transaction is rejected unless ownership is transferred atomically and the final owner invariant is valid.

Owner role demotion outside owner transfer must also be rejected by the trigger.

## 4. Workspace closure

Closure does not suspend the owner invariant. D-021 requires CLOSED workspaces to retain their owner
and membership rows.

A closure transaction must:

1. lock workspace;
2. verify closure authority;
3. set workspace status CLOSED;
4. set closure status and closure revision metadata;
5. preserve every existing membership, including the active OWNER membership;
6. preserve audit history;
7. increment revisions;
8. commit atomically.

CLOSED workspaces reject new memberships and operational membership changes. There is no closure
context that permits owner removal or suspends the cross-table invariant.

## 5. Revision and audit behavior

Owner operations must increment:

- `team_workspaces.revision`;
- old/new `workspace_members.revision`;
- relevant `sync_operations` or server operation record when synchronized.

Each operation inserts an append-only activity event containing at minimum:

- acting user;
- workspace;
- target entity;
- action;
- previous owner and role;
- resulting owner and role;
- UTC timestamp;
- correlation/request ID.
