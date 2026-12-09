# FormyJob Documentation Migration Map

**Status:** INTERNAL PLANNING — PHASE IDENTITY RESOLVED (M-08), PUBLICATION PENDING (M-06)  
**Phase:** R03B-DOCS — Documentation Rebranding Preparation and Closure  
**Nature:** planning record. Canonical repository documentation remains unedited. R03B-DOCS renamed
only its own implementation report inside `brand/formyjob/`; no root or `docs/` file was renamed,
moved, or deleted.

## 1. How to use this document

This map lists the repository documentation that would need attention if the owner approves the
FormyJob rebrand. It is a recommendation, not an execution record.

Rules applied:

1. Historical reports and evidence are preserved as written. They are not rewritten to imply that
   FormyJob was always the product name.
2. Technical identifiers are not renamed for visual consistency. See
   [`TECHNICAL_COMPATIBILITY.md`](./TECHNICAL_COMPATIBILITY.md).
3. A file may be rebranded only in its recommended phase, with the dependencies satisfied.
4. “Owner approval” means explicit approval for that file group, not approval of this map alone.
5. The migration authority remains the
   [R02.1 corrected plan](../../../docs/rebranding/PHASE_R02_1_CORRECTED_PLAN.md).
6. Phase identity follows the 2026-12-05 owner decision (M-08): the historical
   `docs/rebranding/PHASE_R03B_IMPLEMENTATION_REPORT.md` remains R03B and is not edited; the
   documentation-preparation phase in this package is **R03B-DOCS**.

Reference counts below were measured on 2026-12-05 by counting matching lines in each file. They
indicate rebranding effort, not correctness or priority.

## 2. Phase key

| Phase label | Scope | Preconditions |
|---|---|---|
| **R03B-DOCS follow-up** | Documentation publication and canonical replacement | Owner approves this package and the remaining naming decisions (M-03 to M-07) |
| **R03C** | Public website branding | Final logo, favicon, social image, and public copy approved (M-03, M-04, M-05, M-12, M-13) |
| **R04** | Android application identity and package migration | Clean-install policy approved; controlled device available |
| **R05** | Domain, hosting, TLS, and provider configuration | Domain ownership, provider access, backups, and rollback plan verified |
| **None** | Preserve as historical record | No change without a separate archival decision |

## 3. Root-level governance documents

| File | Current naming | Proposed naming/content | Required changes | Dependencies | Risk | Recommended phase | Owner approval |
|---|---|---|---|---|---|---|---|
| `README.md` | TUNTAS title, tagline, status, and architecture (9 lines) | FormyJob title and product introduction; keep technical facts and status | Replace brand copy; keep architecture, status, and links accurate; point to the new documentation package | Approved tagline/description; R03B-DOCS docs accepted | Medium | R03B-DOCS follow-up | Yes |
| `AGENTS.md` | “TUNTAS — Permanent Development Rules” (2 lines) | “FormyJob — Permanent Development Rules” or product-neutral title | Change the title and purpose sentence only; preserve every engineering rule | Owner approval of product name in governance text | Low | R03B-DOCS follow-up | Yes |
| `.github/copilot-instructions.md` | “GitHub Copilot Instructions — TUNTAS” (1 line) | FormyJob or neutral title | Title-only change; do not alter rules | Same as `AGENTS.md` | Low | R03B-DOCS follow-up | Yes |
| `IMPLEMENTATION_STATUS.md` (root) | TUNTAS landing-page status report (1 line) | Historical task report; add a FormyJob context note only if approved | Prefer no rewrite; if renamed, preserve the original verdicts and dates | Owner decision on historical-report policy | Low | None, or R03B-DOCS follow-up note | Yes |
| `DEPLOYMENT_READINESS.md` (root) | TUNTAS deployment readiness summary (1 line) | FormyJob deployment readiness summary after real verification | Update only when domain/hosting evidence changes; do not relabel “BLOCKED” as complete | R05 verification evidence | Medium | R05 | Yes |

The two root status files are task-specific summaries. They must not be used to claim that the
FormyJob deployment exists.

## 4. Canonical product and engineering documentation

All files are under `docs/`.

