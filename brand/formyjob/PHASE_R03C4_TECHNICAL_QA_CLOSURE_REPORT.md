# PHASE R03C.4 — Technical QA Closure Report

| Field | Value |
|---|---|
| Project | FormyJob |
| Phase | R03C.4 — Technical QA Closure |
| Date and time | 2026-12-07, 11:21 +07:00 (UTC 04:21) |
| Mode | **READ-ONLY TECHNICAL QA AND DOCUMENTATION** |
| Target | `brand/formyjob/local-preview/R03C3/` |
| Preview | `http://127.0.0.1:8765/` — loopback only, pre-existing listener |
| QA verdict | **ACTION REQUIRED — VALIDATION REMAINS OPEN** |
| Owner visual approval | **OWNER APPROVED — VISUAL PRESENTATION** — preserved |
| Requested visual redesign | **NONE** |
| Source modified | **NO** |
| Publication/deployment | **NOT AUTHORIZED** |
| M-18 | **CLOSED — NOT AUTHORIZED** |

> This report distinguishes **newly executed R03C.4 results** from **prior R03C.3.1/R03C.3.2
> evidence**. A prior pass is never relabeled as a new execution, and an unavailable test is never
> converted into a pass.

## 1. Executive Summary

R03C.4 performed read-only technical QA against the existing local FormyJob page. No HTML, CSS,
JavaScript, SVG, PNG, website, release-mirror, Android, backend, database, environment, or provider
configuration was changed.

Newly executed R03C.4 results:

- **Formal HTML conformance: PASS.** The already-installed Nu Html Checker returned
  `{"messages":[]}` for `index.html`.
- **Formal CSS validation: PASS.** The same checker returned `{"messages":[]}` for `styles.css`.
- **Formal SVG validation: FAIL — asset-level, non-blocking.** The unreferenced legacy
  `assets/favicon.svg` produced one `aria-label` error. The page does not reference this asset, so
  the page-level HTML result remains clean.
- **Content verification: PASS.** All 18 approved copy sections match exactly; the exact title,
  tagline, product description, SEO description, six navigation labels and destinations, and the
  approved Offline-first paragraph are present.
- **Chrome and Edge QA: PASS.** Chrome `158.0.8127.108` and Edge `158.0.4370.61` passed layout at
  nine widths, forward and reverse keyboard and skip-link checks, mobile-menu Enter/Space/Escape
  behavior with focus return, reduced motion, forced colors, and no-JS/blocked-JS content
  visibility.
- **Contrast recalculation: PASS.** All 27 implemented text/non-text token pairs meet their WCAG 2.2
  thresholds. The lowest text ratio is `5.04:1`; the lowest focus ring ratio is `6.73:1`.
- **Source scan: PASS.** No external HTTP URLs, API paths, credentials, provider references, forms,
  password inputs, canonical link, Open Graph metadata, or Twitter metadata were found.

Still not available:

- **axe or equivalent automated accessibility audit: NOT TESTED.**
- **Lighthouse accessibility audit: NOT TESTED.**
- **Firefox: NOT TESTED.** Not installed.
- **WebKit/Safari: NOT TESTED.** No engine or browser cache installed.
- **Screen-reader verification: NOT TESTED.** Narrator is installed but was not launched or
  audio-verified; NVDA is absent.

The owner has approved the visual presentation only. The owner has **not** accepted the remaining
technical limitations. Therefore the truthful verdict remains **ACTION REQUIRED — VALIDATION
REMAINS OPEN**, not “complete with accepted limitations.” No unresolved gate is closed here.

## 2. Owner Approval Context

R03C.3.3 recorded the exact owner decision:

> **OWNER APPROVED — VISUAL PRESENTATION**
>
> “Tampilan web FormyJob sudah bagus dan saya menyetujui tampilan visualnya.”

The approved scope covers overall visual design, Concept B color presentation, typography and visual
hierarchy, desktop layout, mobile layout, section composition, navigation appearance, and button and
card appearance. Requested visual redesign: **NONE**.

This report does not reopen, reinterpret, or replace that decision. Technical QA acceptance is
separate. The visual approval does not close formal validation, automated accessibility, Firefox,
WebKit, screen-reader, asset-rights, trademark, domain/hosting, or publication gates.

## 3. Pre-QA Integrity Gate

All integrity checks passed before testing. No stop condition was triggered.

### 3.1 Six-file R03C3 working copy

| File | Measured SHA-256 | Result |
|---|---|---|
| `index.html` | `2f845b4c29a73fed0902889faf13879e997a253f4eed097a2c8de1de3bdbf004` | **MATCH** |
| `README.md` | `8fd3fe091501a472d21992fb74bdd0aba06bc24db6ccc1fb1766411b2e859a5f` | **MATCH** |
| `assets/favicon.svg` | `90baa27776dfa45727ef81fe10a946eb1055d421fb220fd7978833fca595641b` | **MATCH** |
| `assets/og-image.png` | `788a822624a2c59414e2bbbd0bc78011bba3c10668dcb7ac03c65635f4f79c6a` | **MATCH** |
| `assets/css/styles.css` | `238631fcbe3dcc9fe8cbd642e29d0b6fb36a8caec208bdb5c6da0bfa00af8105` | **MATCH** |
| `assets/js/main.js` | `f4ed87c79e3f9efaa4761d29f1a1494b61aea3b3fd5bf7d4a9500a17c128bd52` | **MATCH** |

