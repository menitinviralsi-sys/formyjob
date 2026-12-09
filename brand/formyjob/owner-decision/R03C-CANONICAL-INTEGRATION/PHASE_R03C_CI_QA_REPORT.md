# PHASE R03C-CI — QA Report

| Field | Value |
|---|---|
| Project | FormyJob |
| Phase | **R03C-CI — Canonical Website Local Integration** |
| QA date | 2026-12-08 (UTC) |
| Target | `C:\Project\TUNTAS\website` |
| Preview | `http://127.0.0.1:8765/` — loopback only |
| QA verdict | **LOCAL QA PASS — FORMAL HTML/CSS VALIDATION BLOCKED** |
| Publication | **NOT AUTHORIZED / NOT PERFORMED** |
| Evidence root | `brand/formyjob/owner-decision/R03C-CANONICAL-INTEGRATION/qa-evidence/R03C-CI/` |

## 1. Environment and method

| Tool | Version / role |
|---|---|
| Windows | Microsoft Windows NT 10.0.26300.0 |
| Python | 3.13.17 — loopback static server and content/contrast checks |
| Node.js | 24.21.0 — JavaScript syntax check and Chrome DevTools Protocol harness |
| Chrome | 158.0.8127.108 — real headless browser |
| Edge | 158.0.4370.61 — real headless browser |
| Nu Html Checker | NetBeans 21 `validator.jar` — **attempted, blocked** (see §4) |

No tool, browser, package, validator, or extension was downloaded or installed. All servers were
bound exclusively to `127.0.0.1`. The static server and CDP listeners were closed after QA; a final
check found no listener on ports 8765, 9333, or 9334.

The same checks were run first against an isolated staging copy
(`%TEMP%\R03C-CI-staging`) and then against the canonical `website/` directory. The results below
are the canonical results; staging evidence is retained separately.

## 2. Content validation

| # | Check | Expected | Result |
|---:|---|---|---|
| 1 | HTML title (M-20) | `FormyJob: Platform Pengelolaan Pekerjaan dan Proyek` | **PASS** — exact |
| 2 | Tagline (M-04) | `Organize Work. Move Forward Together.` | **PASS** — exact, English retained; 2 occurrences (hero and footer) |
| 3 | Product description | Exact approved string, 179 characters | **PASS** — exact and 179 characters |
| 4 | SEO description | Exact approved string, 111 characters | **PASS** — exact meta description and 111 characters |
| 5 | Copy section count | 18 sections numbered 1–18 | **PASS** — 18 unique numbers |
| 6 | Section order and content | Approved order and headings | **PASS** — see table below |
| 7 | Revised Offline-first paragraph | Exact approved revision | **PASS** — exact match verified |
| 8 | Navigation mapping | Six exact label/target pairs | **PASS** — see §2.2 |
| 9 | Fragment targets | Every `#` link resolves | **PASS** |
| 10 | Duplicate IDs | None | **PASS** — 25 IDs, no duplicates |
| 11 | Heading hierarchy | One `h1`, no skipped levels | **PASS** — one `h1`; subsequent headings are `h2` |
| 12 | Local resource paths | `assets/css/styles.css`, `assets/js/main.js` resolve | **PASS** |
| 13 | External runtime dependencies | None | **PASS** — no external URLs, imports, or fetches |
| 14 | Old TUNTAS branding | Absent from visible FormyJob content | **PASS** |
| 15 | Favicon / Open Graph metadata | No reference to legacy assets | **PASS** — zero icon links; no `og:*` or Twitter image |
| 16 | Absolute host metadata | No canonical URL, `og:url`, or availability claim | **PASS** |
| 17 | Unapproved copy / claims | None introduced | **PASS** — canonical HTML is byte-identical to the approved R03C3 reference |
| 18 | Static preview disclaimer | Present | **PASS** |

The canonical `index.html`, `styles.css`, and `main.js` are byte-for-byte identical to the approved
`brand/formyjob/local-preview/R03C3/` reference, so no copy or visual redesign was introduced.

### 2.1 Approved 18-section register

