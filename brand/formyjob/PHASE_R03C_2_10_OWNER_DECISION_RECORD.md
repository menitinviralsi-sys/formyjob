# PHASE R03C.2.10 — Owner Decision Record

| Field | Value |
|---|---|
| Project | FormyJob |
| Phase | R03C.2.10 — Owner Decision Recording and Gate Update |
| Decision date | 2026-12-06 |
| Approval authority | Product owner |
| Mode | Documentation-only |
| R03C.2.9 local-implementation amendment | **APPROVED** |
| R03C.3 source implementation | **NOT AUTHORIZED — SEPARATE EXPLICIT AUTHORIZATION REQUIRED** |

This dated record supplements the R03C.2.9 proposal and preserves all earlier records. It approves
the restricted local-only amendment and records a narrowly scoped local trademark-risk acceptance.
It does not authorize source implementation, asset integration, release, or publication.

## 1. Owner decisions

| Decision ID | Subject | Exact owner decision | Status | Date |
|---|---|---|---|---|
| D1 | R03C.2.9 Local-Implementation Amendment | **APPROVE** | **APPROVED** | 2026-12-06 |
| D2 | Local use of the FormyJob name while trademark review is pending | **ACCEPT** | **ACCEPTED** | 2026-12-06 |
| — | Separate R03C.3 source implementation authorization | **Not granted** | **PENDING** | 2026-12-06 |
| — | Source modification in this task | **Not authorized** | **PROHIBITED** | 2026-12-06 |
| — | Publication/deployment | **Not authorized** | **PROHIBITED** | 2026-12-06 |

### Decision-ID scope

D1 and D2 above are labels scoped to this R03C.2.10 owner-decision set. Earlier R03C records also
use D1 for logo decisions and D2 for variation or language decisions. Those earlier decisions are
not renamed, superseded, or changed by this record. Refer to these decisions by their full
R03C.2.10 subject when disambiguation is needed.

### D1 — Amendment approval

The owner approves the R03C.2.9 proposed local-only amendment together with the additional
safeguards recorded in this decision record. The amendment approval changes the local-development
gate only as defined below. It does **not** authorize R03C.3 source modifications.

### D2 — Local trademark-risk acceptance

The owner accepts the risk of using the text `FormyJob` locally on `127.0.0.1` while trademark
review remains pending. This is restricted local-context risk acceptance only. It is not trademark
clearance, legal clearance, registration, a finding of availability, or permission for public use.
Trademark status remains **PENDING**.

## 2. Approved local-only safeguards

Any future R03C.3 work is subject to every condition below. A condition that cannot be met blocks
the affected implementation.

1. Use an isolated working copy at `brand/formyjob/local-preview/R03C3/`. Do not create that copy
   until separate explicit R03C.3 source authorization is granted.
2. Keep the existing `website/` and `github-pages-release/` directories byte-identical to their
   verified pre-implementation baseline.
3. Bind any future preview exclusively to `127.0.0.1`. LAN binding, public binding, and any
   publicly accessible preview are prohibited.
4. Consider only the approved FormyJob copy, approved title, approved text-only wordmark, and
   approved Concept B color tokens within the restricted local scope.
5. Text-only `FormyJob` wordmark use is conditionally permitted locally because D2 accepts the
   pending-trademark risk. This is not legal or trademark clearance.
6. Do not integrate unresolved logo, symbol, favicon, or other visual brand assets while their
   rights/provenance evidence remains unresolved. Asset integration requires adequate evidence and
   its own explicit approval.
7. Do not insert Candidate B — Dark Flow into production metadata, social previews, or other source
   files under this amendment.
8. Do not add a canonical/custom-domain URL, public Open Graph URL, sitemap, PWA manifest, or other
   public publication configuration as part of restricted local work.
9. Do not use production credentials, production data, or deployment credentials.
10. Preserve the verified pre-implementation backup and hash baseline. Any future separately
    authorized source work must include post-work integrity verification. The recorded archive
    SHA-256 is
    `be1de600942d228e62a23106aedebbfd4056fe3e645d71c50ce5d61f07cee259`; the website/release-mirror
    baseline covers 12 files.
11. This amendment does not authorize mirror synchronization, Git staging, commit, push, deployment,
    DNS/TLS modification, hosting-provider change, or publication.
12. If any condition cannot be met, the affected implementation remains blocked.

## 3. Gate boundaries

| Gate | Decision/status |
|---|---|
| R03C.2.9 local-only amendment | **APPROVED** with the safeguards in this record |
| Local FormyJob text risk | **ACCEPTED** only for the restricted local context; trademark remains **PENDING** |
| M-03 asset rights/provenance | **OPEN / EVIDENCE UNRESOLVED**; no unresolved visual asset integration |
| R03C.3 source implementation | **NOT AUTHORIZED — WAITING FOR SEPARATE EXPLICIT OWNER AUTHORIZATION** |
| Source modification in this task | **PROHIBITED** |
| M-18 release/publication | **CLOSED — NOT AUTHORIZED** |
| Publication/deployment, mirror synchronization, DNS/TLS, provider changes | **NOT AUTHORIZED** |

The amendment approval is not an implementation authorization. Separate explicit owner
authorization of the R03C.3 source scope is required before creating the isolated working copy or
modifying any source. No source authorization is granted by this record.

## 4. Historical record and references

The R03C.2.9 proposal remains an unchanged historical proposal. Its former
**PROPOSED — PENDING OWNER APPROVAL** status is superseded for current gate purposes by this dated
R03C.2.10 decision. The R03C.2.9 report and owner-input checklist remain historical evidence; this
record closes only the amendment approval and local-name risk acceptance decisions. It does not
close trademark or asset-rights evidence.

- [R03C.2.9 local implementation amendment proposal](PHASE_R03C_2_9_LOCAL_IMPLEMENTATION_AMENDMENT.md)
- [R03C.2.9 owner input checklist](PHASE_R03C_2_9_OWNER_INPUT_CHECKLIST.md)
- [R03C.2.6 gate status](PHASE_R03C_2_6_GATE_STATUS.md)
- [R03C.3 implementation plan](PHASE_R03C_3_IMPLEMENTATION_PLAN.md)
- [R03C.2.10 implementation report](PHASE_R03C_2_10_IMPLEMENTATION_REPORT.md)
