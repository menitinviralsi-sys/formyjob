# R03C Canonical Website Integration — Owner Decision Package

| Field | Value |
|---|---|
| Project | FormyJob |
| Package date | 2026-12-08 |
| Package status | **PROPOSED — PENDING OWNER APPROVAL** |
| Mode | Documentation and read-only reconciliation |
| Source implementation | **NOT AUTHORIZED** |
| Publication | **NOT AUTHORIZED** |
| Controlling local decision | R03C.4 owner acceptance — Option A, local milestone only |
| Package root | `brand/formyjob/owner-decision/R03C-CANONICAL-INTEGRATION/` |

> This package prepares an owner decision. It does not authorize a website edit, source
> implementation, release-mirror change, metadata change, Git write, deployment, DNS/TLS change,
> provider change, or publication.

## 1. Purpose

The 2026-12-08 roadmap audit found that:

- R03C.4 is closed as a **local milestone only**.
- The approved FormyJob page exists only at
  `brand/formyjob/local-preview/R03C3/`.
- The canonical `website/` page and the `github-pages-release/` mirror still contain the old
  TUNTAS page.
- R03C.5 and R03C.6 are not approved phases and have no adequate definitions.
- R04 is blocked by M-10 and its other prerequisites.
- R05 is blocked by domain, hosting, TLS, provider, backup, and publication gates.
- No next implementation phase is currently authorized.

This package exists to resolve that gap through an explicit owner decision.

## 2. Decision required

The owner must choose one of two directions:

| Option | Direction | Result |
|---|---|---|
| **A** | Continue FormyJob canonical website rebranding | A new owner-approved canonical integration phase is defined and, only if separately authorized, implemented against `website/` |
| **B** | Formally close R03C as a local-only milestone and defer the public website rebrand | The local preview remains the approved reference; `website/` and the release mirror remain TUNTAS |

The recommended direction is **Option A**, because the project objective is to complete FormyJob
branding. The decision belongs exclusively to the owner.

## 3. Current baseline

| Item | Current state |
|---|---|
| R03C.4 local milestone | **CLOSED WITH ACCEPTED LIMITATIONS — LOCAL MILESTONE ONLY** |
| Approved visual presentation | **OWNER APPROVED — VISUAL PRESENTATION** |
| Approved copy package | **APPROVED FOR THE REVIEWED 18-SECTION PACKAGE** |
| Approved title | `FormyJob: Platform Pengelolaan Pekerjaan dan Proyek` |
| Approved tagline | `Organize Work. Move Forward Together.` |
| Approved SEO description | `FormyJob membantu individu dan tim mengatur pekerjaan, tugas, proyek, serta tindak lanjut secara terorganisasi.` |
| Local implementation | `brand/formyjob/local-preview/R03C3/` |
| Canonical website | `website/index.html` — old TUNTAS page, unchanged |
| Release mirror | `github-pages-release/index.html` — old TUNTAS page, unchanged |
| M-03 asset rights/provenance | **OPEN** |
| Trademark/name clearance | **PENDING** |
| Candidate B social image | **OWNER SELECTED — NOT PRODUCTION AUTHORIZED** |
| Deferred favicon SVG | **FAIL — DEFERRED; NO SOURCE CHANGE AUTHORIZED** |
| M-12 domain/hosting/DNS/TLS | **SELECTED — OPERATIONALLY UNVERIFIED** |
| M-18 publication/release | **CLOSED — NOT AUTHORIZED** |
| R04 | **NOT STARTED**; M-10 remains pending |
| R05 | **NOT STARTED**; operational gates remain open |

## 4. Package contents

