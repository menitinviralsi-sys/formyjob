# PHASE R03C-CI — Implementation Report

| Field | Value |
|---|---|
| Project | FormyJob |
| Phase | **R03C-CI — Canonical Website Local Integration** |
| Report date | 2026-12-08 (UTC) |
| Authorization | **APPROVED — OPTION A**, local source implementation only |
| Implementation verdict | **LOCAL CANONICAL SOURCE INTEGRATION COMPLETE — OWNER REVIEW REQUIRED** |
| QA verdict | **LOCAL QA PASS — FORMAL HTML/CSS VALIDATION BLOCKED** |
| Canonical source | `C:\Project\TUNTAS\website` |
| Approval reference | `C:\Project\TUNTAS\brand\formyjob\local-preview\R03C3` |
| Publication | **NOT AUTHORIZED / NOT PERFORMED** |
| Git writes | **NOT AUTHORIZED / NOT PERFORMED** |

## 1. Verdict and completion conditions

| # | Completion condition | Status |
|---:|---|---|
| 1 | Exact approved FormyJob page present in `website/` | **PASS** — byte-identical approved HTML |
| 2 | All required content preserved | **PASS** — 18 sections, exact title, tagline, descriptions, navigation |
| 3 | Local QA executed and documented truthfully | **PASS** — content, browser, contrast, integrity; formal validation **BLOCKED** |
| 4 | Protected release mirror unchanged | **PASS** — all six files at original hashes |
| 5 | Backup and integrity hashes verified | **PASS** — archive and extracted files |
| 6 | No unauthorized operation occurred | **PASS** — no Git, publication, host, or out-of-scope source operation |
| 7 | Owner review package complete | **PASS** — this report plus authorization, QA, and evidence manifest |

**Verdict: LOCAL CANONICAL SOURCE INTEGRATION COMPLETE — OWNER REVIEW REQUIRED.**

This verdict covers the local canonical source only. It does not authorize or imply publication,
deployment, mirror synchronization, or public trademark use.

## 2. Authorization used

The owner approved OPTION A with the instruction:

> Proceed with the new R03C-CI phase to integrate the approved FormyJob landing page into the
> canonical `website/` source locally.

The authorization was limited to local source integration and explicitly excluded modification of
`github-pages-release/`, Git commits/pushes, publication/deployment, DNS/TLS/Pages/hosting/provider
changes, unresolved production assets, trademark claims, redesign, and Android/backend/database
changes. The full record is in
[`OWNER_AUTHORIZATION_RECORD.md`](OWNER_AUTHORIZATION_RECORD.md).

## 3. Files changed

Only the four authorized files were changed.

| File | Before bytes | Before SHA-256 | After bytes | After SHA-256 |
|---|---:|---|---:|---|
| `website/index.html` | 36,253 | `3c9e42284e393653c47db6917aeeafa9dd92a1cc8adec2c6b7a4cf59f4d148f4` | 9,683 | `2f845b4c29a73fed0902889faf13879e997a253f4eed097a2c8de1de3bdbf004` |
| `website/README.md` | 6,382 | `6dfd21c3d6cd735777fbe08d4a291a47ff4e30acc7a5928c3e8496ed1011a856` | 3,599 | `73a7ae0e60bd3da0dfaad6b28605666949e1b0162a79f440a68facb3c7fc8e85` |
| `website/assets/css/styles.css` | 51,130 | `f1431fd8d9f69392f999bfa4861f76ca91d7e5ff40bb6f1092764c52c544d000` | 8,262 | `238631fcbe3dcc9fe8cbd642e29d0b6fb36a8caec208bdb5c6da0bfa00af8105` |
| `website/assets/js/main.js` | 6,383 | `0475b005c942afee744ad8e70c4f5e7f8b63aa14003c64c908fcdf8851446491` | 1,132 | `f4ed87c79e3f9efaa4761d29f1a1494b61aea3b3fd5bf7d4a9500a17c128bd52` |

### 3.1 Files preserved unchanged