### 3.2 Protected website and release mirror

| Protected file | Measured SHA-256 | Result |
|---|---|---|
| `website/index.html` | `3c9e42284e393653c47db6917aeeafa9dd92a1cc8adec2c6b7a4cf59f4d148f4` | **MATCH** |
| `website/README.md` | `6dfd21c3d6cd735777fbe08d4a291a47ff4e30acc7a5928c3e8496ed1011a856` | **MATCH** |
| `website/assets/favicon.svg` | `90baa27776dfa45727ef81fe10a946eb1055d421fb220fd7978833fca595641b` | **MATCH** |
| `website/assets/og-image.png` | `788a822624a2c59414e2bbbd0bc78011bba3c10668dcb7ac03c65635f4f79c6a` | **MATCH** |
| `website/assets/css/styles.css` | `f1431fd8d9f69392f999bfa4861f76ca91d7e5ff40bb6f1092764c52c544d000` | **MATCH** |
| `website/assets/js/main.js` | `0475b005c942afee744ad8e70c4f5e7f8b63aa14003c64c908fcdf8851446491` | **MATCH** |
| `github-pages-release/index.html` | `3c9e42284e393653c47db6917aeeafa9dd92a1cc8adec2c6b7a4cf59f4d148f4` | **MATCH** |
| `github-pages-release/PUBLISH_TO_GITHUB.md` | `fe4f95b26a0c5cc4482c87794af6d6e17c7728ce3af57d3b0814411357951eaa` | **MATCH** |
| `github-pages-release/assets/favicon.svg` | `90baa27776dfa45727ef81fe10a946eb1055d421fb220fd7978833fca595641b` | **MATCH** |
| `github-pages-release/assets/og-image.png` | `788a822624a2c59414e2bbbd0bc78011bba3c10668dcb7ac03c65635f4f79c6a` | **MATCH** |
| `github-pages-release/assets/css/styles.css` | `f1431fd8d9f69392f999bfa4861f76ca91d7e5ff40bb6f1092764c52c544d000` | **MATCH** |
| `github-pages-release/assets/js/main.js` | `0475b005c942afee744ad8e70c4f5e7f8b63aa14003c64c908fcdf8851446491` | **MATCH** |

### 3.3 Backup

| Item | Value |
|---|---|
| Archive | `C:\Project\TUNTAS-backups\R03C-pre-implementation\R03C-pre-implementation.zip` |
| Size | 340,779 bytes |
| Expected SHA-256 | `be1de600942d228e62a23106aedebbfd4056fe3e645d71c50ce5d61f07cee259` |
| Measured | same |
| Result | **MATCH** |

### 3.4 Git

| Check | Result |
|---|---|
| Branch | `main` |
| Commit history | No commits on `main`; `HEAD` is unborn |
| Host-managed refs | `refs/agents/...` checkpoint refs exist from the agent harness; they are not commits on `main` and no project Git write was performed |
| Staged files | **NONE** |
| Remotes | **NONE** |
| Working tree | All project paths untracked; no Git write performed |

## 4. Tests Performed

| # | Test | Actual procedure | Tool / version | Result | Evidence |
|---:|---|---|---|---|---|
| 1 | Six-file source integrity | Recomputed SHA-256 and compared to R03C.3 baseline | PowerShell `Get-FileHash` | **PASS** | §3.1 |
| 2 | 12 protected files | Recomputed SHA-256 for `website/` and `github-pages-release/` | PowerShell | **PASS** | §3.2 |
| 3 | Backup | Recomputed archive SHA-256 and size | PowerShell | **PASS** | §3.3 |
| 4 | Formal HTML conformance | Local Nu Html Checker against `index.html` | Nu Html Checker in NetBeans `validator.jar`; version output `[unknown version]` | **PASS** — `{"messages":[]}` | `nu-validator-html.json` |
| 5 | Formal CSS validation | Local Nu Html Checker against `styles.css` | Same | **PASS** — `{"messages":[]}` | `nu-validator-css.json` |
| 6 | Formal SVG validation | Local Nu Html Checker against `favicon.svg` | Same | **FAIL** — one error; unreferenced asset | `nu-validator-svg.json` |
| 7 | Chrome full QA | CDP harness: layout, content, keyboard, mobile menu, AX tree, preferences, JS failure | Chrome `158.0.8127.108`; Node `24.21.0` | **PASS** | `browser-qa-chrome.json`; three PNGs |
| 8 | Edge full QA | Same harness | Edge `158.0.4370.61`; Node `24.21.0` | **PASS** | `browser-qa-edge.json`; three PNGs |
| 9 | Responsive layout | Nine widths: 320, 360, 390, 414, 768, 1024, 1280, 1440, 1920 px | Chrome and Edge | **PASS** — no overflow, no clipping | Browser JSON |
| 10 | Keyboard, skip link, forward and reverse tab order | Tab, Enter, 10-step forward order, 10-step Shift+Tab order, focus styles | Chrome and Edge | **PASS** | Browser JSON |
| 11 | Mobile menu Enter/Space/Escape | Focus toggle, activate with Enter and Space, close with Escape | Chrome and Edge | **PASS** — `aria-expanded` toggles; focus returns | Browser JSON |
| 12 | Accessibility tree | CDP `Accessibility.getFullAXTree` | Chrome and Edge | **PASS — structural only** | Browser JSON |
| 13 | Reduced motion | Emulated `prefers-reduced-motion: reduce` | Chrome and Edge | **PASS** | Browser JSON |
| 14 | Forced colors | Emulated `forced-colors: active` | Chrome and Edge | **PASS** | Browser JSON |
| 15 | No-JS and blocked `main.js` | Script execution disabled; then `main.js` blocked | Chrome and Edge | **PASS** — 18/18 copy sections visible | Browser JSON |
| 16 | Approved content | Exact-string extraction of 18 sections and metadata | Python 3.13.17 `HTMLParser` | **PASS** — 18/18 | `content-verification.json` |
| 17 | Contrast | Recomputed WCAG ratios from implemented CSS tokens | Python implementation of WCAG 2.2 formula | **PASS** — 27/27 | `contrast-verification.json` |
| 18 | Source scan | Pattern scan for URLs, credentials, API paths, providers, auth UI, metadata | Python 3.13.17 | **PASS** | `source-scan.json` |
| 19 | Screen-reader availability | Verified Narrator presence; checked NVDA locations | File/version inspection only | **Narrator present; run NOT TESTED** | §10 |
| 20 | Firefox/WebKit availability | Executable, PATH, Appx, and Playwright cache audit | Read-only inspection | **NOT TESTED** | §11 |
| 21 | axe/Lighthouse availability | Command, npm, extension, and Chrome resource audit | Read-only inspection | **NOT TESTED** | §11 |

