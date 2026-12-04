# TUNTAS Security Guidelines

## Authentication

- Use authenticated API access.
- Do not bypass authentication for demos.
- Never place passwords, tokens, API keys, or secrets in source code.
- Store demo credentials outside source code and provision demo accounts securely.

## Authorization

Supported roles:

- SUPER_ADMIN
- ADMIN
- MEMBER
- PERSONAL

All protected operations require backend role and permission validation. Android menu visibility is not authorization.

Authorization must evaluate three independent inputs:

1. Authenticated user identity.
2. Global account role.
3. Active workspace membership role and matter-level access.

Every user must retain authorization to their Personal Workspace. Team membership must not remove personal access or expose personal matters.

## Team Workspace governance

- An authenticated eligible account may create its own Team Workspace; the backend assigns the
  caller as OWNER and does not change the global role.
- SUPER_ADMIN may administer Team Workspaces.
- ADMIN may administer only explicitly scoped Team Workspaces.
- SUPER_ADMIN, authorized scoped ADMIN, and authorized workspace OWNER/ADMIN may provision,
  activate, suspend, and revoke membership within their allowed scope.
- Workspace owners and other authorized administrators manage membership only within their
  authorized workspace scope.
- MEMBER and PERSONAL receive team access only through server-validated membership.
- Workspace UUIDs are never authorization credentials.
- Membership revocation removes Team Workspace access but does not delete Personal Workspace or personal matters.
- Workspace creation, updates, membership changes, revocation, and SUPER_ADMIN access require audit records.

## Approved Team Workspace closure

Closure:

- changes the Team Workspace status to CLOSED;
- retains workspace data, memberships, and audit history;
- preserves exactly one owner and active OWNER membership;
- rejects new matters and operational mutations;
- rejects new membership changes;
- permits reopening only through authorized backend administration;
- generates immutable closure/reopening audit events;
- does not imply physical deletion or Personal Workspace deletion.

## Approved Team Workspace closure security

A CLOSED Team Workspace:

- has no backend-authorized new matter or operational mutation;
- retains data, active membership history, and audit history;
- retains exactly one owner and an active OWNER membership;
- may be reopened only through authorized backend administration;
- generates immutable closure/reopening audit events;
- does not delete Personal Workspaces or personal data.

## Approved Personal Workspace break-glass access boundary

SUPER_ADMIN must not implicitly gain access to private Personal Workspace content.

Exceptional access requires a dedicated active break-glass grant containing explicit purpose, authorized grantor, narrow target and scope, UTC start/expiry times, status, and correlation/request ID. Access is revalidated by the backend on every protected operation.

Revocation or expiry immediately prevents new access. Access decisions and attempts are immutable in activity history.

## SUPER_ADMIN

A presentation account may exist as one demonstration SUPER_ADMIN account, provisioned through seed or secure provisioning.

SUPER_ADMIN access includes:

- Dashboard
- Case Management
- Task Management
- Follow-up
- Evidence
- Approval
- Personal Workspace
- Team Workspace
- User Management
- Workspace Management
- Analytics
- Notifications
- Sync Management
- System Settings

SUPER_ADMIN must not be granted automatically to all users.

## Demo account provisioning

The presentation SUPER_ADMIN account must be provisioned through an approved seed or administrative mechanism. Credentials must remain outside source control and application bundles.

The demo account must authenticate normally and receive SUPER_ADMIN permissions from backend role records. It must not receive an Android-only bypass or an unconditional backend bypass.

## Data protection

- Use HTTPS.
- Validate all API input.
- Apply least-privilege data access.
- Log operational events without unnecessary sensitive content.
- Use secure local storage for sensitive Android values.
- Review privacy and retention requirements before evidence or notification features.

## Authentication token lifecycle

Passwords use Argon2-compatible password hashing. Password hash values are never returned by API
schemas or logged. JWT access tokens validate signature, expiration, issuer, audience, subject,
and access-token type.

Refresh tokens are random opaque secrets stored only as SHA-256 hashes. Each refresh session has
an independent database record and token family. A valid refresh rotates the session; replay of
an old rotated token revokes the active family. Logout revokes the named session. Login attempts
use configurable limits and UTC lockout timestamps.

The first SUPER_ADMIN is provisioned only through an explicit management command. Credentials
come from environment variables or secure provisioning and must not be defaulted or printed.
The bootstrap is advisory-lock serialized, idempotent for the same existing SUPER_ADMIN, and does
not promote or alter existing non-Super-Admin accounts.

## Team Workspace administration authorization

Protected Team Workspace administration checks the current database account and global role for
every request. JWT role claims are presentation metadata and never override database state.

SUPER_ADMIN may administer all Team Workspaces. Global ADMIN requires an active
`workspace_admin_scopes` row for the target workspace. Workspace OWNER and workspace ADMIN
memberships may administer their own workspace; MEMBER and PERSONAL may not.

Workspace UUIDs do not confer authorization. Every membership mutation rechecks workspace status,
target membership status, account eligibility, and owner invariant. CLOSED workspaces reject
provisioning and membership mutation. The final active owner cannot be suspended or revoked
without transfer.

Ownership transfer is authorized only for the current OWNER of the target Team Workspace.
Workspace ADMIN membership, organization position (including MANAGER or SPV), SUPER_ADMIN, and
scoped global ADMIN do not independently authorize ownership transfer.

## Matter authorization

Matter reads and mutations recheck current account status and Matter tenant scope. Personal Matter
access requires ownership of the private Personal Workspace; SUPER_ADMIN has no implicit access.
Team Matter access requires Team Workspace membership plus Matter ownership or an active Matter
Collaborator role. Workspace OWNER/ADMIN roles do not grant access to every Matter.

Matter mutations are owner-authorized in the initial Matter API. Collaborator write behavior is
deferred until write roles are specified more completely. Delete and restore retain actor,
tombstone, revision, and append-only audit evidence.

## Task authorization

Task APIs revalidate the parent Matter, Matter owner, account status, Personal/Team tenant scope,
and workspace status. Matter collaborators have read access only; assigned users do not receive
implicit mutation authority.

Personal Task assignees must be the Personal Workspace owner or null. Team Task assignees must be
active members of the same Team Workspace. Cross-workspace assignment is denied. Task lifecycle
uses the existing `OPEN`, `IN_PROGRESS`, `COMPLETED`, and `CANCELLED` vocabulary; no transition
matrix is invented.

## FollowUp authorization

FollowUp APIs revalidate the parent Matter, account status, tenant scope, workspace status, and
Matter owner mutation authority. Personal FollowUp owner is the Personal Matter owner.
Team FollowUp owner defaults to the Team Matter owner; arbitrary reassignment is not implemented.
Collaborators remain read-only, and FollowUp ownership does not grant Matter access.
