# TUNTAS Security Enforcement Contract

## 1. Database roles

Recommended roles:

- `tuntas_migration_owner`: migration and schema ownership;
- `tuntas_app_runtime`: FastAPI runtime DML;
- `tuntas_reporting`: limited read-only reporting;
- optionally `tuntas_audit_retention`: separately authorized retention procedure.

No role other than migration owner may modify schema.

## 2. Audit append-only privileges

For `activity_logs`:

- runtime role: INSERT only;
- runtime role: SELECT only if tenant policy permits;
- runtime role: no UPDATE or DELETE;
- migration owner: schema/triggers, with no normal runtime DELETE;
- retention role: controlled administrative deletion only after approved policy.

No superuser bypass is claimed as prevented. PostgreSQL superusers and migration owner can bypass normal application constraints.

## 3. Break-glass enforcement

Every protected access must validate:

- authenticated actor;
- global SUPER_ADMIN role;
- target personal workspace;
- resource scope;
- grant status ACTIVE;
- granted_at <= now();
- now() < expires_at;
- revoked_at is NULL;
- authorizer is valid;
- correlation ID is present.

No workspace UUID or SUPER_ADMIN role alone authorizes access.

Revocation or expiry prevents new access immediately for the backend. Existing database sessions do not grant a new security decision; every request rechecks policy.

## 4. Global role and workspace role

Global role is stored in `users.global_role`.

Workspace role is stored in `workspace_members.workspace_role`.

Backend authorization combines:

- authenticated identity;
- global role;
- workspace membership status;
- workspace role;
- workspace admin scope;
- matter-level permission.

## 5. Tenant isolation

Application queries must include workspace tenant context.

Database constraints prevent direct XOR violation and task/follow-up mismatch.

Backend authorization remains responsible for:

- membership status;
- matter collaborator status;
- access grants;
- workspace admin scope;
- polymorphic workspace/entity references.

## 6. Sync authorization

Every sync operation must revalidate:

- operation user;
- active membership or personal owner;
- entity tenant;
- operation permission;
- base revision;
- idempotency key.

The sync worker must not bypass authorization by trusting operation payload or workspace UUID.

## Team Workspace closure and sync

- Workspace status is independent from membership status.
- Closing a workspace does not change existing membership rows.
- New membership provisioning and mutation operations are denied after closure.
- Existing read access remains subject to membership and matter authorization.
- Pending uncommitted operations become BLOCKED with `WORKSPACE_CLOSED`.
- Already committed operations preserve their committed results.
- Closure and mutation transactions serialize on workspace state.
- Reopening restores availability but does not replay BLOCKED operations.
- BLOCKED operations remain historical and may be retried only by a new operation UUID.
- Retry operations use `retry_of_operation_id` and a separate idempotency record.
- A BLOCKED retry creates a new operation UUID and separate idempotency record.
- The retry references the old operation through `retry_of_operation_id`.
- The old operation remains historical and is never silently acknowledged or mutated into the retry.
- Every retry revalidates workspace, account, membership, matter, base revision, and idempotency.

## 7. Security testing contract

Phase 02C must test:

- runtime UPDATE/DELETE on activity logs fails;
- migration owner only can alter schema;
- superuser bypass limitation is documented;
- break-glass expiry/revoke denies access;
- UUID guessing cannot grant team/personal access;
- owner transfer cannot create two owners;
- unresolved sync conflict cannot ACK.