## 5. Formal Validation

### 5.1 Validator identity

| Field | Value |
|---|---|
| Validator | Nu Html Checker (v.Nu), bundled in NetBeans 21 |
| Executable class | `nu.validator.client.SimpleCommandLineValidator` |
| JAR | `C:\Program Files\NetBeans-21\netbeans\ide\modules\ext\validator.jar` |
| JAR SHA-256 | `cc6271c9543b584d8aaa12285fbe58ad17807d2b8557c73129ba3589db7def54` |
| JAR size | 4,284,852 bytes |
| Version output | `[unknown version]` — the bundled build does not expose a version string |
| Java | Oracle Java 24.0.1 |
| Date of run | 2026-12-07, approximately 10:57 +07:00 |
| Installation | **None** — existing NetBeans and Android Studio jars only |

The validator required several already-installed dependencies (Jing, HTML5 parser, Galimatias, Apache
HTTP client/core, Commons Logging, and Jetty JSON). They were located in existing NetBeans and
Android Studio installations and assembled into a read-only classpath. No package, browser,
extension, or validator was downloaded or installed.

### 5.2 HTML and CSS results

| Document | Command result | Exit code | Output |
|---|---|---|---:|---|
| `index.html` | **PASS** | 0 | `{"messages":[]}` |
| `assets/css/styles.css` | **PASS** | 0 | `{"messages":[]}` |

The HTML run used `--format json --no-langdetect --stdout`. The stderr log contains only a Jetty
`INFO` initialization line, not an error or validation message.

### 5.3 SVG result

The SVG run returned exit code `1` with exactly one message:

```text
Attribute “aria-label” not allowed on element “svg” at this point.
```

The file is `brand/formyjob/local-preview/R03C3/assets/favicon.svg`, a legacy TUNTAS-branded asset
from the excluded visual set. `index.html` contains no icon link and no SVG element. Therefore:

- **Page-level HTML conformance: PASS.**
- **Asset-level SVG conformance: FAIL — non-blocking for this page.**
- This does not close M-03 and does not authorize the asset for production.

### 5.4 What formal validation proves

The Nu checker validates HTML/CSS syntax and conformance rules exercised by this local file. It does
not prove accessibility, cross-browser rendering, screen-reader output, asset rights, or publication
readiness.

## 6. Browser Compatibility and Responsive Layout

### 6.1 Browsers actually executed

| Browser | Version | Result | Limitation |
|---|---|---|---|
| Google Chrome | `158.0.8127.108` | **PASS** | Chromium engine |
| Microsoft Edge | `158.0.4370.61` | **PASS** | Chromium engine; not independent |
| Mozilla Firefox | — | **NOT TESTED** | Not installed |
| WebKit/Safari | — | **NOT TESTED** | No engine or browser cache |

### 6.2 Responsive widths

Chrome and Edge were each tested at 320, 360, 390, 414, 768, 1024, 1280, 1440, and 1920 CSS pixels.
At every width:

- `scrollWidth` did not exceed the viewport; **no horizontal overflow**.
- Zero overflow offenders and zero clipped text elements in the `h1,h2,h3,p,a,button` check.
- The 17 content sections (sections 2–18) remained visible. Section 1 is the navigation block and is
  excluded from that count; it remains present and reachable.
- At desktop width the menu toggle is hidden and the six-link menu is visible.
- At mobile width the 44×44 menu toggle is available; the open menu measured 366×284 at a 390 px
  viewport.