| File | Current naming | Proposed naming/content | Required changes | Dependencies | Risk | Recommended phase | Owner approval |
|---|---|---|---|---|---|---|---|
| `docs/PRODUCT_SPECIFICATION.md` | TUNTAS identity and tagline (3 lines) | FormyJob identity, approved tagline, approved description | Replace identity block; preserve lifecycle, workspaces, and scope | Approved brand copy | Medium | R03B-DOCS follow-up | Yes |
| `docs/ARCHITECTURE.md` | “TUNTAS Architecture” (2 lines) | “FormyJob Architecture” | Title and product references only; preserve all technical contracts | None beyond copy approval | Low | R03B-DOCS follow-up | Yes |
| `docs/API_CONTRACT.md` | “TUNTAS API Contract” (1 line) | “FormyJob API Contract” | Title only; preserve `/api/v1`, schemas, and JWT values | None | Low | R03B-DOCS follow-up | Yes |
| `docs/DATABASE_DESIGN.md` | “TUNTAS Database Design” (1 line) | “FormyJob Database Design” | Title only; no schema text or identifier changes | None | Low | R03B-DOCS follow-up | Yes |
| `docs/UI_UX_GUIDELINES.md` | TUNTAS product references (2 lines) | FormyJob references; approved visual guidance | Update brand references; do not present Concept B as approved before it is | Final visual identity decision | Medium | R03C/R04 design work | Yes |
| `docs/SECURITY_GUIDELINES.md` | TUNTAS reference (1 line) | FormyJob or neutral product reference | Text-only change; preserve every security rule | None | Low | R03B-DOCS follow-up | Yes |
| `docs/SYNC_STRATEGY.md` | TUNTAS references (2 lines) | FormyJob references | Text-only change; preserve outbox, idempotency, conflict, and workspace rules | None | Low | R03B-DOCS follow-up | Yes |
| `docs/IMPLEMENTATION_STATUS.md` | TUNTAS status and 29 references | FormyJob heading plus an explicit historical note; preserve phase history | Do not rewrite completed phase outcomes; add a rebranding status section only after approval | Owner decision; phase evidence | High | R03B-DOCS follow-up, carefully | Yes |
| `docs/DEVELOPMENT_ROADMAP.md` | TUNTAS roadmap (14 references) | FormyJob roadmap with approved rebranding phases | Replace product name; add approved R03/R04/R05 entries; do not mark them complete early | Approved phase plan | High | R03B-DOCS follow-up | Yes |
| `docs/DECISION_LOG.md` | One TUNTAS reference | FormyJob decision log with new dated decisions | Add rebranding decisions; do not rewrite past decisions | Owner decisions recorded | Medium | R03B-DOCS follow-up | Yes |
| `docs/ADMOB_STRATEGY.md` | TUNTAS references (2 lines) | FormyJob references | Text-only change; AdMob remains separately gated | Explicit AdMob approval | Low | Deferred | Yes |

`docs/IMPLEMENTATION_STATUS.md` and `docs/DEVELOPMENT_ROADMAP.md` are the highest-risk canonical
documents because they carry evidence and phase state. A careless global replacement could make a
past TUNTAS result look like a FormyJob result. Preserve dates, verdicts, and test counts.

## 5. Deployment documentation

| File | Current naming | Proposed naming/content | Required changes | Dependencies | Risk | Recommended phase | Owner approval |
|---|---|---|---|---|---|---|---|
| `docs/deployment/DEPLOYMENT_READINESS.md` | Mixed TUNTAS/FormyJob, 3 TUNTAS lines | FormyJob readiness document with verified target state | Update product identity; keep blocked/unverified status until real evidence exists | R05 provider verification | High | R05 | Yes |
| `docs/deployment/DEPLOYMENT_RUNBOOK.md` | Mixed TUNTAS/FormyJob, 16 TUNTAS lines | FormyJob runbook using `api.formyjob.my.id` | Replace service names, domains, and labels only after they exist; preserve commands and gates | Render/DNS/TLS/email verification | High | R05 | Yes |
| `docs/deployment/ENVIRONMENT_VARIABLES.md` | Mixed TUNTAS/FormyJob, 6 TUNTAS lines | FormyJob display values; compatibility names documented | Keep existing variable names and JWT values; document any approved alias | Backend implementation approval | High | R05 | Yes |
| `docs/deployment/GITHUB_DESKTOP_IMPORT.md` | TUNTAS repository instructions (10 lines) | FormyJob repository instructions if the repository is renamed | Update only after the remote name is approved and changed | Repository rename decision | Medium | R05 or later | Yes |

