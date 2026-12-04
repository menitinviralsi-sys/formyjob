# TUNTAS Product Specification

## Identity

- Name: TUNTAS
- Tagline: Every Matter. Followed Through.
- Category: Case / Matter Management & Follow-through

TUNTAS helps individuals and teams manage matters, responsibilities, work items, requests, and operational processes from start to finish. It is not a to-do list alone and is not an accounting application.

## Primary lifecycle

1. Create a case or matter.
2. Set category, priority, and deadline.
3. Assign responsibility.
4. Create a work checklist.
5. Execute work.
6. Follow up.
7. Collect evidence.
8. Review and approve.
9. Complete work.
10. Preserve timeline and activity history.

## Workspace modes

The product supports:

- Personal workspace
- Team workspace

Shared workspaces require ownership, membership, role, and permission checks in the backend.

## Core domains

- Dashboard
- Case and matter management
- Task and checklist management
- Follow-up
- Evidence
- Approval and collaboration
- Personal and team workspaces
- Users and workspace administration
- Analytics
- Notifications
- Synchronization
- System settings

## Roles

- SUPER_ADMIN
- ADMIN
- MEMBER
- PERSONAL

Role authorization is a backend responsibility. UI menu restrictions are convenience only.

## Feature states

Future UI surfaces must define loading, empty, success, and error states. Offline and synchronization states must be visible or recoverable where applicable.

## Module classification

| Module | Purpose | Primary users | Main actions | Required data | Dependencies | Permission | Release |
|---|---|---|---|---|---|---|---|
| Dashboard | Operational overview of matters and deadlines | All signed-in roles | View assigned, overdue, and recent matters | Matter, task, due date, follow-up, workspace | Matters, tasks, follow-ups | Workspace or personal visibility | MVP |
| Case / Matter Management | Create and manage a matter lifecycle | SUPER_ADMIN, ADMIN, MEMBER, PERSONAL | Create, view, edit, assign, close, reopen | Title, description, category, priority, deadline, owner, status | Auth, workspace, assignments | Create/edit by authorized roles | MVP |
| Task Management | Break matters into executable work | SUPER_ADMIN, ADMIN, MEMBER, PERSONAL | Create tasks, assign, complete, reorder | Task title, status, owner, due date | Matters | Matter edit and assignment rights | MVP |
| Follow-up Management | Record and schedule follow-through | SUPER_ADMIN, ADMIN, MEMBER, PERSONAL | Schedule, complete, postpone, reopen follow-up | Due date, note, status, owner | Matters, tasks | Matter participant rights | MVP |
| Evidence and Attachments | Preserve supporting documents and evidence | SUPER_ADMIN, ADMIN, MEMBER, PERSONAL | Upload, view, replace, remove, submit | File metadata, uploader, matter/task link | Matters, storage, approval | Submitter and authorized reviewer access | Phase 2 |
| Approval and Review | Review and decide submitted work | SUPER_ADMIN, ADMIN | Submit, approve, reject, request revision | Review state, decision, comments | Matters, tasks, evidence | Reviewer authority | Phase 2 |
| Personal Workspace | Organize personal matters | PERSONAL and any account owner | Create/view personal matters | Personal owner, personal matters | Auth | Owner-only | MVP |
| Team Workspace | Collaborate around shared matters | SUPER_ADMIN, ADMIN, MEMBER, PERSONAL | Create/view/manage team matters | Workspace, membership, roles | Auth, users, workspaces | Workspace membership and role | MVP |
| User Management | Administer accounts and roles | SUPER_ADMIN, ADMIN | Invite, deactivate, change role, view users | Account, role, membership | Auth, workspace | SUPER_ADMIN; scoped workspace administrator rights | Phase 2 |
| Workspace Management | Administer workspace settings and membership | SUPER_ADMIN, ADMIN | Create, configure, add/remove members | Workspace, owner, membership | Auth, users | SUPER_ADMIN or scoped workspace owner/admin | MVP foundation; advanced UI Phase 2 |
| Notifications | Surface assignments, deadlines, and decisions | All signed-in roles | Receive and mark notifications read | Recipient, event, delivery status | Matters, tasks, follow-ups | Recipient only | Phase 2 |
| Analytics and Reports | Summarize performance and operational state | SUPER_ADMIN, ADMIN | View summaries and reports | Aggregated matter/task/follow-up data | Matters, tasks, follow-ups | Administrative or authorized workspace scope | Phase 2 |
| Synchronization Management | Monitor and recover offline synchronization | SUPER_ADMIN, ADMIN, MEMBER, PERSONAL | Retry, resolve, inspect sync status | Outbox, server revision, errors | Offline mutations, backend sync | Owner; administrator may view workspace scope | MVP foundation |
| System Settings | Configure application and system policy | SUPER_ADMIN | Manage system settings | Settings, audit identity | Auth, authorization | SUPER_ADMIN | Future |

