# TUNTAS Synchronization State Machine

The synchronization design separates:

1. sync operation status;
2. entity deletion status;
3. conflict resolution status.

No status in one machine implicitly changes another status.

## Contract finalization

- Sync state values use constrained VARCHAR.
- `entity_revisions` is the append-only revision journal; entity revision columns remain fast current-version values.
- Idempotency key scope is `(operation_id, client_user_id)`.
- Request hash mismatch is an error and never replay success.

Sync Operation Option A is final:

- Sync operations use only PENDING, PROCESSING, ACKNOWLEDGED, CONFLICTED, FAILED, and BLOCKED.
- Conflict resolution uses PENDING, PROCESSING, RESOLVED, and REJECTED.
- `RESOLVED` is never a valid sync operation state.

## 1. Sync operation status

### PENDING

- Entry: client app creates a valid outbox operation.
- Meaning: operation is not yet processed by the server.
- Actor: Android sync outbox or backend sync dispatcher.
- Retry: eligible immediately or after backoff.
- Evidence: request payload, operation UUID, request hash, base revision.
- Exit: PROCESSING, FAILED, or BLOCKED.

### PROCESSING

- Entry: server atomically claims operation.
- Meaning: operation is being authorized and applied.
- Actor: backend sync transaction.
- Retry: not retried by another worker concurrently; processing lease must be checked.
- Exit: ACKNOWLEDGED, CONFLICTED, FAILED.

### ACKNOWLEDGED

- Entry: mutation persisted and conflict resolved or not conflicted.
- Meaning: server has accepted and can report authoritative result revision.
- Actor: backend sync transaction.
- Retry: replay returns original acknowledgement and cannot duplicate mutation.
- Exit: terminal in normal operation; an outbox cleanup may occur only after client confirmation.

### CONFLICTED

- Entry: base revision mismatch or delete-versus-update conflict.
- Meaning: operation must not be acknowledged or silently overwritten.
- Actor: backend sync detector.
- Retry: retry remains idempotent but cannot auto-resolve.
- Exit: ACKNOWLEDGED after conflict resolution or FAILED by explicit backend policy.

### FAILED

- Entry: permanent validation, authorization, malformed payload, or processing failure.
- Meaning: operation did not succeed but evidence remains.
- Actor: backend sync worker.
- Retry: only after correcting input or approved retry policy.
- Exit: PENDING for an approved retry or terminal blocked/rejected state.

### BLOCKED

- Entry: policy, permission, workspace, or human decision prevents processing.
- Meaning: automatic retry is unsafe until conditions change.
- Actor: backend authorization or policy engine.
- Required fields: stable reason code, human-safe description, affected scope, first blocked time (`blocked_at`).
- Required fields: `blocked_reason_code`, `blocked_description`, `next_attempt_at` or null while human recovery is required.
- Retry: a BLOCKED operation is never mutated back to PENDING. An authorized retry creates a separate PENDING operation with a new UUID and `retry_of_operation_id`.
- Exit: remains BLOCKED; only a new retry operation can enter PENDING.

## 2. Sync operation transition matrix

| Initial | Allowed next | Actor/process | Condition | Revision | Acknowledgement |
|---|---|---|---|---|---|
| PENDING | PROCESSING | Sync worker | Authenticated, hash valid, tenant authorized | No change | No |
| PENDING | FAILED | Sync worker | Permanent invalid payload or authorization | No change | No |
| PROCESSING | ACKNOWLEDGED | Sync transaction | Mutation applied, no conflict | Increment result_revision | Yes |
| PROCESSING | CONFLICTED | Sync transaction | Revision mismatch/delete-update conflict | Preserve prior/server revision | No |
| PROCESSING | FAILED | Sync worker | Unexpected or permanent processing failure | No authoritative result | No |
| CONFLICTED | PROCESSING | Authorized conflict resolver | Explicit resolution attempt begins | No change until accepted | No |
| CONFLICTED | FAILED | Backend policy | Resolution is rejected or cannot proceed | No automatic increment | No |
| CONFLICTED | ACKNOWLEDGED | Backend sync transaction | Conflict resolution is RESOLVED; mutation/revision persisted; idempotency recorded | Increment result_revision once | Yes |
| FAILED | PENDING | Sync worker/user | Corrected input or approved retry | No change until reapplied | No |
| BLOCKED | NEW PENDING OPERATION | Authorized retry | New UUID, reference to old operation, revalidation and separate idempotency | No change to old operation | No |

