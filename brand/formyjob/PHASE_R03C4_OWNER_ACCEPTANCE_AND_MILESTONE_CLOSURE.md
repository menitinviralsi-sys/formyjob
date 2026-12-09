# PHASE R03C.4 — Owner Acceptance and Milestone Closure

| Field | Value |
|---|---|
| Project | FormyJob |
| Phase | R03C.4 — Technical QA Closure |
| Document type | Additive owner decision and milestone closure record |
| Decision date and time | 2026-12-08, 21:12 +07:00 (UTC 14:12) |
| Decision source | Explicit owner approval in the phase conversation |
| Owner | Project owner — name not stated in the authorizing message |
| Decision type | **OPTION A** |
| Scope | **LOCAL MILESTONE ONLY** |
| Target implementation | `brand/formyjob/local-preview/R03C3/` |
| Owner visual approval | **OWNER APPROVED — VISUAL PRESENTATION** — preserved |
| Milestone verdict | **TECHNICAL QA COMPLETE WITH ACCEPTED LIMITATIONS — LOCAL MILESTONE ONLY** |
| Publication | **NOT AUTHORIZED** |
| M-18 | **CLOSED — NOT AUTHORIZED** |

This is a new, additive decision record. It does not modify, rewrite, or replace the R03C.4
technical QA report, remaining-validation checklist, evidence manifest, or screen-reader manual
guide. Those documents remain the historical record of the QA execution and its results.

The decision recorded here was made after the R03C.4 QA report. It is not retroactively dated to
the QA execution date. No test result is converted from `NOT TESTED`, `NOT RERUN`, or `FAIL` to
`PASS` by this decision.

## A. Decision metadata

| Field | Entry |
|---|---|
| Project | FormyJob |
| Phase | R03C.4 — Technical QA Closure |
| Decision date and time | 2026-12-08, 21:12 +07:00 (UTC 14:12) |
| Decision source | Explicit owner approval in the phase conversation |
| Decision type | **OPTION A — ACCEPT THE DOCUMENTED LIMITATIONS FOR THE LOCAL MILESTONE** |
| Scope | Local QA milestone only |
| Target | `brand/formyjob/local-preview/R03C3/` |
| Requested visual redesign | **NONE** — the earlier visual approval is preserved |
| Publication or launch approval | **NOT GRANTED** |

The owner identifier is recorded as the project owner. No personal name, signature, or credential
was supplied in the authorizing message, so none is invented or inferred here.

## B. Exact owner decision

The owner explicitly recorded:

> **OWNER APPROVED — OPTION A: ACCEPT DOCUMENTED LIMITATIONS FOR THE LOCAL MILESTONE.**

> **OWNER APPROVED — DEFER UNREFERENCED assets/favicon.svg. NO SOURCE CHANGE AUTHORIZED.**

The decision accepts the limitations documented in the R03C.4 QA record for the local milestone.
It does not assert that every test passed. It does not authorize publication, deployment, source
changes, installation, or a new validation phase.

The owner's decision is also limited by its own terms: it is approval for local milestone QA
closure with accepted limitations, not approval for product launch or public release.

## C. Accepted technical limitations

The following statuses are preserved exactly as reported. “Accepted limitation” means the owner
accepts the residual risk for the local milestone; it does not mean the item passed.

| Item | Accepted status |
|---|---|
| axe automated audit | **NOT TESTED — accepted limitation** |
| Lighthouse accessibility audit | **NOT TESTED — accepted limitation** |
| Firefox | **NOT TESTED — accepted limitation** |
| WebKit/Safari | **NOT TESTED — accepted limitation** |
| Screen-reader verification | **NOT TESTED — accepted limitation** |
| Actual 200% zoom rerun in R03C.4 | **NOT RERUN — previous R03C.3.2 PASS evidence preserved** |
| Formal SVG validation of unreferenced favicon | **FAIL — asset-level finding; deferred** |

The browser accessibility-tree inspection performed in R03C.4 remains structural evidence only.
It is not screen-reader testing and does not close the screen-reader limitation.

## D. Verified results preserved

The following results are preserved as actually verified in R03C.4. They are not reclassified or
newly claimed by this decision record.