| Document | Purpose |
|---|---|
| [`CANONICAL_INTEGRATION_DECISION.md`](CANONICAL_INTEGRATION_DECISION.md) | Defines Option A and Option B, their consequences, and the owner decision record |
| [`PROPOSED_PHASE_CHARTER.md`](PROPOSED_PHASE_CHARTER.md) | Proposed charter for a canonical integration phase under a working label, not R03C.5 or R03C.6 |
| [`OWNER_APPROVAL_CHECKLIST.md`](OWNER_APPROVAL_CHECKLIST.md) | Checklist the owner can use to record the decision and required acknowledgements |
| [`DEPENDENCY_AND_GATE_MATRIX.md`](DEPENDENCY_AND_GATE_MATRIX.md) | Current dependencies, open gates, host reconciliation, and R04/R05 boundaries |
| [`CHANGE_CONTROL_PROPOSAL.md`](CHANGE_CONTROL_PROPOSAL.md) | Proposed Git/backup/isolated-working-copy controls before any future canonical edit |
| [`IMPLEMENTATION_REPORT.md`](IMPLEMENTATION_REPORT.md) | Preparation report, files inspected, validation results, integrity evidence, and operations not performed |

## 5. Status labels

All forward-looking content in this package is labelled:

**PROPOSED — PENDING OWNER APPROVAL**

No proposal becomes effective because it appears in this package. The owner must record an explicit
dated decision in the approval checklist or another owner-controlled record.

## 6. What this package does not authorize

This package does not authorize:

- editing `website/` or `github-pages-release/`;
- copying the local preview into either target;
- changing HTML, CSS, JavaScript, SVG, PNG, metadata, canonical URLs, Open Graph, or Twitter data;
- integrating Candidate B, the deferred favicon, unresolved logo assets, separate web icons, or PWA
  assets;
- extending the local D2 trademark-risk acceptance to public use;
- changing Android application ID, namespace, Java package, Room database, or assets;
- changing backend, API, JWT, database, or provider configuration;
- Git initialization, staging, commit, push, branch, or remote configuration;
- DNS, hosting, TLS, GitHub Pages, Render, Supabase, Resend, or other provider changes;
- deployment, mirror synchronization, release, or publication;
- advancing R04 or R05.

## 7. Reading order

1. [`CANONICAL_INTEGRATION_DECISION.md`](CANONICAL_INTEGRATION_DECISION.md)
2. [`PROPOSED_PHASE_CHARTER.md`](PROPOSED_PHASE_CHARTER.md)
3. [`DEPENDENCY_AND_GATE_MATRIX.md`](DEPENDENCY_AND_GATE_MATRIX.md)
4. [`CHANGE_CONTROL_PROPOSAL.md`](CHANGE_CONTROL_PROPOSAL.md)
5. [`OWNER_APPROVAL_CHECKLIST.md`](OWNER_APPROVAL_CHECKLIST.md)
6. [`IMPLEMENTATION_REPORT.md`](IMPLEMENTATION_REPORT.md)

## 8. Final package verdict

**READY FOR OWNER DECISION — CANONICAL INTEGRATION NOT AUTHORIZED**

The package is complete as a decision aid. It is not an implementation authorization and does not
change any canonical roadmap, decision log, gate register, source file, mirror file, or Git state.

## 9. References

- [Corrected migration plan](../../../../docs/rebranding/PHASE_R02_1_CORRECTED_PLAN.md)
- [R03C readiness report](../../PHASE_R03C_READINESS_REPORT.md)
- [R03C.3 implementation plan](../../PHASE_R03C_3_IMPLEMENTATION_PLAN.md)
- [R03C.4 owner acceptance and milestone closure](../../PHASE_R03C4_OWNER_ACCEPTANCE_AND_MILESTONE_CLOSURE.md)
- [Current gate status](../../PHASE_R03C_2_6_GATE_STATUS.md)
- [R03C.4 technical QA report](../../PHASE_R03C4_TECHNICAL_QA_CLOSURE_REPORT.md)
- [R03C.3.3 owner visual approval record](../../local-preview/R03C3/R03C3_3_OWNER_VISUAL_APPROVAL_RECORD.md)
- [Development roadmap](../../../../docs/DEVELOPMENT_ROADMAP.md)
- [Decision log](../../../../docs/DECISION_LOG.md)
- [Permanent project rules](../../../../AGENTS.md)