Deployment documentation must separate verified configuration from planned configuration. The
current readiness posture is recorded in the existing documents and is not upgraded by R03B-DOCS.

## 6. Database documentation

Files are under `docs/database/`. All describe PostgreSQL schema, migration, security, or
synchronization contracts.

| File group | Current naming | Proposed naming/content | Required changes | Dependencies | Risk | Recommended phase | Owner approval |
|---|---|---|---|---|---|---|---|
| `POSTGRESQL_SCHEMA_DESIGN.md`, `DATA_DICTIONARY.md`, `ERD_CONCEPTUAL.md`, `ERD_LOGICAL.md`, `CONSTRAINT_AND_INDEX_DESIGN.md` | TUNTAS title/reference (1 line each) | FormyJob title/reference | Title or introductory reference only; no table, column, or constraint rename | None | Low if text-only; Critical if identifiers change | R03B-DOCS follow-up (text) | Yes |
| `MIGRATION_EXECUTION_PLAN.md`, `SCHEMA_TRACEABILITY.md`, `SCHEMA_VERIFICATION_MATRIX.md`, `SCHEMA_ENFORCEMENT_REVIEW.md` | TUNTAS references (1 line each) | FormyJob references | Text-only; preserve Alembic IDs and verification evidence | None | Medium | R03B-DOCS follow-up | Yes |
| `IMPLEMENTATION_CONTRACT.md`, `IMPLEMENTATION_CONTRACT_VERIFICATION.md`, `D020_APPROVAL_CHECKLIST.md` | TUNTAS references (1 line each) | FormyJob references | Text-only; do not alter approvals already granted | Owner approval of historical edits | Medium | R03B-DOCS follow-up | Yes |
| `IDEMPOTENCY_AND_SYNC_IMPLEMENTATION_SPEC.md`, `SYNC_STATE_MACHINE.md`, `REVISION_AND_JSONB_IMPLEMENTATION_SPEC.md` | TUNTAS references (1 line each) | FormyJob references | Text-only; preserve all state machines and payload contracts | None | Medium | R03B-DOCS follow-up | Yes |
| `OWNER_INVARIANT_IMPLEMENTATION_SPEC.md` | 6 TUNTAS references | FormyJob references where brand-only | Preserve constraint names, role names, and invariants | None | High | R03B-DOCS follow-up (reviewed edit) | Yes |
| `SECURITY_ENFORCEMENT_CONTRACT.md` | 5 TUNTAS references | FormyJob references where brand-only | Preserve every enforcement rule and identifier | None | High | R03B-DOCS follow-up (reviewed edit) | Yes |

**Recommendation:** rename no database object and create no branding migration. If a document
contains an identifier such as `TUNTAS_TEAM_OWNER_MISSING`, keep it and add a note that it is a
compatibility identifier.

## 7. Rebranding records

| File | Current naming | Proposed naming/content | Required changes | Dependencies | Risk | Recommended phase | Owner approval |
|---|---|---|---|---|---|---|---|
| `docs/rebranding/PHASE_R01_AUDIT_REPORT.md` | TUNTAS/FormyJob audit (74/73 references) | Preserve as the R01 record | No rewrite; add a superseded/context note only if approved | Historical-record policy | Medium | None | Yes, if edited |
| `docs/rebranding/PHASE_R02_MIGRATION_PLAN.md` | R02 plan | Preserve; mark as superseded by R02.1 | Add a short superseded banner only if approved | Historical-record policy | Low | None | Yes, if edited |
| `docs/rebranding/PHASE_R02_1_CORRECTED_PLAN.md` | R02.1 authoritative plan | Preserve as the authoritative migration reference | No rewrite | None | Low | None | No, for reading only |
| `docs/rebranding/PHASE_R03B_IMPLEMENTATION_REPORT.md` | Historical backend-branding R03B report; claims **IMPLEMENTED** | **PRESERVE UNCHANGED as the historical R03B record** | No edit, rename, or scope rewrite. M-08 (2026-12-05) separates it from R03B-DOCS | Owner policy for historical docs (M-07) | Resolved by M-08; do not touch | None | No |
| `docs/rebranding/FORMYJOB_BACKEND_OVERVIEW.md` | FormyJob backend overview | Keep and review for accuracy | Verify after backend deployment; no R03B-DOCS change | R05 deployment evidence | Medium | R05 | Yes |
| `docs/rebranding/FORMYJOB_API_DOCUMENTATION.md` | FormyJob API documentation | Keep and review for accuracy | Confirm against deployed OpenAPI later | R05 deployment evidence | Medium | R05 | Yes |
| `docs/rebranding/FORMYJOB_DEPLOYMENT_READINESS.md` | FormyJob deployment readiness | Keep; update only with verified evidence | No R03B-DOCS change | R05 | Medium | R05 | Yes |
| `docs/rebranding/FORMYJOB_ENVIRONMENT_REFERENCE.md` | FormyJob environment reference | Keep; verify variable names and values | No R03B-DOCS change | R05 | Medium | R05 | Yes |
| `docs/rebranding/FORMYJOB_BACKEND_BRANDING_MIGRATION.md` | Records earlier backend branding as applied | Keep as historical record; reconcile with this phase | Do not edit; the R03B/R03B-DOCS split is recorded in the closure report | Owner policy for historical docs (M-07) | Medium | Owner review | Yes, if edited |

