# TUNTAS Synchronization Strategy

## Core model

TUNTAS uses hybrid online/offline operation:

- Room provides Android UI data.
- PostgreSQL is authoritative for shared and permission data.
- Offline mutations are stored in a sync outbox.
- WorkManager performs synchronization.
- Outbox entries remain until server acknowledgement.

## Requirements

- Idempotency for retried operations
- Stable client operation identifiers
- Server confirmation before outbox deletion
- Conflict detection and documented resolution
- Revision or version tracking
- Retry, backoff, and failure visibility
- Correct handling of deletion and restore
- No direct Android access to PostgreSQL

## Conflict handling

The synchronization design must distinguish:

- no conflict
- create-versus-create conflict
- update-versus-update conflict
- delete-versus-update conflict
- permission or workspace conflict

## Validated MVP workflow

1. Create or edit an operation locally and append it to the sync outbox.
2. Assign a stable UUID operation ID and preserve UTC timestamps.
3. Mark the operation pending and keep it visible in the UI.
4. Send the operation through the authenticated API.
5. On successful server acknowledgement, record the server revision and remove the operation only after confirmed persistence.
6. On transient failure, retain the operation and schedule WorkManager retry.
7. On permanent validation or permission failure, keep the operation visible as blocked and require user intervention or cancellation.
8. On conflict, show a server-authoritative resolution screen or a documented non-destructive merge. Never silently overwrite data.

Recommended baseline resolution policy:

- New local creates that have no server counterpart are accepted when valid.
- Field-level updates use revision comparison.
- Delete-versus-update requires explicit confirmation; server audit history is retained.
- Permission/workspace changes reject the operation and do not move it to another workspace.
- Server-authoritative identity and membership checks always win.

## Approved delete-versus-update conflict policy

When a client deletes an entity while another client updates the same base revision:

1. Detect the base-revision mismatch on the server.
2. Preserve the deletion tombstone.
3. Preserve the update operation and relevant prior revision.
4. Move the operation to `CONFLICTED`.
5. Do not acknowledge it as successfully synchronized.
6. Require backend-authorized explicit conflict resolution.
7. Record resolution actor, decision, UTC time, and correlation/request ID.
8. Produce a new server revision after resolution.

Recommended operation states:

- `PENDING`
- `PROCESSING`
- `ACKNOWLEDGED`
- `CONFLICTED`
- `FAILED`
- `RESOLVED`

Sync operation status describes synchronization progress. Entity deletion status describes the tombstone. Conflict resolution status describes the separate delete/update decision. These statuses must not be conflated.

## Workspace-aware synchronization

- Personal outbox operations belong to one Personal Workspace and owner.
- Team outbox operations belong to exactly one Team Workspace.
- Server synchronization rechecks authenticated identity, Personal/Team Workspace ownership, membership, and matter permission.
- Membership in one Team Workspace must not authorize outbox operations for another.
- Switching the active workspace must not transfer an operation or matter across workspace scopes.
- Conflict resolution must not grant team visibility to personal matters or expose unrelated workspace data.
