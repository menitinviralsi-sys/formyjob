# Implementation Report — R03C Canonical Integration Decision Package

| Field | Value |
|---|---|
| Project | FormyJob |
| Document date | 2026-12-08 |
| Mode | Documentation and read-only reconciliation |
| Package status | **PROPOSED — PENDING OWNER APPROVAL** |
| Source implementation | **NOT AUTHORIZED** |
| Publication | **NOT AUTHORIZED** |
| Package verdict | **READY FOR OWNER DECISION — CANONICAL INTEGRATION NOT AUTHORIZED** |

> This report describes the preparation of a decision package. It is not an implementation report for
> a website change. No canonical source, release mirror, metadata, asset, Android, backend, database,
> provider, DNS, TLS, or Git state was modified.

## 1. Executive summary

The package resolves the post-R03C.4 roadmap gap by presenting two explicit owner options:

- **Option A** — continue FormyJob canonical website rebranding through a new, separately authorized
  phase using the approved local preview as the reference;
- **Option B** — formally close R03C as a local-only milestone and defer the public website rebrand.

The package recommends Option A because the project objective is to complete FormyJob branding, but
the decision remains exclusively with the owner. Neither option is selected or effective.

Seven documents were created under
`brand/formyjob/owner-decision/R03C-CANONICAL-INTEGRATION/`. No existing file was changed. The
238-file protected/existing set matches its pre-write digest exactly:

`3c334a60779a9f2fefa4dfb57ddad916f154955990be3443b9f013a55b501596`

## 2. Files inspected

### 2.1 Rules and roadmap

- `AGENTS.md`
- `docs/DEVELOPMENT_ROADMAP.md`
- `docs/DECISION_LOG.md`
- `docs/IMPLEMENTATION_STATUS.md`
- `docs/rebranding/PHASE_R02_1_CORRECTED_PLAN.md`

### 2.2 FormyJob readiness and decisions

- `brand/formyjob/PHASE_R03C_READINESS_REPORT.md`
- `brand/formyjob/PHASE_R03C_2_6_GATE_STATUS.md`
- `brand/formyjob/PHASE_R03C_2_IMPLEMENTATION_REPORT.md`
- `brand/formyjob/PHASE_R03C_2_7_IMPLEMENTATION_REPORT.md`
- `brand/formyjob/PHASE_R03C_2_7_DOMAIN_READINESS.md`
- `brand/formyjob/PHASE_R03C_2_7_IMPLEMENTATION_ENTRY_GATE.md`
- `brand/formyjob/PHASE_R03C_2_8_IMPLEMENTATION_REPORT.md`
- `brand/formyjob/PHASE_R03C_2_9_LOCAL_IMPLEMENTATION_AMENDMENT.md`
- `brand/formyjob/PHASE_R03C_2_10_OWNER_DECISION_RECORD.md`
- `brand/formyjob/PHASE_R03C_3_IMPLEMENTATION_PLAN.md`
- `brand/formyjob/PHASE_R03C_3_IMPLEMENTATION_REPORT.md`
- `brand/formyjob/PHASE_R03C_3_1_QA_REPORT.md`
- `brand/formyjob/local-preview/R03C3/R03C3_3_OWNER_VISUAL_APPROVAL_RECORD.md`
- `brand/formyjob/PHASE_R03C4_TECHNICAL_QA_CLOSURE_REPORT.md`
- `brand/formyjob/PHASE_R03C4_OWNER_ACCEPTANCE_AND_MILESTONE_CLOSURE.md`
- `brand/formyjob/PHASE_R03C4_EVIDENCE_MANIFEST.md`
- `brand/formyjob/PHASE_R03C4_REMAINING_VALIDATION_CHECKLIST.md`
- `brand/formyjob/documentation/OWNER_APPROVAL_CHECKLIST.md`
- `brand/formyjob/documentation/OWNER_DECISION_RECORD.md`

### 2.3 Source identity and current pages

- `website/index.html`
- `github-pages-release/index.html`
- `brand/formyjob/local-preview/R03C3/index.html`
- `android/app/build.gradle.kts`
- `android/app/src/main/AndroidManifest.xml`
- `android/app/src/main/res/values/strings.xml`
- `android/app/src/main/java/id/mfahmifauzy/tuntas/data/local/TuntasDatabase.java`
- `backend/app/core/config.py`
- `backend/app/main.py`
- `backend/app/api/router.py`
- `backend/alembic/versions/*.py` (revision heads inspected)

### 2.4 Git

- Branch, commit history, remotes, staged files, and working-tree state inspected read-only.

## 3. Documents created

All seven files are new and confined to the package directory.

