# Phase 02D.5.0 — Offline Mutation Synchronization Contract

## Status and scope

This contract is based on the current Android and backend source as of 2026-12-01. It uses the
approved outbox/WorkManager architecture (D-005), server-authoritative authorization (D-012),
delete/update conflict policy (D-018), operation/conflict state separation (D-022), and blocked
retry policy (D-023). It does not change domain roles, workspace rules, or lifecycle vocabulary.

The synchronization transport replays the existing authenticated domain mutation endpoints. It
does not introduce a generic unauthenticated batch endpoint or allow a client to write directly to
PostgreSQL. The conflict API exposes durable server-authoritative conflict and resolution state.

## Audit findings

### Android baseline

- At audit time Room was version 4, with no outbox or worker. The implementation that followed
  added durable outbox migrations 4→5→6, WorkManager, authenticated replay, and dashboard state.
- Matter, Task, and FollowUp mutations were online-only at audit time. They now enqueue operation
  IDs and optimistic cache updates in one Room transaction.
- Cached entities have server `revision` and `synchronizedAt`; they have no local sync status.
- Workspace caches are keyed by workspace. Matter, Task, and FollowUp cache queries constrain
  workspace and parent Matter, but cached domain rows are not account-scoped.
- The app has an encrypted token vault, an authenticated Retrofit client with refresh
  authentication, a cached current user, and an active-workspace preference. No credential may
  be copied into an outbox record.
- Organization invitations, registration/OTP, membership administration, and workspace
  administration are not part of offline mutation replay; they have email, privilege, or
  one-time side effects and are not approved for offline execution.

### Backend

The following authenticated domain mutation routes exist:

| Entity | Operation | Request operation ID | Revision precondition | Current successful response |
|---|---|---|---|---|
| Matter | Create | JSON `operation_id` | None; server creates revision 1 | Matter DTO with ID/revision |
| Matter | Update | JSON `operation_id` | JSON `base_revision` | Matter DTO with ID/revision |
| Matter | Soft delete | Query `operation_id` and `base_revision` | Required | Typed acknowledgement with operation/entity/revision/tombstone |
| Matter | Restore | JSON `operation_id` | Server evaluates current tombstone | Matter DTO with ID/revision |
| Task | Create | JSON `operation_id` | None; server creates revision 1 | Task DTO with ID/revision |
| Task | Update | JSON `operation_id` | JSON `base_revision` | Task DTO with ID/revision |
| Task | Soft delete | Query `operation_id` and `base_revision` | Required | Typed acknowledgement with operation/entity/revision/tombstone |
| Task | Restore | Query `operation_id` | Server evaluates current tombstone | Task DTO with ID/revision |
| FollowUp | Create | JSON `operation_id` | None; server creates revision 1 | FollowUp DTO with ID/revision |
| FollowUp | Update/reschedule/status | JSON `operation_id` | JSON `base_revision` | FollowUp DTO with ID/revision |
| FollowUp | Soft delete | Query `operation_id` and `base_revision` | Required | Typed acknowledgement with operation/entity/revision/tombstone |
| FollowUp | Restore | Query `operation_id` | Server evaluates current tombstone | FollowUp DTO with ID/revision |

Domain services reserve `sync_operations` and `idempotency_records` in the same transaction as
mutation, revision, and audit writes. Operation replay is scoped to the same actor, workspace,
entity type, operation type, entity (except server-generated create IDs), base revision, and
request hash. Reuse outside that scope is rejected. Updates and deletes compare server revision
to `base_revision`. Server create operations generate canonical entity UUIDs. The worker retains
the provisional local UUID and resolves the server ID through acknowledged outbox mappings when
replaying Task/FollowUp references; it does not rewrite local IDs or every payload.

The synchronization API persists stale conflicts and provides authenticated list/detail/resolution
routes. A stale revision response includes the durable conflict ID, operation, entity type/ID,
base/server revisions, server entity snapshot, local request fields, and update timestamp; stale
deletes return the same conflict shape without changing the tombstone. Existing soft-delete
services record server tombstones and revisions, and DELETE routes return a typed acknowledgement.
Android retains the conflict ID and server/local data in Room.