| File | Bytes | SHA-256 |
|---|---:|---|
| `website/assets/favicon.svg` | 706 | `90baa27776dfa45727ef81fe10a946eb1055d421fb220fd7978833fca595641b` |
| `website/assets/og-image.png` | 150,703 | `788a822624a2c59414e2bbbd0bc78011bba3c10668dcb7ac03c65635f4f79c6a` |

Both legacy assets remain byte-identical and are referenced by nothing in the new page.

## 4. Backup and restore evidence

### 4.1 Historical backup verified

| Item | Value |
|---|---|
| Path | `C:\Project\TUNTAS-backups\R03C-pre-implementation\R03C-pre-implementation.zip` |
| Bytes | 340,779 |
| SHA-256 | `be1de600942d228e62a23106aedebbfd4056fe3e645d71c50ce5d61f07cee259` |
| Result | **PASS** — preserved, not overwritten |

### 4.2 Phase-specific backup created

| Item | Value |
|---|---|
| Path | `C:\Project\TUNTAS-backups\R03C-CI-pre-implementation\R03C-CI-pre-implementation.zip` |
| Bytes | 172,121 |
| SHA-256 | `c5365b3e574874a8577d5bbc9508423ceabd3da66d6620141324925ea79c2d23` |
| Contents | Six pre-implementation website files, `PRE_IMPLEMENTATION_HASHES.txt`, `RESTORE_INSTRUCTIONS.md` |
| Extraction verification | Extracted to `%TEMP%\R03C-CI-backup-verify-20261208T151214Z`; all six hashes and sizes matched |
| Result | **PASS** |

Pre-backup hashes recorded in the manifest:

| File | SHA-256 |
|---|---|
| `index.html` | `3c9e42284e393653c47db6917aeeafa9dd92a1cc8adec2c6b7a4cf59f4d148f4` |
| `README.md` | `6dfd21c3d6cd735777fbe08d4a291a47ff4e30acc7a5928c3e8496ed1011a856` |
| `assets/favicon.svg` | `90baa27776dfa45727ef81fe10a946eb1055d421fb220fd7978833fca595641b` |
| `assets/og-image.png` | `788a822624a2c59414e2bbbd0bc78011bba3c10668dcb7ac03c65635f4f79c6a` |
| `assets/css/styles.css` | `f1431fd8d9f69392f999bfa4861f76ca91d7e5ff40bb6f1092764c52c544d000` |
| `assets/js/main.js` | `0475b005c942afee744ad8e70c4f5e7f8b63aa14003c64c908fcdf8851446491` |

