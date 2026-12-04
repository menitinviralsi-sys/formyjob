# TUNTAS Database Design

## Platform

- PostgreSQL
- UUID primary keys
- UTC timestamps
- Foreign keys
- Proper indexes
- Migration-managed schema changes

## Schema principles

- Use consistent snake_case table and column names unless a documented exception applies.
- Store creation and update timestamps in UTC.
- Use foreign keys for relationships.
- Use indexes for foreign keys and frequent filters.
- Apply constraints at the database and API layers.
- Use soft deletion only where the entity lifecycle requires it.
- Store synchronization revisions or versions for conflict detection.

## Synchronization fields

Server-authoritative entities should be designed to support:

- UUID entity identifier
- created/updated UTC timestamps
- revision or version value
- soft-delete state when required
- stable client operation identifier for idempotency

Exact tables and fields are deferred to the database engineering phase.

## Phase 01.1 conceptual relationships

- `users`: one account UUID identity.
- `personal_workspaces`: one workspace UUID context per user, with exactly one owner.
- `team_workspaces`: independent UUID workspaces with owner/administrator arrangements.
- `workspace_members`: relates a user UUID to a team workspace UUID and a workspace-level role/state.
- `matters`: relates to a Personal Workspace plus owner or exactly one Team Workspace.
- `matter_collaborators`: relates team-matter users to matter-level access.
- `tasks`: belongs to exactly one matter and inherits the matter's workspace scope.
- `follow_ups`: belongs to a matter or task and inherits the matter's workspace scope.
- `activity_logs`: records actor, workspace, entity, action, state change, and UTC timestamp.

A Personal Workspace should have its own UUID and a one-to-one ownership relationship with its owner. This supports a consistent workspace context while preserving private tenant isolation.

No table, constraint, migration, or SQLAlchemy model is created by this phase.

## MVP conceptual entity review

| Entity | Purpose | Ownership | Important relationships | Lifecycle | Authorization implications | MVP |
|---|---|---|---|---|---|---|
| users | Account identity and global role | System-owned account record | Owns one personal workspace; may have multiple team memberships | Active/suspended/deleted according to policy | Authentication and global role inputs | MVP |
| personal_workspaces | Private workspace context | Exactly one user | One-to-one owner; personal matters and personal sync data | Created with account; revoked account policy governs | Only owner; SUPER_ADMIN access audited | MVP |
| team_workspaces | Team collaboration tenant | Workspace owner/administrator policy | Multiple memberships; one or more matters | Active/suspended/deleted under admin policy | Super/admin scoped administration; server membership required | MVP |
| workspace_members | User membership and workspace role | Team workspace; user is member | User, team workspace, optional workspace role/status/history | Provisioned, active, suspended, revoked | Required for team view/create/edit | MVP |
| matters | Personal or team matter root | Personal owner/workspace or exactly one team workspace | Tasks, follow-ups, collaborators, activity | Draft/open/in-progress/completed/reopened/cancelled | Mutually exclusive personal/team scope | MVP |
| matter_collaborators | Matter-level access | Owning matter/workspace | Matter and user; team members only unless future sharing approved | Granted/revoked | Independent of workspace membership | MVP |
| tasks | Executable work item | Parent matter | Matter; optional assignee | Open/in-progress/completed/cancelled | Inherits matter scope and permission | MVP |
| follow_ups | Recorded or scheduled follow-through | Parent matter/task | Matter/task/owner | Scheduled/completed/postponed/cancelled | Inherits matter scope and permission | MVP |
| activity_logs | Immutable operational and audit history | Matter/workspace/user scope | Actor, workspace, entity and state transition | Append-only; retention follows policy | No authorization bypass; supports admin audit | MVP |
| sync metadata / outbox concepts | Track offline operations and server acknowledgements | User/device plus workspace/matter scope | Operation, entity, revision, status | Pending, sending, acknowledged, blocked/conflicted | Revalidate identity, scope and permission | MVP foundation |

## Integrity requirements