The earlier `docs/rebranding/PHASE_R03B_IMPLEMENTATION_REPORT.md` describes backend display-name
changes that already exist in source and marks them **IMPLEMENTED**. The 2026-12-05 decision M-08
resolves the naming conflict: the historical file remains R03B and is preserved unchanged, while this
documentation phase and its implementation report use the name **R03B-DOCS**.

## 8. Historical phase reports and evidence

`docs/reports/` contains phase reports, test evidence, screenshots, and lecturer-demo records, most of
which reference TUNTAS.

| File group | Proposed handling | Required changes | Risk | Recommended phase | Owner approval |
|---|---|---|---|---|---|
| `docs/reports/PHASE_*.md` | Preserve as historical evidence | None | Low (leave) / High (if rewritten) | None | Yes, if edited |
| `docs/reports/TUNTAS_*.md` | Preserve file names and content | None | High if renamed; links and evidence may break | None | Yes, if renamed |
| `docs/reports/evidence/**` | Preserve byte-for-byte | None | High if altered | None | Yes, if altered |
| `docs/reports/assets/**` | Preserve | None | Medium | None | Yes, if replaced |
| `docs/reports/LECTURER_DEMO_*.md` | Preserve; optionally add a current-name note | Note only after approval | Medium | R03B-DOCS follow-up | Yes |

Historical reports prove what was tested under the TUNTAS name. Rewriting them would weaken the
audit trail. New FormyJob documents should link to them rather than replace them.

## 9. Component and release documentation

| File | Current naming | Proposed naming/content | Required changes | Dependencies | Risk | Recommended phase | Owner approval |
|---|---|---|---|---|---|---|---|
| `android/README.md` | “TUNTAS Android” (5 lines) | FormyJob Android README | Update product name now; update package/application ID only in R04 | R04 identity decision | Medium | R03B-DOCS follow-up (name), R04 (identity) | Yes |
| `backend/README.md` | Mixed TUNTAS/FormyJob (12/2 lines) | Consistent FormyJob backend README | Reconcile remaining TUNTAS references; keep technical facts | Backend display approval | Medium | R03B-DOCS follow-up | Yes |
| `website/README.md` | “TUNTAS Landing Page” (8 lines) | FormyJob landing-page README | Update only when website work is approved | R03C assets/copy | Medium | R03C | Yes |
| `database/README.md` | TUNTAS reference (1 line) | FormyJob or neutral reference | Text-only | None | Low | R03B-DOCS follow-up | Yes |
| `github-pages-release/PUBLISH_TO_GITHUB.md` | TUNTAS publication instructions (2 lines) | FormyJob publication instructions | Update with the actual target host and repository after approval | R03C/R05 | Medium | R03C | Yes |
| `github-source-release/` snapshot | Older TUNTAS snapshot (many references) | Regenerate the release snapshot from the approved source | Do not hand-edit the mirror; rebuild it under the release policy | Release packaging decision | High | R05 or release phase | Yes |
| `scripts/README.md` | Neutral, no TUNTAS count observed | Keep or update product context | No rebrand required | None | Low | None | No |
| `scripts/backup/README.md` | TUNTAS backup references (2 lines) | FormyJob backup labels after operational migration | Coordinate labels with retention and restore filters | Backup/restore verification | High | R05 | Yes |