Restore procedure: reconstruct the six files under `website/` from `files\` using the manifest, then
recompute the hashes above. The historical backup must not be removed or overwritten.

## 5. Implementation sequence performed

1. **Preflight integrity gate — PASS.** Git state inspected; decision-package hashes, canonical
   baseline hashes, approved-reference hashes, and the historical backup hash all matched.
2. **Phase-specific backup — PASS.** Created, archived, extracted, and hash-verified.
3. **Isolated staging — PASS.** HTML/CSS/JS copied to `%TEMP%\R03C-CI-staging`; content and browser
   QA passed before touching canonical files.
4. **Canonical integration — PASS.** The three approved runtime files copied byte-for-byte;
   `website/README.md` rewritten under the authorized scope.
5. **Canonical content and hash verification — PASS.**
6. **Canonical local preview and browser QA — PASS.** Loopback-only server on port 8765; Chrome and
   Edge; server stopped and listener confirmed closed.
7. **Canonical contrast and integrity verification — PASS** (formal validation blocked).
8. **Owner review package — PASS.** Four additive documents and retained QA evidence created.
9. **Stop.** No release, mirror, or Git action was taken.

## 6. Content validation results

| # | Requirement | Result |
|---:|---|---|
| 1 | Exact M-20 title | **PASS** |
| 2 | Exact M-04 tagline, English retained | **PASS** |
| 3 | Exact 179-character product description | **PASS** |
| 4 | Exact 111-character SEO description | **PASS** |
| 5 | 18 numbered copy sections | **PASS** |
| 6 | Approved section order and headings | **PASS** |
| 7 | Revised Offline-first paragraph | **PASS** |
| 8 | Six exact navigation mappings | **PASS** |
| 9 | All fragment targets resolve | **PASS** |
| 10 | No duplicate IDs | **PASS** — 25 IDs |
| 11 | One `h1`, no skipped heading levels | **PASS** |
| 12 | Local CSS/JS resources resolve | **PASS** |
| 13 | No external runtime dependencies | **PASS** |
| 14 | No old TUNTAS branding in visible content | **PASS** |
| 15 | No favicon/Open Graph metadata to legacy assets | **PASS** |
| 16 | No canonical URL, `og:url`, `og:image`, Twitter image, or host claim | **PASS** |
| 17 | No unapproved copy or commercial claims | **PASS** — byte-identical to approved reference |
| 18 | Static preview disclaimer present | **PASS** |

The canonical HTML, CSS, and JavaScript hashes equal the approved R03C3 reference hashes exactly.
The complete section register and navigation mapping are in
[`PHASE_R03C_CI_QA_REPORT.md`](PHASE_R03C_CI_QA_REPORT.md).

## 7. Browser and accessibility evidence

| Area | Result |
|---|---|
| Chrome 158.0.8127.108 — 10 widths from 320 to 1920 px | **PASS** — no horizontal overflow |
| Edge 158.0.4370.61 — same 10 widths | **PASS** — no horizontal overflow |
| Desktop 1280 × 800 and mobile 390 × 844 | **PASS** — screenshots retained |
| Mobile navigation open/close, Enter/Space/Escape, focus return | **PASS** |
| Skip link, forward/reverse keyboard order | **PASS** |
| Reduced motion, forced colors | **PASS** |
| JavaScript disabled, `main.js` blocked, simulated initialization failure | **PASS** — content and navigation remain available |
| Contrast, 27 measured pairs | **PASS** — minimum 5.04:1 |
| Formal HTML/CSS validation | **BLOCKED** — missing local Jetty AJAX dependency |
| axe, Lighthouse, Firefox, WebKit, screen reader | **NOT TESTED** |

Evidence files and hashes are listed in
[`PHASE_R03C_CI_EVIDENCE_MANIFEST.md`](PHASE_R03C_CI_EVIDENCE_MANIFEST.md).

## 8. Excluded assets and metadata

| Item | Treatment |
|---|---|
| D1/D2 logo and symbol candidates | Excluded; text-only `FormyJob` wordmark used |
| Legacy `website/assets/favicon.svg` | Preserved byte-for-byte; unreferenced; not validated as a FormyJob asset |
| Legacy `website/assets/og-image.png` | Preserved byte-for-byte; unreferenced |
| Candidate B — Dark Flow | Owner selected, not production authorized; not copied or used |
| New web icons / Apple touch icons | Not created |
| PWA manifest / service worker | Not created |
| Sitemap / CNAME / robots policy | Not created |
| Unapproved fonts / font packages | Not added; system font stack only |
| Social/Open Graph images | Not added |
| Canonical URL / `og:url` / `og:image` / Twitter image | Not added |
| API endpoints or host-availability claims | Not added |

## 9. Protected-surface verification

| Surface | Result |
|---|---|
| `github-pages-release/index.html` | **UNCHANGED** — `3c9e4228…d148f4` |
| `github-pages-release/assets/css/styles.css` | **UNCHANGED** — `f1431fd8…44d000` |
| `github-pages-release/assets/js/main.js` | **UNCHANGED** — `0475b005…446491` |
| `github-pages-release/assets/favicon.svg` | **UNCHANGED** — `90baa277…95641b` |
| `github-pages-release/assets/og-image.png` | **UNCHANGED** — `788a8226…f79c6a` |
| `github-pages-release/PUBLISH_TO_GITHUB.md` | **UNCHANGED** — `fe4f95b2…7951ea` |
| Approved preview reference (six files) | **UNCHANGED** — all hashes match |
| Seven original decision documents | **UNCHANGED** — all hashes match |
| Historical R03A–R03C.4 reports | **UNCHANGED** — no modification detected |
| Android / Gradle / backend / database | **UNCHANGED** — no out-of-scope file modified |
| No modification outside `website/` and phase evidence after backup cutoff | **CONFIRMED** |
| Phase listeners closed | **CONFIRMED** — ports 8765, 9333, 9334 free |
| `.env`, credentials, secrets | **NOT READ, NOT MODIFIED** |

## 10. Current open gates

| Gate | Status | Meaning |
|---|---|---|
| M-03 asset rights/provenance | **OPEN** | Logo/asset rights evidence remains unresolved |
| Trademark/name clearance | **PENDING** | D2 acceptance is local-only; no public rights granted |
| D5 social image production | **NOT PRODUCTION AUTHORIZED** | Candidate B remains selected only |
| Favicon | **FAIL — DEFERRED** | No production favicon authorized; legacy file preserved unreferenced |
| M-10 | **PENDING** | Remains open in the gate register |
| M-12 | **UNVERIFIED** | Host/domain operation remains unverified |
| M-18 release-mirror synchronization | **CLOSED — NOT AUTHORIZED** | Mirror must remain untouched |

Publication and Git writes are **NOT AUTHORIZED**. R04 and R05 were not started.

## 11. Deviations and unresolved issues

1. **Formal HTML/CSS validation could not be executed.** The already-installed Nu Html Checker fails
   before document validation because `org/eclipse/jetty/util/ajax/JSON` is absent, and no
   `jetty-util-ajax` jar exists in the installed NetBeans, Android Studio, Gradle, or Maven
   locations. No dependency was downloaded or installed. Status: **BLOCKED**.
2. **No automated axe/Lighthouse, Firefox, WebKit, or screen-reader run.** These tools were not
   available in the authorized local toolset. Status: **NOT TESTED**.
3. No other deviation from the authorized scope was identified.

## 12. Operations not performed

- No publication, deployment, hosting, or public serving.
- No modification, synchronization, or rebuild of `github-pages-release/`.
- No Git staging, commit, push, pull, remote change, merge, or reset.
- No DNS, TLS, GitHub Pages, Render, Supabase, or Resend change.
- No Android, Gradle, backend, database, Alembic, Room, API-contract, or JWT change.
- No modification of the legacy `app/` project.
- No credential, secret, token, or environment-file access or creation.
- No production asset, web icon, PWA asset, sitemap, CNAME, robots file, or social image added.
- No dependency, package, browser, validator, or extension downloaded or installed.
- No R04 or R05 work started.
- No M-18 mirror synchronization.

## 13. Git state

| Item | State |
|---|---|
| Branch | `main` |
| Commits | None — repository still has no commits |
| Remotes | None |
| Staged changes | None |
| Project files | Untracked, as before the phase |
| Git operations performed | **NONE** |

The working tree contains the intended local source changes; no commit, remote, branch, or staging
operation was created.

## 14. Publication and deployment state

| Surface | State |
|---|---|
| `https://formyjob.my.id/` | Selected intended landing host; **NOT operationally verified** |
| `https://api.formyjob.my.id/` | Separately planned API host; **NOT configured by this phase** |
| `app.formyjob.my.id` | Reserved/unused for this landing-page scope |
| Canonical FormyJob page | Present locally in `website/`; **NOT published** |
| Release mirror | Unchanged; **NOT synchronized** |
| DNS / TLS / Pages / hosting / providers | **NOT CHANGED** |

## 15. Required owner review

The owner is asked to review:

1. This report, the authorization record, the QA report, and the evidence manifest.
2. The canonical local preview of `website/` if desired, using a loopback-only server.
3. The blocked formal-validation status and the unexecuted automated accessibility tools.
4. The open gates M-03, trademark, D5, favicon, M-10, M-12, and M-18 before any later publication
   decision.

No further action beyond this owner review is authorized by R03C-CI.

**Final status: LOCAL CANONICAL SOURCE INTEGRATION COMPLETE — OWNER REVIEW REQUIRED.**