1. Exactly one Personal Workspace per user.
2. Exactly one owner per Personal Workspace.
3. Multiple Team Workspace memberships per user.
4. No duplicate active membership for the same user/workspace.
5. Team matter belongs to exactly one Team Workspace.
6. Personal matter belongs to exactly one Personal Workspace.
7. Personal and Team matter ownership are mutually exclusive.
8. Task and follow-up inherit the scope of their parent matter.
9. Membership revocation does not delete personal data.
10. Workspace and membership administration must be auditable.
11. Cross-workspace references are prohibited.
12. UUID identifiers and UTC timestamps are consistent.

These are conceptual integrity rules. Exact constraints, indexes, cascades, and SQL implementation belong to Phase 02.

## Soft-delete and retention readiness

Operational deletion should use soft-delete/tombstone semantics where appropriate.

Deletion metadata must identify actor and UTC timestamp. Offline deletion must remain in the outbox until server confirmation and must be conflict-aware.

Permanent deletion must follow an approved retention policy. Workspace deletion must account for matters, membership records, and required audit history.

Membership revocation is not user deletion and must not remove personal data. Deleting a user is not deleting a workspace. Retention duration remains an open business decision.

## Phase 02A logical design deliverables

- Conceptual ERD: `docs/database/ERD_CONCEPTUAL.md`
- Logical ERD: `docs/database/ERD_LOGICAL.md`
- Data dictionary: `docs/database/DATA_DICTIONARY.md`

The Phase 02A design recommends:

- one Personal Workspace row per user, with a one-to-one owner UUID;
- a dedicated `workspace_members` table with `OWNER`, `ADMIN`, and `MEMBER`;
- a dedicated `workspace_admin_scopes` table for scoped global ADMIN authority;
- a single `matters` table with an XOR constraint across personal and team workspace foreign keys;
- task and follow-up scope inherited through the parent matter;
- append-only activity logs;
- server-side sync operation and idempotency concepts;
- server-managed revisions and UTC timestamps.

## Phase 02B.2 implementation contract

The finalized implementation contract is in `docs/database/IMPLEMENTATION_CONTRACT.md`.

Final technical decisions include:

- constrained VARCHAR instead of PostgreSQL native enums;
- current revision columns plus append-only `entity_revisions`;
- deferred cross-table owner triggers with partial owner uniqueness indexes;
- database role and trigger protection for append-only activity logs;
- operation UUID plus `(operation_id, client_user_id)` idempotency scope;
- JSONB with schema versions and secret-free payloads;
- RESTRICT/NO ACTION deletion behavior for evidence tables;
- migration dependency order and controlled rollback.

These are design recommendations only. Phase 02B must implement them only after external approval.

## Approved D-016 owner invariant

Every Team Workspace has exactly one owner, represented by `team_workspaces.owner_user_id` and an active `workspace_members` row with role `OWNER`.

PostgreSQL will enforce the active-owner uniqueness where possible with a partial unique index, but cross-table consistency cannot be guaranteed by that index alone. Phase 02B must use one atomic transaction for creation/transfer/revoke plus a constraint trigger or guarded transaction assertion if a database-enforced invariant is required. The trigger should verify:

- owner reference is non-null;
- owner membership exists;
- membership status is ACTIVE;
- membership role is OWNER;
- no other active OWNER membership exists.

Owner transfer updates workspace owner reference, both membership roles, revisions, and immutable audit history in one transaction.

## Approved D-017 break-glass model

Use a dedicated `personal_workspace_access_grants` entity for MVP. It is safer and smaller than a general exception framework.

Each grant contains target workspace, authorized SUPER_ADMIN, authorizing actor, purpose, scope, status, UTC grant/expiry/revoke times, and correlation/request ID.

Every protected Personal Workspace access revalidates an active, unexpired, matching grant and backend authorization. A workspace UUID or global SUPER_ADMIN role alone is never sufficient.

## Approved D-018 conflict model

Delete-versus-update conflict is modeled separately from sync operation status and entity deletion status.

Approved sync operation states are `PENDING`, `PROCESSING`, `ACKNOWLEDGED`, `CONFLICTED`, `FAILED`, `BLOCKED`.

Conflict records preserve both deletion tombstone and update payload/revision. Conflict resolution uses only PENDING, PROCESSING, RESOLVED, and REJECTED. Resolution is backend-authorized, auditable, and creates a new authoritative entity revision. An unresolved operation remains non-acknowledged.
