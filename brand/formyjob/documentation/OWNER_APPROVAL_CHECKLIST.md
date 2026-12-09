# FormyJob Owner Approval Checklist

**Decision date recorded:** 2026-12-05  
**Phase:** R03B-DOCS — Documentation Rebranding Preparation and Closure  
**Status:** OWNER DECISIONS PARTIALLY RECORDED — OPEN ITEMS PENDING  
**Full decision detail:** [`OWNER_DECISION_RECORD.md`](./OWNER_DECISION_RECORD.md)

> Approved items authorize only the specific documentation or design boundary recorded below. They do
> not authorize source changes, deployment, DNS, provider configuration, or publication. Items not
> explicitly approved remain **PENDING** and must not be treated as approved by implication.

## 1. Current approval state

| Area | Current state | Evidence |
|---|---|---|
| Product name “FormyJob” | **APPROVED** (M-01) | Owner decision dated 2026-12-05 |
| Visual concept | **APPROVED** — Concept B (M-02, O-01) | Owner decision dated 2026-12-05 |
| Logo, icon, favicon, social asset usage | **PENDING** (M-03) | Asset-level approval and rights review not recorded |
| Tagline and product description | **REVISION REQUIRED** (M-04) | Five alternatives in [`TAGLINE_OPTIONS.md`](./TAGLINE_OPTIONS.md); none selected |
| Public-facing terminology | **PENDING** (M-05) | No terminology set approved |
| Documentation package | **INTERNAL DRAFT** | Publication/canonical replacement pending (M-06) |
| Historical documentation policy | **PENDING** (M-07) | General rewrite policy not approved |
| Phase identity conflict | **RESOLVED** (M-08) | Historical R03B preserved; docs phase is R03B-DOCS |
| Android target identity | **APPROVED — TARGET ONLY** (M-09) | Not applied; current source remains TUNTAS |
| Android local-data/clean-install policy | **PENDING** (M-10) | Separate-installation policy not approved |
| JWT issuer/audience | **APPROVED — KEEP** (M-11) | `TUNTAS` / `tuntas-api`; no config change |
| Domain ownership and DNS | **PENDING** (M-12) | No ownership or DNS evidence |
| Web scope | **APPROVED — STATIC ONLY** (M-13) | No authenticated web application; hosting/TLS pending |
| API hosting and TLS | **PENDING** (M-14) | Render/hosting not verified |
| Database backup and migration | **PENDING** (M-15) | No backup, restore, or remote migration evidence |
| Email sender domain/provider | **PENDING** (M-16) | Resend verification and delivery not established |
| Provider display names | **PENDING** (M-17) | No provider rename approved |
| GitHub publication/repository | **PENDING** (M-18) | No commit, push, or repository rename |
| AdMob/monetization | **PENDING** (M-19) | Separately gated; no approval |
| Production deployment | **NOT CLAIMED** | R03B-DOCS is documentation-only |

## 2. Mandatory decisions

| ID | Status | Recorded decision or required action | Implementation boundary |
|---|---|---|---|
| M-01 | **APPROVED** | Product name is FormyJob. | Name use in internal documentation is recorded. Trademark/name clearance is not proven. No source or public copy change is authorized. |
| M-02 | **APPROVED** | Visual direction is Concept B — Productivity & Connection. | Concept approval only. No asset may be copied into source or published until M-03. |
| M-03 | **PENDING** | Approve final logo/icon assets and confirm usage rights, font licenses, and third-party asset rights. | No Android resource, website asset, social image, or brand-file publication. |
| M-04 | **REVISION REQUIRED** | Previous tagline is not approved. Select, revise, or reject the five options in [`TAGLINE_OPTIONS.md`](./TAGLINE_OPTIONS.md). | No tagline is final. No website, store, email, or public copy change. |
| M-05 | **PENDING** | Approve public-facing terminology and the short/long product descriptions. | No UI label or public-copy migration. Technical identifiers remain unchanged regardless. |
| M-06 | **PENDING** | Decide whether this package is published, kept internal, or used as a canonical replacement. | The package remains internal. No root or canonical document is replaced. |
| M-07 | **PENDING** | Decide the general policy for historical TUNTAS reports and evidence. | Existing historical reports remain unchanged. Only the M-08 phase separation is recorded. |
| M-08 | **RESOLVED** | Historical `docs/rebranding/PHASE_R03B_IMPLEMENTATION_REPORT.md` remains R03B and is not edited. This phase is R03B-DOCS; its report is `PHASE_R03B_DOCS_IMPLEMENTATION_REPORT.md`. | No historical file was rewritten. Naming changes are limited to the `brand/formyjob/` package. |
| M-09 | **APPROVED — TARGET ONLY** | Target application ID, namespace, Java package: `id.mfahmifauzy.formyjob`; target label: `FormyJob`. | No Gradle, manifest, package, class, or label change. Current source remains `id.mfahmifauzy.tuntas` / `TUNTAS`. M-10 remains pending. |
| M-10 | **PENDING** | Decide the separate-installation policy and the handling of Room data, tokens, outbox, conflicts, and preferences. | No application ID migration. No claim of automatic local-data transfer. |
| M-11 | **APPROVED — KEEP** | Keep JWT issuer `TUNTAS` and audience `tuntas-api`. | No JWT secret, configuration, session, or authentication change. |
| M-12 | **PENDING** | Confirm ownership/registrar access for `formyjob.my.id` and approve DNS changes. | No DNS record, domain, or hosting change. M-13 does not authorize DNS. |
| M-13 | **APPROVED — STATIC ONLY** | Web scope is limited to the static landing page. No authenticated web application is approved. | No website source change, publication, hosting, DNS, or TLS change. |
| M-14 | **PENDING** | Approve API hosting and TLS for `api.formyjob.my.id`, including health, custom-domain, and rollback evidence. | No Render or hosting change. No claim that the API hostname exists. |
| M-15 | **PENDING** | Approve database backup, isolated restore, starting Alembic revision, and any remote migration window. | No Supabase/PostgreSQL change and no migration. |
| M-16 | **PENDING** | Approve the sender domain, provider, DNS authentication, and controlled delivery test. | No Resend configuration, email send, or OTP delivery change. |
| M-17 | **PENDING** | Decide whether Render, Supabase, Resend, and GitHub display names change. | No provider dashboard or identity change. |
| M-18 | **PENDING** | Decide whether to commit, push, or rename the repository. | No Git operation is authorized or performed. |
| M-19 | **PENDING** | Decide the separate AdMob gate. | AdMob is not part of R03B-DOCS and no SDK or monetization work is authorized. |

