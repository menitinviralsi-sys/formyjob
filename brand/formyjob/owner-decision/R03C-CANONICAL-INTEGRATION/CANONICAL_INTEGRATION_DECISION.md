# Canonical Website Integration — Owner Decision

| Field | Value |
|---|---|
| Project | FormyJob |
| Document date | 2026-12-08 |
| Status | **PROPOSED — PENDING OWNER APPROVAL** |
| Mode | Documentation and read-only reconciliation |
| Source implementation | **NOT AUTHORIZED** |
| Publication | **NOT AUTHORIZED** |
| Decision owner | Project owner |
| Decision required | Choose Option A or Option B |

> This document presents a decision. It does not record a decision, authorize implementation, or
> change any source, mirror, metadata, gate, roadmap, decision log, or Git state.

## 1. Terminology note

Two different decisions have used the label “Option A”:

| Record | “Option A” meaning |
|---|---|
| R03C.4 owner acceptance (2026-12-08) | Accept the documented QA limitations **for the local milestone** |
| This package | Continue the **canonical website rebranding** |

The R03C.4 decision is already recorded and remains in force. This package’s Option A is a new,
separate question. Neither option here reopens, changes, or extends the R03C.4 limitation acceptance.

## 2. Why a decision is required

The 2026-12-08 roadmap audit established the following current state:

| Item | Current state |
|---|---|
| R03C.4 local milestone | **CLOSED — TECHNICAL QA COMPLETE WITH ACCEPTED LIMITATIONS, LOCAL MILESTONE ONLY** |
| FormyJob local implementation | Present at `brand/formyjob/local-preview/R03C3/` |
| Owner visual approval | **OWNER APPROVED — VISUAL PRESENTATION**; no redesign requested |
| Canonical `website/` | Still the old TUNTAS page, 36,253 bytes, SHA-256 `3c9e42284e393653c47db6917aeeafa9dd92a1cc8adec2c6b7a4cf59f4d148f4` |
| Release mirror `github-pages-release/` | Still the old TUNTAS page, byte-identical to `website/index.html` |
| R03C.5 / R03C.6 | No approved definition; must not be assigned or executed without owner approval |
| Next authorized phase | **NONE** |

R03C is therefore not complete as a website rebrand: the approved FormyJob presentation exists only
in an isolated local preview. The project must either continue into a separately authorized canonical
integration phase or formally close R03C as local-only and defer the public rebrand.

## 3. Options at a glance

| Dimension | Option A — Continue canonical rebrand | Option B — Close R03C as local-only |
|---|---|---|
| Canonical `website/` | Becomes FormyJob only after a new phase is approved and implemented | Remains TUNTAS |
| Release mirror | Remains unchanged during the proposed phase; separate M-18 authorization required | Remains TUNTAS and unchanged |
| Local preview | Retained as the approved implementation reference | Retained as the approved reference, but not promoted |
| Public rebrand | Planned, still gated by M-03, trademark, M-12/M-14, M-18 | Formally deferred; no public FormyJob site is planned in R03C |
| Brand coherence | Website can eventually match the approved local presentation | Website, mirror, Android, and backend remain mixed for longer |
| Risk exposure | Requires disciplined asset exclusion and change control | Lowest immediate execution risk; unresolved public risks remain unresolved |
| R04 / R05 | Remain independent, separately gated | Remain independent, separately gated |
| Reversibility | Source-level rollback possible with change control | Decision can be revisited only by a new owner decision |

Neither option closes M-03, trademark review, M-12, M-14, or M-18.

## 4. Option A — Continue FormyJob canonical website rebranding

**PROPOSED — PENDING OWNER APPROVAL**

### 4.1 What the owner would approve

The owner would approve the *direction* to prepare and, only through a separate explicit
authorization, implement a canonical integration phase against `website/`, using
`brand/formyjob/local-preview/R03C3/` as the design and implementation reference.

Approving Option A does **not** itself authorize a source edit. The proposed phase charter,
phase identity/number, change-control method, and implementation authorization remain separate
owner decisions.

### 4.2 Proposed scope

