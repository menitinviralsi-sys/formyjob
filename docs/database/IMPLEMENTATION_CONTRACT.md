# TUNTAS Database Implementation Contract

This contract defines final technical decisions for Phase 02C. It is documentation-only and does not execute SQL or create migrations.

## Contract freeze

D-020 was approved by the project owner on 2026-11-29. D-023 was approved on the same date. This freeze is authoritative for database and backend implementation planning. It does not prove implementation, migration success, or database readiness.

## 1. PostgreSQL status representation

**Decision: constrained VARCHAR values.**

Use `VARCHAR(32-100)` plus `CHECK` constraints for global roles, workspace roles, membership, matter, task, sync, and conflict states.

Rejected alternative: PostgreSQL native enum types.

Reason:

- Alembic and test environments can evolve CHECK constraints without enum ALTER TYPE deployment complexity.
- Application/Pydantic mappings remain stable.
- New lifecycle states can be introduced through reviewed migrations.

Consequences:

- SQLAlchemy models should map values to stable Python enums or validated strings.
- Alembic migrations must update CHECK constraints when lifecycle states change.
- Invalid values are rejected at the database boundary.

Tests:

- reject every unknown role/status value;
- verify approved state transitions;
- verify migration downgrade restores previous allowed values.

## 2. Revision storage strategy

**Decision: mutable entities keep a server-managed `revision BIGINT`; `entity_revisions` is the append-only history source.**

Both are required:

- entity `revision` is the fast current-version value used for optimistic concurrency;
- `entity_revisions` records each accepted server revision and its operation/audit context.

Each entity revision row contains:

- entity type;
- entity UUID;
- new revision;
- operation UUID;
- actor UUID;
- UTC timestamp;
- before/after snapshot or a payload reference policy.

For MVP, snapshots should remain minimal and JSONB-based. Full payload snapshots are mandatory for delete/tombstone and conflict evidence. They are optional for low-risk fields if audit logs record prior/result state.

Rejected alternative: revision columns without history.

Reason:

- columns answer "what is current";
- history answers "what changed and which operation created it";
- the pair supports idempotency and conflict detection.

Monotonicity:

- every accepted mutation increments the entity revision exactly once;
- concurrent writes use row locks or compare-and-set;
- no server transaction may decrease a revision;
- entity revision history has unique `(entity_type, entity_id, revision)`;
- resolved conflicts create a new authoritative revision.

Implementation authority:

- Only the backend mutation transaction generates authoritative entity revisions.
- Android and client payloads never generate server revision numbers.
- Entity replay never calls the revision increment mechanism.

Testing:

- concurrent updates produce one accepted revision and one conflict/retry;
- conflict resolution increments once;
- replay of an acknowledged operation does not increment revision.

## 3. Owner invariant implementation

**Decision: partial unique indexes plus deferred constraint triggers plus atomic transactions.**

Indexes:

- unique active membership `(workspace_id, user_id) WHERE status = 'ACTIVE'`;
- unique active OWNER `(workspace_id) WHERE status = 'ACTIVE' AND workspace_role = 'OWNER'`.

Trigger timing:

- deferred constraint triggers on `team_workspaces.owner_user_id/status/deleted_at`;
- deferred constraint triggers on `workspace_members.workspace_id/user_id/workspace_role/status`;
- triggers run at `COMMIT`, so workspace creation and owner transfer can update both tables atomically.

Trigger behavior:

- active workspace requires exactly one matching active OWNER membership;
- owner reference and matching membership user must be equal;
- no active second owner is allowed;
- a designated OWNER cannot be suspended or revoked until ownership has been transferred in the same transaction;
- CLOSED workspaces retain the same owner and membership invariants; closure is not an exception.

Workspace creation transaction:

1. lock/insert creator account scope;
2. insert workspace with explicitly assigned owner;
3. insert active OWNER membership;
4. set revisions and audit event;
5. commit;
6. deferred trigger validates final state.

Owner transfer transaction:

1. lock workspace row;
2. lock both memberships;
3. verify authorized actor and target active member;
4. update old membership to ADMIN or MEMBER;
5. update target membership to OWNER;
6. update workspace owner reference;
7. increment revisions;
8. add immutable audit event;
9. commit and let deferred triggers validate final state.

Rejected alternative: owner reference only or partial index only.

Reason: neither mechanism can enforce both owner tables together.

Testing:

- workspace created without owner must fail;
- creator alone must not become OWNER;
- duplicate active OWNER must fail;
- mismatch between owner reference and membership must fail;
- owner revoke/suspend must fail;
- transfer transaction must commit atomically;
- concurrent competing transfers must serialize safely.

## 4. Workspace closure

**Decision: closure is an explicit atomic operation, not ordinary owner removal.**

It must:

- lock workspace;
- verify closure authority;
- set workspace `CLOSED`;
- set closure status/revision metadata;
- do not suspend or revoke existing memberships;
- retain exactly one active OWNER membership matching `owner_user_id`;
- reject new memberships and operational mutations while CLOSED;
- preserve audit and conflict evidence;
- increment revisions;
- commit together.