## MVP scope

The initial usable release must support this complete workflow:

1. Sign in and establish an authorized personal or team context.
2. Create a personal or team matter.
3. Set category, priority, deadline, owner, and optional collaborators.
4. Add a checklist or required tasks.
5. Update task and follow-up status.
6. Record follow-up actions and overdue follow-ups.
7. Review a timeline of activity.
8. Complete a matter and reopen it if explicitly approved.
9. Continue creating and updating matters while offline.
10. Synchronize pending mutations with server acknowledgement and conflict visibility.

MVP also includes Dashboard, Personal Workspace, Team Workspace, basic Synchronization status/recovery, notifications limited to in-app assignment/deadline state, and local loading/empty/error states.

Evidence/Attachments and Approval/Review are excluded from MVP as separate feature implementations, although the matter lifecycle state model must reserve types and activity events for later integration.

MVP Team Workspace governance is controlled:

- SUPER_ADMIN can create and administer Team Workspaces.
- ADMIN can create and administer Team Workspaces only within an explicitly authorized scope.
- SUPER_ADMIN and authorized ADMIN can provision, activate, suspend, or revoke Team Workspace membership.
- MEMBER and PERSONAL cannot independently create Team Workspaces or invite members.
- MEMBER and PERSONAL can view and use only Team Workspaces they are authorized to join.
- Workspace switching never removes Personal Workspace access.
- Self-service creation, invitations, links, codes, and public workspace discovery are deferred.

Exclusions:

- Advanced analytics and reports
- Full evidence storage and versioning
- Formal multi-stage approval
- System-wide settings UI
- Full notification delivery infrastructure
- AdMob SDK integration
- Super-admin UI administration before core authentication and authorization exist

## Role and permission matrix

Legend: Full = all authorized records; Own = owned personal records; Workspace = records in an accessible workspace; View means read-only.

| Operation | SUPER_ADMIN | ADMIN | MEMBER | PERSONAL |
|---|---|---|---|---|
| View personal matters | Full audited access | Own only unless approved | Own only | Own |
| View team matters | Full audited access | Managed workspace and matter permission | Member workspace and matter permission | Joined workspace and matter permission |
| Create personal matter | Yes | Yes | Yes | Yes |
| Create team matter | Yes | In managed workspace with permission | In permitted workspace | In joined workspace with permission |
| Edit matter | Full authorized access | Managed workspace | Assigned/collaborator or matter permission | Own personal matter or granted team permission |
| Delete matter | Full; requires confirmation | Managed workspace; requires confirmation | Matter policy permission | Own personal or granted team policy |
| Assign/reassign owner | Full authorized access | Managed workspace | Matter permission only | Own personal matter or granted team permission |
| Add/edit tasks | Full | Managed workspace | Assigned matter participants | Own personal or granted team permission |
| Record follow-ups | Full | Managed workspace | Matter participants | Own personal or granted team permission |
| Submit evidence | Full | Managed workspace | Granted submitter role | Own personal or granted team role |
| Approve/reject | Full | Authorized reviewer for workspace | Only if granted reviewer role | Only granted team role or approved personal policy |
| Manage users | Full | Scoped workspace members only | No | No |
| Manage workspaces | Full | Own/managed workspace settings | No | No |
| View analytics | Full | Scoped workspace analytics | No by default | Own personal summary only |
| Manage system settings | Full | No | No | No |
| Synchronization status | Full | Workspace scope | Own scope | Own scope |

## Identity, global roles, and workspace roles

### Identity

A user has one account and one UUID identity.

### Global account role

Global roles remain:

- SUPER_ADMIN
- ADMIN
- MEMBER
- PERSONAL

Global role and workspace membership role are separate authorization inputs. The global role does not define the user's rights inside every Team Workspace.

PERSONAL is not a restriction preventing team participation. Every eligible account may join or be assigned to one or multiple Team Workspaces unless a future explicit decision says otherwise.

### Workspace membership role

A workspace membership record may grant a workspace-level role such as owner, administrator, or member. Exact workspace role names and limits are finalized during database/authentication engineering.

Authorization for a team matter requires:

1. A valid authenticated user.
2. Membership in the matter's Team Workspace.
3. The workspace-level membership role.
4. Matter-level owner/collaborator/access rights.

Workspace membership alone does not grant access to every matter.

Every user retains access to a Personal Workspace even when joining or switching Team Workspaces.

