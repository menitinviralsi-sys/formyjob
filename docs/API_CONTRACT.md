# TUNTAS API Contract

## Protocol

- REST over HTTPS
- Version prefix: `/api/v1`
- JSON request and response bodies
- UTC timestamps
- UUID identifiers
- Pydantic validation
- FastAPI error handling

## General requirements

Every endpoint must define:

- Authentication requirements
- Authorization requirements
- Request validation
- Response schema
- Error response behavior
- Idempotency behavior where mutations may be retried

## Expected resources

The final contract will cover, as phases approve them:

- Authentication and authorization
- Users
- Workspaces
- Members and permissions
- Cases and matters
- Tasks and checklists
- Follow-ups
- Evidence
- Reviews and approvals
- Notifications
- Synchronization
- Analytics
- System settings

No endpoint is part of Phase 00.1; exact paths and fields are deferred.

## Phase 02C.3C.1 authentication and workspace context

The following MVP endpoints are implemented:

- `POST /api/v1/auth/login`
- `POST /api/v1/auth/refresh`
- `POST /api/v1/auth/logout`
- `GET /api/v1/auth/me`
- `GET /api/v1/workspaces`
- `GET /api/v1/workspaces/{workspace_id}`

Login uses email/password and returns separate access and refresh tokens. Refresh performs a
server-persisted session rotation; replay and logout invalidate the appropriate refresh session.
Logout requires the current access token and the refresh token to revoke. `/auth/me` exposes only
identity fields and never exposes credential hashes.

Workspace list/detail reads distinguish Personal and Team Workspace access. Team access requires an
ACTIVE membership and a Team Workspace that is ACTIVE or CLOSED. Suspended/revoked memberships and
SUSPENDED/soft-deleted workspaces are not exposed. CLOSED workspaces are readable but report
`mutations_allowed=false`. Super Admin role does not imply Personal or Team Workspace access.

## Phase 02C.3C.2 Team Workspace administration

The following administration endpoints are implemented:

- `POST /api/v1/workspaces`
- `GET /api/v1/workspaces/{workspace_id}/members`
- `POST /api/v1/workspaces/{workspace_id}/members`
- `PATCH /api/v1/workspaces/{workspace_id}/members/{user_id}`
- `DELETE /api/v1/workspaces/{workspace_id}/members/{user_id}`

`POST /api/v1/workspaces` requires an authenticated active account and creates a Team Workspace
owned by that same account. `owner_user_id` may be omitted or must match the authenticated
account; clients cannot assign another owner or elevate the caller's global role. Membership
administration remains scoped to SUPER_ADMIN, an authorized global ADMIN, or an authorized
workspace OWNER/ADMIN.

Membership creation accepts `user_id` or exact `email` and requires an existing active account.
Workspace roles are `OWNER`, `ADMIN`, or `MEMBER`. Owner replacement uses the existing atomic
owner-transfer service and is authorized only for the current workspace OWNER; workspace ADMIN
and platform administrators cannot transfer ownership. `PATCH` accepts one of a role or status
transition per operation. Revoked memberships remain historical and cannot be silently
reactivated. Suspended memberships may be activated with `status=ACTIVE`.

Workspace mutation is denied while CLOSED or SUSPENDED. `DELETE` is an explicit revoke transition
and not a row deletion.

## Phase 02C.4.1 Matter Management

Matter endpoints:

- `POST /api/v1/workspaces/{workspace_id}/matters`
- `GET /api/v1/workspaces/{workspace_id}/matters`
- `GET /api/v1/matters/{matter_id}`
- `PATCH /api/v1/matters/{matter_id}`
- `DELETE /api/v1/matters/{matter_id}`
- `POST /api/v1/matters/{matter_id}/restore`
- `GET /api/v1/matters/{matter_id}/timeline`

Personal Matters require Personal Workspace ownership and remain private. Team Matters require
active membership and retain the existing XOR tenant constraint. Matter reads allow the owner or
an active MatterCollaborator with `OWNER`, `EDITOR`, or `VIEWER`. Matter mutations are
owner-authorized in this phase; collaborator write administration remains outside scope.

Updates require `base_revision`; stale revisions return HTTP 409. Delete is a soft-tombstone
operation and restore clears the tombstone while preserving historical revisions. Timeline returns
paginated safe ActivityLog events and never accepts audit mutations.

## Phase 02C.4.2 Task Management

Task endpoints:

- `POST /api/v1/matters/{matter_id}/tasks`
- `GET /api/v1/matters/{matter_id}/tasks`
- `GET /api/v1/tasks/{task_id}`
- `PATCH /api/v1/tasks/{task_id}`
- `DELETE /api/v1/tasks/{task_id}`
- `POST /api/v1/tasks/{task_id}/restore`

Task scope is derived only from `matter_id`; no redundant workspace identifier is accepted. Task
list supports status, assignee, due-date, search, pagination, and stable sequence/creation ordering.
Normal lists exclude soft-deleted Tasks.

Task mutation is Matter-owner-authorized in this phase. Matter collaborators retain read access
only. Personal assignees must be the Personal Workspace owner or null. Team assignees must be
active members of the same Team Workspace. Status values remain `OPEN`, `IN_PROGRESS`,
`COMPLETED`, and `CANCELLED`.

Matter detail responses include derived `total_tasks`, `completed_tasks`, `pending_tasks`, and
`calculated_progress_percentage`; soft-deleted Tasks are excluded.

## Phase 02C.4.3 FollowUp Management

FollowUp endpoints:

