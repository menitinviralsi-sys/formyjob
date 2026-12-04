# TUNTAS Phase 02C.2.1 — Model Contract Reconciliation Report

## 1. Executive Summary

Audited all 15 SQLAlchemy models against D-015 through D-024, the PostgreSQL schema design, logical ERD, data dictionary, implementation contract, verification matrix, owner/revision/sync specifications, and the Phase 02C.2 report.

Two schema requirements that were unambiguous in the approved contract were added without introducing a service or migration:

- `sync_operations.blocked_at` records the first time an operation becomes BLOCKED and is required by its BLOCKED-details check.
- `retry_of_operation_id` cannot reference the new operation itself.

The project owner resolved the documented choices in D-024. The models and design documents now consistently use tombstones plus revision/audit history without a separate deletion-state column; `id` primary keys for Task and FollowUp; the selected VARCHAR limits; and the approved workspace-role, priority, and collaborator-role defaults. PostgreSQL 17 integration tests verify those metadata choices alongside the existing retry, owner-index, entity-reference, and EntityRevision behavior.

The targeted PostgreSQL model tests passed 14/14 and the complete backend suite passed 29/29. `pip check`, `compileall`, and Alembic environment loading succeeded. The test schema was removed, and the TUNTAS-only container/network were cleaned up. No migration or Phase 02C.3 work was started.

## 2. Final Verdict

**PASS — MODEL CONTRACT RECONCILED AND VERIFIED**

All identified model/document discrepancies in scope were resolved by owner decisions recorded in D-024 and verified against live PostgreSQL 17 metadata. This verdict covers only model metadata reconciliation and its tests; it does not mean the production schema is deployed, all cross-table invariants are enforced, or a migration is approved. External audit remains a gate before the first migration.

## 3. Audit Matrix — All 15 Models

Notation: `NN` = NOT NULL; `NULL` = nullable; `DB DEFAULT` = SQLAlchemy server default. Common mapped mixins:

- `ID`: `id UUID NOT NULL PRIMARY KEY`.
- `T`: `created_at`, `updated_at TIMESTAMPTZ NOT NULL DEFAULT now()`.
- `R`: `revision BIGINT NOT NULL DEFAULT 1`.
- `D`: `deleted_at TIMESTAMPTZ NULL`; `deleted_by UUID NULL REFERENCES users(id) ON DELETE RESTRICT`.

All reported types/defaults/nullability below were read from the live SQLAlchemy `Base.metadata`; the integration fixture created those tables on PostgreSQL 17 and dropped them afterward. All declared foreign keys use `RESTRICT`. ORM relationships listed are the actual mapped relationships.

