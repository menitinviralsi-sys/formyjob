# FormyJob Owner Decision Record

**Decision date:** 2026-12-05  
**Phase:** R03B-DOCS — Documentation Rebranding Preparation and Closure  
**Status:** RECORDED — IMPLEMENTATION GATES REMAIN OPEN  
**Decision source:** Owner instruction dated 2026-12-05, transcribed during the R03B-DOCS closure.

> This record captures decisions for documentation and planning purposes. It does not authorize
> source changes, asset publication, DNS changes, provider configuration, or deployment. Decisions
> not listed here remain pending and must not be treated as approved.

## 1. Decision summary

| ID | Decision area | Status | Recorded decision |
|---|---|---|---|
| M-01 | Product name | **APPROVED** | FormyJob is the approved product name. |
| M-02 | Visual concept | **APPROVED** | Concept B — Productivity & Connection is the approved visual direction. Asset usage rights remain separate. |
| M-03 | Logo, icon, and usage rights | **PENDING** | Final logo/icon approval and rights review are not complete. |
| M-04 | Tagline and product description | **REVISION REQUIRED** | The previous tagline is not approved. Five alternatives are pending owner selection. |
| M-05 | Public-facing terminology | **PENDING** | No public terminology set has been approved. |
| M-06 | Documentation publication and canonical replacement | **PENDING** | The package remains internal; no canonical document has been replaced. |
| M-07 | Historical documentation policy | **PENDING** | No general historical-rewrite policy has been approved. |
| M-08 | Earlier R03B record conflict | **RESOLVED** | Phase identity is separated: historical report remains R03B; this documentation phase is R03B-DOCS. |
| M-09 | Android application identity | **APPROVED — TARGET ONLY** | Target application ID, namespace, Java package, and app label are approved as design targets, not applied. |
| M-10 | Android local data and clean-install policy | **PENDING** | The separate-installation data policy is not approved. |
| M-11 | JWT issuer and audience | **APPROVED — KEEP** | Issuer `TUNTAS` and audience `tuntas-api` remain unchanged. |
| M-12 | Domain ownership and DNS | **PENDING** | Ownership, registrar access, and DNS changes are not approved. |
| M-13 | Web target and hosting | **APPROVED — STATIC ONLY** | The web scope is limited to the static landing page; no authenticated web application is approved. |
| M-14 | API hosting and TLS | **PENDING** | Render/hosting and TLS configuration are not approved or verified. |
| M-15 | Database backup and migration gate | **PENDING** | Backup, restore, and remote migration gates remain open. |
| M-16 | Email sender domain and provider | **PENDING** | Resend/sender-domain verification and live email are not approved. |
| M-17 | Provider display names | **PENDING** | Render, Supabase, Resend, and GitHub display-name changes are not approved. |
| M-18 | GitHub repository and publication | **PENDING** | Commit, push, and repository rename are not approved. |
| M-19 | AdMob and monetization | **PENDING** | AdMob remains separately gated; no approval is recorded. |
| O-01 | Concept B recommendation | **APPROVED** | Concept B is approved as the visual direction, subject to M-03 asset rights. |
| O-02 to O-08 | Other optional recommendations | **PENDING** | No approval is recorded for aliases, package naming, backup labels, repository rename, terminology retention, web-client expansion, or commercial claims. |

## 2. Technical consequences and implementation boundaries

### M-01 — Product name approved

**Recorded decision:** the product name is FormyJob.

**Consequences:**

- Documentation may use FormyJob as the product display name.
- The previous TUNTAS name remains in historical reports and technical compatibility identifiers.
- Trademark and name-availability clearance is not proven by this decision.
- No source, package, application label, backend display value, email copy, or website copy is
  changed by this record.

**Implementation boundary:** public use still requires M-06 publication approval. Brand-name
clearance remains an owner risk.

### M-02 and O-01 — Concept B approved as visual direction