- `POST /api/v1/matters/{matter_id}/follow-ups`
- `GET /api/v1/matters/{matter_id}/follow-ups`
- `GET /api/v1/follow-ups/{follow_up_id}`
- `PATCH /api/v1/follow-ups/{follow_up_id}`
- `DELETE /api/v1/follow-ups/{follow_up_id}`
- `POST /api/v1/follow-ups/{follow_up_id}/restore`

FollowUps belong to one Matter and may reference one Task in the same Matter. Owner reassignment
is not implemented; FollowUp owner defaults to the Matter owner. Rescheduling preserves
`previous_due_at`. Completion sets UTC `completed_at`; reopening/other statuses clear it only
according to the implemented status semantics. Status values are `PENDING`, `COMPLETED`,
`POSTPONED`, and `CANCELLED`.

Normal lists exclude soft-deleted FollowUps and can filter status, owner, Task, due date,
overdue, upcoming, and text search.

## Workspace-aware contract implications

Future endpoints must identify authentication, active Personal/Team Workspace context, and server-authorized workspace membership.

The contract must distinguish:

- Personal Workspace operations from Team Workspace operations.
- Global account role from workspace membership role.
- Workspace membership from matter-level collaborator permission.
- Personal matter owner from team matter owner/workspace owner.

Team endpoints must reject unrelated workspace IDs and prevent cross-workspace assignment or data visibility. Personal endpoints must use the owner identity and private Personal Workspace scope.

### Organization position and invitation permissions

`GET /api/v1/workspaces/{workspace_id}/organization-position` requires an authenticated active
Team Workspace member. The response includes the workspace-scoped `organization_position`,
`workspace_role`, and server-derived `can_invite_manager`, `can_invite_spv`,
`can_invite_staff`, and `can_manage_personnel` flags. Android may use these values to present
eligible actions, but invitation creation and acceptance must continue to revalidate the current
position, workspace membership, and reporting relationship in the backend. Global account roles
do not grant organization-position permissions.

New invitees request and verify an invitation-purpose OTP, then use the returned one-time
`grant_id` to list matching invitations and accept one. Acceptance consumes that email-bound,
purpose-bound grant atomically with account and membership creation; the OTP is not submitted a
second time. Existing accounts accept only with an authenticated identity whose email matches the
invitation.

## MVP workspace governance operations

Protected operations require backend authorization for:

- Creating a Team Workspace for the authenticated owner; the caller cannot select another owner.
- Updating a Team Workspace through authorized administration.
- Provisioning, activating, suspending, or revoking membership.
- Viewing a Team Workspace.
- Creating, viewing, or editing a Team Matter.
- Assigning matter collaborators.
- Accessing Personal Workspace data.
- SUPER_ADMIN audited access.

ADMIN scope must be verified against the target workspace. Creating one's own Team Workspace
does not grant access to other workspaces or change global role. MEMBER and PERSONAL workspace
UUID access must not be inferred from possession of the UUID; server membership remains mandatory.

Invitation links, invitation codes, and public workspace discovery are not part of MVP endpoints.

## Data-model implications

Team endpoints must include server-authoritative workspace, membership, and matter identifiers; workspace UUIDs do not grant access.

Matter mutation payloads must preserve:

- creator separate from owner;
- personal versus team ownership exclusivity;
- parent matter scope for tasks/follow-ups;
- base revision for concurrency;
- stable client operation UUID for idempotency.

## Approved break-glass and conflict contracts

Break-glass protected operations must carry normal authentication and be authorized against an active `personal_workspace_access_grant`. The target Personal Workspace and requested scope must match the grant.

Conflict-related synchronization responses must identify operation status and conflict resolution status separately. An unresolved conflict must never return `ACKNOWLEDGED`. Conflict resolution requires explicit backend authorization and produces a new authoritative revision.

### Phase 02D.5 conflict management

Authenticated conflict endpoints:

- `GET /api/v1/sync/conflicts?resolution_status={PENDING|PROCESSING|RESOLVED|REJECTED}`
- `GET /api/v1/sync/conflicts/{conflict_id}`
- `POST /api/v1/sync/conflicts/{conflict_id}/resolve`

Conflict records include the originating operation/account, workspace and Matter, entity and
operation type, base/current server revisions, classification, local request and server snapshot,
resolution state/action, new resolution operation UUID when applicable, resolved revision, and
timestamps. The stale-mutation `409` response includes `conflict_id` so Android can retain the
server record reference in Room.

List/detail access is restricted to the originating account and requires current Matter read
access. Resolutions revalidate current account, Matter/workspace access, entity state, permissions,
and revision. Inaccessible conflicts are not exposed as other accounts' records.

Resolution request fields are `action`, `expected_server_revision`,
`resolution_operation_id`, and optional `changes`:

- `ACCEPT_SERVER` requires no new operation UUID or changes. The server state is retained and
  audited; Android updates its Room projection only after success.
- `REAPPLY_LOCAL` requires a new UUID and the latest server revision. The normal entity mutation
  service revalidates the original local intent and creates the new revision.
- `MANUAL` requires a new UUID, latest revision, and explicit field patch. It is offered only for
  update conflicts. The backend validates the patch with the normal entity request schema.
- Delete conflicts support only actions currently authorized and returned by `available_actions`;
  there is no automatic merge or last-write-wins.

After a resolution is reserved, clients persist and replay the same action, body, and new operation
UUID after ambiguous network failures. The original operation remains `CONFLICTED`; resolution
state is separate and audited in append-only ActivityLog.

Team Workspace closure and reopening are backend-administered operations. After closure, workspace mutation endpoints must reject new matters, memberships, tasks, follow-ups, and other operational mutations. Read access remains policy-dependent and must preserve existing tenant authorization.