| Document | Bytes | Lines | SHA-256 |
|---|---:|---:|---|
| `README.md` | 6,971 | 132 | `51a8dcbab22bdf2d9b98aea460a7723da4a7f600087ff1775bf9f8d81055d060` |
| `CANONICAL_INTEGRATION_DECISION.md` | 12,306 | 232 | `9d6f30a50d7befaa66438a33d68c84834adc348c8ab9b85032f985c9b9e7ccae` |
| `PROPOSED_PHASE_CHARTER.md` | 11,774 | 276 | `fab7dbab30077e478983e55cf3542f0116784bc38cfdcdc21331a5f20c35492d` |
| `OWNER_APPROVAL_CHECKLIST.md` | 9,411 | 187 | `393eab0c5f22b4a8bc725be30e9bd418e7ed952f1a6b83dc3725b3d6221e7170` |
| `DEPENDENCY_AND_GATE_MATRIX.md` | 13,159 | 238 | `7c9910e8cb5e8302b383fec4c200679d3049072ef8330b9866608857e98647dd` |
| `CHANGE_CONTROL_PROPOSAL.md` | 10,549 | 220 | `d02549f768a3220159abbb1558dadde314e3138278792f66620d0fba2d7dbae3` |
| `IMPLEMENTATION_REPORT.md` | — | — | Not self-embedded; computed after creation and reported in the phase message |

All proposal content is labelled **PROPOSED — PENDING OWNER APPROVAL**.

## 4. Current roadmap findings

| Finding | Status |
|---|---|
| R03C.4 local milestone | **CLOSED — TECHNICAL QA COMPLETE WITH ACCEPTED LIMITATIONS, LOCAL MILESTONE ONLY** |
| Owner visual approval | **OWNER APPROVED — VISUAL PRESENTATION**; redesign none |
| Approved copy | **18-SECTION PACKAGE APPROVED** within its reviewed scope |
| Canonical `website/` | Old TUNTAS page, unchanged |
| Release mirror | Old TUNTAS page, byte-identical to `website/index.html`, unchanged |
| FormyJob implementation | Exists only at `brand/formyjob/local-preview/R03C3/` |
| R03C.5 / R03C.6 | **NO APPROVED DEFINITION**; not assigned by this package |
| R04 | Defined, **NOT STARTED**, blocked by M-10 and other prerequisites |
| R05 | Defined, **NOT STARTED**, blocked by operational/publication gates |
| Next authorized phase | **NONE** |

The audit finding that R03C.2 lacked a dedicated report was corrected during inspection:
`PHASE_R03C_2_IMPLEMENTATION_REPORT.md` exists and was reviewed.

## 5. Option A proposal

**PROPOSED — PENDING OWNER APPROVAL**

Continue canonical website rebranding under a working label (`R03C-CI`) until the owner approves a
phase number. The proposed scope is limited to `website/`, using the approved local preview as the
reference, preserving the visual presentation, 18-section copy, exact metadata, Indonesian navigation
and anchors, accessibility corrections, responsive layout, and progressive enhancement.

`github-pages-release/` remains unchanged. Publication remains unauthorized. Implementation requires
a separate explicit authorization after the charter, numbering, and change-control method are
approved.

Unresolved assets are excluded: Candidate B from Open Graph/Twitter metadata, the deferred favicon
SVG, unresolved logo/symbol assets, and separate web icons/PWA assets. The text-only wordmark remains
subject to public trademark-risk approval.

## 6. Option B proposal

**PROPOSED — PENDING OWNER APPROVAL**

Close R03C as a local-only milestone. The local FormyJob preview remains the approved reference but is
not promoted. `website/` and the release mirror remain TUNTAS. Public rebranding is formally deferred.

The package states the consequences honestly: brand inconsistency persists, unresolved public risks
remain unresolved, reopening requires a new owner decision and phase, and neither R04 nor R05 is
advanced.

## 7. Canonical host conflict

The conflict is documented, not silently resolved:

| Record | Host |
|---|---|
| R02.1 corrected plan | `app.formyjob.my.id` as the web application host; canonical URLs point there |
| Later M-12 / R03C.2.7–R03C.2.8 | `https://formyjob.my.id/` selected for the static landing page and GitHub Pages |

Proposed reconciliation, requiring explicit owner confirmation:

| Host | Proposed role |
|---|---|
| `https://formyjob.my.id/` | Static landing page / canonical host, subject to verification |
| `https://api.formyjob.my.id/` | Separately planned API host |
| `https://app.formyjob.my.id/` | Reserved/unused unless the owner later directs otherwise |

No host is claimed to be operationally verified. DNS/TLS/hosting/Pages claims remain unverified.
No DNS, TLS, hosting, redirect, or canonical metadata change was made.

## 8. Asset and trademark boundaries