**Recorded decision:** Concept B — Productivity & Connection is approved.

**Consequences:**

- Concept B may be used as the reference direction for future design work.
- The three-concept comparison remains historical documentation.
- Approval of the concept does not approve every generated logo, icon, favicon, or social asset.
- Approval does not confirm the owner’s rights to use all artwork, fonts, or marks.

**Implementation boundary:** M-03 remains pending. No asset may be copied into Android, website, or
backend source until asset-level approval and rights review are recorded.

### M-04 — Tagline revision required

**Recorded decision:** the previous tagline is not approved. Five alternatives are required.

**Consequences:**

- The R03A tagline is not final and must not be published as approved copy.
- Five alternatives are recorded in [`TAGLINE_OPTIONS.md`](./TAGLINE_OPTIONS.md), each marked
  **PROPOSED — PENDING OWNER SELECTION**.
- No tagline is selected by this record.
- The short and long product descriptions remain subject to M-04 and M-05.

**Implementation boundary:** website, store listing, email, and documentation copy must not present
any tagline as final.

### M-08 — Phase identity separated

**Recorded decision:**

- `docs/rebranding/PHASE_R03B_IMPLEMENTATION_REPORT.md` remains the historical R03B record and must
  not be edited, renamed, overwritten, or deleted.
- This documentation-preparation phase is named **R03B-DOCS**.
- The documentation implementation report is renamed to
  `brand/formyjob/PHASE_R03B_DOCS_IMPLEMENTATION_REPORT.md`.
- References inside the `brand/formyjob/` package are updated to the new name.
- No file under `docs/rebranding/` is edited merely to normalize naming.

**Consequences:** the two records can be cited without ambiguity. The historical report is preserved
byte-for-byte; its hash is checked during closure validation.

### M-09 — Android target identity approved, not applied

**Recorded decision:** the following target identity is approved for a later Android phase:

| Item | Approved target |
|---|---|
| Application ID | `id.mfahmifauzy.formyjob` |
| Namespace | `id.mfahmifauzy.formyjob` |
| Java package | `id.mfahmifauzy.formyjob` |
| App label | `FormyJob` |

**Consequences:**

- The target is a design decision, not an executed migration.
- Current source remains `id.mfahmifauzy.tuntas` with label `TUNTAS`.
- No Gradle, manifest, Java package, class, test, or application-label file is changed by R03B-DOCS.
- Changing the application ID in a future phase creates a separate installation; private Room data,
  tokens, outbox items, conflicts, and preferences do not transfer automatically.
- **M-10 remains pending**; M-09 approval does not approve the clean-install or local-data policy.

**Implementation boundary:** R04 may not start until M-10 and the R04 preconditions are approved.

### M-11 — JWT issuer and audience retained

**Recorded decision:** keep issuer `TUNTAS` and audience `tuntas-api`.

**Consequences:**

- Existing token compatibility is preserved.
- No JWT secret, issuer, audience, expiry, or session behavior is changed.
- A future change would be a separate security migration with a token-compatibility plan.

**Implementation boundary:** this decision does not authorize any backend configuration change.

### M-13 — Static web scope approved

**Recorded decision:** the web scope is limited to the static landing page.

**Consequences:**

- No authenticated web application is approved.
- The existing static landing page remains the only web deliverable in scope.
- Publishing, hosting, DNS, and TLS are still separate decisions.
- M-12 (domain/DNS) and M-14 (API hosting/TLS) remain pending.

**Implementation boundary:** M-13 does not authorize DNS records, hosting changes, website source
edits, publication, or any claim that `app.formyjob.my.id` is live.

## 3. What this record does not authorize