PERSONAL data is isolated to the account owner unless explicit sharing is introduced in a later approved capability.

Backend authorization is authoritative for every operation. Android role/menu restrictions are presentation only.

## Personal versus team ownership

- Personal Workspace: exactly one owner and one personal UUID context.
- Personal matter: belongs to exactly one Personal Workspace and owner user.
- Personal matters are private by default and are never exposed because the owner joins a Team Workspace.
- Team Workspace: exactly one UUID context, one owner or administrator arrangement, and a membership list.
- Team matter: exactly one owning Team Workspace and optional collaborators who are members of that workspace.
- A team collaborator must have both workspace membership and a matter-level permission.
- Workspace membership alone does not grant access to all matter content.
- SUPER_ADMIN may access all authorized operational data for support and administration, but such access must be audited and backend-authorized.

## Revised role and permission matrix

| Operation | SUPER_ADMIN | ADMIN | MEMBER | PERSONAL |
|---|---|---|---|---|
| Access own Personal Workspace | Yes | Yes | Yes | Yes |
| Create personal matters/tasks/follow-ups | Yes | Yes | Yes | Yes |
| View own Personal Workspace matters | Full operational access | Own only unless approved | Own only | Own only |
| Join or have membership in Team Workspaces | Yes | Yes, per policy | Yes, multiple | Yes, unless future restriction approved |
| Switch active workspace context | Yes | Yes | Yes | Yes |
| View team matters | Full, backend-audited | In managed workspaces, with matter permission | In member workspaces, with matter permission | In joined workspaces, with matter permission |
| Create team matter | Yes | In managed workspace with create permission | In workspace with create permission | In joined workspace with create permission |
| Edit matter | Full authorized access | Managed workspace and matter permission | Assigned owner/collaborator or matter permission | Own personal matter; team permission only if granted |
| Assign/reassign team owner | Full authorized access | Workspace-admin or matter permission | Matter permission only | Not for team matters unless explicitly granted |
| Add/edit tasks and follow-ups | Full | Workspace/matter permission | Workspace/matter permission | Own personal data or granted team permission |
| Delete matter | Full, confirmed | Workspace/matter policy | Matter policy | Own personal or granted team policy |
| View/approve/review evidence | Full | Authorized workspace reviewer | Only if granted matter/reviewer role | Own personal or granted team role |
| Manage workspace members | Full | Own/managed workspace | No unless granted workspace administrator permission | No unless granted workspace administrator permission |
| Manage workspace settings | Full | Own/managed workspace | No unless granted workspace administrator permission | No unless granted workspace administrator permission |
| View analytics | Full | Scoped workspace or authorized personal summary | Assigned/workspace summary only if granted | Own personal summary |
| Manage system settings | Full | No | No | No |

Joining a Team Workspace never removes or restricts Personal Workspace access.

## Controlled Team Workspace governance

### Workspace roles

- Workspace owner: owns or is primarily responsible for a Team Workspace and has the owner rights granted by policy.
- Workspace administrator: has scoped administration rights for one or more explicitly assigned Team Workspaces.
- Workspace member: has authorized participation rights but cannot independently administer workspace membership unless also granted such capability.
- Global SUPER_ADMIN: may administer all Team Workspaces and memberships according to audited backend policy.
- Global ADMIN: may administer only workspaces in an explicitly authorized scope; global ADMIN is not automatically unrestricted.

### Workspace creation

- An authenticated eligible account may create its own Team Workspace and is assigned OWNER.
- The backend does not allow the caller to assign another owner or elevate its global role.
- SUPER_ADMIN and authorized ADMIN may administer within their global or explicit workspace scope.

### Membership management

- SUPER_ADMIN, authorized scoped ADMIN, and authorized workspace OWNER/ADMIN may provision,
  activate, suspend, or revoke membership within their allowed scope.
- MEMBER and PERSONAL cannot directly add members or issue invitations.
- Membership status and history are auditable.
- Revocation removes team access according to server authorization and must not delete Personal Workspace or personal matter data.
- Membership revocation is not account deletion or workspace deletion.

### Deferred capabilities

The following are excluded from MVP:

- Self-service invitations outside OWNER → MANAGER → SPV → STAFF
- Invitation links
- Invitation codes
- Public workspace discovery

## Approved Team Workspace closure

A Team Workspace may transition to `CLOSED`.

Closure:

- retains existing workspace data;
- retains membership history;
- retains audit history;
- prevents new matters and operational mutations;
- preserves exactly one owner and active-owner invariant;
- does not revoke or delete the owner's Personal Workspace;
- does not imply physical deletion or a retention period.