| # | Element | Heading / role |
|---:|---|---|
| 1 | Navigation | `Navigasi utama` — six links |
| 2 | Hero | `Organize Work. Move Forward Together.` |
| 3 | Product | `Pekerjaan, proyek, tugas, dan tindak lanjut dalam satu alur terorganisasi` |
| 4 | Problems | `Menjaga konteks pekerjaan tetap jelas` |
| 5 | Workflow | `Dari Pekerjaan ke langkah berikutnya` |
| 6 | Personal workspace | `Ruang kerja pribadi` |
| 7 | Team workspace | `Ruang kerja tim` |
| 8 | Matter | `Kelola Pekerjaan sebagai konteks utama` |
| 9 | Task | `Uraikan Pekerjaan menjadi Tugas` |
| 10 | Follow-up | `Catat Tindak Lanjut` |
| 11 | Offline-first | `Tetap menata pekerjaan saat koneksi terbatas` |
| 12 | Synchronization | `Sinkronisasi dengan pemeriksaan akses dan revisi` |
| 13 | How it works | `Alur kerja yang saling terhubung` |
| 14 | Audience | `Untuk individu dan tim` |
| 15 | Development status | `FormyJob masih dikembangkan` |
| 16 | Principles | `Prinsip dalam pengembangan` |
| 17 | Closing | `Kenali langkah berikutnya` |
| 18 | Footer | `FormyJob` |

### 2.2 Navigation mapping

| Label | Target | Result |
|---|---|---|
| Beranda | `#beranda` | **PASS** |
| Pekerjaan | `#pekerjaan` | **PASS** |
| Ruang Kerja | `#ruang-kerja` | **PASS** |
| Cara Kerja | `#cara-kerja` | **PASS** |
| Prinsip | `#prinsip` | **PASS** |
| Status Pengembangan | `#status` | **PASS** |

### 2.3 Revised Offline-first paragraph

> Offline-first (pendekatan yang mengutamakan penyimpanan dan pengelolaan data secara lokal) sedang
> dikembangkan. Tujuannya adalah menjaga perubahan lokal tetap tercatat untuk proses sinkronisasi;
> pengujian menyeluruh masih dalam verifikasi.

Verified as an exact match in the canonical page.

## 3. JavaScript and resource checks

| Check | Method | Result |
|---|---|---|
| JavaScript syntax | `node --check website/assets/js/main.js` | **PASS** — exit code 0 |
| Local CSS/JS references | Content parser + browser load | **PASS** |
| External runtime dependency | Static scan of HTML/CSS/JS | **PASS** — none |
| Old branding tokens | Static scan | **PASS** — none |
| Forbidden metadata | Static scan | **PASS** — no favicon link, `og:*`, Twitter image, or canonical URL |
| Absolute host references | Static scan | **PASS** — none |

## 4. Formal HTML/CSS validation — BLOCKED

| Attempt | Result |
|---|---|
| Nu Html Checker (`nu.validator.client.SimpleCommandLineValidator`) with an existing NetBeans 21 + Android Studio classpath | **BLOCKED** — `NoClassDefFoundError: org/eclipse/jetty/util/ajax/JSON` |
| Search for `jetty-util-ajax*.jar` in `Program Files`, `Program Files (x86)`, `.gradle`, `.m2` | **NOT FOUND** |
| Download or install the missing dependency | **NOT PERFORMED — NOT AUTHORIZED** |

The failure occurs while initializing the language-detection checker, before any document is
validated. The full attempt log is retained at
`qa-evidence/R03C-CI/canonical/formal-validation-attempt.txt`. Formal HTML conformance and formal
CSS validation are therefore reported as **BLOCKED**, not PASS and not FAIL. The prior R03C.4
validation result remains historical evidence for the identical approved reference; it is not
claimed here as a new canonical run.

## 5. Browser QA

Real Chrome and Edge were driven through the DevTools Protocol against the canonical `website/`
directory. Both browsers produced identical results.

### 5.1 Responsive layout

| Width (px) | Horizontal overflow | Body content sections visible | Navigation mode |
|---:|---|---:|---|
| 320 | None | 17 of 18 | Toggle (collapsed) |
| 360 | None | 17 of 18 | Toggle (collapsed) |
| 390 | None | 17 of 18 | Toggle (collapsed) |
| 414 | None | 17 of 18 | Toggle (collapsed) |
| 640 | None | 17 of 18 | Toggle (collapsed) |
| 768 | None | 17 of 18 | Toggle (collapsed) |
| 1024 | None | 17 of 18 | Full horizontal menu |
| 1280 | None | 17 of 18 | Full horizontal menu |
| 1440 | None | 17 of 18 | Full horizontal menu |
| 1920 | None | 17 of 18 | Full horizontal menu |

The harness counts copy sections 2–18 as body content (17); copy section 1 is the navigation, which
is measured separately. All 18 copy sections are present. Explicit desktop (1280 × 800) and mobile
(390 × 844) screenshots were captured in both browsers.

### 5.2 Interaction and resilience