| Model / table | Actual primary key and column metadata | Actual constraints and indexes | ORM relationships and source trace |
|---|---|---|---|
| `User` / `users` | `ID`, `T`, `R`, `D`; `email VARCHAR(320) NN`; `global_role VARCHAR(32) NN`; `account_status VARCHAR(32) NN DEFAULT 'ACTIVE'`; `last_login_at TIMESTAMPTZ NULL`. | `uq_users_email`; checks `ck_users_global_role`, `ck_users_account_status`, `ck_users_revision_positive`; indexes `ix_users_account_status_id`, `ix_users_global_role_account_status`; self-FK for `deleted_by`. | `personal_workspace`, `owned_team_workspaces`, `memberships`, `matters_owned`. Sources: Data Dictionary §1, PostgreSQL Schema §3, verification matrix `users`, ERD `users`. |
| `PersonalWorkspace` / `personal_workspaces` | `ID`, `T`, `R`, `D`; `owner_user_id UUID NN FK users.id`. | `uq_personal_workspaces_owner_user`; `ck_personal_workspaces_revision_positive`; `ix_personal_workspaces_deleted_owner`; owner and deleted-actor FKs. | `owner`, `matters`. Sources: Data Dictionary §2, PostgreSQL Schema §4, verification matrix `personal_workspaces`, ERD. |
| `TeamWorkspace` / `team_workspaces` | `ID`, `T`, `R`, `D`; `name VARCHAR(200) NN`; `owner_user_id UUID NN FK users.id`; `status VARCHAR(32) NN DEFAULT 'ACTIVE'`. | `ck_team_workspaces_name_nonempty`, `ck_team_workspaces_status`, `ck_team_workspaces_revision_positive`; `ix_team_workspaces_status_id`, `ix_team_workspaces_owner_status`; owner/deleted-actor FKs. | `owner`, `members`, `admin_scopes`, `matters`. Sources: Data Dictionary §3, PostgreSQL Schema §5, D-016, owner invariant spec, verification matrix. The cross-table owner invariant is not provided by these model constraints. |
| `WorkspaceMember` / `workspace_members` | `ID`, `T`, `R`; `workspace_id UUID NN FK team_workspaces.id`; `user_id UUID NN FK users.id`; `workspace_role VARCHAR(32) NN DEFAULT 'MEMBER'`; `status VARCHAR(32) NN DEFAULT 'ACTIVE'`; `provisioned_at`, `status_changed_at TIMESTAMPTZ NN DEFAULT now()`; `status_changed_by UUID NN FK users.id`; `revoked_at TIMESTAMPTZ NULL`; `revoked_by UUID NULL FK users.id`. | Checks `ck_workspace_members_role`, `ck_workspace_members_status`, `ck_workspace_members_revocation`, `ck_workspace_members_revision_positive`; partial unique indexes `ux_workspace_members_active_user` and `ux_workspace_members_active_owner`; indexes `ix_workspace_members_workspace_status_role`, `ix_workspace_members_user_status`, `ix_workspace_members_status_changed_at`. | `workspace`, `user`. Sources: Data Dictionary §4, PostgreSQL Schema §6, D-016/D-019/D-024, owner invariant spec, verification matrix. |
| `WorkspaceAdminScope` / `workspace_admin_scopes` | `ID`, `T`; `admin_user_id UUID NN FK users.id`; `team_workspace_id UUID NN FK team_workspaces.id`; `status VARCHAR(32) NN DEFAULT 'ACTIVE'`; `granted_at TIMESTAMPTZ NN DEFAULT now()`; `granted_by UUID NN FK users.id`; `revoked_at TIMESTAMPTZ NULL`; `revoked_by UUID NULL FK users.id`. | Checks `ck_workspace_admin_scopes_status`, `ck_workspace_admin_scopes_revocation`; partial unique index `ux_workspace_admin_scopes_active`; indexes `ix_workspace_admin_scopes_admin_status`, `ix_workspace_admin_scopes_workspace_status`; all actor/workspace FKs. | `admin_user`, `workspace`. Sources: Data Dictionary §5, PostgreSQL Schema §7, D-015/D-019, verification matrix. |
| `Matter` / `matters` | `ID`, `T`, `R`, `D`; `owner_user_id`, `creator_user_id UUID NN FK users.id`; `personal_workspace_id`, `team_workspace_id UUID NULL` with FKs; `category VARCHAR(64) NN`; `priority VARCHAR(32) NN DEFAULT 'MEDIUM'`; `status VARCHAR(32) NN DEFAULT 'DRAFT'`; `title VARCHAR(200) NN`; `description TEXT NULL`; `due_at TIMESTAMPTZ NULL`. | Checks `ck_matters_priority`, `ck_matters_status`, `ck_matters_title_nonempty`, `ck_matters_workspace_xor`, `ck_matters_revision_positive`; six indexes: personal/team/owner status-due, created, and soft-delete tenant indexes; restrictive FKs. | `owner`, `creator`, `personal_workspace`, `team_workspace`, `collaborators`, `tasks`, `follow_ups`. Sources: Data Dictionary §6, PostgreSQL Schema §8, D-018/D-024, verification matrix. No category check was invented because no approved category set exists. |
| `MatterCollaborator` / `matter_collaborators` | `ID`, `T`; `matter_id`, `user_id UUID NN FK`; `access_role VARCHAR(32) NN DEFAULT 'VIEWER'`; `status VARCHAR(32) NN DEFAULT 'ACTIVE'`; `granted_at TIMESTAMPTZ NN DEFAULT now()`; `granted_by UUID NN FK users.id`; `revoked_at TIMESTAMPTZ NULL`; `revoked_by UUID NULL FK users.id`. | Checks `ck_matter_collaborators_access_role`, `ck_matter_collaborators_status`; partial unique `ux_matter_collaborators_active`; indexes `ix_matter_collaborators_matter_status_role`, `ix_matter_collaborators_user_status`; restrictive FKs. | `matter`, `user`, `grantor`. Sources: Data Dictionary §7, PostgreSQL Schema §9, D-024, security contract tenant rules, verification matrix. |
| `Task` / `tasks` | `ID`, `T`, `R`, `D`; `matter_id UUID NN FK matters.id`; `assignee_user_id UUID NULL FK users.id`; `title VARCHAR(200) NN`; `description TEXT NULL`; `status VARCHAR(32) NN DEFAULT 'OPEN'`; `sequence_number INTEGER NULL`; `due_at TIMESTAMPTZ NULL`. | Checks `ck_tasks_status`, `ck_tasks_title_nonempty`, `ck_tasks_sequence_number`, `ck_tasks_revision_positive`; `uq_tasks_id_matter`; indexes `ix_tasks_matter_status_sequence`, `ix_tasks_assignee_status_due`, `ix_tasks_due_status`; restrictive FKs. | `matter`, `assignee`, `follow_ups`. Sources: Data Dictionary §8, PostgreSQL Schema §10, ERD, D-024. |
| `FollowUp` / `follow_ups` | `ID`, `T`, `R`, `D`; `matter_id UUID NN FK matters.id`; `task_id UUID NULL`; `owner_user_id UUID NN FK users.id`; `note TEXT NULL`; `status VARCHAR(32) NN DEFAULT 'PENDING'`; `due_at TIMESTAMPTZ NN`; `previous_due_at`, `completed_at TIMESTAMPTZ NULL`. | Checks `ck_follow_ups_status`, `ck_follow_ups_revision_positive`; composite FK `(task_id, matter_id) -> tasks(id, matter_id)` named `fk_follow_ups_task_same_matter`, plus matter/owner/deleted-actor FKs; indexes `ix_follow_ups_matter_status_due`, `ix_follow_ups_owner_status_due`, `ix_follow_ups_task_status`, `ix_follow_ups_due_status`. | `matter`, `task`, `owner`. Sources: Data Dictionary §9, PostgreSQL Schema §11, ERD, D-024. |
| `ActivityLog` / `activity_logs` | `id UUID NN PK`; `actor_user_id UUID NN FK users.id`; `workspace_id UUID NULL` logical reference; `target_entity_type VARCHAR(100) NN`; `target_entity_id UUID NN`; `action_type VARCHAR(100) NN`; `previous_state`, `resulting_state`, database column `metadata` JSONB NULL; `source VARCHAR(32) NN DEFAULT 'API'`; `correlation_id UUID NULL`; `occurred_at TIMESTAMPTZ NN DEFAULT now()`. | Four indexes: `ix_activity_logs_workspace_occurred`, `ix_activity_logs_actor_occurred`, `ix_activity_logs_target_occurred`, `ix_activity_logs_correlation`; actor FK. No append-only trigger/privilege is present in model metadata. | `actor`. Sources: Data Dictionary §10, PostgreSQL Schema §12, D-020/D-024 audit contract, verification matrix. |
| `PersonalWorkspaceAccessGrant` / `personal_workspace_access_grants` | `ID`, `T`; `personal_workspace_id`, `authorized_super_admin_user_id`, `authorizing_user_id UUID NN FK`; `purpose`, `resource_scope VARCHAR(500) NN`; `status VARCHAR(32) NN DEFAULT 'ACTIVE'`; `granted_at TIMESTAMPTZ NN DEFAULT now()`; `expires_at TIMESTAMPTZ NN`; `revoked_at TIMESTAMPTZ NULL`; `revoked_by UUID NULL FK users.id`; `correlation_id UUID NULL`. | Checks `ck_personal_workspace_access_grants_purpose_nonempty`, `_status`, `_expiry`, `_revocation`; partial unique `ux_personal_workspace_access_grants_active`; indexes `ix_pw_access_grants_admin_ws_status_expiry`, `ix_personal_workspace_access_grants_workspace_status_expiry`, `_expiry_status`, `_correlation`; restrictive FKs. | `personal_workspace`, `authorized_super_admin`. Sources: Data Dictionary §14, PostgreSQL Schema §13, D-017, security contract, verification matrix. |
| `SyncOperation` / `sync_operations` | `operation_id UUID NN PK`; `retry_of_operation_id UUID NULL FK self`; `client_user_id UUID NN FK users.id`; `workspace_id UUID NN` logical reference; `entity_type VARCHAR(100) NN`; `entity_id UUID NN` logical reference; `operation_type VARCHAR(30) NN`; `status VARCHAR(32) NN DEFAULT 'PENDING'`; `base_revision`, `result_revision BIGINT NULL`; `request_hash VARCHAR(64) NULL`; `attempted_at TIMESTAMPTZ NN DEFAULT now()`; `acknowledged_at TIMESTAMPTZ NULL`; `error_code VARCHAR(100) NULL`; `attempt_count INTEGER NN DEFAULT 0`; `claimed_at TIMESTAMPTZ NULL`; `claimed_by VARCHAR(100) NULL`; `next_attempt_at TIMESTAMPTZ NULL`; `blocked_reason_code VARCHAR(100) NULL`; `blocked_description VARCHAR(500) NULL`; `blocked_at TIMESTAMPTZ NULL`; `created_at`, `updated_at TIMESTAMPTZ NN DEFAULT now()`. | Unique `uq_sync_operations_operation_client`; checks for operation/status/revisions/attempt/acknowledgement/BLOCKED details and `ck_sync_operations_retry_not_self`; indexes `ix_sync_operations_client_status_attempted`, `_workspace_status`, `_entity_result`, `_retry_of`, `_status_next_attempt`, `_status_claimed`; client and self FKs. BLOCKED check requires reason, description, and `blocked_at`. | `client_user`, `retry_of`, `retries`, `conflict`, `idempotency_record`, `revisions`. Sources: Data Dictionary §11, PostgreSQL Schema §14, D-022/D-023/D-024, implementation contract §§6–7, sync/idempotency specs, verification matrix. |
| `SyncConflict` / `sync_conflicts` | `id UUID NN PK`; `operation_id UUID NN FK sync_operations.operation_id`; `entity_type VARCHAR(100) NN`; `entity_id UUID NN`; `base_revision`, `server_revision BIGINT NN`; `deletion_tombstone`, `update_payload JSONB NULL`; `resolution_status VARCHAR(32) NN DEFAULT 'PENDING'`; `resolved_by UUID NULL FK users.id`; `resolved_at TIMESTAMPTZ NULL`; `resolved_revision BIGINT NULL`; `correlation_id UUID NULL`; `created_at`, `updated_at TIMESTAMPTZ NN DEFAULT now()`. | Unique `uq_sync_conflicts_operation`; checks for base/server/resolved revisions, allowed resolution states, and complete resolution; indexes `_entity_resolution`, `_resolved_at`, `_correlation`; restrictive FKs. | `operation`, `resolver`. Sources: Data Dictionary §15, PostgreSQL Schema §15, D-018/D-022, sync state machine, verification matrix. |
| `IdempotencyRecord` / `idempotency_records` | `operation_id UUID NN PK`; `client_user_id UUID NN FK users.id`; `target_entity_id UUID NN`; `request_hash VARCHAR(64) NN`; `result_status VARCHAR(32) NN`; `result_payload_hash VARCHAR(64) NULL`; `created_at TIMESTAMPTZ NN DEFAULT now()`; `expires_at TIMESTAMPTZ NULL`. | Unique `uq_idempotency_records_client_operation`; composite FK `(operation_id, client_user_id) -> sync_operations(operation_id, client_user_id)` and user FK; check `ck_idempotency_records_result_status`; indexes `_target_entity`, `_expires_at`. | `operation`, `client_user`. Sources: Data Dictionary §12, PostgreSQL Schema §16, D-020/D-023, idempotency spec, verification matrix. |
| `EntityRevision` / `entity_revisions` | Composite PK `(entity_type VARCHAR(100) NN, entity_id UUID NN, revision BIGINT NN)`; `operation_id UUID NN FK sync_operations.operation_id`; `actor_user_id UUID NN FK users.id`; `action_type VARCHAR(100) NN`; `payload_snapshot JSONB NULL`; `changed_at TIMESTAMPTZ NN DEFAULT now()`. | Check `ck_entity_revisions_revision_positive`; index `ix_entity_revisions_entity_revision_desc`; restrictive operation and actor FKs. | `operation`, `actor`. Sources: Data Dictionary §13, D-020, Revision/JSONB spec, ERD. These agree on the extra actor/action/snapshot fields and required operation/actor; PostgreSQL Schema §17 had an older incomplete excerpt, corrected in this phase. |