### 6.3 Console and rendering observations

- Each browser logged only the expected `/favicon.ico` 404. The page does not reference a favicon;
  this is a browser default request, not a page failure.
- No JavaScript exception was recorded.
- Chrome and Edge screenshots are byte-identical at each captured viewport. This is consistent with
  their shared Chromium rendering and is not presented as independent-engine evidence.

### 6.4 Prior 200% zoom evidence

The actual 200% browser zoom test from R03C.3.2 remains **PASS** on its original evidence: Chrome
applied a genuine 200% zoom (`devicePixelRatio` 2.0, CSS viewport 632 px from 1264 px,
`visualViewport.scale` 1.0), with no horizontal overflow and working keyboard navigation.

**This was not rerun in R03C.4.** It is preserved prior evidence, not a new R03C.4 result.

## 7. Keyboard and Accessibility Checks

### 7.1 Skip link and tab order

- First Tab focused the skip link, fully visible at 49 px height, with a 3 px solid
  `rgb(29, 78, 170)` focus outline.
- Enter moved focus to `<main id="konten-utama">` and set `#konten-utama`.
- The 10-step desktop tab order was:
  1. `Lewati ke konten utama`
  2. `FormyJob`
  3. `Beranda`
  4. `Pekerjaan`
  5. `Ruang Kerja`
  6. `Cara Kerja`
  7. `Prinsip`
  8. `Status Pengembangan`
  9. `Jelajahi alur kerja`
  10. `Lihat cara kerja`
- The reverse (Shift+Tab) check also started from the skip link and produced:
  1. `body` — `focusVisible=false`. The first reverse step left the page's focusable sequence and
     landed on the document body with no visible ring. This is a browser focus-boundary behavior,
     not a page control, and it was identical in Chrome and Edge.
  2. `Lihat cara kerja` — closing action
  3. `Kembali ke ringkasan alur`
  4. `Lihat cara kerja` — section action
  5. `Jelajahi alur kerja`
  6. `Status Pengembangan`
  7. `Prinsip`
  8. `Cara Kerja`
  9. `Ruang Kerja`
  10. `Pekerjaan`
- Every page-control stop in the forward pass exposed a visible focus indicator. The hero button
  used the light focus token `rgb(120, 164, 255)` against navy; the others used
  `rgb(29, 78, 170)`. The reverse pass exposed the same indicators and colors.
- No keyboard trap was encountered in either direction.

### 7.2 Mobile navigation

At 390×844:

| Action | Result |
|---|---|
| Initial state | `aria-expanded="false"`, label `Buka navigasi utama`, menu hidden |
| Enter on toggle | `aria-expanded="true"`, label `Tutup navigasi utama`, menu visible 366×284 |
| Escape after Enter | `aria-expanded="false"`, label restored, menu hidden, focus returned to toggle |
| Space on toggle | `aria-expanded="true"`, menu visible |
| Escape after Space | `aria-expanded="false"`, menu hidden, focus returned to toggle |
| Pointer click | Menu opened; Escape closed it with focus return |

No horizontal overflow occurred in the open or closed states.

### 7.3 Accessibility tree — structural evidence only

The browser accessibility tree showed:

- Landmarks: `banner`, `main`, `contentinfo`, and `navigation` named `Navigasi utama`, plus 16 named
  regions.
- Headings: one level-1 heading and 16 level-2 headings; no other heading levels.
- Links: 12 named links, including the skip link, brand, six navigation links, and four calls to
  action.
- Desktop buttons: none visible (the toggle is hidden).
- Mobile closed: button `Buka navigasi utama`.
- Mobile open: button `Tutup navigasi utama`.
- No unnamed link or button was reported.

This is **not** screen-reader testing. The manual guide in
[`PHASE_R03C4_SCREEN_READER_MANUAL_GUIDE.md`](PHASE_R03C4_SCREEN_READER_MANUAL_GUIDE.md) remains
unexecuted.

### 7.4 Reduced motion and forced colors

| Mode | Observation | Result |
|---|---|---|
| `prefers-reduced-motion: reduce` | `scroll-behavior: auto`; transition duration `0.00001s` | **PASS** |
| `forced-colors: active` | Canvas black, CanvasText white, button border solid white | **PASS** |

### 7.5 JavaScript-failure behavior

With script execution disabled and with `main.js` blocked:

- 18/18 copy sections remained visible.
- The navigation menu remained present with six links.
- The exact page title remained present.
- The `nav-ready` enhancement class was absent, as intended.

## 8. Contrast Recalculation

Contrast was recomputed from the implemented CSS custom properties using the WCAG 2.2
relative-luminance formula. Values were not sampled from screenshots. All **27/27** checks pass.

