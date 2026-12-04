# TUNTAS Implementation Contract Verification

This document verifies the existing implementation contracts against D-015 through D-020. It does not execute SQL or create implementation artifacts.

## 1. Documented decisions

| Topic | Resolved contract |
|---|---|
| Status values | Constrained VARCHAR plus CHECK |
| Revision | Mutable `revision` column plus append-only `entity_revisions` |
| Owner invariant | Partial indexes plus deferred cross-table constraint triggers plus atomic transactions |
| Audit | Privilege denial plus append-only trigger protection |
| Idempotency | Operation UUID global primary key; replay scope user plus operation |
| Sync | Separate operation, conflict, and entity-deletion state machines |
| JSONB | Versioned, secret-free, relational-filter-first payloads |
| Foreign keys | RESTRICT/NO ACTION for evidence; no evidence CASCADE |
| Migration order | Identity/workspaces/members/domains/audit/sync/enforcement |

## 2. Contradictions found and resolved

### A. Owner trigger and creation timing

The prior text said the trigger runs at commit but did not fully define row locking or workspace creation.

Resolved:

- The trigger is a deferred constraint trigger on both owner and membership tables.
- Workspace creation updates workspace and membership in one transaction.
- An owner is explicitly assigned during creation.
- The creator is not automatically assigned owner.
- At commit, exactly one active matching owner membership must exist.

### B. Idempotency request replay

The prior data dictionary described operation UUID globally but did not fully define timeout and hash mismatch cases.

Resolved:

- `sync_operations.operation_id` is the global idempotency key.
- `idempotency_records.operation_id` is primary key.
- Replays are scoped to the submitting client user.
- Hash mismatch is rejected, not replayed.
- Timeout replay is safe because the server transaction is either committed or rolled back.
- Committed work is replayed by operation UUID; rolled-back work is retried with no existing mutation.

### C. Revision authority

The prior logical design called `entity_revisions` optional.

Resolved:

- Entity revisions are MVP foundational history, not optional.
- The authoritative revision generator is the server mutation transaction.
- Android never generates or accepts a server revision as authoritative.
- No replay, audit-only operation, or conflict record by itself increments an entity revision.

### D. Audit immutability

The prior contract said privileges and trigger protection but did not state which role can retain data.

Resolved:

- Runtime role cannot UPDATE or DELETE.
- A separate authorized retention role or procedure is required for approved archive cleanup.
- Superusers and migration owner remain trusted administrative boundaries.

## 3. Owner invariant verification

The owner invariant is enforced through:

- partial unique active-owner index;
- partial unique active membership index;
- deferred constraint trigger;
- atomic transactions;
- workspace-row locks;
- revision and audit updates.

No owner-only reference or partial-index-only implementation is accepted.

## 4. Sync acknowledgement verification

ACKNOWLEDGED requires:

- mutation or resolved mutation persisted;
- result revision present;
- acknowledgement timestamp present;
- no unresolved conflict;
- no conflict resolution status PENDING or PROCESSING;
- idempotency result recorded.

## 5. JSONB verification

JSONB is allowed only for activity, conflict, and optional revision evidence.

Secret values are rejected or stripped. Payload objects use `schema_version` where snapshots are stored. GIN indexes require measured query evidence.

## 6. Migration verification

Migration dependencies are acyclic.

Owner triggers are created after owner/membership tables and partial indexes.

Audit trigger is created after activity table.

Runtime privileges are granted after trigger and table creation.

Rollback removes privileges/triggers before dropping child tables. No evidence-bearing CASCADE is used.

## 7. Revision history reconciliation

Every accepted server mutation creates exactly one entity revision row.

The entity's current `revision` column is updated once in the same transaction.

Replay:

- returns the existing idempotency result;
- does not write entity revision history;
- does not append duplicate activity events;
- does not increment entity revision.

Conflict detection does not increment revision.