## 4. Document and Implementation Discrepancies

The initial audit identified the following discrepancies. Owner confirmation has resolved each item in scope and the schema documents now agree:

1. **Entity deletion lifecycle:** D-024 confirms tombstone fields plus revision/audit history, with no separate persisted deletion-status column. `RESTORED` is a transition that clears the current tombstone and records a restore revision; `PERMANENT_DELETED` is a separate retention operation, not a row state.
2. **Task and FollowUp PKs:** D-024 selects `id` for both. The logical ERD now agrees with the Data Dictionary, PostgreSQL schema, and model metadata.
3. **VARCHAR lengths:** D-024 selects `sync_operations.operation_type VARCHAR(30)` and `activity_logs.source VARCHAR(32)`. Model metadata and design documents now agree.
4. **Defaults:** D-024 confirms `workspace_members.workspace_role='MEMBER'`, `matters.priority='MEDIUM'`, and `matter_collaborators.access_role='VIEWER'`. The PostgreSQL design and model metadata include these defaults.
5. **EntityRevision excerpt drift:** the stale SQL excerpt and verification matrix were aligned to D-020 and the approved revision specification: required operation/actor references, action type, and JSONB snapshot metadata.
6. **Data Dictionary duplication:** the duplicate `retry_of_operation_id` row was removed.
7. **Matter category:** no approved category vocabulary exists, so no category CHECK or values were invented. This remains an intentional open definition, not a model discrepancy.