Rejected alternative: allow ownerless or arbitrary membership cleanup.

Reason: owner invariant must not become an orphan state or erase evidence.

## 5. Audit append-only contract

**Decision: database role privileges plus trigger protection.**

Roles:

- migration owner: can create and, only with a separate retention procedure, delete archive records;
- runtime application role: INSERT only on `activity_logs`; UPDATE/DELETE denied;
- reporting role: SELECT where tenant and role policy permit;

Database trigger:

- reject normal UPDATE and DELETE on `activity_logs`;
- allow controlled migration-owner retention cleanup only through an explicit, authenticated migration/retention procedure.

Postgres superusers are outside runtime application boundaries and may bypass normal enforcement. Documentation must state this limit.

Retained fields include actor, workspace, target, action, prior/result state, metadata, source, correlation, and UTC timestamp.

JSONB must not contain credentials or secret values.

Testing:

- runtime role UPDATE/DELETE fails;
- runtime role INSERT succeeds;
- migration/retention cleanup is separated and auditable;
- superuser bypass is documented, not claimed as impossible.

## 6. Idempotency

**Decision: global operation UUID is unique; replay scope is `(operation_id, client_user_id)`.**

For a repeated operation:

- same operation UUID, client, and request hash returns original safe replay result;
- same operation UUID but different client is rejected;
- same operation UUID, client, and mismatched request hash is rejected;
- no replay may increment revision or create duplicate evidence.

`idempotency_records.operation_id` is primary key and a `(client_user_id, operation_id)` replay index provides explicit replay scope.

For D-023, a retry of a BLOCKED operation creates a new UUID and a new idempotency record. `retry_of_operation_id` references the historical BLOCKED operation. The old operation and idempotency record remain unchanged and cannot become ACKNOWLEDGED through reopening or retry.

Cleanup is not performed until acknowledged operation evidence and retention policy allow it.

## 7. Sync acknowledgement

**Decision: ACKNOWLEDGED is terminal and requires server result revision plus acknowledgement timestamp.**

A conflict operation can never transition directly to ACKNOWLEDGED.

Resolution:

- conflict resolution status becomes RESOLVED;
- one authoritative revision is created;
- sync conflict stores resolved revision;
- sync operation remains in CONFLICTED until final persistence and then may transition to ACKNOWLEDGED;
- sync operation then transitions ACKNOWLEDGED in the same server transaction or only after final persistence is confirmed.

FAILED preserves evidence and is retryable only after a correction or approved policy.

BLOCKED requires:

- blocked reason code;
- human-safe description;
- affected scope;
- first blocked time;
- optional next attempt time;
- manual or policy recovery before PENDING retry.

## 8. JSONB policy

Allowed JSONB fields:

- activity prior/result state;
- activity metadata;
- conflict deletion tombstone;
- conflict update payload;
- optional entity revision snapshot;
- optional sync result payload hash/reference.

JSONB must not contain passwords, tokens, API keys, private keys, raw secret values, or unnecessary personal evidence.

Versioning:

- payload objects include a stable `schema_version` when snapshots are stored;
- producers validate payload shape before persistence;
- consumers reject unsupported major versions explicitly;
- payload updates do not silently change historical snapshot interpretation.

Size:

- no fixed byte limit is imposed by the database contract until operational measurements justify one;
- the backend must reject unsupported payload size and store an explicit sync error instead of truncating evidence;
- PostgreSQL TOAST storage is retained for large JSONB values.

Indexing:

- do not create GIN indexes on every JSONB field;
- add GIN or expression indexes only after a measured query pattern is documented;
- conflict/audit queries use relational identifiers and timestamps as primary filters.

Sanitization:

- strip secrets and authorization headers before persistence;
- store stable IDs and non-sensitive values;
- maintain payload hash when full payload storage is not approved.

## 9. Foreign-key deletion behavior

Final contract:

- use `RESTRICT` or `NO ACTION` for audit, membership, workspace, matter, task, follow-up, sync, conflict, and idempotency relationships;
- no `CASCADE` for operational evidence;
- soft delete precedes permanent deletion;
- permanent deletion requires separate approved retention procedure;
- `entity_revisions` is retained unless an approved archival policy explicitly permits cleanup.

The self-reference `users.deleted_by -> users.id` should use `RESTRICT` or `SET NULL` only as an approved account-retention exception. It must not cascade-delete audit.

## 10. Migration dependency and rollback contract

Migration dependencies follow the plan in `MIGRATION_EXECUTION_PLAN.md`.

Deferred triggers are migration-created after base owner/membership tables exist.

Rollback:

- reverse application grants/triggers;
- remove trigger protection in migration owner context;
- drop child sync/audit tables only with an approved retention decision;
- do not use `DROP TABLE ... CASCADE`;
- preserve owner/membership history unless migration explicitly replaces pre-release data.
