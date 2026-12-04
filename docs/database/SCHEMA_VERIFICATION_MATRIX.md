# TUNTAS Schema Verification Matrix

This matrix verifies the 15 logical tables against the approved design and Phase 02C.2.1 owner decisions (D-024). It marks unsupported details as open rather than inventing implementation.

## 1. Table matrix

| Table | PK | Important columns | PostgreSQL types | Nullable / default | FK targets | Unique constraints | Check constraints | Indexes | Deletion behavior |
|---|---|---|---|---|---|---|---|---|---|
| users | id UUID | email, global_role, account_status, revision | UUID, varchar, timestamptz, bigint | email/status/role/revision NOT NULL; status ACTIVE; revision 1 | deleted_by -> users.id | email; id PK | role/account status/revision | email unique; status/role composite | Soft tombstone, no normal hard delete |
| personal_workspaces | id UUID | owner_user_id, revision | UUID, timestamptz, bigint | owner NOT NULL; revision 1 | owner_user_id -> users.id | owner_user_id | revision >= 1 | owner_user_id unique; tenant indexes | Soft tombstone; owner data retained |
| team_workspaces | id UUID | name, owner_user_id, status, revision | UUID, varchar, timestamptz, bigint | name/status/owner/revision NOT NULL; status ACTIVE | owner_user_id -> users.id | id PK; owner uniqueness cross-table not solely unique | status CLOSED/SUSPENDED/ACTIVE; name nonempty | owner/status; status/id | Closed/soft deleted only through approved lifecycle |
| workspace_members | id UUID | workspace_id, user_id, workspace_role, status, metadata, revision | UUID, varchar, timestamptz, bigint | roles/status/revision NOT NULL; workspace_role MEMBER; status ACTIVE | workspace/team and user/actors | active `(workspace_id,user_id)`; active owner `(workspace_id)` | role/status/revoke metadata/revision | workspace status role; user status; status time | Revoke/suspend preserves row/history |
| workspace_admin_scopes | id UUID | admin_user_id, team_workspace_id, status | UUID, varchar, timestamptz | admin/workspace/status/granted_by NOT NULL | admin and workspace and grant actors | active `(admin_user_id,team_workspace_id)` | status/revoke metadata | admin/status; workspace/status | Revoke row/status, not delete history |
| matters | id UUID | owner, creator, personal/team workspace, priority/status, revision | UUID, varchar, text, timestamptz, bigint | owner/creator/category/priority/status/title/revision NOT NULL; priority MEDIUM | users and workspace XOR targets | id PK | exactly one workspace XOR; priority/status/title/revision | personal/team/owner plus status/due indexes | Soft tombstone until conflict/audit retention |
| matter_collaborators | id UUID | matter_id,user_id,access_role,status | UUID, varchar,timestamptz | matter/user/role/status/granted_by NOT NULL; access_role VIEWER | matter,user,actor users | active `(matter_id,user_id)` | role/status/revoke metadata | matter/status/role; user/status | Revoke/suspend preserves row |
| tasks | id UUID | matter_id, assignee,title,status,revision | UUID, varchar,text,timestamptz,bigint | matter/title/status/revision NOT NULL | matter; assignee -> users | id PK and `(id,matter_id)` | status/revision/sequence/title | matter/status/sequence; assignee/status/due | Soft tombstone |
| follow_ups | id UUID | matter_id, task_id, owner,status,due_at,revision | UUID, text,varchar,timestamptz,bigint | matter/owner/status/due/revision NOT NULL | matter; task composite; owner | id PK | status/revision/due/task scope | matter/status/due; owner/status/due; task/status | Soft tombstone |
| activity_logs | id UUID | actor,target,workspace,action,metadata,correlation,time | UUID,varchar(32),jsonb,timestamptz | actor,target type/ID/action/time NOT NULL; source API | actor -> users | id PK | no normal update/delete; source/type constraints open | workspace/time; actor/time; target/time; correlation | Append-only, retention-policy controlled |
| personal_workspace_access_grants | id UUID | target workspace,authorized super admin,authorizer,purpose,scope,status,times | UUID,varchar,timestamptz | target/actor/purpose/scope/status/granted_at/expiry NOT NULL | workspace,actors | active `(authorized_super_admin_user_id,personal_workspace_id,resource_scope)` | expiry>grant; revoke metadata; status | actor/workspace/status/expiry; target/status/expiry | Revoke/expire status, retain audit |
| sync_operations | operation_id UUID | client user,workspace,entity,operation VARCHAR(30),status,revisions,request hash,attempt/claim/retry/block fields including `blocked_at` | UUID,varchar,bigint,timestamptz,integer | operation/user/workspace/entity/type/status NOT NULL; blocked_at required when BLOCKED | client -> users; retry -> sync_operations | operation_id PK; `(operation_id,client_user)` replay scope | operation/status/revision/acknowledge/block/retry checks | user/status/time; workspace/status; entity/revision; retry_of; status/next retry; status/claimed time | Retain until safe ACK/retention policy |
| sync_conflicts | id UUID | operation_id,entity,base/server revision,payload,status,resolution | UUID,bigint,jsonb,varchar,timestamptz | operation/entity/base/server/status NOT NULL | operation; resolver -> users | operation_id unique | resolved fields require complete resolution | operation; entity/status; resolved time; correlation | Retain until resolution and retention eligibility |
| idempotency_records | operation_id UUID | client user,target,request hash,result,payload hash | UUID,varchar,timestamptz | operation/client/target/hash/result NOT NULL | operation and client | operation_id PK; `(client_user_id,operation_id)` | result status/request hash scope | target; expiry | Retain replay evidence under retention policy |
| entity_revisions | `(entity_type,entity_id,revision)` | operation_id, actor_user_id, action_type, payload_snapshot, changed_at | varchar, UUID, bigint, jsonb, timestamptz | entity type/id/revision/operation/actor/action NOT NULL; payload_snapshot NULL | operation -> sync_operations; actor -> users | composite PK | revision >= 1 | entity/revision DESC | Append-only accepted-mutation history; no rows for read/replay/reject/lease-only work |