## 3. Optional recommendations

| ID | Recommendation | Status | Notes |
|---|---|---|---|
| O-01 | Adopt Concept B | **APPROVED** | Same visual direction as M-02; asset rights remain under M-03. |
| O-02 | Add `FORMYJOB_*` Gradle aliases before removing `TUNTAS_*` | **PENDING** | No Gradle change. |
| O-03 | Rename the Python distribution to `formyjob-backend` | **PENDING** | Runtime package `app` remains. |
| O-04 | Rename backup asset labels to `formyjob-staging` | **PENDING** | Coordinate with retention and restore filters. |
| O-05 | Rename the repository | **PENDING** | Separate owner decision under M-18. |
| O-06 | Keep Matter/Task/Follow-up terminology | **PENDING** | Recommendation only; M-05 controls public terminology. |
| O-07 | Build a real authenticated web client later | **PENDING** | Explicitly outside M-13. |
| O-08 | Defer commercialization claims | **PENDING** | No commercial commitment is recorded. |

## 4. Boundaries of the recorded approvals

The following implications are explicitly rejected:

- **M-01 does not prove trademark availability.** A name-availability and trademark review is still
  required before public launch.
- **M-02 does not approve asset usage rights.** Concept approval is not asset-level approval, and it
  does not confirm font, artwork, or third-party licenses.
- **M-09 does not complete M-10.** Target identity approval does not approve a separate-installation
  data policy or authorize the Android migration.
- **M-09 does not authorize source changes.** Current application ID, namespace, package, and label
  remain TUNTAS.
- **M-11 does not authorize backend configuration changes.** It only records that the current JWT
  issuer and audience must be retained.
- **M-13 does not authorize DNS, hosting, TLS, or publication.** It only limits the approved web
  scope to a static landing page.
- **M-08 does not authorize editing historical reports.** It separates phase identities and
  preserves the historical report unchanged.
- **M-04 does not select a tagline.** All five alternatives remain pending owner selection.
- **Approval of documentation content does not authorize a Git commit or push.** M-18 remains
  pending.

## 5. Approval gates by phase

| Gate | Decisions still required | May start only when |
|---|---|---|
| Documentation publication / canonical replacement (R03B-DOCS follow-up) | M-03 (if assets are included), M-04, M-05, M-06, M-07 | The owner accepts the internal package and explicitly authorizes publication |
| Website branding (R03C) | M-03, M-04, M-05, M-12, M-13 | Final assets, copy, host, DNS, TLS, and publication scope approved |
| Android identity (R04) | M-03 (if assets included), M-10, M-02 asset-level follow-up | Clean-install policy, coexistence plan, and device evidence approved |
| Backend/domain/provider (R05) | M-12, M-14, M-15, M-16, M-17 | Provider access, backup/restore, DNS, TLS, and rollback verified |
| Repository rename/publication | M-18 | Explicit owner approval and secret/scope review |
| AdMob | M-19 | Separate monetization phase approval |

## 6. Owner sign-off

| Field | Value |
|---|---|
| Decision date | 2026-12-05 |
| Decision source | Owner instruction transcribed during R03B-DOCS closure |
| Approver name | Not recorded in this workspace |
| Formal signature | Not captured in this workspace |
| Approved | M-01, M-02, M-09 (target only), M-11 (keep), M-13 (static only), O-01 |
| Revision required | M-04 |
| Resolved | M-08 |
| Pending | M-03, M-05, M-06, M-07, M-10, M-12, M-14, M-15, M-16, M-17, M-18, M-19; O-02 to O-08 |
| Conditions | No implementation, publication, DNS, provider, or deployment action without the remaining approvals |

Do not record passwords, API keys, tokens, connection strings, private keys, or certificate material
in this checklist.

## 7. Related documents

- [Owner decision record](./OWNER_DECISION_RECORD.md)
- [Tagline options](./TAGLINE_OPTIONS.md)
- [Documentation package introduction](./README.md)
- [Naming and terminology](./NAMING_AND_TERMINOLOGY.md)
- [Technical compatibility](./TECHNICAL_COMPATIBILITY.md)
- [Deployment and domain notes](./DEPLOYMENT_AND_DOMAIN_NOTES.md)
- [Documentation migration map](./DOCUMENTATION_MIGRATION_MAP.md)
- [Validation report](./VALIDATION_REPORT.md)
- [Closure report](../PHASE_R03B_DOCS_CLOSURE_REPORT.md)
- [R02.1 corrected plan](../../../docs/rebranding/PHASE_R02_1_CORRECTED_PLAN.md)
