# Proposed Phase Charter — Canonical Website Integration

| Field | Value |
|---|---|
| Project | FormyJob |
| Document date | 2026-12-08 |
| Status | **PROPOSED — PENDING OWNER APPROVAL** |
| Proposed working identity | **R03C-CI — Canonical Website Integration** |
| Approved phase number | **NONE ASSIGNED** |
| Relationship to R03C.5 / R03C.6 | **NOT DEFINED AS EITHER; DO NOT ASSIGN WITHOUT OWNER APPROVAL** |
| Target | `website/` |
| Reference | `brand/formyjob/local-preview/R03C3/` |
| Release mirror | **OUT OF SCOPE — UNCHANGED** |
| Publication | **NOT AUTHORIZED** |

> This charter is a proposal. It does not create a phase, assign a phase number, authorize source
> implementation, or change any file outside this decision package.

## 1. Phase identity

The roadmap audit found no approved definition for R03C.5 or R03C.6. This package therefore uses a
working label only:

**R03C-CI — Canonical Website Integration (working label)**

The owner must explicitly approve the phase number and title before implementation. Until then:

- Do not refer to this work as R03C.5 or R03C.6.
- Do not insert this phase into the canonical roadmap.
- Do not treat the working label as a roadmap commitment.
- Do not begin implementation under any label.

## 2. Objective

Integrate the owner-approved FormyJob static landing page into the canonical `website/` source so
the canonical source eventually matches the approved local presentation, without redesigning it and
without integrating any asset whose rights or production approval remain unresolved.

The phase is source integration only. Publication, mirror synchronization, deployment, DNS, TLS, and
provider configuration remain outside it.

## 3. Inputs and authority

| Input | Role |
|---|---|
| `brand/formyjob/local-preview/R03C3/` | Approved design and implementation reference |
| R03C.3.3 owner visual approval | Visual presentation approved; redesign none |
| R03C.2.6 owner copy approval | 18-section copy package approved within its reviewed scope |
| M-20 decision | Exact HTML title approved as a value only |
| R03C.4 owner acceptance | Local milestone closed with accepted limitations |
| This charter | **PROPOSED — PENDING OWNER APPROVAL** |
| Separate implementation authorization | **REQUIRED — NOT YET GRANTED** |

No input above authorizes a canonical edit by itself. The owner must approve this charter, the phase
identity, the change-control method, and a separate implementation authorization.

## 4. Scope

**PROPOSED — PENDING OWNER APPROVAL**

### 4.1 Canonical source

- Target directory: `website/`.
- Replace the TUNTAS presentation with the approved FormyJob page.
- Reuse the approved local implementation as the reference, subject to reconciliation with the
  existing canonical file structure.
- Preserve the existing static architecture; do not introduce a framework, build system, or runtime
  dependency.

### 4.2 Visual and content preservation

Preserve without redesign:

- owner-approved visual presentation, including Concept B color presentation, typography, hierarchy,
  section composition, navigation appearance, and card/button appearance;
- the approved 18-section copy package;
- the approved Indonesian navigation and section anchors;
- accessibility corrections already implemented in the local preview;
- responsive behavior across the documented viewport range;
- JavaScript progressive enhancement and no-JavaScript resilience.

### 4.3 Exact approved strings

These values are fixed and must not be translated, paraphrased, or extended:

| Item | Exact value |
|---|---|
| HTML title | `FormyJob: Platform Pengelolaan Pekerjaan dan Proyek` |
| English tagline | `Organize Work. Move Forward Together.` |
| SEO description | `FormyJob membantu individu dan tim mengatur pekerjaan, tugas, proyek, serta tindak lanjut secara terorganisasi.` |

No other metadata or public claim may be invented. Metadata beyond these approved values requires a
separate owner decision.

### 4.4 Unresolved assets — excluded

| Excluded asset or use | Required handling |
|---|---|
| Candidate B social image | Do **not** add it to Open Graph or Twitter metadata |
| `assets/favicon.svg` | Do **not** integrate; the asset-level validation remains **FAIL — DEFERRED** |
| Unresolved logo/symbol assets | Do **not** integrate; M-03 rights evidence remains **OPEN** |
| Separate web icons, manifest, PWA assets | Do **not** add; scope remains unapproved/deferred |
| Text-only FormyJob wordmark | May be proposed only as text, subject to public trademark-risk approval |

Every exclusion must remain documented in the implementation report and in the pre-publication
review. Logo approval does not establish legal ownership. Local D2 acceptance does not extend to
public use.

### 4.5 Host and canonical URL

Do not finalize a production canonical URL in this proposed phase unless the owner records the host
decision and the operational evidence required by M-12/M-14.

The proposed reconciliation is:

| Host | Proposed role |
|---|---|
| `https://formyjob.my.id/` | Landing page / canonical host, subject to verification |
| `https://api.formyjob.my.id/` | API host, separately planned and gated |
| `https://app.formyjob.my.id/` | Reserved/unused unless the owner later directs otherwise |

This is **PROPOSED — PENDING OWNER APPROVAL**. No DNS, TLS, hosting, Pages, redirect, or metadata
change is part of this phase.

### 4.6 Website behavior

Preserve:

- static HTML, CSS, and vanilla JavaScript;
- no WebView application;
- no login or registration;
- no dashboard;
- no backend credential exposure;
- no analytics or unapproved external resources.

### 4.7 Release mirror

`github-pages-release/` must remain unchanged in this proposed phase. Mirror synchronization requires
a separate M-18 authorization. This phase does not authorize copying canonical files into the mirror.

## 5. Non-goals

This proposed phase does not:

- redesign the approved page;
- add new sections, copy, claims, or metadata;
- add Candidate B, the favicon, unresolved logos, web icons, or PWA assets;
- change Android application ID, namespace, Java package, Room database, version, migrations, assets,
  or code;
- change backend, API, JWT issuer/audience, database schema, or provider configuration;
- change DNS, hosting, TLS, Pages, Render, Resend, Supabase, or other provider settings;
- synchronize the release mirror;
- commit, push, deploy, release, or publish;
- advance R04 or R05;
- resolve M-03, trademark, M-12, M-14, or M-18.

## 6. Proposed execution sequence

Each step remains subject to separate owner authorization where indicated.

| Step | Work | Authorization |
|---|---|---|
| 1 | Owner selects Option A and approves this charter | Owner decision |
| 2 | Owner approves the phase number and title | Owner decision |
| 3 | Owner accepts a change-control method | Owner decision |
| 4 | Verify backup, hash manifest, and isolated working copy | Read-only verification |
| 5 | Apply the approved page to `website/` in the isolated working copy | **Separate implementation authorization** |
| 6 | Run content, accessibility, responsive, and asset-exclusion QA | Within implementation authorization |
| 7 | Reconcile findings; no redesign without owner approval | Within implementation authorization |
| 8 | Produce implementation and QA evidence | Documentation |
| 9 | Owner reviews canonical diff and accepts or rejects | Owner decision |
| 10 | Publication and mirror sync remain closed | Separate M-18 authorization |

## 7. Acceptance criteria

**PROPOSED — PENDING OWNER APPROVAL**

The phase may be reported complete only when all applicable criteria have evidence:

- [ ] `website/` contains the approved FormyJob presentation, not the TUNTAS presentation.
- [ ] The 18 approved copy sections are present and exact.
- [ ] The exact title, tagline, and SEO description match the approved strings.
- [ ] Indonesian navigation and section anchors are preserved.
- [ ] Approved accessibility corrections are preserved.
- [ ] Responsive layout is verified at the documented widths.
- [ ] Progressive enhancement and no-JavaScript behavior are verified.
- [ ] No excluded asset appears in HTML, CSS, JavaScript, metadata, or file references.
- [ ] No Candidate B reference exists in Open Graph or Twitter metadata.
- [ ] No favicon, web icon, manifest, or PWA reference is added.
- [ ] No unapproved external resource, analytics, credential, login, registration, dashboard, or
  WebView behavior is introduced.
- [ ] `github-pages-release/` is byte-identical to its pre-phase state.
- [ ] Protected hashes match the approved baseline.
- [ ] No canonical URL is finalized without the host decision and operational evidence.
- [ ] No gate status is overstated or implicitly closed.
- [ ] Git state matches the approved change-control method; no unauthorized commit or remote.

Failure of any criterion blocks a completion claim.

## 8. Evidence requirements

The implementation report must include:

- files inspected and files changed;
- before/after hashes for changed files;
- protected-file and mirror hashes;
- exact-string verification;
- excluded-asset scans;
- responsive and accessibility results, distinguishing newly executed tests from preserved prior
  evidence;
- any `NOT TESTED`, `NOT RERUN`, `FAIL`, or `NOT VERIFIED` status;
- explicit list of operations not performed;
- the owner authorization reference and date.

No test may be converted from `NOT TESTED`, `NOT RERUN`, or `FAIL` to `PASS` without a new execution.

## 9. Rollback

Before any edit, the owner-approved change-control method must provide:

- a verified backup or reproducible copy of the canonical files;
- a hash manifest of protected files;
- an isolated working copy;
- a documented restore procedure;
- a way to verify restoration byte-for-byte.

If rollback evidence is unavailable, implementation must not begin.

## 10. Stop conditions

Stop and request owner approval if the work would:

- assign or execute R03C.5 or R03C.6 without approval;
- redesign the approved visual presentation;
- add or alter approved copy, metadata, or claims;
- integrate any excluded or unresolved asset;
- extend local trademark-risk acceptance to public use;
- finalize a canonical URL or make a host claim without reconciliation;
- modify `github-pages-release/`, DNS, TLS, hosting, Pages, or provider settings;
- modify Android or backend identity, Room, JWT, database, or provider configuration;
- commit, push, deploy, release, or publish;
- close or alter a gate without evidence and owner approval;
- require a dependency not approved for this phase.

## 11. Deliverables

If the phase is later authorized, its documentation set should include:

1. implementation report;
2. QA and evidence report;
3. exact metadata and copy verification;
4. asset-exclusion verification;
5. protected-hash and mirror verification;
6. rollback evidence;
7. owner review record.

## 12. Approval block

| Field | Entry |
|---|---|
| Charter status | **PROPOSED — PENDING OWNER APPROVAL** |
| Phase identity approved | **NO** |
| Phase number approved | **NO** |
| Scope approved | **NO** |
| Implementation authorized | **NO** |
| Publication authorized | **NO** |

## 13. References

- [Decision document](CANONICAL_INTEGRATION_DECISION.md)
- [Dependency and gate matrix](DEPENDENCY_AND_GATE_MATRIX.md)
- [Change-control proposal](CHANGE_CONTROL_PROPOSAL.md)
- [Owner approval checklist](OWNER_APPROVAL_CHECKLIST.md)
- [R03C.3 implementation plan](../../PHASE_R03C_3_IMPLEMENTATION_PLAN.md)
- [R03C.3.3 owner visual approval](../../local-preview/R03C3/R03C3_3_OWNER_VISUAL_APPROVAL_RECORD.md)
- [R03C.4 owner acceptance](../../PHASE_R03C4_OWNER_ACCEPTANCE_AND_MILESTONE_CLOSURE.md)