The `github-source-release/` directory is an older snapshot, not the canonical tree. Its presence
means a naive repository-wide search-and-replace would create an inconsistent second copy. Any
release snapshot must be regenerated from approved source, not edited independently.

## 10. Brand package and this documentation package

| File | Status | Proposed handling | Owner approval |
|---|---|---|---|
| `brand/formyjob/README.md` | PROPOSED / owner decision recorded | Keep; asset use still gated by M-03 | Yes |
| `brand/formyjob/BRAND_GUIDELINES.md` | PROPOSED guidance | Concept B is the approved direction (M-02/O-01); asset rights pending | Yes |
| `brand/formyjob/BRAND_DECISIONS.md` | PROPOSED recommendation | Keep the three concepts and rationale as the R03A record | Yes |
| `brand/formyjob/BRAND_ASSET_MANIFEST.md` | PROPOSED assets, structurally validated | Do not copy into application source before M-03 approval | Yes |
| `brand/formyjob/PHASE_R03A_IMPLEMENTATION_REPORT.md` | PARTIALLY IMPLEMENTED | Preserve; it records proposed assets, not deployment | No, for reading |
| `brand/formyjob/validation/**` | Existing structural evidence | Preserve | No |
| `brand/formyjob/documentation/**` | R03B-DOCS internal drafts; owner decisions recorded 2026-12-05 | Publish only after M-06 approval and validation | Yes |
| `brand/formyjob/PHASE_R03B_DOCS_IMPLEMENTATION_REPORT.md` | R03B-DOCS preparation report | Renamed from `PHASE_R03B_IMPLEMENTATION_REPORT.md` under M-08; preserve | No, for reading |
| `brand/formyjob/PHASE_R03B_DOCS_CLOSURE_REPORT.md` | R03B-DOCS closure report | Created during closure; preserve | No, for reading |

## 11. Recommended migration order

1. **Owner decisions:** approve or reject the remaining items — tagline (M-04), asset rights (M-03),
   public terminology (M-05), documentation publication (M-06), historical policy (M-07),
   Android clean-install policy (M-10), domain/DNS (M-12), hosting/TLS (M-14), database gate (M-15),
   email sender (M-16), provider names (M-17), repository publication (M-18), and AdMob (M-19).
2. **R03B-DOCS follow-up:** apply approved text-only documentation changes to canonical docs; preserve
   historical reports. The R03B/R03B-DOCS identity conflict is already resolved by M-08.
3. **R03C:** update the static website title, metadata, copy, favicon, and social image after final
   assets and copy are approved.
4. **R04:** perform the Android application ID, namespace, package, and associated test migration
   with clean-install and coexistence evidence.
5. **R05:** configure DNS, hosting, TLS, Render, Supabase, Resend, and email sender domain with
   backups, rollback, and live verification. Update deployment docs only from captured evidence.
6. **Repository/provider display names:** last, because they affect clones, links, and provider
   integrations.

## 12. Explicit non-actions in R03B-DOCS

- No canonical root or `docs/` documentation file was modified, renamed, moved, or deleted.
- The historical `docs/rebranding/PHASE_R03B_IMPLEMENTATION_REPORT.md` was not rewritten.
- Only the `brand/formyjob/` documentation package was edited, plus the phase-identity rename of its
  own implementation report.
- No source, Gradle, database, migration, `.env`, provider, DNS, or deployment file was changed.
- No commit or push was performed.

## 13. Related documents

- [Documentation package introduction](./README.md)
- [Product overview](./PRODUCT_OVERVIEW.md)
- [Naming and terminology](./NAMING_AND_TERMINOLOGY.md)
- [Technical compatibility](./TECHNICAL_COMPATIBILITY.md)
- [Deployment and domain notes](./DEPLOYMENT_AND_DOMAIN_NOTES.md)
- [Owner decision record](./OWNER_DECISION_RECORD.md)
- [Owner approval checklist](./OWNER_APPROVAL_CHECKLIST.md)
- [Tagline options](./TAGLINE_OPTIONS.md)
- [Closure report](../PHASE_R03B_DOCS_CLOSURE_REPORT.md)
- [R02.1 corrected plan](../../../docs/rebranding/PHASE_R02_1_CORRECTED_PLAN.md)