## 5. Approved Sources for Changes

- D-020, `IMPLEMENTATION_CONTRACT.md` §7, and the sync specifications require BLOCKED operations to retain their first blocked time. `attempted_at` is documented as the latest attempt, so it cannot substitute for that timestamp. Added `blocked_at` and required it in the BLOCKED-details CHECK.
- D-023 requires a new UUID for retry; the retry must not reuse the original operation UUID. Added a check rejecting self-reference while retaining the existing self-FK with `ON DELETE RESTRICT`.
- D-020 and the Revision specification require operation, actor, action, and snapshot support in revision history. Reconciled the stale PostgreSQL schema excerpt and verification matrix to that approved contract.
- D-024 records the owner’s resolution of deletion lifecycle representation, Task/FollowUp primary keys, column lengths, and defaults without changing D-015 through D-023.
- Updated the logical ERD, data dictionary, PostgreSQL schema, state machine, constraint design, and verification matrix to consistently represent those decisions.

## 6. Entity Deletion State

The six models using the approved soft-delete mixin are `User`, `PersonalWorkspace`, `TeamWorkspace`, `Matter`, `Task`, and `FollowUp`. Each has nullable `deleted_at TIMESTAMPTZ`, nullable `deleted_by UUID` with a restrictive user FK, and a mutable `revision BIGINT`. PostgreSQL tests inspected these columns/FKs. The models do not have a separate deletion-status column or a CHECK state machine.

