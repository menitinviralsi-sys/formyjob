# OWNER LOCAL INTEGRATION ACCEPTANCE

| Field | Value |
|---|---|
| Project | FormyJob |
| Phase | **R03C-CI — Canonical Website Local Integration** |
| Document type | Additive owner acceptance record |
| Acceptance date | 2026-12-08 |
| Decision source | Explicit owner statement in the phase conversation |
| Owner | Project owner — personal name not stated in the authorizing message |
| Target | `C:\Project\TUNTAS\website\` |
| Scope | **LOCAL CANONICAL WEBSITE FUNCTIONAL REVIEW ONLY** |
| Owner functional review | **ACCEPTED** |
| Owner visual review | **APPROVED — VISUAL PRESENTATION** — preserved from R03C.3.3 |
| Local milestone | **CLOSED — LOCAL ONLY** |
| Public website publication | **NOT AUTHORIZED** |
| Release mirror synchronization | **NOT AUTHORIZED** |
| M-18 | **CLOSED — NOT AUTHORIZED** |

This is a new, additive acceptance record. It does not modify, rewrite, or replace the R03C.4
technical QA report, the R03C.4 owner acceptance record, the R03C-CI implementation report, the
R03C-CI QA report, the evidence manifest, or any historical website report. Those documents remain
the historical record of their own execution and decisions.

## 1. Exact owner statement

The owner reviewed the canonical local FormyJob website at `C:\Project\TUNTAS\website\` and stated:

> Semua berfungsi dengan baik.

For readers who need an English working translation only, this means: “Everything functions well.”
The original Indonesian statement is the authoritative record. The translation is informational and
does not add scope.

## 2. Recorded decision

**OWNER ACCEPTED — CANONICAL LOCAL WEBSITE FUNCTIONAL REVIEW.**

The acceptance covers:

- The inspected functionality of the canonical local website.
- The existing approved visual presentation recorded as **OWNER APPROVED — VISUAL PRESENTATION**
  in R03C.3.3 and preserved by the R03C.4 owner acceptance record.

The owner did not supply a step-by-step test script, a per-feature checklist, a named browser list,
a device list, or individual pass/fail results in the authorizing message. No such procedure or result
is invented here.

## 3. What this acceptance does not mean

| Area | Status after this acceptance |
|---|---|
| Public website deployment | **NOT AUTHORIZED** |
| GitHub Pages publication | **NOT AUTHORIZED** |
| DNS ownership or DNS records | **UNVERIFIED** |
| TLS certificate issuance or renewal | **UNVERIFIED** |
| Automated accessibility tools, including axe | **NOT TESTED** |
| Lighthouse accessibility audit | **NOT TESTED** |
| Firefox compatibility | **NOT TESTED** |
| WebKit/Safari compatibility | **NOT TESTED** |
| Screen-reader verification | **NOT TESTED** |
| Trademark or name clearance | **PENDING** |
| Asset rights and provenance | **OPEN** — M-03 |
| Release mirror synchronization | **NOT AUTHORIZED** |
| GitHub commit, push, or repository publication | **NOT AUTHORIZED** — M-18 closed as not authorized |
| Android rebranding or R04 implementation | **NOT AUTHORIZED / NOT STARTED** |
| Backend, database, API, JWT, or role changes | **NOT AUTHORIZED** |
| Production readiness | **NOT CLAIMED** |

The owner accepted the documented limitations for the local milestone only. This record does not
convert any `NOT TESTED`, `NOT RERUN`, `BLOCKED`, or `FAIL` result into `PASS`.

## 4. Verified source baseline

The acceptance applies to the following exact files. All hashes were measured during this closure
and match the R03C-CI evidence manifest.

| File | Bytes | SHA-256 |
|---|---:|---|
| `website/index.html` | 9,683 | `2f845b4c29a73fed0902889faf13879e997a253f4eed097a2c8de1de3bdbf004` |
| `website/README.md` | 3,599 | `73a7ae0e60bd3da0dfaad6b28605666949e1b0162a79f440a68facb3c7fc8e85` |
| `website/assets/css/styles.css` | 8,262 | `238631fcbe3dcc9fe8cbd642e29d0b6fb36a8caec208bdb5c6da0bfa00af8105` |
| `website/assets/js/main.js` | 1,132 | `f4ed87c79e3f9efaa4761d29f1a1494b61aea3b3fd5bf7d4a9500a17c128bd52` |
| `website/assets/favicon.svg` | 706 | `90baa27776dfa45727ef81fe10a946eb1055d421fb220fd7978833fca595641b` |
| `website/assets/og-image.png` | 150,703 | `788a822624a2c59414e2bbbd0bc78011bba3c10668dcb7ac03c65635f4f79c6a` |

The three runtime files (`index.html`, `styles.css`, `main.js`) are byte-identical to the approved
R03C3 reference. The favicon and social image remain preserved legacy assets and are not referenced
by the page.

## 5. Evidence supporting the acceptance

| Evidence | Result |
|---|---|
| Canonical source hashes | **PASS** — all six match the manifest |
| Approved R03C3 reference | **PASS** — all six hashes match |
| R03C.4 formal HTML validation | **PASS** — Nu Html Checker returned `{"messages":[]}` for the byte-identical `index.html` |
| R03C.4 formal CSS validation | **PASS** — Nu Html Checker returned `{"messages":[]}` for the byte-identical `styles.css` |
| R03C-CI repeat formal validation | **BLOCKED** — missing Jetty AJAX class; not converted to PASS |
| R03C-CI Chrome and Edge QA | **PASS** — executed against the canonical directory |
| R03C-CI contrast verification | **PASS** — 27/27 measured pairs |
| R03C-CI content verification | **PASS** — 18/18 approved copy sections |
| QA evidence package | **PASS** — 20 evidence files across canonical and staging roots |
| Evidence manifest entries | **PASS** — 58/58 entries verified, zero mismatches |
| Phase backup archive | **PASS** — `c5365b3e574874a8577d5bbc9508423ceabd3da66d6620141324925ea79c2d23` |
| Pre-integration source in sealed archive | **PASS** — all six extracted files match the manifest |
| Protected release mirror | **PASS** — all six files retain their original TUNTAS hashes |
| Git state | **UNCHANGED** — branch `main`, no commits, no remotes, no staged files |

The formal HTML and CSS results are referenced, not re-executed. They are applicable to the
canonical runtime files only because the SHA-256 values are exactly equal. The later R03C-CI repeat
attempt is recorded separately as **BLOCKED**. The detailed reconciliation is in
[`R03C_CI_LOCAL_CLOSURE_RECORD.md`](./R03C_CI_LOCAL_CLOSURE_RECORD.md).

## 6. Accepted local limitations

The following limitations remain exactly as recorded in the R03C.4 and R03C-CI QA evidence. The
R03C.4 owner acceptance record accepted them for the local milestone; acceptance is not a test pass.

| Item | Preserved status |
|---|---|
| Formal SVG validation of unreferenced `assets/favicon.svg` | **FAIL — DEFERRED** |
| R03C-CI repeat formal HTML/CSS validation | **BLOCKED** |
| axe automated accessibility audit | **NOT TESTED** |
| Lighthouse accessibility audit | **NOT TESTED** |
| Firefox | **NOT TESTED** |
| WebKit/Safari | **NOT TESTED** |
| Screen-reader verification | **NOT TESTED** |
| Real physical mobile-device website audit | **NOT TESTED** |
| DNS, hosting, TLS, and publication verification | **NOT PERFORMED** |
| Trademark and asset-rights clearance | **PENDING / OPEN** |

Chrome and Edge are both Chromium-based. Their pass results do not establish compatibility with
Firefox, WebKit, or an independent browser engine.

## 7. Boundary of the recorded acceptance

This acceptance:

- Closes the R03C-CI local integration milestone together with the companion closure record.
- Preserves the earlier owner visual approval.
- Records the owner’s functional acceptance exactly within the scope of the statement supplied.
- Leaves the canonical website exactly as accepted.

This acceptance does not:

- Declare the public rebranding complete.
- Authorize publication, deployment, DNS, TLS, hosting, or release-mirror synchronization.
- Authorize a Git commit, push, pull, branch change, remote addition, or repository rename.
- Authorize any change to `website/` or `github-pages-release/`.
- Approve trademark, name availability, asset rights, or third-party licences.
- Authorize R04 Android implementation, M-10, or any later roadmap phase.
- Approve the M-10 separate-installation data policy.
- Change any backend, database, API, JWT, role, synchronization, Android, or provider
  configuration.

## 8. Integrity statement

- No `.env`, credential, token, secret, or provider configuration was read or modified.
- No website source file was modified during this acceptance action.
- No Android, Gradle, backend, database, Alembic, Room, API, or JWT file was modified.
- No release mirror or approved preview reference file was modified.
- No Git state was changed.
- No external host, publication surface, DNS record, TLS certificate, or provider resource was
  contacted or changed.
- No prior report was edited, replaced, or removed.

## 9. Record status

**OWNER ACCEPTED — CANONICAL LOCAL WEBSITE FUNCTIONAL REVIEW.**

**LOCAL MILESTONE: CLOSED — LOCAL ONLY.**

**PUBLIC WEBSITE PUBLICATION: NOT AUTHORIZED.**