- Modifying Android Java, XML, Kotlin, Gradle, application ID, namespace, package, or label.
- Modifying backend Python/FastAPI, API routes, schemas, or JWT configuration.
- Modifying PostgreSQL, Supabase, Room, or migrations.
- Modifying website source or assets.
- Modifying `.env`, secrets, credentials, or provider configuration.
- Modifying Render, Supabase, Resend, DNS, domain, hosting, TLS, or cloud settings.
- Running `git init`, commit, push, pull, or renaming the repository.
- Deleting, rewriting, or normalizing the historical R03B report.
- Starting R03C, R04, R05, or any deployment phase.

## 4. Decisions still pending

**Mandatory:** M-03, M-04, M-05, M-06, M-07, M-10, M-12, M-14, M-15, M-16, M-17, M-18, M-19.

**Optional:** O-02, O-03, O-04, O-05, O-06, O-07, O-08.

## 5. Related documents

- [Owner approval checklist](./OWNER_APPROVAL_CHECKLIST.md)
- [Tagline options](./TAGLINE_OPTIONS.md)
- [Documentation package introduction](./README.md)
- [Naming and terminology](./NAMING_AND_TERMINOLOGY.md)
- [Technical compatibility](./TECHNICAL_COMPATIBILITY.md)
- [Closure report](../PHASE_R03B_DOCS_CLOSURE_REPORT.md)
- [R03B-DOCS implementation report](../PHASE_R03B_DOCS_IMPLEMENTATION_REPORT.md)
- [R02.1 corrected plan](../../../docs/rebranding/PHASE_R02_1_CORRECTED_PLAN.md)

## Additive owner decision — M-20 (2026-12-06)

| Field | Value |
|---|---|
| Decision ID | M-20 |
| Subject | HTML page title |
| Exact approved value | `FormyJob: Platform Pengelolaan Pekerjaan dan Proyek` |
| Status | **APPROVED** |
| Decision date | 2026-12-06 |
| Approval authority | Product owner |
| Supersedes | R03C.2.7 proposed/pending title status |

The approval covers only the exact HTML page-title value above. It does **not** authorize editing
website HTML or metadata, implementing R03C.3, or publishing the title. It does not expand the
approved 18-section copy package or close asset-rights, trademark, domain/hosting, TLS, or
publication gates. Earlier decision snapshots in this record and prior reports remain unchanged.

The uniqueness check before recording M-20 found no earlier use of this decision ID in the
workspace. The proposed value is recorded in
[R03C.2.7 page-title options](../PHASE_R03C_2_7_PAGE_TITLE_OPTIONS.md); that historical proposal
remains unchanged.

## Additive owner decisions — R03C.2.10 (2026-12-06)

The product owner recorded the following decisions for the R03C.2.9 local-only amendment:

| Decision ID | Subject | Owner decision | Status |
|---|---|---|---|
| D1 | R03C.2.9 Local-Implementation Amendment | **APPROVE** | **APPROVED** |
| D2 | Local use of the FormyJob name while trademark review is pending | **ACCEPT** | **ACCEPTED** |

D2 is risk acceptance only for the restricted local context on `127.0.0.1`. It is not trademark
clearance, legal clearance, registration, availability, or permission for public use. Trademark
review and asset-rights/provenance evidence remain **PENDING / OPEN**.

These D1/D2 identifiers are scoped to R03C.2.10 and do not rename, supersede, or alter earlier
R03C asset/language decisions that used the same short identifiers. The full phase-specific record
is the [R03C.2.10 owner decision record](../PHASE_R03C_2_10_OWNER_DECISION_RECORD.md).

**R03C.2.9 amendment: APPROVED.** This approval does not grant implementation permission.
**R03C.3 source implementation: NOT AUTHORIZED — WAITING FOR SEPARATE EXPLICIT OWNER
AUTHORIZATION.** M-18, publication, deployment, mirror synchronization, DNS/TLS, and provider
changes remain **NOT AUTHORIZED**. See the [current gate status](../PHASE_R03C_2_6_GATE_STATUS.md)
and [R03C.3 implementation plan](../PHASE_R03C_3_IMPLEMENTATION_PLAN.md).
