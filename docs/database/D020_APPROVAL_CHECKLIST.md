# TUNTAS D-020 Approval Checklist

Project-owner approval was granted for D-020 on 2026-11-29. D-020 remains a contract freeze, not evidence that database implementation or migration testing is complete.

## 1. Final technical decisions

## Approved business decisions

- D-015 through D-019 remain approved.
- D-021 Team Workspace closure lifecycle is approved.
- D-022 Sync Option A is approved.
- D-023 BLOCKED operation retry policy is approved.

D-020 is APPROVED with the four deferred policies listed below.

### D-020-A: Status representation

**Decision:** Constrained VARCHAR and PostgreSQL CHECK constraints.

**Consequences:**

- SQLAlchemy maps validated strings or Python enums.
- Alembic updates CHECK constraints when states evolve.
- Native enum migration complexity is avoided.

**Blocker:** No; implementation may proceed after schema review.

### D-020-B: Revision storage

**Decision:** Every mutable entity has a server-managed `revision BIGINT`, and every accepted mutation adds one append-only `entity_revisions` row.

**Consequences:**

- replay and audit-only operations do not increment revisions;
- owner transfer increments workspace and membership revisions;
- conflict resolution creates one authoritative new revision;
- deletion tombstones require one revision.

**Blocker:** No for core schema; full snapshot format remains a feature-sensitive technical policy.

### D-020-C: Owner invariant

**Decision:** Deferred cross-table constraint triggers, partial unique indexes, and atomic transactions.

**Consequences:**

- exactly one matching active OWNER is required;
- owner transfer is serialized and atomic;
- direct owner suspension/revoke is rejected;
- workspace closure is the only owner-removal exception;
- trigger and migration SQL require Phase 02C tests.

**Blocker:** No for implementation planning; trigger SQL and closure lifecycle need final external audit.

### D-020-D: Audit append-only enforcement

**Decision:** runtime INSERT/no UPDATE/no DELETE privileges plus append-only trigger protection.

**Consequences:**

- runtime role cannot mutate audit history;
- migration and separately authorized retention roles remain trusted boundaries;
- PostgreSQL superusers are not prevented by application-level protection.

**Blocker:** No for initial schema; audit retention duration is not required to choose the privilege model.

### D-020-E: Idempotency

**Decision:** operation UUID is globally unique; replay scope is `(operation_id, client_user_id)`; request hash mismatch rejects.

**Consequences:**

- concurrent duplicates cannot create duplicate mutations/revisions;
- timeout after commit can replay the committed result;
- timeout after rollback can retry safely;
- hash mismatch cannot replay an existing operation under altered data.

**Blocker:** No for core sync schema.

### D-020-F: Sync and conflict states

**Decision:** separate sync operation, conflict resolution, and entity deletion state machines.

**Consequences:**

- unresolved conflict is never ACKNOWLEDGED;
- conflict resolution creates a new revision;
- conflict resolution must be RESOLVED before an applicable sync operation can persist ACKNOWLEDGED; the sync operation never uses RESOLVED.

**Blocker:** No for initial schema.

### D-020-G: JSONB

**Decision:** schema-versioned, secret-free JSONB; no fixed byte limit until operational evidence.

**Consequences:**

- Pydantic/backend validation is required;
- GIN indexes are deferred unless measured;
- unsupported major schema versions are rejected.

**Blocker:** No for initial core schema; fixed product payload limits may block future large-evidence features.

### D-020-H: Foreign-key deletion

**Decision:** RESTRICT/NO ACTION for evidence-bearing relationships; no evidence CASCADE.

**Consequences:**

- history and unresolved operations are preserved;
- permanent deletion requires a separate policy and transaction.

**Blocker:** No for core schema.

### D-020-I: Migration and rollback

**Decision:** dependency-ordered migrations, reverse rollback order, no DROP CASCADE.

**Consequences:**

- owner triggers are created after membership tables;
- runtime privileges are granted after enforcement;
- rollback does not erase audit/revision evidence.

**Blocker:** No for migration planning; exact trigger SQL and rollback test remain implementation-stage work.

## 2. Decisions safe to defer

- Fixed JSONB payload size limit.
- GIN JSONB indexes.
- Audit permanent retention duration.
- Sync idempotency record cleanup timing.
- Workspace closure detail is resolved by D-021 and must remain in initial schema policy.
- Break-glass authorizer organizational policy beyond explicit authorizer and scope fields.
- Evidence/approval table design.

## 3. Deferred D-020 policies

The following remain DEFERRED and are not approved values:

- Audit/data retention duration.
- Permanent deletion policy.
- Break-glass authorizer scope.
- Fixed JSONB size limit.

## CLOSED workspace and pending sync contract

- Workspace status controls operational availability.
- Membership status remains independent and is not changed automatically by closure.
- Existing memberships and roles remain valid for read access subject to backend authorization.
- New membership provisioning is rejected while CLOSED.
- Reopening restores operational availability only through authorized administration.
- Owner and active OWNER membership remain valid.
- Unprocessed operations targeting a CLOSED workspace become BLOCKED with reason `WORKSPACE_CLOSED`.
- Already committed operations preserve their committed results.
- Operations not committed before closure do not commit after closure.
- Closure and mutation transactions serialize by workspace row locking.
- BLOCKED operations create no entity revision.
- Reopening does not replay blocked operations.

## 4. Decisions required before initial schema implementation

- Final constrained VARCHAR state lists.
- Final owner trigger SQL and deferrable timing.
- Final audit role names and retention procedure separation.
- Final sync acknowledgement guard.
- Final migration names, rollback behavior, and role privilege sequence.
- Entity revision journal and mutable revision column ownership.

## 5. Decisions required only by future features

- Fixed JSONB payload limit.
- Evidence/attachment storage entities.
- Advanced notification payload search.
- Audit retention and permanent deletion scheduling.
- Full break-glass approval workflow.
- Public workspace discovery/invitations.

## 6. Explicit project-owner approval checklist

The project owner should confirm:

- [x] D-015 remains approved.
- [x] D-016 remains approved.
- [x] D-017 remains approved.
- [x] D-018 remains approved.
- [x] D-019 remains approved.
- [x] D-021 workspace closure remains approved.
- [x] D-022 Sync Option A remains approved.
- [x] D-020 technical contract is approved by the project owner on 2026-11-29.
- [x] D-023 BLOCKED retry policy is approved by the project owner on 2026-11-29.
- [x] Constrained VARCHAR is accepted instead of PostgreSQL native enums.
- [x] Mutable revision columns plus append-only entity_revisions are accepted.
- [x] Deferred owner triggers plus atomic transfer are accepted.
- [x] Runtime INSERT/no UPDATE/no DELETE on activity_logs is accepted.
- [x] Operation UUID plus `(operation_id, client_user_id)` replay scope is accepted.
- [x] JSONB is limited to versioned, secret-free evidence.
- [x] No evidence-bearing CASCADE is accepted.
- [x] D-021 closure lifecycle is preserved; audit retention and break-glass authorizer scope remain separate policies.

Project-owner approved D-020 and D-023 on 2026-11-29. Deferred policies remain unchecked until separately approved.
