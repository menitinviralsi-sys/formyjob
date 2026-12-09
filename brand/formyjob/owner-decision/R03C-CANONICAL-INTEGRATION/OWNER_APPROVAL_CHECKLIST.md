# Owner Approval Checklist — Canonical Website Integration

| Field | Value |
|---|---|
| Project | FormyJob |
| Document date | 2026-12-08 |
| Status | **PROPOSED — PENDING OWNER APPROVAL** |
| Purpose | Record the owner’s Option A / Option B decision and required acknowledgements |
| Current selection | **NONE — NOT DECIDED** |
| Implementation authorization | **NOT GRANTED** |
| Publication authorization | **NOT GRANTED** |

> **This checklist is intentionally blank.** Only the project owner may complete it. Checking a box
> in an unapproved draft, or discussing an option, does not create approval. The owner must record a
> dated decision and identifier below, or in another dated owner-controlled record that explicitly
> references this package.

## 1. How to use

1. Read [`CANONICAL_INTEGRATION_DECISION.md`](CANONICAL_INTEGRATION_DECISION.md).
2. Review [`DEPENDENCY_AND_GATE_MATRIX.md`](DEPENDENCY_AND_GATE_MATRIX.md) for open gates.
3. Review [`CHANGE_CONTROL_PROPOSAL.md`](CHANGE_CONTROL_PROPOSAL.md) before authorizing any edit.
4. Select **only one** option in section 2.
5. Complete the acknowledgements in section 3.
6. Complete the option-specific section (4 or 5).
7. Complete the record block in section 7.
8. Do not mark implementation or publication approved unless separately and explicitly granted.

## 2. Decision selection — choose one

| Selection | Option | Meaning |
|---|---|---|
| [ ] | **Option A** | Continue FormyJob canonical website rebranding under a new, separately authorized phase |
| [ ] | **Option B** | Close R03C as a local-only milestone and defer the public website rebrand |

**Selected option (owner writes):** ______________________________

**Decision date (owner writes):** ______________________________

**Owner identifier (owner writes):** ______________________________

No option is selected until the owner writes a selection and date.

## 3. Acknowledgements required for either option

- [ ] I understand R03C.4 is closed as a **local milestone only**, with accepted limitations.
- [ ] I understand the canonical `website/` and `github-pages-release/` still contain the TUNTAS page.
- [ ] I understand no FormyJob host is operationally verified; M-12 remains unverified.
- [ ] I understand M-03 asset rights/provenance remains **OPEN**.
- [ ] I understand trademark/name clearance remains **PENDING**.
- [ ] I understand local D2 trademark-risk acceptance does **not** extend to public use.
- [ ] I understand Candidate B is **OWNER SELECTED — NOT PRODUCTION AUTHORIZED**.
- [ ] I understand the favicon SVG is **FAIL — DEFERRED**, with no source change authorized.
- [ ] I understand unresolved logo/symbol assets, web icons, and PWA assets are excluded.
- [ ] I understand M-18 publication/release is **CLOSED — NOT AUTHORIZED**.
- [ ] I understand this decision does not authorize Git writes, deployment, DNS, TLS, hosting, or
      provider changes.
- [ ] I understand R04 and R05 remain independently gated and are not advanced by this decision.
- [ ] I understand this decision does not close, waive, or reopen any gate.

## 4. Option A — additional approvals

Complete only if Option A is selected.

### 4.1 Direction and charter

- [ ] I approve the **direction** of canonical website rebranding.
- [ ] I approve the proposed scope in [`PROPOSED_PHASE_CHARTER.md`](PROPOSED_PHASE_CHARTER.md).
- [ ] I approve using `brand/formyjob/local-preview/R03C3/` as the design and implementation reference.
- [ ] I confirm the approved visual presentation must not be redesigned.
- [ ] I confirm the approved 18-section copy package must be preserved exactly.
- [ ] I confirm the exact title, tagline, and SEO description must be preserved exactly.

### 4.2 Phase identity and numbering

- [ ] I approve the phase number and title (owner writes): ______________________________
- [ ] I approve using the working label `R03C-CI` only until a number is assigned.
- [ ] I understand R03C.5 and R03C.6 are not approved and must not be assigned by implication.

### 4.3 Asset and metadata boundaries

- [ ] I approve excluding Candidate B from Open Graph and Twitter metadata.
- [ ] I approve excluding `assets/favicon.svg` from the canonical integration.
- [ ] I approve excluding unresolved logo/symbol assets.
- [ ] I approve excluding separate web icons, manifest, and PWA assets.
- [ ] I approve the text-only FormyJob wordmark **subject to public trademark-risk approval**.
- [ ] I understand no new metadata or public claim may be invented.
- [ ] I understand no canonical URL may be finalized until the host decision and operational evidence
      are reconciled.

### 4.4 Host reconciliation