The concrete data dictionary, PostgreSQL schema, ERD, and D-024 all specify `deleted_at`, `deleted_by`, and revision/audit history rather than a separate persisted deletion-status column. Lifecycle semantics:

- `ACTIVE`: no current tombstone.
- `SOFT_DELETED`: tombstone with actor/time and a new authoritative revision.
- `RESTORED`: a restore mutation clears the current tombstone and creates a new revision/audit event; history distinguishes it from never-deleted state.
- `PERMANENT_DELETED`: physical removal only through a future separately approved retention procedure. D-020 defers permanent-deletion policy; it is not represented as a row status or implemented here.

Deletion tombstones are supported by the entity fields and revision/conflict JSONB structures. The model does not itself enforce the full tombstone payload (entity UUID, prior/tombstone revision, operation/correlation) or require a full EntityRevision snapshot for deletion. That is a future mutation-transaction/audit enforcement responsibility. No operation-state or conflict-state value is treated as an entity deletion state.

D-024 explicitly settles that no persistent `deletion_status` column is required. PostgreSQL verification confirmed the six soft-deletable tables contain `deleted_at`/`deleted_by` metadata and no separate column by that name.

## 7. D-023 Retry and Idempotency

`SyncOperation` has a new operation UUID PK, nullable `retry_of_operation_id` self-FK with `ON DELETE RESTRICT`, and an index for retry lookup. A CHECK now rejects a retry whose reference equals its own `operation_id`.