| Verified area | Preserved result |
|---|---|
| Formal HTML validation | **PASS** — Nu Html Checker returned `{"messages":[]}` for `index.html` |
| Formal CSS validation | **PASS** — Nu Html Checker returned `{"messages":[]}` for `styles.css` |
| Chrome functional QA | **PASS** — Chrome `158.0.8127.108` |
| Microsoft Edge functional QA | **PASS** — Edge `158.0.4370.61`; Chromium-based, not an independent engine |
| Responsive viewport checks | **PASS** — nine widths from 320 to 1920 px; no horizontal overflow |
| Keyboard navigation and skip link | **PASS** — forward and reverse order, visible focus, Enter behavior |
| Mobile navigation | **PASS** — Enter, Space, Escape, and focus return |
| Reduced motion | **PASS** — emulated `prefers-reduced-motion: reduce` |
| Forced colors | **PASS** — emulated `forced-colors: active` |
| No-JavaScript and blocked-JavaScript resilience | **PASS** — 18/18 copy sections remained visible |
| Approved content verification | **PASS** — 18/18 exact copy sections and exact metadata strings |
| Contrast verification | **PASS** — 27/27 text and non-text pairs |
| Source scan | **PASS** — no external URLs, API paths, credentials, provider references, auth UI, or public canonical/OG/Twitter metadata |
| Six-file source integrity | **PASS** — all six R03C3 hashes matched the baseline |
| 12 protected files | **PASS** — all hashes matched the baseline |
| Backup archive | **PASS** — `be1de600942d228e62a23106aedebbfd4056fe3e645d71c50ce5d61f07cee259` |

The actual 200% browser zoom result from R03C.3.2 remains preserved prior evidence. It was not
rerun in R03C.4, and this record does not claim a new R03C.4 execution.

Chrome and Edge are both Chromium-based. Their passing results do not establish Firefox, WebKit,
or independent-engine compatibility.

## E. Favicon decision

The owner decided:

> **OWNER APPROVED — DEFER UNREFERENCED assets/favicon.svg. NO SOURCE CHANGE AUTHORIZED.**

Accordingly:

- `brand/formyjob/local-preview/R03C3/assets/favicon.svg` remains in place, unchanged.
- The asset is not referenced by the current page.
- The Nu Html Checker finding is not fixed by this decision:
  `Attribute “aria-label” not allowed on element “svg” at this point.`
- No edit, correction, deletion, renaming, replacement, or integration is authorized.
- No claim is made that the asset is valid, conformant, rights-cleared, or production-ready.
- Any future handling requires separate explicit authorization and revalidation.

This deferral is an asset-level decision. It does not convert the SVG `FAIL` into a `PASS` and does
not close M-03.

## F. Explicitly unchanged gates

Option A does not change any of the following gates. They remain exactly as previously recorded:

| Gate | Status after this decision |
|---|---|
| M-03 asset rights/provenance | **OPEN** |
| Trademark/name clearance | **PENDING** |
| M-12 domain/hosting/DNS/TLS operational verification | **UNVERIFIED** |
| M-18 publication/release | **CLOSED — NOT AUTHORIZED** |
| Public deployment | **NOT AUTHORIZED** |

Option A is not publication approval, deployment approval, legal clearance, trademark clearance,
asset-rights approval, or production-readiness approval.

## G. Milestone verdict

**TECHNICAL QA COMPLETE WITH ACCEPTED LIMITATIONS — LOCAL MILESTONE ONLY.**

This verdict is an administrative and technical closure for the local milestone, based on the
evidence available in R03C.4 and the limitations the owner has explicitly accepted. It means:

- The locally executed checks that could be performed are documented, and their results are preserved.
- The owner accepts the documented residual validation gaps for this local milestone.
- The R03C.4 local milestone is closed under that acceptance.

It does **not** mean:

- that every browser, automated accessibility audit, and screen reader has been verified;
- that the page has received a comprehensive accessibility certification;
- that legal, asset-rights, or trademark clearance has been obtained;
- that the page is ready for production, deployment, or publication;
- that the Android application or backend for FormyJob is complete;
- that any previously `NOT TESTED`, `NOT RERUN`, or `FAIL` result has become `PASS`.

## H. Next phase boundary

R03C.4 is complete within the limits of this decision. No automatic authorization is granted for:

- R03C.5;
- R03C.6;
- R04 Android;
- R05 deployment or publication.

Any next phase must follow the approved roadmap and the applicable gate authorization. No next
phase was started as part of this documentation action.

## I. Integrity verification

A read-only integrity check was performed before creating this record. The baseline was the
R03C.4 evidence manifest and the verified R03C.4 document set.