- Replace the TUNTAS presentation in `website/` with the approved FormyJob static landing page.
- Preserve the owner-approved visual presentation exactly; no redesign.
- Preserve the approved 18-section copy package.
- Preserve the exact approved title, tagline, SEO description, Indonesian navigation, and anchors.
- Preserve accessibility corrections already implemented in the local preview.
- Preserve the responsive layout and JavaScript progressive enhancement.
- Keep the page static HTML, CSS, and vanilla JavaScript.
- Keep `github-pages-release/` unchanged in the proposed phase.

### 4.3 Explicit exclusions

| Excluded item | Reason |
|---|---|
| Candidate B social image in Open Graph metadata | **OWNER SELECTED — NOT PRODUCTION AUTHORIZED**; M-03 rights evidence remains open |
| `assets/favicon.svg` | **FAIL — DEFERRED; NO SOURCE CHANGE AUTHORIZED**; invalid `aria-label` finding is unresolved |
| Unresolved logo/symbol assets | M-03 creator/assignment/license evidence remains open |
| Separate web icons, manifest, PWA assets | Scope not approved; entry gate defers them |
| Any new or invented metadata or public claim | Not approved; exact approved strings only |
| Canonical URL finalization | Host reconciliation and M-12/M-14 evidence remain unresolved |

The text-only FormyJob wordmark may be proposed only as a text wordmark, and remains subject to
public trademark-risk approval. Local D2 acceptance must not be extended to public use.

### 4.4 Why Option A is recommended

The project objective is to complete FormyJob branding. The local presentation is already owner
approved and technically documented. Continuing with a tightly scoped canonical integration phase
is the only path that can eventually make the public website match the approved brand without
redesigning it.

The recommendation is procedural, not a claim that public-use gates are closed. Option A remains
conditional on the asset exclusions, trademark boundary, host reconciliation, and separate
publication authorization documented in this package.

### 4.5 Principal risks and controls

| Risk | Control |
|---|---|
| Unresolved assets leak into public metadata | Explicit exclusion list; pre-implementation and pre-publication scans |
| Local trademark-risk acceptance is misread as public clearance | Written acknowledgement that D2 is local-only; public trademark review remains pending |
| Canonical URL is invented or points at an unverified host | No canonical/OG URL finalization until host reconciliation and M-12/M-14 evidence |
| Website and mirror diverge silently | Mirror explicitly out of scope; M-18 remains closed |
| No Git baseline means no reliable rollback | Change-control proposal must be accepted before implementation |
| Accessibility gaps are overstated | Preserve actual statuses: axe/Lighthouse/Firefox/WebKit/screen reader remain untested |

## 5. Option B — Close R03C as a local-only milestone

**PROPOSED — PENDING OWNER APPROVAL**

### 5.1 What the owner would approve

The owner would formally close R03C as a local-only branding milestone. The local FormyJob preview
remains the approved reference, but it is not promoted to `website/` or the release mirror, and the
public website rebrand is deferred.

### 5.2 Honest consequences

- `website/` remains the TUNTAS page and the release mirror remains TUNTAS.
- The public site and the FormyJob local preview continue to present different brands.
- The FormyJob name remains visible only in local/internal contexts under D2.
- Public trademark, asset-rights, domain, TLS, and publication risks remain unresolved; deferral does
  not reduce or discharge them.
- Reopening the public rebrand later requires a new owner decision, a new phase, and the same gates.
- R04 (Android identity) and R05 (DNS/hosting/TLS/providers) remain independently gated and are not
  advanced by this closure.
- The local preview must still be described as a local reference, not a published site.

### 5.3 When Option B may be appropriate

Option B is defensible if the owner wants to avoid any public-brand exposure before trademark and
asset-rights evidence exists, or wants to prioritize R04/R05 prerequisites without carrying an open
website phase. It does not make the public website “done”; it records a deliberate deferral.

## 6. Canonical host conflict

The records conflict and must not be silently reconciled:

| Source | Recorded host | Context |
|---|---|---|
| R02.1 corrected plan | `app.formyjob.my.id` | “Web application” host; canonical URLs point there |
| Later M-12 / R03C.2.7–R03C.2.8 records | `formyjob.my.id` | Selected root host for the static landing page and GitHub Pages |

The R02.1 wording predates the approved static-only website scope (M-13, no authenticated web
application). The later records select the apex for the landing page and reserve `app.` and `api.`
for later.

**PROPOSED — PENDING OWNER APPROVAL** reconciliation:

| Host | Proposed role |
|---|---|
| `https://formyjob.my.id/` | Static landing page and canonical host, subject to verification |
| `https://api.formyjob.my.id/` | Separately planned API host; M-14 remains pending |
| `https://app.formyjob.my.id/` | Reserved/unused unless the owner later directs otherwise |

This is a proposal only. No DNS, TLS, Pages, hosting, redirect, or canonical metadata change is
authorized. No FormyJob host is operationally verified. Read-only DNS checks previously returned
`DNS server failure`/SERVFAIL, which is not proof of ownership or availability either way.

## 7. Boundaries that apply to both options

Neither option authorizes:

- editing `website/`, `github-pages-release/`, or any local-preview source;
- copying the local preview into a canonical target;
- changing HTML, CSS, JavaScript, SVG, PNG, metadata, canonical URLs, Open Graph, or Twitter data;
- integrating Candidate B, the deferred favicon, unresolved logo assets, web icons, or PWA assets;
- extending D2 to public use or claiming trademark/legal clearance;
- changing Android application ID, namespace, Java package, Room database, version, migrations, or assets;
- changing backend, API, JWT issuer/audience, database, or provider configuration;
- Git initialization, staging, commit, push, branch, or remote configuration;
- DNS, hosting, TLS, GitHub Pages, Render, Supabase, Resend, or other provider changes;
- deployment, mirror synchronization, release, or publication;
- advancing R04 or R05.

## 8. Gate statuses preserved by this document

| Gate | Status |
|---|---|
| M-03 asset rights/provenance | **OPEN** |
| Trademark/name clearance | **PENDING** |
| D5 Candidate B | **OWNER SELECTED — NOT PRODUCTION AUTHORIZED** |
| Favicon SVG | **FAIL — DEFERRED; NO SOURCE CHANGE AUTHORIZED** |
| M-10 local-data policy | **PENDING** |
| M-12 domain/hosting/DNS/TLS | **SELECTED — OPERATIONALLY UNVERIFIED** |
| M-14 API deployment/TLS | **PENDING** |
| M-15 backup/migration evidence | **PENDING** |
| M-16 email sender domain | **PENDING** |
| M-17 provider display names | **PENDING** |
| M-18 publication/release | **CLOSED — NOT AUTHORIZED** |

## 9. Decision recording

The owner records the decision in
[`OWNER_APPROVAL_CHECKLIST.md`](OWNER_APPROVAL_CHECKLIST.md), or in another dated owner-controlled
record that explicitly references this package. A selection is effective only when the owner records
it; silence, discussion, or this recommendation is not approval.

| Field | Entry |
|---|---|
| Selected option | **NOT SELECTED** |
| Decision date | **NOT RECORDED** |
| Owner identifier | **NOT RECORDED** |
| Implementation authorization | **NOT GRANTED** |
| Publication authorization | **NOT GRANTED** |

## 10. References

- [Package index](README.md)
- [Proposed phase charter](PROPOSED_PHASE_CHARTER.md)
- [Dependency and gate matrix](DEPENDENCY_AND_GATE_MATRIX.md)
- [Change-control proposal](CHANGE_CONTROL_PROPOSAL.md)
- [Owner approval checklist](OWNER_APPROVAL_CHECKLIST.md)
- [Corrected migration plan](../../../../docs/rebranding/PHASE_R02_1_CORRECTED_PLAN.md)
- [R03C.4 owner acceptance and milestone closure](../../PHASE_R03C4_OWNER_ACCEPTANCE_AND_MILESTONE_CLOSURE.md)
- [Current gate status](../../PHASE_R03C_2_6_GATE_STATUS.md)