- [ ] I approve the proposed host role for `https://formyjob.my.id/` as the landing page/canonical host,
      subject to verification.
- [ ] I approve `https://api.formyjob.my.id/` as the separately planned API host.
- [ ] I approve keeping `https://app.formyjob.my.id/` reserved/unused unless I later direct otherwise.
- [ ] I understand this host reconciliation is **PROPOSED — PENDING OWNER APPROVAL** and does not
      authorize DNS, TLS, hosting, Pages, or redirect changes.
- [ ] I understand no FormyJob host is claimed to be operationally verified.

### 4.5 Change control

- [ ] I approve the change-control method in [`CHANGE_CONTROL_PROPOSAL.md`](CHANGE_CONTROL_PROPOSAL.md).
- [ ] I approve creating a verified backup and hash manifest before any canonical edit.
- [ ] I approve using an isolated working copy with a reproducible restore procedure.
- [ ] I approve the proposed local baseline commit **only if separately checked**:
      [ ] Yes — separately approved, subject to secret-safety review.
      [ ] No — baseline commit not approved.
- [ ] I understand no remote, push, deployment, or publication is approved by change control.

### 4.6 Implementation and release

- [ ] I authorize canonical source implementation in `website/` (separate authorization):
      **YES / NO** (owner writes).
- [ ] I confirm `github-pages-release/` must remain unchanged in this phase.
- [ ] I confirm mirror synchronization requires a separate M-18 authorization.
- [ ] I confirm publication remains **NOT AUTHORIZED** until all public gates are separately approved.

## 5. Option B — additional acknowledgements

Complete only if Option B is selected.

- [ ] I formally close R03C as a **local-only milestone**.
- [ ] I confirm the local FormyJob preview remains the approved reference but is not promoted.
- [ ] I confirm `website/` remains the TUNTAS page.
- [ ] I confirm `github-pages-release/` remains unchanged and TUNTAS.
- [ ] I confirm public FormyJob rebranding is **deferred**.
- [ ] I understand deferral does not resolve trademark, asset-rights, domain, TLS, or publication risks.
- [ ] I understand reopening the public rebrand requires a new owner decision and a new phase.
- [ ] I confirm R04 and R05 remain independently gated and are not advanced by this closure.
- [ ] I confirm no source, mirror, metadata, Git, DNS, TLS, hosting, provider, or publication change is
      authorized by this closure.

## 6. Explicit non-approvals

The following remain **NOT APPROVED** under either option unless separately recorded:

| Item | Status |
|---|---|
| Editing `website/` or `github-pages-release/` | **NOT AUTHORIZED** by this checklist |
| Copying the local preview into canonical targets | **NOT AUTHORIZED** |
| Integrating Candidate B | **NOT AUTHORIZED** |
| Integrating the favicon SVG | **NOT AUTHORIZED** |
| Integrating unresolved logo/symbol assets | **NOT AUTHORIZED** |
| Adding web icons, manifest, or PWA assets | **NOT AUTHORIZED** |
| Public trademark use / legal clearance | **NOT GRANTED** |
| Finalizing a canonical URL | **NOT AUTHORIZED** |
| Mirror synchronization | **NOT AUTHORIZED** |
| Git initialization, staging, commit, push, or remote | **NOT AUTHORIZED** |
| Deployment, release, or publication | **NOT AUTHORIZED** |
| DNS, TLS, hosting, Pages, or provider changes | **NOT AUTHORIZED** |
| Advancing R04 or R05 | **NOT AUTHORIZED** |

## 7. Owner record block

| Field | Owner entry |
|---|---|
| Selected option | |
| Decision date and time | |
| Owner identifier | |
| Phase number/title (Option A only) | |
| Canonical implementation authorized? | |
| Change-control method approved? | |
| Local baseline commit approved? | |
| Host reconciliation approved? | |
| Public trademark-risk review acknowledged? | |
| Conditions or reservations | |
| Signature or recorded approval reference | |

## 8. Routing after the decision

| Decision | Next permitted action |
|---|---|
| Option A selected | Prepare the approved phase record; obtain separate implementation authorization; verify change control and backup |
| Option B selected | Record R03C local-only closure; keep `website/` and mirror unchanged; do not start R04/R05 |

In both cases, publication remains closed and no source change occurs until the owner explicitly
authorizes it in a separate dated record.

## 9. References

- [Decision document](CANONICAL_INTEGRATION_DECISION.md)
- [Proposed phase charter](PROPOSED_PHASE_CHARTER.md)
- [Dependency and gate matrix](DEPENDENCY_AND_GATE_MATRIX.md)
- [Change-control proposal](CHANGE_CONTROL_PROPOSAL.md)
- [Current gate status](../../PHASE_R03C_2_6_GATE_STATUS.md)
- [R03C.4 owner acceptance](../../PHASE_R03C4_OWNER_ACCEPTANCE_AND_MILESTONE_CLOSURE.md)
