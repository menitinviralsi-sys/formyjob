# TUNTAS Idempotency and Sync Implementation Specification

## 1. Operation UUID uniqueness

`sync_operations.operation_id` is globally unique.

`idempotency_records.operation_id` is primary key and references the operation.

The replay scope is `(operation_id, client_user_id)`.

## 2. Replay rules

| Scenario | Required result |
|---|---|
| Same UUID, same client, same hash | Return original safe replay result |
| Same UUID, different client | Reject operation collision |
| Same UUID, same client, different hash | Reject hash mismatch |
| Same operation committed but server returns timeout | Replay ACK/authorized result from idempotency record |
| Operation transaction rolled back | No mutation or revision; retry may proceed |
| PENDING retry | Reuse UUID and hash |
| FAILED retry | Reuse UUID and hash only after correction/retry policy |
| BLOCKED retry | Create a new UUID and idempotency record referencing the old operation |
| Unprocessed operation targeting CLOSED workspace | Transition old operation to BLOCKED with reason `WORKSPACE_CLOSED`; no new revision |
| BLOCKED operation after reopening | No silent replay. A new authorized operation may retry after revalidation |

## 3. Concurrent duplicate requests

The first transaction creates/claims the operation. Concurrent duplicate request:

- inserts or reads idempotency record;
- obtains operation lock;
- waits for result or returns a safe processing state;
- cannot create a second mutation or revision.

The idempotency record and entity mutation must be committed atomically when possible.

## 4. Expiration and retention

Idempotency records should not expire before:

- operation ACKNOWLEDGED evidence is safe;
- client retry window is complete;
- conflict/tombstone retention requirement is met.

Expiration is not a reason to process the same operation payload twice. Cleanup is a separate retention process.

## 5. Sync operation state rules

| State | Meaning | Allowed retry |
|---|---|---|
| PENDING | Waiting for processing | Yes |
| PROCESSING | Claimed and active | Lease recovery only |
| ACKNOWLEDGED | Mutation accepted and result persisted | Replay only |
| CONFLICTED | Mismatch preserved, awaiting resolution | No automatic mutation |
| FAILED | Permanent or processing failure | Only after correction |
| BLOCKED | Policy/permission prevents processing | Only after recovery |

## 6. Conflict acknowledgement sequence

1. Detect revision mismatch.
2. Create or update sync conflict.
3. Preserve tombstone and update payload.
4. Set sync operation CONFLICTED.
5. Resolve by authorized actor.
6. Create one authoritative entity revision.
7. Set sync conflict RESOLVED.
8. Keep the sync operation in CONFLICTED until all acknowledgement prerequisites are persisted.
9. Persist ACKNOWLEDGED and result revision in a single safe transaction.
10. Return acknowledgement.

No unresolved conflict may become ACKNOWLEDGED.

## 7. FAILED recovery

FAILED operations preserve:

- request hash;
- payload;
- base revision;
- error code;
- attempt count;
- timestamps.

Retry is allowed only after:

- payload correction;
- authorization/permission correction;
- approved replay policy.

No retry may create duplicate entity revision if the original operation actually committed. Idempotency and server transaction commit state resolve this.

## 8. BLOCKED recovery

BLOCKED operations preserve:

- reason code;
- human-safe description;
- first blocked time (`blocked_at`);
- affected scope;
- optional next attempt time.

Recovery requires explicit permission/policy correction or approved resolution. BLOCKED does not imply permanent failure.

### CLOSED workspace recovery

An uncommitted mutation targeting a CLOSED Team Workspace becomes BLOCKED with `WORKSPACE_CLOSED`.

It creates no entity revision and preserves operation payload, request hash, and audit evidence.

Closure and operational mutation transactions must serialize using workspace row locking.

Reopening does not replay the operation.

An authorized retry must:

1. keep the original operation BLOCKED and unchanged;
2. create a new operation UUID;
3. store `retry_of_operation_id = original operation UUID`;
4. create a separate idempotency record for the new operation;
5. revalidate workspace status, account status, membership, matter permission, base revision, and idempotency;
6. preserve audit evidence for both operations;
7. process or reject the new operation independently.

The old operation must never become ACKNOWLEDGED as a result of reopening or retry.

## 9. Processing leases

PROCESSING claims should use:

- claimed_at;
- claimed_by;
- attempt_count;
- next_attempt_at.

A stale lease may return PENDING only after server lease expiry and no active processor owns the operation.

## 10. Audit events

Sync operations should create events for:

- operation claimed;
- operation acknowledged;
- operation failed;
- operation blocked;
- conflict detected;
- conflict resolved/rejected;
- retry or replay result.