| Check | Pre-write result |
|---|---|
| Six R03C3 source hashes | **PASS** — all six matched the baseline |
| 12 protected `website/` and `github-pages-release/` hashes | **PASS** — all 12 matched the baseline |
| Backup archive SHA-256 | **PASS** — `be1de600942d228e62a23106aedebbfd4056fe3e645d71c50ce5d61f07cee259` |
| 17 R03C4 evidence files | **PASS** — all hashes matched the evidence manifest |
| Original R03C4 QA report | **PASS — unchanged** — `a3e723ee165f09ce43ba27adaf2d2eaaabafee12b1f23670a4ef99d219ae3e48` |
| Remaining validation checklist | **PASS — unchanged** — `acd1ba13300314587cee9ee15ceba7039ed58c7675bc4cff0ab17ea87f4a0812` |
| Evidence manifest | **PASS — unchanged** — `1f802fbf7096e420a264d87559828c7ae5e71aa83facb41f0e3995fa6916c98f` |
| Screen-reader manual guide | **PASS — unchanged** — `10b0499b1ad9661039d8e1222d63dbbb41ceecf44b40932d7aa734c1f7862b94` |
| Gate status register | **PASS — unchanged** — `8b1cc2520e6e0ec21b29af25eedeb2b15368f0c267dcab18a972ea9453470f17` |
| R03C.3 implementation plan | **PASS — unchanged** — `e07c6f0c76058144525c527718dc9ec1aef8c63fdef5ce9126dea91688b4f89d` |
| Git branch | `main` |
| Git project commit history | **No commits** — `HEAD` is unborn |
| Staged files | **NONE** |
| Remotes | **NONE** |

A post-write recheck was performed after this document was created. The source, protected,
backup, evidence, and original-document hashes remained unchanged; the only new project file is
this record. The post-write result is reported in the phase implementation report. This document
cannot embed its own SHA-256; its hash is reported there.

Host-managed `refs/agents/...` checkpoint refs may exist from the agent harness. They are not
commits on `main`, are outside project history, and were not created by a project Git write in this
documentation phase.

## J. Relationship to prior records

The R03C.4 technical QA report remains **ACTION REQUIRED — VALIDATION REMAINS OPEN** as the
QA-time technical verdict. That report is not rewritten.

The remaining-validation checklist keeps its §4 decision request and §5 blank decision table as
the historical request. It is not rewritten.

The gate status register and R03C.3 implementation plan keep their R03C.4 QA-time entries,
including the earlier “owner acceptance — OPEN” status. This separate owner decision record is the
controlling record for the owner-acceptance decision and the local milestone disposition. It does
not change any test status, any other gate, or any earlier report.

## K. Evidence basis and references

Documents inspected:

- [`PHASE_R03C4_TECHNICAL_QA_CLOSURE_REPORT.md`](PHASE_R03C4_TECHNICAL_QA_CLOSURE_REPORT.md) — R03C.4 QA verdict, test results, limitations, and evidence hashes.
- [`PHASE_R03C4_REMAINING_VALIDATION_CHECKLIST.md`](PHASE_R03C4_REMAINING_VALIDATION_CHECKLIST.md) — decision request and exit criteria.
- [`PHASE_R03C4_EVIDENCE_MANIFEST.md`](PHASE_R03C4_EVIDENCE_MANIFEST.md) — 17-file evidence inventory and tool record.
- [`PHASE_R03C4_SCREEN_READER_MANUAL_GUIDE.md`](PHASE_R03C4_SCREEN_READER_MANUAL_GUIDE.md) — unexecuted manual screen-reader procedure.
- [`PHASE_R03C_2_6_GATE_STATUS.md`](PHASE_R03C_2_6_GATE_STATUS.md) — current gate register and additive R03C.4 entry.
- [`PHASE_R03C_3_IMPLEMENTATION_PLAN.md`](PHASE_R03C_3_IMPLEMENTATION_PLAN.md) — implementation plan and additive R03C.4 entry.
- [`local-preview/R03C3/R03C3_3_OWNER_VISUAL_APPROVAL_RECORD.md`](local-preview/R03C3/R03C3_3_OWNER_VISUAL_APPROVAL_RECORD.md) — preserved visual approval.
- [`local-preview/R03C3/R03C3_2_QA_VERIFICATION_REPORT.md`](local-preview/R03C3/R03C3_2_QA_VERIFICATION_REPORT.md) — preserved prior 200% zoom evidence.

Evidence root:

- `brand/formyjob/local-preview/R03C3/qa-evidence/R03C4/` — 17 unchanged evidence files.

The evidence manifest remains the authoritative inventory for the individual evidence-file hashes,
tool versions, commands, and test-to-evidence mapping.

## L. Record confirmation

| Field | Entry |
|---|---|
| Decision | **OPTION A — ACCEPT THE DOCUMENTED LIMITATIONS FOR THE LOCAL MILESTONE** |
| Favicon decision | **DEFER — NO SOURCE CHANGE AUTHORIZED** |
| Milestone verdict | **TECHNICAL QA COMPLETE WITH ACCEPTED LIMITATIONS — LOCAL MILESTONE ONLY** |
| Source modified by this record | **NO** |
| Publication/deployment authorized | **NO** |
| M-18 status | **CLOSED — NOT AUTHORIZED** |
| R03C.5 / R03C.6 / R04 / R05 started | **NO** |
| Recorded from | Explicit owner approval in the phase conversation |
| Separate signature | **None provided; not fabricated** |