| Check | Chrome | Edge |
|---|---|---|
| Mobile menu closed initially (`aria-expanded="false"`, menu hidden) | **PASS** | **PASS** |
| Enter opens menu, `aria-expanded="true"`, label becomes `Tutup navigasi utama` | **PASS** | **PASS** |
| Escape closes menu and returns focus to toggle | **PASS** | **PASS** |
| Space also opens menu | **PASS** | **PASS** |
| Menu link selection closes menu | **PASS** | **PASS** |
| Skip link visible on focus with 3 px focus outline | **PASS** | **PASS** |
| Skip link activates `#konten-utama` and focuses main content | **PASS** | **PASS** |
| Forward Tab order follows DOM order | **PASS** | **PASS** |
| Reverse Shift+Tab order observed | **PASS** | **PASS** |
| Reduced motion: `scroll-behavior: auto`, transitions effectively disabled | **PASS** | **PASS** |
| Forced colors: system colors and visible button borders | **PASS** | **PASS** |
| JavaScript disabled: 18 sections visible, menu usable, title intact | **PASS** | **PASS** |
| `main.js` blocked: same no-JS behavior | **PASS** | **PASS** |
| Simulated initialization failure: page content remains visible and navigation remains usable | **PASS** | **PASS** |

Console notes:

- `/favicon.ico` returned 404 because the page deliberately references no icon. This is the browser's
  default request, not a page defect, and does not affect content or layout.
- One exception was deliberately injected to test initialization failure; it is expected test
  evidence, not a production defect.

## 6. Accessibility

| Check | Result |
|---|---|
| Contrast pairs measured against actual CSS tokens | **PASS — 27/27** |
| Minimum measured contrast ratio | **5.04:1** (normal-text threshold 4.5:1) |
| Large-text threshold | **PASS** — all large-text pairs ≥ 3:1 |
| Non-text focus indicator threshold | **PASS** — all focus pairs ≥ 3:1 |
| Visible keyboard focus | **PASS** — observed on all tab stops |
| Skip link | **PASS** |
| Heading hierarchy | **PASS** — one `h1`, no skipped levels |
| Mobile navigation semantics (`aria-expanded`, `aria-controls`, label changes) | **PASS** |
| Escape-to-close and focus return | **PASS** |
| Reduced motion | **PASS** |
| Forced colors | **PASS** |
| Failure-safe JavaScript | **PASS** |
| Content available without JavaScript | **PASS** |

Automated axe scan, Lighthouse audit, Firefox, WebKit, and screen-reader testing were **NOT TESTED**
because the required tools were not part of the authorized, already-installed toolset.

## 7. Integrity verification

| Check | Result |
|---|---|
| `website/index.html` matches approved reference | **PASS** — `2f845b4c…bf004` |
| `website/assets/css/styles.css` matches approved reference | **PASS** — `238631fc…af8105` |
| `website/assets/js/main.js` matches approved reference | **PASS** — `f4ed87c7…28bd52` |
| Legacy `favicon.svg` preserved | **PASS** — `90baa277…95641b` |
| Legacy `og-image.png` preserved | **PASS** — `788a8226…f79c6a` |
| Release mirror unchanged (six files) | **PASS** — all original hashes |
| Approved preview reference unchanged | **PASS** — all six hashes |
| Seven original decision documents unchanged | **PASS** — all hashes |
| Files modified outside `website/` and phase evidence | **NONE** detected after backup cutoff |
| Android/backend/database files modified | **NONE** |
| Git state changed | **NONE** — no commits, remotes, or staged changes |
| Phase listeners closed | **PASS** — no listener on 8765, 9333, 9334 |
| Secrets or `.env` read/modified | **NONE** |

## 8. Honest limitations

- Formal HTML and CSS validation is **BLOCKED** by a missing already-installed dependency.
- Automated accessibility tooling (axe, Lighthouse) and Firefox/WebKit/screen-reader checks are
  **NOT TESTED**.
- No real physical mobile device, zoom-specific audit, or visual pixel-diff was executed in this
  phase.
- No host, DNS, TLS, publication, or deployment verification was performed or authorized.
- Visual correctness is supported by the approved reference hash equality and captured screenshots,
  not by a new independent design review.

## 9. QA verdict

**LOCAL QA PASS — FORMAL HTML/CSS VALIDATION BLOCKED.**

All executed content, JavaScript, browser, interaction, contrast, and integrity checks passed. The
only unexecuted formal checks are blocked by an absent local dependency and are recorded without
relaxing acceptance criteria.
