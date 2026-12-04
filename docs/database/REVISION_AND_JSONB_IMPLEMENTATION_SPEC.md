# TUNTAS Revision and JSONB Implementation Specification

## 1. Entity revision columns

Mutable server entities have `revision BIGINT NOT NULL DEFAULT 1`.

Initial revisioned entity scope includes:

- users;
- personal_workspaces;
- team_workspaces;
- workspace_members;
- matters;
- tasks;
- follow_ups;

Workspace admin scopes and matter collaborators may use revision fields in their synchronization if future mutations require conflict checks.

Entity revisions are server-authoritative.

`sync_operations` are operation/idempotency evidence, not revisioned domain entities. Their
processing and acknowledgement lifecycle is represented by the operation state fields and
`idempotency_records`; operation lease changes do not create `entity_revisions` rows. This scope
clarification is recorded in D-025.

## 2. Mutations that increment revision

Increment revision for accepted mutations to entity state:

- create: initial revision 1;
- update: +1;
- soft delete: +1;
- restore: +1;
- owner transfer: workspace and both memberships increment;
- membership status/role change: membership increment;
- conflict resolution: target entity increments by one authoritative revision.

One server mutation transaction increments one entity revision once.

## 3. Mutations that do not increment revision

No entity revision increment for:

- idempotent replay;
- read-only access;
- grant expiry;
- claim/lease update;
- conflict detection or audit-only record;
- rejected or blocked operation;
- activity log insertion.

Grant expiry may update grant status through an audit-preserved grant lifecycle if it is considered a server mutation of grant state.

## 4. Base and server revision

The client sends `base_revision` only for mutations that have an update base.

Creates may have no base revision.

The server:

1. reads current authoritative revision;
2. compares base revision;
3. rejects stale permission/tenant operations;
4. increments once for accepted mutation;
5. records result revision.

## 5. Entity revisions journal

`entity_revisions` contains:

- entity type;
- entity UUID;
- revision;
- operation UUID;
- actor UUID;
- action type;
- UTC timestamp;
- optional versioned payload snapshot.

The composite key `(entity_type, entity_id, revision)` prevents duplicate history.

## 6. Snapshot policy

Full snapshots:

- delete tombstones;
- owner transfer;
- conflict resolution evidence;
- membership role/status changes;
- break-glass grant lifecycle.

Partial snapshots:

- low-risk matter/task updates;
- follow-up changes;
- non-sensitive metadata updates.

Activity logs remain the primary audit trail. Snapshots must not duplicate secrets or credentials.

## 7. JSONB allowed fields

- activity prior/result state;
- activity metadata;
- conflict deletion/update evidence;
- revision snapshots;
- stable sync result references.

Every snapshot object includes `schema_version`.

## 8. JSONB validation and sanitization

The backend validates JSON against a versioned Pydantic or equivalent server schema before persistence.

Reject:

- credentials;
- tokens;
- private keys;
- authorization headers;
- unsupported major schema version;
- non-serializable payload;
- payload that may cause tenant/cross-workspace data disclosure.

No payload is silently truncated.

## 9. JSONB size

No fixed byte limit is currently justified by product measurements.

Before implementation, set a product-approved initial operational policy. Until it exists:

- do not add arbitrary truncation;
- reject payloads that exceed infrastructure or API framework safety limits;
- preserve a payload hash/reference for evidence;
- document any later limit as an explicit migration-compatible constraint.

GIN indexes are added only for measured JSONB query requirements.