PostgreSQL tests inserted a BLOCKED original operation with an idempotency record, then a different PENDING operation referencing it with a distinct idempotency record. They verified both UUIDs remain present, the old row and BLOCKED idempotency result remain unchanged, the new record is separate, and duplicate idempotency rows, missing retry targets, and self-reference fail.

The database model does not enforce that the referenced operation's current status is BLOCKED, that every retry has an idempotency row at commit, or that workspace/account/membership/matter permission/base revision are revalidated. These are cross-row transaction/service rules; no trigger or service was added. Reopening does not execute retries in this phase.

## 8. Owner Invariant

The model has `team_workspaces.owner_user_id -> users.id`, role/status CHECKs on membership, unique active membership `(workspace_id,user_id)`, and partial unique active OWNER `(workspace_id) WHERE status='ACTIVE' AND workspace_role='OWNER'`.

PostgreSQL tests prove the index rejects a second active OWNER and allows a suspended duplicate membership. A separate test demonstrates that a workspace owner reference can differ from its active OWNER membership without the current metadata rejecting it. The model does **not** enforce exactly one matching OWNER or atomic transfer.

Still required by D-016/D-020 before schema enforcement: deferred constraint triggers on both tables, row locks, atomic create/transfer/closure transactions, revision updates, and immutable audit events. No such triggers/services were created.

## 9. Task and FollowUp

Actual metadata uses `tasks.id` and `follow_ups.id`; both are UUID PKs. Task has restrictive matter and optional assignee FKs. FollowUp has restrictive matter/owner FKs and the composite `(task_id,matter_id) -> tasks(id,matter_id)` FK. `task_id` is nullable; when present it must refer to a task in the same matter. PostgreSQL tests accepted a matching task/follow-up, rejected nonexistent task/matter references, and rejected cross-matter task assignment.

This matches the Data Dictionary and PostgreSQL schema. D-024 resolved the former logical ERD mismatch in favor of `id`; the ERD now agrees. PostgreSQL tests verified the PK and composite FK behavior.

## 10. EntityRevision

Actual metadata uses composite PK `(entity_type, entity_id, revision)`, required `operation_id`, required `actor_user_id`, required `action_type`, nullable JSONB `payload_snapshot`, and server-timestamped `changed_at`. It has `revision >= 1`, operation/user `RESTRICT` FKs, and a descending entity/revision index.

PostgreSQL tests inspected the required columns/PK/FKs, inserted a JSONB snapshot, rejected a duplicate revision and a nonpositive revision, and verified timezone-aware timestamps.

D-020 and the Revision specification require exactly one history row and exactly one current-revision increment for each accepted mutation, no revision on replay/read/audit-only/rejected/FAILED/BLOCKED/lease processing, and full snapshots for specified evidence operations. The metadata supports those records but cannot enforce transaction cardinality, increment semantics, append-only protection, or conditional full-snapshot policy without future service/trigger/role enforcement. No mutation service was added.

## 11. Constraints and Indexes Tested