| Item | Status | Handling |
|---|---|---|
| M-03 asset rights/provenance | **OPEN** | No unresolved asset may be published |
| Trademark/name clearance | **PENDING** | Local D2 acceptance is not public clearance |
| D5 Candidate B | **OWNER SELECTED — NOT PRODUCTION AUTHORIZED** | Excluded from Open Graph metadata |
| Favicon SVG | **FAIL — DEFERRED; NO SOURCE CHANGE AUTHORIZED** | Excluded; not integrated |
| Logo/symbol assets | Rights evidence open | Excluded |
| Web icons / PWA | Scope deferred | Excluded |
| Text-only wordmark | Proposed only | Subject to public trademark-risk approval |

No legal clearance or ownership is asserted. Evidence still needed before public use includes
creator/assignment/license records, the exact production asset set, public trademark review or a
documented public-risk decision, and successful asset validation for anything integrated.

## 9. R04 and R05 prerequisites

### R04 — Android identity

**NOT STARTED / NOT AUTHORIZED.** M-10 remains **PENDING**. Future work requires an approved
clean-install/no-transfer policy, Room 7 and migrations 1–7 preservation, schema-export handling, a
controlled test device, and separate installation acknowledgement. Current Android state remains:

- namespace and applicationId `id.mfahmifauzy.tuntas`;
- label `TUNTAS`;
- Room database `tuntas_local_cache`, version 7, migrations 1–7.

### R05 — Domain, hosting, TLS, providers

**NOT STARTED / NOT AUTHORIZED.** M-12 remains **UNVERIFIED**; M-14, M-15, M-16, and M-17 remain
**PENDING**; M-18 remains **CLOSED — NOT AUTHORIZED**. R05 covers DNS, hosting, TLS, GitHub Pages
custom domain, Render API custom domain, Resend sender domain, and provider configuration. It is
owner/provider activity, not source implementation.

## 10. Git and change-control proposal

Current Git state is unchanged: `main` is unborn, there are no project commits, no remotes, no staged
files, and all project files are untracked. Fourteen host-managed `refs/agents/...` checkpoint refs
exist for this session; they are outside project history and are not project Git writes.

The proposal evaluates:

1. a local baseline commit, subject to separate owner approval and secret-safety review;
2. a scoped verified backup with SHA-256 manifests;
3. an isolated working copy with a reproducible restore procedure.

Recommended sequence: verified backup and manifest first, isolated working copy second, optional local
baseline commit later and separately, no remote or push. The proposal includes a deny list for
`.env`, credentials, signing material, build outputs, databases, logs, and provider configuration; an
explicit path allowlist instead of blanket staging; secret scans that report paths only; and a
byte-for-byte restore test.

No Git change was made. No secret value was inspected or printed.

## 11. Validation results

| Check | Result | Evidence |
|---|---|---|
| Relative references resolve | **PASS** | All package links checked; report link resolves after creation |
| Historical files unchanged | **PASS** | 238-file protected digest matches baseline |
| R03C.4 acceptance unchanged | **PASS** | File hash `31a709d4fcfc086b6c85442e0a2515ec54807561ca1362afc258d46f70a53993`; inside protected set |
| Gate register unchanged | **PASS** | Hash `8b1cc2520e6e0ec21b29af25eedeb2b15368f0c267dcab18a972ea9453470f17` |
| R03C.3 plan unchanged | **PASS** | Hash `e07c6f0c76058144525c527718dc9ec1aef8c63fdef5ce9126dea91688b4f89d` |
| R03C.4 QA report unchanged | **PASS** | Hash `a3e723ee165f09ce43ba27adaf2d2eaaabafee12b1f23670a4ef99d219ae3e48` |
| Exact title present | **PASS** | `FormyJob: Platform Pengelolaan Pekerjaan dan Proyek` |
| Exact tagline present | **PASS** | `Organize Work. Move Forward Together.` |
| Exact SEO description present | **PASS** | `FormyJob membantu individu dan tim mengatur pekerjaan, tugas, proyek, serta tindak lanjut secara terorganisasi.` |
| Host conflict documented | **PASS** | Decision document §6; matrix §4 |
| Pending gates not closed | **PASS** | Gate matrix preserves all statuses |
| No false implementation claim | **PASS** | Package repeatedly states not authorized |
| No false publication claim | **PASS** | M-18 preserved as closed/not authorized |
| Secret or credential exposure | **PASS** | No credential patterns found; no secret values read |
| Source or asset modified | **PASS** | Only seven new package files created |
| `website/` unchanged | **PASS** | 36,253 bytes; SHA-256 `3c9e42284e393653c47db6917aeeafa9dd92a1cc8adec2c6b7a4cf59f4d148f4` |
| Mirror unchanged | **PASS** | Byte-identical to `website/index.html` |
| Git unchanged | **PASS** | Unborn `main`; 0 commits on `main`; 14 host-managed checkpoint refs outside project history; 0 staged; 0 remotes |
| R03C.5/R03C.6 not assigned | **PASS** | Working label only; explicit non-assignment statements |