| Pair | Ratio | Threshold | Result |
|---|---:|---:|---|
| Body text on page background | 14.93:1 | 4.5:1 | **PASS** |
| Section paragraph on background | 5.13:1 | 4.5:1 | **PASS** |
| Section paragraph on card | 5.04:1 | 4.5:1 | **PASS** |
| Card index (12 px / 750) on card | 5.04:1 | 4.5:1 | **PASS** |
| Nav link on white | 15.75:1 | 4.5:1 | **PASS** |
| Primary button white on `#245ec7` | 6.00:1 | 4.5:1 | **PASS** |
| Primary button hover white on `#1d4eaa` | 7.71:1 | 4.5:1 | **PASS** |
| Light button ink on white | 15.75:1 | 4.5:1 | **PASS** |
| Footer tagline cyan on navy | 7.78:1 | 4.5:1 | **PASS** |
| Inline link on background | 7.31:1 | 4.5:1 | **PASS** |
| Inline link on card | 7.18:1 | 4.5:1 | **PASS** |
| Focus ring on white | 7.71:1 | 3.0:1 | **PASS** |
| Focus ring on page background | 7.31:1 | 3.0:1 | **PASS** |
| Focus ring on card | 7.18:1 | 3.0:1 | **PASS** |
| Light focus ring on navy | 6.73:1 | 3.0:1 | **PASS** |

The full 27-pair table is in `contrast-verification.json`.

Recorded observations, not failures:

- The decorative nav-toggle border is `1.29:1` on white, but the hamburger bars provide the
  identifying non-text contrast at high contrast. The border is not the only control indicator.
- The decorative card border is `1.23:1`; the cards are not interactive and convey no meaning by
  border alone.
- The cyan status accent is `2.12:1`; it is decorative and is not the sole carrier of meaning.

## 9. Content and Functional Acceptance

### 9.1 Exact approved strings

| Item | Result |
|---|---|
| HTML title: `FormyJob: Platform Pengelolaan Pekerjaan dan Proyek` | **EXACT MATCH** |
| Tagline: `Organize Work. Move Forward Together.` | **EXACT MATCH** — hero heading and footer tagline |
| Product description: `FormyJob adalah platform yang sedang dikembangkan untuk membantu individu dan tim mengelola pekerjaan, proyek, tugas, serta tindak lanjut dalam satu alur kerja yang terorganisasi.` | **EXACT MATCH** — one occurrence |
| SEO description: `FormyJob membantu individu dan tim mengatur pekerjaan, tugas, proyek, serta tindak lanjut secara terorganisasi.` | **EXACT MATCH** — meta description |
| Approved Offline-first paragraph | **EXACT MATCH** |
| Development-stage disclaimer | **PRESENT** — includes “bukan aplikasi untuk masuk atau mendaftar” |

### 9.2 Copy, navigation, and scope

| Check | Result |
|---|---|
| Approved copy sections | **18/18 exact** |
| Navigation labels/destinations | **6/6**: Beranda `#beranda`, Pekerjaan `#pekerjaan`, Ruang Kerja `#ruang-kerja`, Cara Kerja `#cara-kerja`, Prinsip `#prinsip`, Status Pengembangan `#status` |
| Duplicate IDs | **NONE** |
| Text-only wordmark | **PASS** — `FormyJob` is HTML text |
| Images in page | **0** |
| SVG elements in page | **0** |
| Icon links | **0** |
| Canonical link | **NONE** |
| Open Graph metadata | **NONE** |
| Twitter card metadata | **NONE** |
| Public hostname or URL claim | **NONE** |
| Forms | **0** |
| Password inputs | **0** |
| External scripts | **NONE** |
| External HTTP URLs | **NONE** |
| API paths (`/api/v1` etc.) | **NONE** |
| Credential/secret/token terms | **NONE** |
| Provider references (Supabase, Render, Resend, etc.) | **NONE** |
| Login/registration/dashboard UI | **NONE** |
| Approved assets excluded from page | `assets/favicon.svg` and `assets/og-image.png` remain unreferenced |

The words “masuk” and “mendaftar” occur only in the approved disclaimer stating that the page is not
an application for signing in or registering. They are not interactive controls and are not an
authentication surface.

## 10. Screen-Reader Validation

**Result: NOT TESTED.**

| Item | Finding |
|---|---|
| Windows Narrator | Installed, version `10.0.26100.8972` |
| NVDA | Not installed in standard locations and not on PATH |
| Narrator launched in R03C.4 | **NO** |
| Spoken output captured or verified | **NO** |
| Manual guide | Delivered as [`PHASE_R03C4_SCREEN_READER_MANUAL_GUIDE.md`](PHASE_R03C4_SCREEN_READER_MANUAL_GUIDE.md) |

Narrator could not be started and audio-verified safely in this non-interactive session without
changing the owner's desktop session. The accessibility tree is structural evidence, not a
screen-reader run. No title, landmark, heading, link-name, skip-link, mobile-menu, or
development-status announcement is claimed as screen-reader verified.

## 11. Tests Not Performed