- Matter workspace XOR, priority/status and other representative checks.
- Unique Personal Workspace owner.
- Active membership unique index and partial active OWNER index.
- Demonstrated partial owner index scope and cross-table owner mismatch limitation.
- FK existence and RESTRICT deletion options.
- Task-to-Matter and FollowUp-to-Matter FKs; FollowUp composite Task/Matter FK.
- Task and FollowUp `id` primary keys; owner-selected PostgreSQL VARCHAR lengths and server defaults.
- Sync operation state, BLOCKED required fields/`blocked_at`, retry self-FK and no-self-reference CHECK.
- Separate original/retry operation UUIDs and separate idempotency rows; duplicate and client-scope integrity.
- EntityRevision composite PK, positive revision, required actor/operation FKs, JSONB snapshot.
- Soft-delete timestamp/actor/revision column metadata across the six soft-deletable tables.

## 12. Invariants Requiring Future Trigger or Service Work

- Exact cross-table owner match and at-least-one owner: deferred triggers plus transaction locks/atomic transfer.
- Owner transfer/create/closure revision updates and immutable audit event.
- Retry target must be BLOCKED; retry idempotency row creation must be atomic; original operation must remain unchanged.
- Retry authorization revalidation for workspace, account, membership, matter permission, base revision, and idempotency.
- Every accepted mutation creates exactly one EntityRevision and increments the entity revision exactly once in the same transaction.
- Read/replay/audit-only/rejected/FAILED/BLOCKED/lease changes do not create revisions.
- Required full tombstone snapshots and append-only retention/role protection.
- Cross-table ADMIN/SUPER_ADMIN scope validation, collaborator tenant membership, personal owner consistency, polymorphic workspace/entity references.

## 13. PostgreSQL Integration Results

Test environment:

- Docker Desktop `4.82.0.233772`.
- Docker Engine `29.6.1`; Compose `v5.3.0`.
- Image `postgres:17-alpine`; server returned PostgreSQL `17.12`.
- Container `tuntas-test-postgres`, `TUNTAS_TEST` / `tuntas_test`, bound to `127.0.0.1:5433`.
- Health reported `healthy`; no host mounts or persistent volumes; test data used the configured 256 MiB `tmpfs`.
- Fixture strictly validates `postgresql+psycopg`, username, host, port, database, and PostgreSQL major version before `drop_all/create_all`.
- After testing, the TUNTAS test container and Compose network were removed. Port 5433 has no listener and the local secret file remains present.

Targeted command, run from `backend/` with `TUNTAS_TEST_DATABASE_URL` set in the process environment to the validated local PostgreSQL test target:

```text
.\.venv\Scripts\python.exe -m pytest tests/integration/test_model_metadata.py -q
```

Result: **14 passed, 0 failed**. These PostgreSQL integration tests exercise the fifteen registered model tables, including the owner-approved column lengths/defaults, deletion metadata, retry/idempotency behavior, owner partial index limits, Task/FollowUp integrity, and EntityRevision metadata. The fixture dropped all test tables afterward.

## 14. Regression Results

Final complete command, with the validated test URL set only in the process environment:

```text
.\.venv\Scripts\python.exe -m pytest -q
```

Result: **29 passed, 0 failed, 0 skipped**. One non-failing Starlette/httpx deprecation warning remains.

## 15. pip, Compile, and Alembic

```text
.\.venv\Scripts\python.exe -m pip check
No broken requirements found.

.\.venv\Scripts\python.exe -m compileall -q app tests
passed (quiet)

.\.venv\Scripts\python.exe -m alembic -c alembic.ini current
INFO [alembic.runtime.migration] Context impl PostgresqlImpl.
INFO [alembic.runtime.migration] Will assume transactional DDL.
```

Alembic loaded its PostgreSQL environment and model metadata. `backend/alembic/versions/` contains only `.gitkeep`; there are **zero migration revisions**. No upgrade or deployment command was run.

## 16. Files Created and Modified

Created:

- `docs/reports/PHASE_02C_2_1_REPORT.md`

Modified:

- `backend/app/db/models/sync.py`
- `backend/app/db/models/audit.py`
- `backend/app/db/models/identity.py`
- `backend/tests/integration/test_model_metadata.py`
- `docs/DECISION_LOG.md`
- `docs/database/DATA_DICTIONARY.md`
- `docs/database/ERD_CONCEPTUAL.md`
- `docs/database/ERD_LOGICAL.md`
- `docs/database/POSTGRESQL_SCHEMA_DESIGN.md`
- `docs/database/IDEMPOTENCY_AND_SYNC_IMPLEMENTATION_SPEC.md`
- `docs/database/SYNC_STATE_MACHINE.md`
- `docs/database/SCHEMA_VERIFICATION_MATRIX.md`
- `docs/database/SCHEMA_TRACEABILITY.md`
- `docs/database/CONSTRAINT_AND_INDEX_DESIGN.md`
- `docs/IMPLEMENTATION_STATUS.md`
- `docs/DEVELOPMENT_ROADMAP.md`
- `docs/reports/PHASE_02C_2_1_REPORT.md`

No dependency manifest was changed.

## 17. Scope and No-Deployment Evidence

- No migration was created or run; no schema was deployed.
- Integration fixture used only `TUNTAS_TEST` after strict target validation and dropped created metadata after tests.
- Post-test PostgreSQL inventory: `public_tables=0`, `public_triggers=0`, `public_functions=0`.
- No business API, CRUD, auth/authorization service, sync engine, retry service, PostgreSQL trigger/function, or Android change was added.
- The existing local `.env.test.local` was preserved; its contents and connection URL are omitted. `.gitignore` contains the exact `backend/.env.test.local` rule.
- The workspace has no `.git` directory, so `git check-ignore` could not be run; the explicit ignore rule is present in `.gitignore`.
- No production database was configured or altered.
- Cleanup output: `Container tuntas-test-postgres Removed`, `Network backend_default Removed`, `ContainerAbsent=True`, `Port5433Listening=False`, `SecretFilePreserved=True`.

## 18. Remaining Risks and Unresolved Decisions

The in-scope schema choices are resolved by D-024. Remaining work is implementation responsibility or deferred policy, not an unresolved model-contract decision:

- The partial unique active OWNER index enforces at most one active OWNER, not exactly one OWNER matching `team_workspaces.owner_user_id`. Cross-table enforcement needs a deferred constraint trigger or equivalent approved mechanism, row locking, an atomic owner-transfer transaction, and immutable audit events.
- D-023 revalidation, atomic idempotency creation, and retry eligibility require future transactional service enforcement.
- Exactly-one revision per accepted mutation, one-step revision increments, full snapshots for specified operations, no revisions for rejected/replayed/read/lease-only operations, and append-only protection remain transaction/service/trigger/role concerns.
- Matter category vocabulary and permanent-deletion/retention policy remain open and were not invented or implemented.

This report does not claim complete owner-invariant enforcement, production readiness, or migration approval.

## 19. Recommendation

The model contract reconciliation is verified. Stop here: await external audit before the first migration; do not create a migration or begin Phase 02C.3.

## 20. Actual Commands and Evidence

Executed from `backend/`:

```text
docker --version
docker compose version
docker compose --env-file .env.test.local -f docker-compose.test.yml up -d --wait
docker exec tuntas-test-postgres pg_isready -U tuntas_test -d TUNTAS_TEST
docker exec tuntas-test-postgres psql -U tuntas_test -d TUNTAS_TEST -Atqc "SELECT current_database(), current_user, version();"
.\.venv\Scripts\python.exe -m pytest tests/integration/test_model_metadata.py -q
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m compileall -q app tests
.\.venv\Scripts\python.exe -m alembic -c alembic.ini current
docker exec tuntas-test-postgres psql -U tuntas_test -d TUNTAS_TEST -Atqc "SELECT 'public_tables=' || count(*) FROM information_schema.tables WHERE table_schema='public' AND table_type='BASE TABLE'; SELECT 'public_triggers=' || count(*) FROM pg_trigger t JOIN pg_class c ON c.oid=t.tgrelid JOIN pg_namespace n ON n.oid=c.relnamespace WHERE n.nspname='public' AND NOT t.tgisinternal; SELECT 'public_functions=' || count(*) FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace WHERE n.nspname='public';"
docker compose --env-file .env.test.local -f docker-compose.test.yml down
```

The test URL was assembled from `.env.test.local` in the test process and intentionally not printed or recorded. An initial `python -m pytest` used the system Python, which did not have pytest installed; no packages were installed, and all validation was rerun successfully with `backend/.venv`. Docker cleanup completed and no test container/network remains.
