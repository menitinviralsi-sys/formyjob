# TUNTAS Schema Traceability

## D-015 / D-026 — Team Workspace Creation and Administration

| Requirement | PostgreSQL design | Enforcement location |
|---|---|---|
| Authenticated owner creates own workspace without global-role promotion | `team_workspaces.owner_user_id`, `workspace_members.organization_position` | Backend binds owner to authenticated account; atomic audited creation |
| SUPER_ADMIN administers workspaces; ADMIN only in explicit scope | `workspace_admin_scopes` | Current role check plus active workspace scope |
| Invitations follow OWNER → MANAGER → SPV → STAFF | `workspace_members.organization_position`, `reports_to_user_id`, invitation tables | Backend position, scope, and reporting validation |
| Membership provision/suspend/revoke | `workspace_members.status`, status metadata | CHECK, partial unique index, audited transaction |
| Global ADMIN not workspace ADMIN/OWNER | Separate global and workspace role fields | `users.global_role` vs `workspace_members.workspace_role` |

## D-016 — Team Workspace Owner Invariant

| Requirement | PostgreSQL design | Enforcement location |
|---|---|---|
| Exactly one owner | `team_workspaces.owner_user_id` | NOT NULL; owner membership trigger |
| Owner active member | `workspace_members.status` and `workspace_role` | Cross-table constraint trigger and transaction |
| Role OWNER | Workspace role check | `workspace_members.workspace_role` |
| No two active owners | Partial unique owner index | `(workspace_id) WHERE status=ACTIVE AND role=OWNER` |
| Atomic owner transfer | Transaction sequence | `team_workspaces.owner_user_id`, old/new membership, revisions, activity log |
| Final owner protected | Revoke/suspend guard | Service authorization and owner invariant trigger |
| Workspace closure | `team_workspaces.status/deleted_at` | Separate approved lifecycle; no silent closure |
| Membership history preserved | Non-deleted membership rows | Status/revision/activity history |

## D-017 — SUPER_ADMIN Personal Workspace Break-glass

| Requirement | PostgreSQL design | Enforcement location |
|---|---|---|
| No implicit access | No SUPER_ADMIN foreign key bypass | Backend authorization and grant lookup |
| Explicit target and purpose | `personal_workspace_access_grants.personal_workspace_id/purpose` | NOT NULL and length check |
| Authorized actor | `authorized_super_admin_user_id` | Global role validation trigger/service |
| Authorizing actor | `authorizing_user_id` | Foreign key and authorizer authorization |
| Narrow scope | `resource_scope` | Backend grant/resource match |
| UTC validity | `granted_at`, `expires_at` | CHECK and runtime revalidation |
| Revocation | `status`, `revoked_at`, `revoked_by` | CHECK and active grant validation |
| Correlation | `correlation_id` | Activity and grant audit |
| Immutable audit | `activity_logs` | Append-only design |

## D-018 — Delete-versus-Update Conflict

| Requirement | PostgreSQL design | Enforcement location |
|---|---|---|
| Base revision mismatch | `sync_operations.base_revision` and entity revision | Server sync transaction |
| Tombstone preserve | Entity deleted_at/deleted_by plus sync conflict payload | Entity and `sync_conflicts.deletion_tombstone` |
| Update payload preserve | `sync_conflicts.update_payload` | Sync conflict record |
| Prior revision preserve | `entity_revisions` and conflict base revision | Revision history |
| Explicit conflict state | `sync_operations.status=CONFLICTED` | CHECK/state transition service |
| Conflict resolution status | `sync_conflicts.resolution_status` | PENDING/PROCESSING/RESOLVED/REJECTED |
| No ACKNOWLEDGED before resolution | Sync acknowledged CHECK and resolution rule | Transaction/transition enforcement |
| New authoritative revision | `resolved_revision`, entity revision | Resolution transaction |
| Idempotent retry | `operation_id`, idempotency record, request hash | Unique operations and replay validation |
| BLOCKED operation's initial block time | `sync_operations.blocked_at` | Required by the BLOCKED-details check |

## D-019 — Workspace Roles

| Requirement | PostgreSQL design | Enforcement location |
|---|---|---|
| OWNER/ADMIN/MEMBER | `workspace_members.workspace_role` CHECK | Workspace role field |
| Global roles separate | `users.global_role` separate | Account role field |
| Global ADMIN not workspace ADMIN/OWNER | `workspace_admin_scopes` separate | Scoped grants and membership |
| Creator not owner | No automatic owner assignment | Creation service transaction |
| Explicit owner assignment | `team_workspaces.owner_user_id` + OWNER membership | Atomic creation/assignment transaction |

## Matter XOR Traceability

| Requirement | PostgreSQL design | Enforcement location |
|---|---|---|
| Personal or team, never both | Matter XOR CHECK | `matters.personal_workspace_id/team_workspace_id` |
| Personal owner equals workspace owner | Cross-table validation | Trigger/service |
| Team no personal workspace | Matter XOR plus trigger | Matter constraint |
| Tasks inherit scope | `tasks.matter_id` only | FK and composite follow-up checks |
| Follow-ups inherit scope | `follow_ups.matter_id` | FK/composite task FK |
| Collaborators stay in tenant | Matter/collaborator trigger | Active team membership cross-check |

## Tenant Isolation

| Requirement | PostgreSQL design | Enforcement location |
|---|---|---|
| Personal private | Owner FK and owner authorization | Personal workspace/matter queries |
| Team tenant isolated | `team_workspace_id` and membership | Matter and membership FK |
| No cross-workspace task | Task follows matter | Composite FK and trigger |
| No cross-workspace collaborator | Matter/collaborator membership check | Constraint trigger/service |
| No cross-workspace sync | Sync workspace ID and entity ID | Server sync authorization |

## UUID and UTC Traceability

| Requirement | PostgreSQL design | Enforcement location |
|---|---|---|
| UUID PK | UUID columns | Tables and composite keys |
| Offline create UUID | Client operation/entity UUID | Server uniqueness validation |
| Server authority | Server-populated timestamps and revisions | DB/service |
| UTC timestamps | TIMESTAMPTZ | UTC-aware application/server handling |

## Audit and Soft-delete Traceability

| Requirement | PostgreSQL design | Enforcement location |
|---|---|---|
| Append-only audit | `activity_logs` | Insert-only application role |
| Actor/action/target/time/context | Activity log columns | Activity creation service |
| Soft delete | deleted_at/deleted_by/revision | Entity tables |
| Conflict evidence retained | sync_conflicts payload/tombstone | Server resolution transaction |
| Permanent deletion policy later | expires_at and retention jobs | Open business/technical decision |
