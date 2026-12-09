# R03C-CI — Local Closure Record

| Field | Value |
|---|---|
| Project | FormyJob |
| Phase | **R03C-CI — Canonical Website Local Integration** |
| Document type | Additive local closure and validation reconciliation record |
| Closure date | 2026-12-08 |
| Closure scope | **LOCAL MILESTONE ONLY** |
| Target | `C:\Project\TUNTAS\website\` |
| Owner functional review | **ACCEPTED** — see [`OWNER_LOCAL_INTEGRATION_ACCEPTANCE.md`](./OWNER_LOCAL_INTEGRATION_ACCEPTANCE.md) |
| Owner visual review | **APPROVED — VISUAL PRESENTATION** — preserved |
| Canonical website local integration | **COMPLETE** |
| Public website publication | **NOT AUTHORIZED** |
| Release mirror synchronization | **NOT AUTHORIZED** |
| M-18 | **CLOSED — NOT AUTHORIZED** |

This record closes the R03C-CI local milestone. It is additive and does not rewrite the R03C-CI
implementation report, QA report, evidence manifest, owner authorization record, or any R03C.4
document.

## 1. Closure basis

The local milestone is closed on the following basis:

1. The canonical website files match the approved R03C3 implementation byte-for-byte.
2. The owner explicitly accepted the local website functionality.
3. The owner had already approved the visual presentation.
4. The executed browser, content, JavaScript, contrast, and integrity checks passed.
5. The remaining validation gaps are documented and were accepted for the local milestone only.
6. The protected release mirror and legacy assets remain unchanged.
7. No publication, deployment, DNS, TLS, hosting, or Git operation was performed.

The owner statement is recorded exactly as:

> Semua berfungsi dengan baik.

## 2. Canonical source baseline

| File | Bytes | SHA-256 | Result |
|---|---:|---|---|
| `website/index.html` | 9,683 | `2f845b4c29a73fed0902889faf13879e997a253f4eed097a2c8de1de3bdbf004` | **MATCH** |
| `website/README.md` | 3,599 | `73a7ae0e60bd3da0dfaad6b28605666949e1b0162a79f440a68facb3c7fc8e85` | **MATCH** |
| `website/assets/css/styles.css` | 8,262 | `238631fcbe3dcc9fe8cbd642e29d0b6fb36a8caec208bdb5c6da0bfa00af8105` | **MATCH** |
| `website/assets/js/main.js` | 1,132 | `f4ed87c79e3f9efaa4761d29f1a1494b61aea3b3fd5bf7d4a9500a17c128bd52` | **MATCH** |
| `website/assets/favicon.svg` | 706 | `90baa27776dfa45727ef81fe10a946eb1055d421fb220fd7978833fca595641b` | **MATCH** |
| `website/assets/og-image.png` | 150,703 | `788a822624a2c59414e2bbbd0bc78011bba3c10668dcb7ac03c65635f4f79c6a` | **MATCH** |

The three runtime files are byte-identical to the approved
`brand/formyjob/local-preview/R03C3/` reference. The favicon and social image are preserved legacy
assets. The page references neither asset.

## 3. Evidence and backup verification

| Check | Result |
|---|---|
| Evidence manifest sections checked | **9 of 9** |
| Manifest entries verified | **58 of 58** |
| QA evidence files | **20 of 20** — 11 canonical and 9 staging |
| Canonical website files | **6 of 6** |
| Pre-integration website files | **6 of 6** — extracted from the sealed phase archive |
| Approved R03C3 reference files | **6 of 6** |
| Original decision documents | **7 of 7** |
| Protected release mirror files | **6 of 6** |
| Owner-review documents | **3 of 3** |
| Phase backup archive | **MATCH** — `c5365b3e574874a8577d5bbc9508423ceabd3da66d6620141324925ea79c2d23` |
| Historical R03C backup archive | **MATCH** — `be1de600942d228e62a23106aedebbfd4056fe3e645d71c50ce5d61f07cee259` |
| Backup restore instructions | **MATCH** — `b79c3f2becbaf76a94cce75fdccbe8bf918c2b11e805293df20c92ef48055c49` |
| Pre-implementation hash record | **MATCH** — `568399d5b70b26c6bc93f14af60c24ebe6da3d2788ff64423519e44b213d3144` |
| Hash mismatches | **0** |

The sealed phase archive contains `files/index.html`, `files/README.md`,
`files/assets/css/styles.css`, `files/assets/js/main.js`, `files/assets/favicon.svg`, and
`files/assets/og-image.png`. Each extracted file matches the pre-implementation values recorded in
the manifest.

## 4. Validation reconciliation

The distinction below is mandatory. A previous pass is not relabeled as a new execution, and a
blocked or unexecuted check is never converted into a pass.

| Validation item | Actual status | Basis |
|---|---|---|
| Formal HTML conformance of current `index.html` | **PASS — REFERENCED** | R03C.4 Nu Html Checker returned `{"messages":[]}` for the byte-identical R03C3 `index.html` |
| Formal CSS validation of current `styles.css` | **PASS — REFERENCED** | R03C.4 Nu Html Checker returned `{"messages":[]}` for the byte-identical R03C3 `styles.css` |
| Formal HTML/CSS repeat during R03C-CI | **BLOCKED** | Nu Html Checker failed to initialize with `NoClassDefFoundError: org/eclipse/jetty/util/ajax/JSON`; no dependency was installed |
| Formal SVG validation of unreferenced `favicon.svg` | **FAIL — DEFERRED** | One `aria-label` error; the page does not reference the asset; owner deferred it without source change |
| Content verification | **PASS** | 18/18 approved copy sections, exact title, tagline, descriptions, navigation, and revised Offline-first paragraph |
| JavaScript syntax | **PASS** | `node --check` exited 0 |
| Chrome functional QA | **PASS** | Chrome `158.0.8127.108` against the canonical directory |
| Microsoft Edge functional QA | **PASS** | Edge `158.0.4370.61`; Chromium-based, not an independent engine |
| Responsive layout | **PASS** | Ten widths from 320 to 1920 px; no horizontal overflow |
| Keyboard, skip link, and mobile menu | **PASS** | Enter, Space, Escape, focus return, forward and reverse tab order |
| Reduced motion and forced colors | **PASS** | Emulated preference checks |
| No-JavaScript and blocked-JavaScript resilience | **PASS** | 18/18 copy sections remained visible |
| Contrast verification | **PASS** | 27/27 measured pairs; lowest normal-text ratio `5.04:1` |
| axe automated accessibility audit | **NOT TESTED** | Tool not part of the authorized installed set |
| Lighthouse accessibility audit | **NOT TESTED** | Tool not part of the authorized installed set |
| Firefox | **NOT TESTED** | Not installed |
| WebKit/Safari | **NOT TESTED** | No engine available |
| Screen-reader verification | **NOT TESTED** | No audio-verified screen-reader execution |
| Real physical mobile-device website audit | **NOT TESTED** | No device execution in R03C-CI |
| DNS, hosting, TLS, and publication | **NOT PERFORMED** | Not authorized |

The R03C.4 formal pass is applicable only because the current runtime files have exactly equal
SHA-256 values. It remains R03C.4 evidence, not a new R03C-CI execution. The R03C-CI repeat attempt
remains **BLOCKED** in the evidence file
`qa-evidence/R03C-CI/canonical/formal-validation-attempt.txt`.

## 5. Protected mirror and excluded assets

| Item | Status |
|---|---|
| `github-pages-release/index.html` | **UNCHANGED** — `3c9e42284e393653c47db6917aeeafa9dd92a1cc8adec2c6b7a4cf59f4d148f4` |
| `github-pages-release/assets/css/styles.css` | **UNCHANGED** — `f1431fd8d9f69392f999bfa4861f76ca91d7e5ff40bb6f1092764c52c544d000` |
| `github-pages-release/assets/js/main.js` | **UNCHANGED** — `0475b005c942afee744ad8e70c4f5e7f8b63aa14003c64c908fcdf8851446491` |
| `github-pages-release/assets/favicon.svg` | **UNCHANGED** — `90baa27776dfa45727ef81fe10a946eb1055d421fb220fd7978833fca595641b` |
| `github-pages-release/assets/og-image.png` | **UNCHANGED** — `788a822624a2c59414e2bbbd0bc78011bba3c10668dcb7ac03c65635f4f79c6a` |
| `github-pages-release/PUBLISH_TO_GITHUB.md` | **UNCHANGED** — `fe4f95b26a0c5cc4482c87794af6d6e17c7728ce3af57d3b0814411357951eaa` |
| Legacy `website/assets/favicon.svg` | **PRESERVED, UNREFERENCED** |
| Legacy `website/assets/og-image.png` | **PRESERVED, UNREFERENCED** |

The release mirror still represents the original TUNTAS release, not the canonical FormyJob local
website. No mirror synchronization occurred.

## 6. Local milestone status

| Area | Status |
|---|---|
| R03C local brand implementation | **COMPLETE** |
| Canonical website local integration | **COMPLETE** |
| Owner visual review | **APPROVED** |
| Owner functional review | **ACCEPTED** |
| Local milestone | **CLOSED** |
| Public website publication | **NOT AUTHORIZED** |
| Release mirror synchronization | **NOT AUTHORIZED** |
| Trademark | **PENDING** |
| Asset rights/provenance | **OPEN** |
| DNS/hosting/TLS | **UNVERIFIED** |
| M-18 | **CLOSED — NOT AUTHORIZED** |

## 7. Operations not performed

- No website source file was edited during this closure.
- No release mirror file was synchronized or edited.
- No public deployment, GitHub Pages publication, or hosting change was made.
- No DNS record, domain, or TLS certificate was changed or verified.
- No GitHub commit, push, pull, branch change, remote addition, or repository rename was made.
- No Git staging area change was made.
- No Android source, Gradle, manifest, package, namespace, label, Room version, migration, or test
  file was modified.
- No build or Android test was run.
- No backend, PostgreSQL, Supabase, Alembic, API, JWT, role, or synchronization behavior was
  changed.
- No `.env`, credential, token, secret, or provider configuration was read or modified.
- No dependency, validator, browser, package, or tool was downloaded or installed.
- No prior report or evidence file was deleted, rewritten, or replaced.

## 8. Preserved prior records

The following records remain in place and unchanged:

- `PHASE_R03C_CI_IMPLEMENTATION_REPORT.md`
- `PHASE_R03C_CI_QA_REPORT.md`
- `PHASE_R03C_CI_EVIDENCE_MANIFEST.md`
- `OWNER_AUTHORIZATION_RECORD.md`
- `IMPLEMENTATION_REPORT.md`
- `CANONICAL_INTEGRATION_DECISION.md`
- `CHANGE_CONTROL_PROPOSAL.md`
- `DEPENDENCY_AND_GATE_MATRIX.md`
- `OWNER_APPROVAL_CHECKLIST.md`
- `PROPOSED_PHASE_CHARTER.md`
- `brand/formyjob/PHASE_R03C4_TECHNICAL_QA_CLOSURE_REPORT.md`
- `brand/formyjob/PHASE_R03C4_OWNER_ACCEPTANCE_AND_MILESTONE_CLOSURE.md`
- All original QA evidence under `qa-evidence/R03C-CI/`

## 9. Closure verdict

**R03C-CI LOCAL CLOSURE — COMPLETE.**

This verdict is limited to the local milestone. It does not declare the public rebranding complete,
does not authorize publication or deployment, and does not change any open release gate. The current
gate register is in [`R03C_CI_CURRENT_GATE_STATUS.md`](./R03C_CI_CURRENT_GATE_STATUS.md). The phase
report is in [`R03C_CI_CLOSURE_REPORT.md`](./R03C_CI_CLOSURE_REPORT.md).