Soft-deletable entities persist `deleted_at` and `deleted_by`, not a separate deletion-state column. The approved lifecycle semantics and audit/revision obligations are defined in D-024 and `SYNC_STATE_MACHINE.md`.

## 2. Foreign key ON DELETE review

| Relationship | Recommended ON DELETE | Reason |
|---|---|---|
| workspace membership -> team workspace | RESTRICT or no cascade | Preserve membership history and owner invariant |
| workspace membership -> user | RESTRICT | Account deletion must be separate policy |
| personal workspace -> user | RESTRICT | Exactly-one Personal Workspace ownership |
| team workspace -> owner user | RESTRICT | Prevent ownerless workspace |
| matter -> workspace | RESTRICT | Tenant integrity |
| matter -> users | RESTRICT | Creator/owner history |
| collaborator -> matter/user | RESTRICT | Preserve collaborator history |
| task -> matter | RESTRICT or soft-delete first | Preserve matter/task evidence |
| follow_up -> matter/task | RESTRICT | Composite scope evidence |
| activity log -> actor | RESTRICT | Immutable audit |
| break-glass grant -> workspace/user | RESTRICT | Preserve security audit |
| sync operation -> client user | RESTRICT | Preserve replay evidence |
| sync conflict -> sync operation | RESTRICT | Preserve unresolved evidence |
| idempotency -> sync operation | RESTRICT | Replay evidence |
| entity revisions -> sync operation | RESTRICT or SET NULL only if retention policy allows | Revision history |

No audit, membership, conflict, tombstone, or idempotency FK should use CASCADE.

## 3. Open matrix details

The following choices remain open:

- enum versus constrained VARCHAR;
- workspace closure lifecycle;
- break-glass authorizer scope;
- idempotency cleanup period;
- activity/audit retention;
- permanent deletion policy;
- entity_revisions versus revision column strategy.