Terminal operation states: ACKNOWLEDGED and intentionally failed/rejected operations. ACKNOWLEDGED never follows unresolved conflict.

## 3. Conflict resolution status

### PENDING

- Entry: delete-versus-update mismatch detected.
- Meaning: evidence retained, waiting for user/authorized resolver.
- Retry: operation remains idempotently blocked.
- Exit: PROCESSING or REJECTED.

### PROCESSING

- Entry: authorized resolver claims the conflict.
- Meaning: a resolution decision is being applied.
- Actor: backend resolution transaction.
- Exit: RESOLVED or REJECTED.

### RESOLVED

- Entry: resolver's accepted decision is persisted.
- Meaning: authoritative server revision produced.
- Actor: backend.
- Effect: conflict resolution is persisted as RESOLVED and the sync operation remains eligible for a later ACKNOWLEDGED transition.
- Exit: terminal.

### REJECTED

- Entry: resolution denied or conflict invalid.
- Meaning: no entity revision is silently created.
- Actor: backend resolver/administrator.
- Effect: sync operation FAILED or remains CONFLICTED according to policy.
- Exit: terminal unless a new resolution is initiated.

## 4. Conflict resolution transition matrix

| Initial | Next | Actor | Condition | Entity revision |
|---|---|---|---|---|
| PENDING | PROCESSING | Authorized resolver | Matching workspace/matter permission | No change |
| PENDING | REJECTED | Authorized resolver/backend | Invalid or unauthorized resolution | No change |
| PROCESSING | RESOLVED | Backend resolution transaction | Resolution payload validated and persisted | One new server revision |
| PROCESSING | REJECTED | Backend resolver | Resolution denied, invalid, or stale | No change |

## 5. Entity deletion/tombstone status

These lifecycle states are conceptual, not values in a separate persisted `deletion_status` column. Persisted entity state uses `deleted_at`, `deleted_by`, and entity revisions; revision history and activity audit preserve transitions. `RESTORED` clears the current tombstone while recording a new restore revision. `PERMANENT_DELETED` means physical removal through a separate approved retention operation and is not stored as a surviving row state. Entity deletion remains separate from sync operation status:

| State | Meaning | Permanent deletion |
|---|---|---|
| ACTIVE | Entity exists normally | Not applicable |
| SOFT_DELETED | Entity has deletion tombstone and revision | Prohibited while unresolved sync/conflict evidence needs it |
| RESTORED | Entity is restored under server-authorized resolution | Requires new authoritative revision |
| PERMANENT_DELETED | Approved retention policy has elapsed | Only after audit/conflict retention eligibility |

The deletion tombstone must preserve:

- entity UUID;
- deleted_at;
- deleted_by;
- prior revision;
- server tombstone revision;
- correlation or operation ID.

Permanent deletion must not occur while an unresolved delete-versus-update conflict refers to it or while audit retention requires it.

## 6. Room responsibilities

- Store an operation UUID and stable request hash.
- Store operation status locally as a presentation projection.
- Keep operation evidence until server acknowledgement.
- Keep deletion tombstone/update payload locally for offline conflict display.
- Retry only with the same operation UUID and payload hash.
- Do not delete Room outbox row on network timeout or server conflict.
- Remove Room outbox row only after server acknowledgement for same operation UUID.