| Item | Status | Exact reason | What would close it |
|---|---|---|---|
| axe automated audit | **NOT TESTED** | No axe-core package, extension, or CLI installed. Cached tarball not extracted because that would be an installation. | Genuine local axe run with version, configuration, and findings |
| Lighthouse accessibility audit | **NOT TESTED** | No Lighthouse CLI or package installed; the Chrome DevTools panel is not drivable through the headless CDP harness without UI automation or new tooling. No score exists. | Genuine Lighthouse run with version, configuration, score, and findings |
| Firefox | **NOT TESTED** | No executable, App Paths entry, Start Menu entry, or Appx package | Real Firefox launch and recorded checks |
| WebKit/Safari | **NOT TESTED** | No engine, Safari executable, or Playwright browser cache; browser binaries not installed | Real WebKit/Safari launch and recorded checks |
| Screen reader | **NOT TESTED** | Narrator cannot be safely automated/audio-verified; NVDA absent | Executed manual guide with recorded announcements |
| Actual 200% zoom | **NOT RERUN** | Prior R03C.3.2 evidence is valid and preserved; R03C.4 did not repeat the zoom-store procedure | Optional rerun; not required to preserve the prior result |
| Publication validation | **NOT APPLICABLE** | No publication, deployment, DNS, TLS, or hosting action is authorized | A separately authorized release phase |

## 12. Findings

### 12.1 Confirmed defects

1. **Asset-level SVG conformance error — non-blocking for the page.**
   `assets/favicon.svg` fails Nu validation with one `aria-label` error. The asset is unreferenced and
   is not rendered. This is a confirmed asset defect, not a page-rendering or HTML-conformance
   failure. It requires a separate authorized decision to defer, correct, or remove.

No confirmed page-level source defect, content loss, broken anchor, navigation failure, horizontal
overflow, keyboard trap, or contrast failure was found.

### 12.2 Non-blocking observations

1. **Expected favicon 404.** Each browser run logged a 404 for `/favicon.ico`; the page references no
   favicon. Browser default behavior, not a page defect.
2. **Chromium-only engine coverage.** Chrome and Edge are both Chromium-based. No
   independent-engine compatibility claim is made.
3. **Decorative contrast below 3:1.** The nav-toggle border, card border, and status accent are
   decorative. Identifying non-text contrast and all text contrast pass; no meaning is carried by
   those decorative colors alone.
4. **Byte-identical screenshots.** Chrome and Edge PNGs match at each viewport, consistent with
   shared Chromium rendering.
5. **Skip-link destination focus styling.** Enter on the skip link moves focus to `<main>` with the
   browser-default focus ring; the skip link itself has the 3 px custom outline. Focus movement works
   and no trap was observed.
6. **Disclaimer wording.** “Masuk”/“mendaftar” appear only in the approved statement that this is not
   a login or registration application.
7. **First reverse-tab stop at the document boundary.** From the skip link, the first Shift+Tab
   focused `body` without a visible ring before the next Shift+Tab entered the last page link. This
   is the browser's focus boundary in the headless CDP run, not a page control or a keyboard trap.
   The page's own focus order was fully reversible in both browsers.

### 12.3 Environmental limitations

| Limitation | Consequence |
|---|---|
| No Firefox | Firefox compatibility NOT TESTED |
| No WebKit engine | WebKit compatibility NOT TESTED |
| No axe/Lighthouse automation | Accessibility automation NOT TESTED |
| Narrator cannot be safely auto-verified; NVDA absent | Screen-reader verification NOT TESTED |
| Read-only phase | SVG observation cannot be corrected here |

### 12.4 Owner actions

1. Decide whether to accept the documented limitations for the local milestone (Option A) or require
   further validation (Option B) using the
   [remaining validation checklist](PHASE_R03C4_REMAINING_VALIDATION_CHECKLIST.md).
2. Decide whether to defer, correct, or remove the unreferenced legacy `favicon.svg` under a separate
   authorized scope.
3. Provide or withhold M-03 asset-rights/provenance evidence.
4. Provide or withhold trademark/name clearance evidence.

### 12.5 Release blockers

The following remain open and block any release claim:

- axe/Lighthouse automation, Firefox, WebKit, and screen-reader validation.
- M-03 asset rights/provenance.
- Trademark/name clearance.
- M-12 domain/hosting/DNS/TLS operational verification.
- M-18 publication authorization — **CLOSED — NOT AUTHORIZED**.

## 13. Final Acceptance Assessment

| Area | Assessment |
|---|---|
| Local implementation | **INTEGRITY VERIFIED** — six source, 12 protected, and backup hashes match |
| Visual presentation | **OWNER APPROVED — VISUAL PRESENTATION**; no redesign requested |
| Approved copy | **VERIFIED** — 18/18 exact sections and exact metadata strings |
| Responsive layout | **EVIDENCE REVIEWED** — Chrome/Edge PASS at nine widths; prior 200% zoom preserved |
| Browser compatibility | **CHROME/EDGE PASS**; Firefox/WebKit **NOT TESTED**; no independent-engine claim |
| Formal HTML | **PASS** — Nu Html Checker `{"messages":[]}` |
| Accessibility automation | **NOT TESTED** — no axe/Lighthouse execution |
| Screen reader | **NOT TESTED** — manual guide delivered, not executed |
| Asset rights | **OPEN** — M-03 unresolved; unreferenced legacy SVG also fails formal SVG validation |
| Trademark | **PENDING** — no clearance evidence |
| Publication | **NOT AUTHORIZED** — M-18 remains closed |

## 14. Gate Status Before and After