## 12. Hash and integrity results

### 12.1 Protected set

| Item | Value |
|---|---|
| Files hashed | **238** |
| Pre-write tree digest | `3c334a60779a9f2fefa4dfb57ddad916f154955990be3443b9f013a55b501596` |
| Post-write tree digest | `3c334a60779a9f2fefa4dfb57ddad916f154955990be3443b9f013a55b501596` |
| Result | **PASS — unchanged** |

Scope: `brand/formyjob` (excluding `brand/formyjob/owner-decision`), `website/`,
`github-pages-release/`, selected roadmap/decision/rules files, Android identity files, backend
config/main, and Alembic versions.

### 12.2 Page hashes

| File | Bytes | SHA-256 |
|---|---:|---|
| `website/index.html` | 36,253 | `3c9e42284e393653c47db6917aeeafa9dd92a1cc8adec2c6b7a4cf59f4d148f4` |
| `github-pages-release/index.html` | 36,253 | `3c9e42284e393653c47db6917aeeafa9dd92a1cc8adec2c6b7a4cf59f4d148f4` |
| `brand/formyjob/local-preview/R03C3/index.html` | 9,683 | `2f845b4c29a73fed0902889faf13879e997a253f4eed097a2c8de1de3bdbf004` |

### 12.3 Reference hashes

| File | SHA-256 |
|---|---|
| `docs/rebranding/PHASE_R02_1_CORRECTED_PLAN.md` | `0050dbb2527285752236f1495c2b3a32b835d76edb49299066e1f2a6b105ea98` |
| `docs/DEVELOPMENT_ROADMAP.md` | `5d0ebe406acd0845de7ee70b906da91cce4554aab970fb9674c0dff291f4136e` |
| `docs/DECISION_LOG.md` | `9d763526dbd61f82935087fdc81aa615060f6383d3fe75a207fa4b528ce737ec` |
| `AGENTS.md` | `34c37e066f5522e3d96658ef8d080a585eec1d312501b69cb17e9ab696c87972` |

The prior R03C.4 backup archive hash
(`be1de600942d228e62a23106aedebbfd4056fe3e645d71c50ce5d61f07cee259`) is preserved in historical
records but was **not re-hashed** in this preparation. Its current integrity is **NOT RE-VERIFIED**
here.

## 13. Limitations and NOT VERIFIED items

| Item | Status |
|---|---|
| `formyjob.my.id` ownership/control | **NOT VERIFIED** |
| DNS for any FormyJob host | **NOT VERIFIED** |
| GitHub Pages custom domain | **NOT VERIFIED** |
| TLS for FormyJob hosts | **NOT VERIFIED** |
| Render API hostname/deployment | **NOT VERIFIED** |
| Resend sender domain | **NOT VERIFIED** |
| Production backup/restore | **NOT VERIFIED** |
| Firefox/WebKit/screen reader/axe/Lighthouse | **NOT TESTED** — accepted only for local milestone |
| 200% zoom rerun in R03C.4 | **NOT RERUN** — prior evidence preserved |
| R03C.4 backup archive re-hash | **NOT RE-VERIFIED** |
| Canonical integration implementation | **NOT STARTED / NOT AUTHORIZED** |

## 14. Operations not performed

- No edit to `website/`, `github-pages-release/`, or any local-preview source.
- No copy of the local preview into a canonical target.
- No HTML, CSS, JavaScript, SVG, PNG, metadata, canonical URL, Open Graph, or Twitter change.
- No Candidate B, favicon, logo, web icon, manifest, or PWA integration.
- No Android, backend, API, JWT, database, Room, or provider configuration change.
- No Git initialization, staging, commit, branch, remote, or push.
- No secret or credential inspection, copy, rotation, or removal.
- No deployment, release, mirror synchronization, or publication.
- No DNS, TLS, hosting, GitHub Pages, Render, Supabase, or Resend change.
- No provider dashboard access.
- No amendment to the roadmap, decision log, gate register, or historical reports.
- No R03C.5 or R03C.6 assignment or execution.
- No R04 or R05 execution.
- No legal or trademark clearance.

## 15. Final verdict

**READY FOR OWNER DECISION — CANONICAL INTEGRATION NOT AUTHORIZED**

The decision package is complete and internally consistent. The owner must select Option A or
Option B in a dated record before any further action. No implementation, publication, or new phase is
authorized by this report.

## 16. References

- [Package index](README.md)
- [Decision document](CANONICAL_INTEGRATION_DECISION.md)
- [Proposed phase charter](PROPOSED_PHASE_CHARTER.md)
- [Owner approval checklist](OWNER_APPROVAL_CHECKLIST.md)
- [Dependency and gate matrix](DEPENDENCY_AND_GATE_MATRIX.md)
- [Change-control proposal](CHANGE_CONTROL_PROPOSAL.md)