Reopening requires authorized backend-controlled administration and generates an immutable audit event.

Closure and reopening membership rules do not change a user's Personal Workspace or personal matters.

## Core business workflows

### 1. Personal matter lifecycle

- Actor: PERSONAL account owner.
- States: Draft, Open, In Progress, Completed, Reopened, Cancelled.
- Transition: create Draft; open when required fields are valid; move to In Progress through task execution; complete after all mandatory tasks are complete; reopen only while the account has edit permission.
- Validation: title, owner, category, priority, and deadline must satisfy the approved schema.
- History: creation, edits, assignment, task changes, follow-ups, completion, reopening, and synchronization events.

### 2. Team matter lifecycle

- Actor: workspace member with matter permission.
- States: the same lifecycle as personal matters plus Pending Review only when evidence/approval is enabled.
- Transition: workspace member creates Open/In Progress matter; participants execute; completion requires mandatory tasks and applicable review policy.
- Validation: workspace existence, membership, matter tenant, owner membership, and permissions.
- History: workspace-scoped creation, assignment, participant changes, task changes, follow-ups, review decisions, and completion.

### 3. Assignment and reassignment

- Actor: matter editor or authorized administrator.
- Rules: owner must belong to the personal owner scope or team workspace; collaborators must be workspace members.
- Reassignment creates an activity event and a new notification event.
- Offline reassignment uses normal outbox rules and is rejected if server authorization or membership differs.

### 4. Follow-up and overdue handling

- Actor: matter owner or participant.
- Rules: follow-up must have a due date, owner, and valid status. It can be Pending, Completed, Postponed, or Cancelled.
- Overdue is derived from due date and not dependent on manual status.
- Completing or postponing creates activity history. Postponement records the prior and new due date.

### 5. Evidence submission

- Actor: submitter and later reviewer.
- Phase 2 workflow: attach evidence, submit, review, approve/reject/request revision.
- Validation: file type, size, malware policy, storage quota, matter/task relationship, and uploader permission.
- History: upload, removal, submission, and review decisions.

### 6. Review and approval

- Actor: authorized reviewer.
- States: Pending Review, Approved, Rejected, Revision Required.
- Only evidence-linked or task-complete matters enter review unless a workspace policy allows direct review.
- The decision and comment are immutable audit records; reopening creates a new decision cycle.

### 7. Rejection and revision

- Actor: reviewer and submitter.
- A rejection or revision request returns the matter/task to In Progress or a dedicated Revision state.
- Required revisions are visible to the submitter and owner.
- Re-submission creates a new review cycle.

### 8. Completion and reopening

- Completion requires mandatory tasks complete and no unresolved required review.
- Reopening requires owner or authorized reviewer permission and records the reason and prior completion timestamp.
- Audit history is append-only.

### 9. Offline creation and synchronization

- Actor: any account with server permissions.
- Local creation receives a UUID and UTC timestamps.
- The mutation enters the outbox and remains visible as Pending.
- Server validation rechecks identity, workspace membership, revision, and permissions.
- Server acknowledgement records accepted revision and removes the outbox operation.

### 10. Synchronization conflict resolution

- Actor: affected user or administrator.
- Preconditions: revision mismatch, delete/update conflict, stale workspace permission, or duplicate operation.
- Validation: never move cross-workspace data; never overwrite server-authoritative identity or permissions.
- Resolution: accept no-op or exact duplicate, preserve non-conflicting fields, require explicit confirmation for conflicting fields, or mark blocked.
- History: conflict detection, selected resolution, server revision, and resulting mutation remain auditable.

## Data ownership and tenancy

- Every server record belongs to a user tenant, workspace tenant, or both as explicitly defined.
- Personal records must include the owner UUID and cannot be queried cross-owner.
- Team records must include workspace UUID and are visible only to authorized members.
- Evidence, timeline, notification, and outbox records must inherit the owning matter/user/workspace scope.
- Cross-workspace assignment or collaborator sharing is forbidden unless a future approved capability explicitly defines it.
- SUPER_ADMIN access is audited and must remain subject to backend authorization policy.
- Audit history should retain immutable actor, action, timestamp, entity, previous state, and resulting state where applicable.

## OPEN DECISION - detail policies

The following details require external approval before database/API implementation:

- Default personal-matter retention period after deletion.
- Workspace data retention and account deactivation policy.
- Evidence storage format, versioning, malware rules, size limits, and retention period.
- Deadline and follow-up overdue notification schedule.
- Delete-versus-update conflict confirmation UI behavior.
- Whether TEAM matters may be reassigned to users outside the current workspace in a future sharing model.
