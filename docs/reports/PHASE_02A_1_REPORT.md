# IMPLEMENTATION REPORT - TUNTAS PHASE 02A.1

# DATABASE DESIGN DECISION FINALIZATION

## 1. Final status

**PASS**

D-016, D-017, D-018, and the workspace role/explicit ownership decision D-019 are recorded as approved. D-015 remains intact. The design is ready for external audit and, after approval, for Phase 02B schema implementation planning.

## 2. User approval confirmation

The following approvals are authoritative:

- D-016: Team Workspace owner and membership invariant.
- D-017: SUPER_ADMIN Personal Workspace exceptional break-glass access.
- D-018: Offline delete-versus-update conflict resolution.
- Workspace roles: OWNER, ADMIN, MEMBER.
- Workspace creator does not automatically become OWNER.

No approved decision is treated as deferred or proposed in this report.

## 3. D-016 decision details

Every Team Workspace must have exactly one owner.

The owner must:

- be named in `team_workspaces.owner_user_id`;
- have an active `workspace_members` row;
- have workspace role `OWNER`.

A Team Workspace cannot have two active owners. Owner transfer must be atomic and must update:

- workspace owner reference;
- old owner's membership role;
- new owner's membership role;
- server revision/version metadata;
- immutable audit history.

The final owner cannot be revoked or suspended without explicit owner transfer or workspace closure. Membership history is preserved.

Workspace closure follows a separately approved lifecycle policy.

Owner transfer does not grant unrelated global privileges.

## 4. D-017 decision details

SUPER_ADMIN does not automatically gain access to private Personal Workspace content.

Exceptional access requires a break-glass grant with:

- explicit purpose and justification;
- authorizing actor;
- authorized SUPER_ADMIN actor;
- narrow Personal Workspace target;
- narrow resource scope;
- UTC grant start and expiry;
- status and revocation fields;
- correlation/request ID;
- immutable audit history.

The backend revalidates the grant on every protected access. Revocation or expiry blocks access. A Personal Workspace UUID or global SUPER_ADMIN role alone is never authorization.

## 5. D-018 decision details

For delete-versus-update conflicts:

- server detects a base-revision mismatch;
- neither operation silently overwrites the other;
- deletion tombstone is preserved;
- update and prior revision are preserved;
- operation enters conflict state;
- backend-authorized explicit resolution is required;
- resolution is auditable;
- unresolved operations are not acknowledged;
- retry remains idempotent;
- resolved operations produce a new authoritative server revision.

## 6. Workspace role decision details

Approved workspace roles:

- OWNER
- ADMIN
- MEMBER

Global roles remain:

- SUPER_ADMIN
- ADMIN
- MEMBER
- PERSONAL

Workspace role and global role are independent.

The creator of a Team Workspace is not automatically OWNER. Ownership must be assigned explicitly in the authorized creation transaction or through later ownership transfer.

GLOBAL ADMIN is neither Workspace ADMIN nor Workspace OWNER unless explicitly scoped or assigned.

## 7. Decision log IDs

- D-016 — Team Workspace owner and membership invariant — APPROVED
- D-017 — SUPER_ADMIN Personal Workspace break-glass access — APPROVED
- D-018 — Offline delete-versus-update conflict resolution — APPROVED
- D-019 — Workspace role model and explicit workspace ownership — APPROVED

D-015 and all earlier IDs are preserved.

## 8. Owner/membership integrity implications

A partial unique index can prevent duplicate active OWNER membership rows within `workspace_members`. It cannot by itself guarantee consistency with `team_workspaces.owner_user_id`.

Recommended implementation mechanism for Phase 02B:

- create workspace owner and owner membership in one database transaction;
- update owner reference and both membership roles in one transaction;
- revoke/suspend final owner only after transfer or authorized closure;
- use a constraint trigger or equivalent database guard for cross-table owner consistency if PostgreSQL enforcement is required;
- maintain immutable membership and activity history;
- use revision/version increments atomically.

Composite foreign keys are not sufficient on their own because they do not require the membership role and status to remain OWNER/ACTIVE.

## 9. Break-glass logical model

Recommended MVP entity: `personal_workspace_access_grants`.

Fields:

- grant UUID;
- target personal workspace UUID;
- authorized SUPER_ADMIN actor UUID;
- authorizing actor UUID;
- purpose;
- resource scope;
- status;
- granted-at UTC timestamp;
- expiry UTC timestamp;
- revocation timestamp;
- revoked-by actor;
- correlation/request UUID;
- created/updated UTC timestamps.

The grant lifecycle is `ACTIVE -> EXPIRED` or `ACTIVE -> REVOKED`.

A separate approval entity is not required for MVP; the authorizing actor and immutable audit record are sufficient when approval workflow is external or delegated to a controlled service.

## 10. Sync operation and conflict lifecycle

Recommended sync operation states:

- PENDING
- PROCESSING
- ACKNOWLEDGED
- CONFLICTED
- FAILED
- RESOLVED

Entity deletion status remains separate:

- active
- deleted/tombstone
- permanent-deletion eligibility

Conflict resolution status remains separate:

- PENDING
- PROCESSING
- RESOLVED
- REJECTED

Android Room responsibilities:

- hold the operation in its outbox;
- preserve base revision and original payload;
- show conflict state;
- do not remove the outbox operation until server acknowledgement;
- retain tombstone/update evidence until resolution.

Backend/PostgreSQL responsibilities:

- detect revision mismatch;
- preserve both operations;
- enforce authorization;
- create conflict record;
- wait for explicit resolution;
- issue a new revision;
- acknowledge operation only after resolution.

## 11. Updated conceptual/logical ERD changes

The conceptual and logical ERDs now include:

- `personal_workspace_access_grants`;
- `sync_conflicts`;
- owner reference and active OWNER membership relationships;
- workspace admin scopes;
- activity and sync operation resolution relationships.

The matter XOR relationship is unchanged.

## 12. Updated Data Dictionary changes

The data dictionary now specifies:

- break-glass grant fields, lifecycle, indexes, and authorization checks;
- sync conflict fields and resolution lifecycle;
- sync operation states;
- owner invariant fields;
- workspace role `OWNER`, `ADMIN`, `MEMBER`;
- explicit deletion tombstone and update payload preservation;
- resolved revision fields.

## 13. Authorization implications

Every protected operation continues to require backend authorization.

D-016 implications:

- Team Workspace operations require matching workspace membership and explicit owner/admin/matter permission.
- A final owner cannot be revoked or suspended without transfer or closure.

D-017 implications:

- SUPER_ADMIN Personal Workspace access requires an active grant.
- Break-glass access is narrow, expiring, and auditable.
- UUID possession is not authorization.

D-018 implications:

- Conflict resolution requires the user's backend-authorized matter/workspace permission.
- An unresolved conflict is never acknowledged.
- Resolution creates a new server revision.

Global role and workspace role remain separate.

## 14. Phase 02B readiness checklist

| Item | Classification |
|---|---|
| D-015 controlled workspace administration | APPROVED |
| D-016 owner invariant | APPROVED |
| D-017 break-glass access | APPROVED |
| D-018 delete-versus-update conflict | APPROVED |
| Workspace role OWNER/ADMIN/MEMBER | APPROVED |
| Global versus workspace role separation | APPROVED |
| Workspace creation authority | APPROVED |
| Membership provisioning/suspension/revocation | APPROVED |
| Matter ownership XOR | APPROVED |
| Tenant isolation | APPROVED |
| Cross-workspace foreign-key integrity | DOCUMENTED BUT NOT IMPLEMENTED |
| Audit history | APPROVED |
| UUID strategy | APPROVED |
| UTC timestamp strategy | APPROVED |
| Soft-delete design | APPROVED |
| Outbox and idempotency | DOCUMENTED BUT NOT IMPLEMENTED |
| Revision and conflict lifecycle | APPROVED |
| Retention policy separation | APPROVED |

No Phase 02A.1 decision is blocking Phase 02B core schema design.

## 15. Remaining open business decisions

- Personal matter retention duration.
- Workspace retention and account-deactivation policy.
- Evidence storage and retention policy.
- Overdue notification schedule.
- Future cross-workspace sharing.
- Team Workspace closure lifecycle details.
- Initial workspace/membership provisioning mechanism details.

The D-016 through D-019 decisions are not open.

## 16. Remaining open technical decisions

- PostgreSQL enum types versus VARCHAR checks.
- Partial unique index syntax and constraint-trigger implementation.
- SQLAlchemy 2.x mapping strategy for owner/membership invariants.
- Entity-revisions table versus revision columns plus sync history.
- Idempotency record retention duration.
- JSONB payload limits and sanitization.
- Index tuning based on query plans.

## 17. Blocking issues

No blocking issue remains for core PostgreSQL schema design.

Owner transfer and break-glass access remain implementation-sensitive, but their invariants are fully documented.

## 18. Files created or modified

Created:

- `docs/reports/PHASE_02A_1_REPORT.md`

Modified:

- `docs/DECISION_LOG.md`
- `docs/DATABASE_DESIGN.md`
- `docs/SYNC_STRATEGY.md`
- `docs/SECURITY_GUIDELINES.md`
- `docs/API_CONTRACT.md`
- `docs/DEVELOPMENT_ROADMAP.md`
- `docs/IMPLEMENTATION_STATUS.md`
- `docs/database/ERD_CONCEPTUAL.md`
- `docs/database/ERD_LOGICAL.md`
- `docs/database/DATA_DICTIONARY.md`

Historical reports remain preserved.

## 19. Explicit confirmation

No PostgreSQL database or table was created.

No SQL, migration, SQLAlchemy model, FastAPI endpoint, or backend dependency was created.

No authentication, authorization, break-glass, owner-transfer, or synchronization code was implemented.

No Android source or Room/Retrofit/WorkManager implementation was changed.

No legacy project was moved or deleted.

## 20. Final recommendation

Phase 02A.1 is complete.

The design may proceed to Phase 02B only after external audit approval of D-016 through D-019 and the documented technical implementation choices.

No Phase 02B work is started by this report.