## Implementation progress — Phase 02D.5 is IN PROGRESS

- Implemented: Room v7 durable outbox, migrations 4→5→6→7, and additive acknowledgement/conflict
  and durable resolution-intent fields; no destructive migration fallback.
- Implemented: optimistic create/update/delete/restore enqueue for Matter, Task, and FollowUp in
  the same transaction as the Room cache mutation.
- Implemented: unique network-constrained WorkManager replay, dependency ordering, local/server ID
  lookup, parent validation, typed acknowledgement checks, cache reconciliation, and retained
  delete tombstones.
- Implemented: retry cap, exponential backoff with jitter and bounded `Retry-After`, processing
  recovery, final-401 account blocking, same-account reauthentication recovery, and a session gate
  that prevents an account/token switch during a sync request.
- Implemented: account switch/logout clears account-unscoped Matter/Task/FollowUp caches but does
  not transfer or delete account-owned outbox operations.
- Implemented: dashboard status counts for pending/retry/auth/conflict/failed work, conflict
  revision details, and user-triggered retry. Ambiguous exhausted retries reuse the original
  operation/idempotency UUID; known permanent rejections use a new UUID and `retryOfOperationId`.
- Implemented earlier in this phase: backend DELETE `base_revision`, typed acknowledgement, and
  structured stale-revision responses for Matter/Task/FollowUp.
- Implemented: backend conflict persistence, account/Matter-scoped list/detail access, resolution
  policy enforcement, resolution audit events, and resolution through existing mutation services.
- Implemented: Java/XML conflict list/detail comparison UI, authenticated Retrofit actions,
  confirmation and progress/error/success states, local resolution intent persistence, and
  confirmed server snapshot reconciliation.
- Verified: full PostgreSQL regression/integration suite (99 tests), Android Room/UI connected
  suite (25 tests on TECNO KM7 Android 15), and instrumented-source compilation.
- Pending: WorkManager-specific runtime retry/interruption/concurrency tests, dependency and
  account/membership race verification, and credentialed online/offline role-chain end-to-end runs.

The local UI mutation repositories are no longer online-first, but Phase 02D.5 is not complete.

## Durable Room outbox record

The Room outbox stores one immutable operation request and its delivery state:

- `operationId`: UUID primary key and idempotency key; generated once before enqueue.
- `clientUserId`: current authenticated account UUID; required for account isolation.
- `workspaceId`: exact Personal or Team Workspace context.
- `matterId`: local/canonical parent ID when the operation is matter-scoped.
- `entityType`, `entityId`, optional `serverEntityId`: local entity identity and server-ID mapping.
- `operationType`: `CREATE`, `UPDATE`, `DELETE`, or `RESTORE`.
- `payloadJson`: versioned, validated domain request fields only; never credentials.
- `payloadVersion`: positive integer used to safely deserialize persisted request data.
- `baseRevision`: server revision expected by an update/delete when applicable.
- `createdAt`, `updatedAt`, `nextRetryAt`: UTC epoch milliseconds.
- `retryCount`, `lastErrorCode`, safe/short `lastErrorMessage`.
- `syncStatus`: `PENDING`, `PROCESSING`, `RETRY`, `SYNCED`, `CONFLICT`, `FAILED`, or
  `BLOCKED_AUTH`.
- `dependsOnOperationId`: optional earlier operation that must be acknowledged first.
- `retryOfOperationId`: optional prior operation UUID when a user-triggered retry creates a new
  operation; the prior terminal operation is preserved.
- `serverConflictId`, `resolutionStatus`, `resolutionAction`, `resolutionOperationId`, and
  `resolutionPayloadJson`: durable reference and exact request intent for conflict actions. A
  network-ambiguous resolution is retried with the same body and UUID.

The unique operation UUID is persisted with the local domain mutation in one Room transaction.
`SYNCED` receipts are retained; they are not removed before a validated server acknowledgement.
No automatic retention/compaction policy is introduced because no local outbox retention duration
has been approved.

## Operation lifecycle and ordering

`PENDING` → `PROCESSING` → one of:

- `SYNCED`: authenticated response matches the expected operation/entity scope and includes a
  valid result entity ID/revision, or a valid delete acknowledgement.
- `RETRY`: transient transport/server response; retain operation and schedule bounded retry.
- `CONFLICT`: stale base revision, remote deletion, or other server-declared revision conflict;
  preserve both local payload and server version/tombstone for explicit action.
- `FAILED`: permanent invalid input, missing dependency, or a permanent server rejection; retain
  safe diagnostic and do not retry automatically.
- `BLOCKED_AUTH`: no valid session, token refresh failed, or authenticated identity differs from
  `clientUserId`; do not send until the same account has authenticated again.

Only one unique sync worker may process a given account's outbox at a time. It processes ready
operations in creation order, skipping any operation whose dependency has not reached `SYNCED`.
Matter and Task create acknowledgements store local-to-server ID mappings with the operation
receipt. The worker resolves parent IDs from those mappings before replay; local cache IDs and
queued payload references remain stable. Switching workspace never changes the workspace
recorded on an operation.

## Request, acknowledgement, and idempotency contract

1. Replay the exact persisted operation UUID and request payload through the existing authenticated
   REST route. Never mint a new UUID merely because transport timed out.
2. The current authenticated account must match `clientUserId`; the backend must still re-check
   active account, workspace membership, Matter ownership/access, and workspace state on every
   replay.
3. Create/update/restore responses must contain a parseable expected entity, matching parent and
   workspace context where present, and a positive server revision before local acknowledgement.
4. DELETE accepts `base_revision` and returns a typed acknowledgement containing
   `operation_id`, entity type/ID, `ACKNOWLEDGED`, result revision, and acknowledgement time. The
   server must reject a stale revision without removing the tombstone or silently deleting a
   newer edit. Retrying the identical request returns the same acknowledgement.
5. Same actor + operation UUID + canonical request hash replays the original result. Different
   actor or changed request/base revision using an existing UUID is rejected and must never mutate
   again.
6. A client timeout is not an acknowledgement. Keep the operation and retry with the same UUID.
   The receipt/replay result is the recovery path if the server committed but the response was
   lost.

Operation hash canonicalization includes all semantic request fields, including workspace/parent
identity, operation type, and `base_revision`. Authentication credentials and transport metadata
are excluded.

## Revision and conflict contract

- Create starts at server revision 1.
- Update carries the cached server revision as `base_revision`; the backend applies only if it
  matches the current revision, then returns the authoritative DTO and new revision.
- Delete also carries the cached server revision. A stale delete must not win over an intervening
  update.
- Restore carries the stable operation UUID and is allowed only under existing backend
  authorization and tombstone rules; its returned DTO provides the new/current revision.
- A `409` caused by revision mismatch must identify conflict code, operation UUID, entity type/ID,
  base and server revisions, and the authorized server snapshot or deletion tombstone. The
  client preserves the local payload and does not auto-merge or mark the operation synchronized.
- Conflict resolution must be a separate authenticated, backend-authorized, audited action. No
  client-side last-write-wins policy is added. Resolution creates a new authoritative revision;
  conflict status and operation status remain distinct per D-022.
- Permission/membership/workspace failures do not become permission grants during retry. The
  operation remains visible and blocked/failed for user intervention.

The backend returns structured revision-conflict data for stale updates and deletes and persists
the conflict in `sync_conflicts`. Authenticated list/detail/resolution APIs and the Android
conflict screen now implement the resolution policy below. PostgreSQL regression and Room/UI
connected instrumented tests pass; WorkManager-specific and device-level offline/online
verification remain acceptance gates.

### Resolution policy — Phase 02D.5.8

The policy implements D-018, D-022, and D-023 without automatic merging or last-write-wins:

- Every stale mutation is durably recorded against its original operation UUID, authenticated
  account, workspace, Matter, entity, base revision, server revision, classification, local
  request, and server snapshot. Its `sync_operations` row remains `CONFLICTED`; its
  `sync_conflicts` resolution state is independent.
- Conflict list/detail access is restricted to the originating account while that account still
  has active read access to the relevant Matter. Workspace identifiers are context only, never
  authorization credentials. Every resolution rechecks active account, workspace, Matter, and
  entity permissions.