| Gate / item | Before R03C.4 | After R03C.4 |
|---|---|---|
| Local implementation integrity | PASS — R03C.3.3 | **PASS — re-verified** |
| Visual presentation | OWNER APPROVED — VISUAL PRESENTATION | **UNCHANGED** |
| Requested visual redesign | NONE | **NONE** |
| Approved copy | PASS — R03C.3.2 | **PASS — newly reverified 18/18** |
| Responsive layout | PASS — prior | **PASS — newly re-executed** |
| Chrome / Edge | PASS — prior | **PASS — newly re-executed** |
| Firefox / WebKit | NOT TESTED | **NOT TESTED — unchanged** |
| Formal HTML | NOT TESTED | **PASS — newly executed** |
| Formal CSS | NOT RECORDED | **PASS — newly executed** |
| Formal SVG | NOT RECORDED | **FAIL — unreferenced asset; non-blocking page observation** |
| Accessibility automation | NOT TESTED | **NOT TESTED — unchanged** |
| Screen reader | NOT TESTED | **NOT TESTED — unchanged** |
| Keyboard, mobile menu, Escape focus return | PASS — prior | **PASS — newly re-executed** |
| Reduced motion / forced colors | PASS — prior | **PASS — newly re-executed** |
| No-JS / blocked `main.js` | PASS — prior | **PASS — newly re-executed** |
| Contrast | PASS — prior | **PASS — newly recomputed 27/27** |
| Actual 200% zoom | PASS — R03C.3.2 | **PASS — prior evidence preserved; not rerun** |
| Owner acceptance of limitations | NOT RECORDED | **OPEN — separate owner decision required** |
| M-03 asset rights/provenance | OPEN | **OPEN — unchanged** |
| Trademark | PENDING | **PENDING — unchanged** |
| M-18 publication/release | CLOSED — NOT AUTHORIZED | **CLOSED — NOT AUTHORIZED** |
| Publication/deployment | NOT AUTHORIZED | **NOT AUTHORIZED — unchanged** |

## 15. Final Integrity and Safety Confirmation

The final check was performed after all testing and documentation work.

| Check | Result |
|---|---|
| Six R03C3 source hashes | **UNCHANGED — all six match** |
| 12 protected website/release-mirror hashes | **UNCHANGED — all 12 match** |
| Backup SHA-256 | **UNCHANGED — `be1de600…e259`** |
| Website source modified | **NO** |
| Android, backend, database, migrations modified | **NO** |
| Environment variables, secrets, providers modified | **NO** |
| Git staging | **NONE** |
| Git commit/branch/remote operation | **NONE** — `main` unborn; host-managed `refs/agents/...` checkpoint refs are outside project history |
| Mirror synchronization | **NONE** |
| Deployment, DNS, TLS, hosting, publication | **NONE** |
| External services changed | **NONE** |
| New project artifacts | Four R03C.4 reports plus 17 files under `qa-evidence/R03C4/` |
| Preview listener started by R03C.4 | **NONE** |
| Pre-existing listener | `python -m http.server 8765 --bind 127.0.0.1`, PID 16040 — observed before and during testing; not listening at the final recheck; R03C.4 did not start or stop it |
| Temporary harness | `%TEMP%\opencode\r03c4-qa\harness.js` — outside the project; browsers terminated after each run |
| Unresolved visual assets integrated | **NO** |

**Deviations:** Initial HTML validator attempts failed because the bundled jar's dependencies were not
on the classpath; the existing NetBeans/Android Studio jars were located and used, with no
installation. Two evidence generation scripts initially wrote placeholder timestamps; they were
corrected to real run timestamps before evidence hashing, with no change to test results. The
initial keyboard pass recorded only forward Tab; the harness was then extended to dispatch
Shift+Tab and both browsers were rerun, so the reverse-order result is newly executed rather than
inferred. That rerun refreshed both browser evidence files and their hashes. No source, scope, or
publication deviation occurred.

## 16. Remaining Owner Decisions

1. **Accept or reject the remaining limitations** — Option A or B in the
   [remaining validation checklist](PHASE_R03C4_REMAINING_VALIDATION_CHECKLIST.md). No choice is made
   on the owner's behalf.
2. **Unreferenced `favicon.svg`** — defer, correct later, or remove later under separate authorization.
3. **M-03** — provide rights/provenance evidence or leave open.
4. **Trademark** — provide clearance evidence or leave pending.
5. **M-12/M-18** — separate domain/hosting/TLS and publication decisions; neither is requested here.

## 17. Recommendation and Next Action

**Verdict: ACTION REQUIRED — VALIDATION REMAINS OPEN.**

The page passes the tests that could genuinely be executed, including formal HTML and CSS validation,
exact content verification, Chrome/Edge functional checks, and contrast. It is not yet eligible for
“TECHNICAL QA COMPLETE WITH ACCEPTED LIMITATIONS” because the owner has not accepted the remaining
limitations.

Recommended next action:

1. Record the owner decision using
   [`PHASE_R03C4_REMAINING_VALIDATION_CHECKLIST.md`](PHASE_R03C4_REMAINING_VALIDATION_CHECKLIST.md).
2. If Option A is chosen, create a separate additive record changing the verdict to
   **TECHNICAL QA COMPLETE WITH ACCEPTED LIMITATIONS**, without closing M-03, trademark, M-12, or
   M-18.
3. If Option B is chosen, obtain real axe/Lighthouse, Firefox, WebKit, and screen-reader evidence in
   a separately authorized environment.

Do not start R03C.5, R03C.6, Android R04, or deployment R05 from this phase.

## 18. Evidence Files and Hashes

All new evidence is confined to
`brand/formyjob/local-preview/R03C3/qa-evidence/R03C4/`. The complete tool, command, and
scope inventory is in [`PHASE_R03C4_EVIDENCE_MANIFEST.md`](PHASE_R03C4_EVIDENCE_MANIFEST.md).

| Evidence file | Bytes | SHA-256 |
|---|---:|---|
| `browser-qa-chrome.json` | 38,983 | `492a4aa0b3c8ee828a0cac2643f81ef87d78ad3fbab87aaf36b93feb570428fd` |
| `browser-qa-edge.json` | 38,985 | `80f5d53cb0967cd67a5ca490c22d57f518686f7f8d346fc3bdc093f5362e171d` |
| `chrome-desktop-1280x800.png` | 47,857 | `105df94b207a2532d136f677329f1549d74a8859fa597d303a7bb04100d8c4bc` |
| `chrome-mobile-390x844.png` | 38,164 | `309750f099bbd48d31d0da525894a88b5faa610b426b3f78f5d74e74ea56042b` |
| `chrome-mobile-nav-open-390x844.png` | 26,257 | `2d9de3577c1a9f5dec74f1c8ba5686f2036a1bbe279a26b3c0290b0d9d0da036` |
| `content-verification.json` | 10,435 | `832289a75420ba63409882672a1252bf258efd256a404b29f056c100bbb93608` |
| `contrast-verification.json` | 11,078 | `f2920184d666bb597cd3708f2cb29d13e937b2c5e5250187cb5f65ad94f701ae` |
| `edge-desktop-1280x800.png` | 47,857 | `105df94b207a2532d136f677329f1549d74a8859fa597d303a7bb04100d8c4bc` |
| `edge-mobile-390x844.png` | 38,164 | `309750f099bbd48d31d0da525894a88b5faa610b426b3f78f5d74e74ea56042b` |
| `edge-mobile-nav-open-390x844.png` | 26,257 | `2d9de3577c1a9f5dec74f1c8ba5686f2036a1bbe279a26b3c0290b0d9d0da036` |
| `nu-validator-css.json` | 36 | `b6e0a1db6fd78d635b90f05edee4be23a85498d1cd56e48e14cba5e743bb0020` |
| `nu-validator-css.stderr.log` | 894 | `df0fe80e9419c8a009e942e9158fc6e83efbd0e7bd02582e9ac880a8a7df42b7` |
| `nu-validator-html.json` | 36 | `b6e0a1db6fd78d635b90f05edee4be23a85498d1cd56e48e14cba5e743bb0020` |
| `nu-validator-html.stderr.log` | 894 | `3bd964c36a70517acc3cdfba270548cb93e062098d2836e526a4652e35201ad1` |
| `nu-validator-svg.json` | 810 | `7e6433f3e804db0fb8a04d575a726d551a37fa2e25421a3ef45fc12e25340e16` |
| `nu-validator-svg.stderr.log` | 894 | `9bff2cb5feb1315b95b0cb6a9023f60a3280519649be50a3f9dfba7fe25f7a2d` |
| `source-scan.json` | 1,589 | `d371d0cb7aaf7b5540ac3f4bca3a92e0af387d720acb2a93be7885b42ad87c88` |

### Documentation delivered

| Document | SHA-256 |
|---|---|
| `PHASE_R03C4_REMAINING_VALIDATION_CHECKLIST.md` | `acd1ba13300314587cee9ee15ceba7039ed58c7675bc4cff0ab17ea87f4a0812` |
| `PHASE_R03C4_SCREEN_READER_MANUAL_GUIDE.md` | `10b0499b1ad9661039d8e1222d63dbbb41ceecf44b40932d7aa734c1f7862b94` |
| `PHASE_R03C_2_6_GATE_STATUS.md` (updated) | `8b1cc2520e6e0ec21b29af25eedeb2b15368f0c267dcab18a972ea9453470f17` |
| `PHASE_R03C_3_IMPLEMENTATION_PLAN.md` (updated) | `e07c6f0c76058144525c527718dc9ec1aef8c63fdef5ce9126dea91688b4f89d` |
| `PHASE_R03C4_TECHNICAL_QA_CLOSURE_REPORT.md` (this report) | Computed after finalization; a file cannot contain its own hash |
| `PHASE_R03C4_EVIDENCE_MANIFEST.md` | Computed after finalization; not embedded here |

## 19. Verdict

**ACTION REQUIRED — VALIDATION REMAINS OPEN.**

R03C.4 verified the local implementation, exact content, responsive layout, keyboard behavior,
Chrome/Edge rendering, no-JS resilience, contrast, and formal HTML/CSS conformance. The remaining
mandatory checks — automated accessibility audit, Firefox, WebKit, and screen-reader verification —
were not executed because the required tooling is unavailable, and the owner has not accepted those
limitations. M-03 and trademark remain open/pending. M-18 remains **CLOSED — NOT AUTHORIZED**.

No source was modified. No Git write, deployment, publication, DNS/TLS, hosting, or provider change
occurred. The phase stops here.