- **Accept Server Version** keeps the current server version/tombstone, records an immutable audit
  event, and resolves the conflict without changing entity revision or acknowledging the old
  conflicting operation. Android discards its optimistic local version only after the server
  confirms the decision and supplies the current snapshot.
- **Reapply Local Changes** is offered only for supported update or soft-delete conflicts and
  only while current server state and authorization permit that operation. It creates a new
  operation UUID referencing the original, uses the latest server revision as its precondition,
  and runs the normal entity service validation, revision, idempotency, and audit path. The
  original operation stays `CONFLICTED`.
- **Manual Resolution** is offered only for update conflicts on Matter, Task, and FollowUp. The
  client submits an explicit field patch (not a whole-entity overwrite) against the latest
  server revision using a new operation UUID. Normal service validation and authorization apply.
  Delete conflicts do not expose manual field editing.
- If the entity is deleted, the workspace is closed, membership/ownership changed, the revision
  advanced again, or domain validation fails, the server rejects the attempted mutation without
  silently restoring, overwriting, or changing the old operation. A retry must use the same
  resolution operation UUID and request body once a resolution has been reserved.
- Conflict creation, resolution start/result, actor, action, revisions, and related operation IDs
  are preserved in append-only ActivityLog audit entries. Conflict payloads/snapshots contain
  domain data only and must not contain credentials or secrets.

## Tombstones and reconciliation

- Local deletion is an optimistic tombstone; keep the cached row and outbox record until the
  server acknowledges.
- On delete acknowledgement, store server tombstone fields and result revision; do not physically
  remove the row.
- Restore is a separate operation with a new operation UUID and is sent only after the prior delete
  is acknowledged or a backend-authorized conflict resolution permits it.
- Remote reconciliation must not clear rows with nonterminal outbox operations. A remote
  soft-deleted row remains hidden from normal active lists but retained for history/recovery.
- Permanent local deletion/cleanup is not added without an approved retention policy.

## Authentication, retry, and isolation

- Use the current Retrofit authenticated client and token refresh authenticator; never place
  access/refresh tokens in the outbox or logs.
- After final `401` or missing session, set `BLOCKED_AUTH`; keep payloads. Resume only after the
  same account signs in and identity is verified.
- A different logged-in account cannot process another account's operations. Logout does not
  transfer, rewrite, or delete pending outbox ownership.
- Retry network loss/timeouts and `408`, `429`, and `5xx` with exponential backoff and jitter,
  honoring a valid `Retry-After` within a bounded maximum. Persist attempt count and next attempt.
- Cap automatic retries per operation; then retain it as `FAILED` with a safe diagnostic and
  user-triggered retry. Ambiguous outcomes reuse their original idempotency UUID to avoid a
  duplicate create; known permanent failures may be reissued with a new UUID and retry reference.
  Do not retry `403`, `404`, `409`, or `422` blindly.
- `403` and workspace/membership changes are permanent authorization failures; `404` requires
  entity/dependency classification; `409` is conflict only when the server response identifies a
  conflict; `422` is a permanent validation failure.
- Every call is scoped by the persisted `workspaceId`/`matterId`; identifiers are never
  authorization credentials. The backend derives Task/FollowUp workspace from their Matter and
  rejects cross-workspace references.

## Supported and excluded operations

Supported for this phase: Matter, Task, and FollowUp create/update/status/reschedule/soft-delete/
restore through the existing domain endpoints. Stale revision conflicts are stored in the backend,
shown in Android, and resolved only through the authorized API actions described above. Android
Room v7 stores the conflict ID and durable resolution request; a confirmed API response and server
snapshot are applied transactionally to the local cache.

Verification status is tracked in `docs/reports/PHASE_02D_5_FINAL_REPORT.md`; phase completion is
not claimed until PostgreSQL, WorkManager-specific tests, and offline/online end-to-end gates have
evidence.

Excluded from offline queuing: login, refresh, registration/OTP, invitations, personnel/membership
administration, and workspace administration. These require online identity, one-time credentials,
permission revalidation, or external side effects. They remain online-only and fail visibly when
offline.
