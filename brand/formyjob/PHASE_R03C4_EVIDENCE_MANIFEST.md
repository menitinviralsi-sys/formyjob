# PHASE R03C.4 — Evidence Manifest

| Field | Value |
|---|---|
| Project | FormyJob |
| Phase | R03C.4 — Technical QA Closure |
| Generated | 2026-12-07, 11:21 +07:00 (UTC 04:21) |
| Evidence root | `brand/formyjob/local-preview/R03C3/qa-evidence/R03C4/` |
| QA verdict | **ACTION REQUIRED — VALIDATION REMAINS OPEN** |
| Source modified | **NO** |
| Publication | **NOT AUTHORIZED** |
| New evidence files | **17** |
| New R03C.4 documents | **4** |
| Additive documents updated | **2** |

This manifest inventories the evidence created by R03C.4 and distinguishes it from preserved
R03C.3.1/R03C.3.2 evidence. All new evidence is local, read-only, and confined to the R03C3 working
copy's QA evidence directory. No screenshot, source file, or report was uploaded externally.

## 1. Scope and integrity statement

- Page under test: `brand/formyjob/local-preview/R03C3/index.html`.
- Preview: `http://127.0.0.1:8765/` only. A pre-existing loopback listener (PID 16040) was observed
  before and during testing; R03C.4 did not start it, and it was no longer listening at the final
  recheck.
- Tested browsers: Google Chrome `158.0.8127.108` and Microsoft Edge `158.0.4370.61`.
- No package, browser, extension, validator, or automation library was installed or downloaded.
- No source, asset, mirror, backup, Android, backend, database, environment, or provider file was
  modified.
- No Git write, mirror synchronization, deployment, DNS/TLS/hosting change, or publication occurred.

## 2. Tool and environment inventory

| Tool / environment | Version or result | Use in R03C.4 |
|---|---|---|
| Windows | Windows 11 Home Single Language, version `10.0.26300`, build `26300` | Host environment |
| Google Chrome | `158.0.8127.108` | Browser QA |
| Microsoft Edge | `158.0.4370.61` | Browser QA |
| Node.js | `24.21.0` | CDP harness (built-in `fetch`/`WebSocket`) |
| Python | `3.13.17` | Content, contrast, and source-scan checks |
| Java | Oracle Java `24.0.1` (build 24.0.1+9-30) | Nu Html Checker runtime |
| PowerShell | Windows PowerShell 5.1, `Get-FileHash` | SHA-256 integrity checks |
| Nu Html Checker | Bundled NetBeans 21 `validator.jar`; version output `[unknown version]` | Formal HTML/CSS/SVG validation |
| Validator JAR SHA-256 | `cc6271c9543b584d8aaa12285fbe58ad17807d2b8557c73129ba3589db7def54` | Tool identity |
| Windows Narrator | `10.0.26100.8972` — installed, **not launched** | Screen-reader availability audit only |
| NVDA | **ABSENT** | Not used |
| Firefox | **ABSENT** — no executable, App Paths entry, Start Menu entry, or Appx package | NOT TESTED |
| WebKit / Safari | **ABSENT** — no engine or Safari executable | NOT TESTED |
| Playwright browsers | **ABSENT** — `ms-playwright` directory not present | NOT TESTED |
| Cached Playwright package | `1.65.2` in npm `_npx` cache; browser binaries absent | **Not used** |
| axe-core | Not installed; cached tarballs only | **NOT TESTED** |
| Lighthouse | No CLI/package found; DevTools panel not automated | **NOT TESTED** |
| axe extension | Not installed in Chrome or Edge profiles | **NOT TESTED** |

### 2.1 Validator dependency note

The NetBeans `validator.jar` required existing dependency jars to run. The classpath assembled from
the already-installed NetBeans and Android Studio installations included:

- `C:\Program Files\NetBeans-21\netbeans\ide\modules\ext\validator.jar` (and the `ext` jar set)
- `html5-parser.jar`, `jing.jar`, `galimatias.jar`
- `httpclient-4.5.13.jar`, `httpcore-4.4.13.jar`, `org-apache-commons-logging.jar`
- Android Studio `jetty-util-9.4.51.v20230217.jar` and
  `jetty-util-ajax-9.4.51.v20230217.jar`

No jar was copied into the project. No dependency was installed or downloaded.

## 3. Commands and methods

### 3.1 Integrity hashes

```powershell
Get-FileHash <file> -Algorithm SHA256
```

Applied to the six R03C3 files, the 12 protected website/release-mirror files, and the backup archive.

### 3.2 Nu Html Checker

Invocation pattern:

```text
java -cp <assembled existing NetBeans/Android Studio jars> ^
  nu.validator.client.SimpleCommandLineValidator ^
  --format json --no-langdetect --stdout <index.html>

java -cp <same> nu.validator.client.SimpleCommandLineValidator ^
  --format json --no-langdetect --stdout --css <styles.css>

java -cp <same> nu.validator.client.SimpleCommandLineValidator ^
  --format json --no-langdetect --stdout --svg <favicon.svg>
```

The output files are UTF-16LE with a BOM; the JSON payloads are `{"messages":[]}` for HTML and CSS.
The stderr logs contain only the Jetty `INFO` initialization line.

### 3.3 Browser QA harness

```text
node %TEMP%\opencode\r03c4-qa\harness.js chrome 9333 <browser-qa-chrome.json> <qa-evidence/R03C4>
node %TEMP%\opencode\r03c4-qa\harness.js edge   9334 <browser-qa-edge.json>   <qa-evidence/R03C4>
```

The harness launched each installed browser headlessly with a disposable profile, enabled CDP
`Page`, `Runtime`, `Network`, `Log`, and `Accessibility` domains, and exercised the page at the
recorded viewports. No browser extension or npm package was used.

### 3.4 Content, contrast, and source scan

- Python `HTMLParser` extracted the 18 `data-copy-section` blocks and compared normalized text with
  the approved strings.
- Contrast was computed from the CSS custom properties using the WCAG 2.2 relative-luminance
  formula; it was not sampled from images.
- The source scan used regular expressions for URLs, emails, API paths, credential terms, provider
  names, authentication markup, and public metadata.

## 4. New evidence inventory

All hashes were computed after the final browser rerun and regeneration of the content, contrast,
and source-scan files.

| # | File | Bytes | SHA-256 | Purpose |
|---:|---|---:|---|---|
| 1 | `browser-qa-chrome.json` | 38,983 | `492a4aa0b3c8ee828a0cac2643f81ef87d78ad3fbab87aaf36b93feb570428fd` | Chrome layout, content, forward/reverse keyboard, AX tree, preferences, JS-failure results |
| 2 | `browser-qa-edge.json` | 38,985 | `80f5d53cb0967cd67a5ca490c22d57f518686f7f8d346fc3bdc093f5362e171d` | Edge results using the same harness |
| 3 | `chrome-desktop-1280x800.png` | 47,857 | `105df94b207a2532d136f677329f1549d74a8859fa597d303a7bb04100d8c4bc` | Chrome desktop capture |
| 4 | `chrome-mobile-390x844.png` | 38,164 | `309750f099bbd48d31d0da525894a88b5faa610b426b3f78f5d74e74ea56042b` | Chrome mobile closed capture |
| 5 | `chrome-mobile-nav-open-390x844.png` | 26,257 | `2d9de3577c1a9f5dec74f1c8ba5686f2036a1bbe279a26b3c0290b0d9d0da036` | Chrome mobile menu-open capture |
| 6 | `content-verification.json` | 10,435 | `832289a75420ba63409882672a1252bf258efd256a404b29f056c100bbb93608` | Exact 18-section and metadata comparison |
| 7 | `contrast-verification.json` | 11,078 | `f2920184d666bb597cd3708f2cb29d13e937b2c5e5250187cb5f65ad94f701ae` | 27-pair WCAG contrast calculation |
| 8 | `edge-desktop-1280x800.png` | 47,857 | `105df94b207a2532d136f677329f1549d74a8859fa597d303a7bb04100d8c4bc` | Edge desktop capture; byte-identical to Chrome |
| 9 | `edge-mobile-390x844.png` | 38,164 | `309750f099bbd48d31d0da525894a88b5faa610b426b3f78f5d74e74ea56042b` | Edge mobile closed; byte-identical to Chrome |
| 10 | `edge-mobile-nav-open-390x844.png` | 26,257 | `2d9de3577c1a9f5dec74f1c8ba5686f2036a1bbe279a26b3c0290b0d9d0da036` | Edge mobile menu-open; byte-identical to Chrome |
| 11 | `nu-validator-css.json` | 36 | `b6e0a1db6fd78d635b90f05edee4be23a85498d1cd56e48e14cba5e743bb0020` | CSS validation payload `{"messages":[]}` |
| 12 | `nu-validator-css.stderr.log` | 894 | `df0fe80e9419c8a009e942e9158fc6e83efbd0e7bd02582e9ac880a8a7df42b7` | CSS validator stderr; Jetty INFO only |
| 13 | `nu-validator-html.json` | 36 | `b6e0a1db6fd78d635b90f05edee4be23a85498d1cd56e48e14cba5e743bb0020` | HTML validation payload `{"messages":[]}` |
| 14 | `nu-validator-html.stderr.log` | 894 | `3bd964c36a70517acc3cdfba270548cb93e062098d2836e526a4652e35201ad1` | HTML validator stderr; Jetty INFO only |
| 15 | `nu-validator-svg.json` | 810 | `7e6433f3e804db0fb8a04d575a726d551a37fa2e25421a3ef45fc12e25340e16` | SVG validation: one `aria-label` error |
| 16 | `nu-validator-svg.stderr.log` | 894 | `9bff2cb5feb1315b95b0cb6a9023f60a3280519649be50a3f9dfba7fe25f7a2d` | SVG validator stderr; Jetty INFO only |
| 17 | `source-scan.json` | 1,589 | `d371d0cb7aaf7b5540ac3f4bca3a92e0af387d720acb2a93be7885b42ad87c88` | Credentials, endpoints, auth UI, metadata scan |

### 4.1 Screenshot inspection

- `chrome-desktop-1280x800.png` was visually inspected: header, hero, body content, and layout
  appearance are correct.
- `chrome-mobile-390x844.png` was visually inspected: compact header, focused menu button, hero,
  and single-column content are correct.
- `chrome-mobile-nav-open-390x844.png` was visually inspected: the six-link menu is visible and
  aligned within the viewport.
- Edge captures are byte-identical to the corresponding Chrome captures, so the same rendered
  pixels were reviewed. This does **not** create independent-engine evidence.

## 5. Test-to-evidence mapping

| Test | Primary evidence | Result |
|---|---|---|
| Pre-QA six-file integrity | This manifest §1; report §3.1 | **PASS** |
| 12 protected files | Report §3.2 | **PASS** |
| Backup archive | Report §3.3 | **PASS** |
| Git read-only state | Report §3.4 | **PASS** |
| HTML conformance | `nu-validator-html.json`; `nu-validator-html.stderr.log` | **PASS** |
| CSS validation | `nu-validator-css.json`; `nu-validator-css.stderr.log` | **PASS** |
| SVG validation | `nu-validator-svg.json`; `nu-validator-svg.stderr.log` | **FAIL — unreferenced asset** |
| Chrome QA | `browser-qa-chrome.json`; three Chrome PNGs | **PASS** |
| Edge QA | `browser-qa-edge.json`; three Edge PNGs | **PASS** |
| Responsive widths | Browser JSON `layouts` arrays | **PASS** |
| Keyboard and skip link — forward | Browser JSON `tabOrder`, `skipLink*` | **PASS** |
| Keyboard — reverse (Shift+Tab) | Browser JSON `shiftTabStart`, `shiftTabOrder` | **PASS** — page focus order reversible; first reverse step lands on `body` at the browser boundary |
| Mobile menu and Escape | Browser JSON `mobileAfterEnter`, `mobileAfterSpace`, `mobileAfter*Escape` | **PASS** |
| Accessibility tree | Browser JSON `accessibility`, `mobileAccessibility`, `mobileOpenAccessibility` | **PASS — structural only** |
| Reduced motion | Browser JSON `reducedMotion` | **PASS** |
| Forced colors | Browser JSON `forcedColors` | **PASS** |
| No-JS / blocked JS | Browser JSON `noJs`, `blockedJs` | **PASS** |
| 18-section content | `content-verification.json` | **PASS** |
| Exact metadata strings | `content-verification.json` | **PASS** |
| Contrast | `contrast-verification.json` | **PASS** |
| Credentials/endpoints/UI exclusion | `source-scan.json` | **PASS** |
| Screen reader | No execution evidence | **NOT TESTED** |
| Firefox / WebKit | No execution evidence | **NOT TESTED** |
| axe / Lighthouse | No execution evidence | **NOT TESTED** |

## 6. Preserved prior evidence

The following evidence was **not** recreated or altered by R03C.4. It remains the basis for the
preserved prior PASS results cited in the report.

| Prior evidence | Location | R03C.4 treatment |
|---|---|---|
| R03C.3.1 QA report and evidence | `brand/formyjob/PHASE_R03C_3_1_QA_REPORT.md`; `local-preview/R03C3/qa-evidence/` | Preserved; prior JS-failure, keyboard, reduced-motion, forced-color, contrast, and layout results cited as prior |
| R03C.3.2 QA report | `local-preview/R03C3/R03C3_2_QA_VERIFICATION_REPORT.md` | Preserved; actual 200% zoom PASS cited as prior, not rerun |
| R03C.3.2 evidence manifest | `local-preview/R03C3/R03C3_2_QA_EVIDENCE_MANIFEST.md` | Preserved; its 14 evidence files were not modified |
| R03C.3.2 browser smoke evidence | `local-preview/R03C3/qa-evidence/R03C3.2/` | Preserved; superseded in R03C.4 only by new independent runs |
| R03C.3.3 owner visual approval | `local-preview/R03C3/R03C3_3_OWNER_VISUAL_APPROVAL_RECORD.md` | Preserved; no visual change requested |

## 7. Documentation hashes

| Document | SHA-256 |
|---|---|
| `brand/formyjob/PHASE_R03C4_TECHNICAL_QA_CLOSURE_REPORT.md` | `a3e723ee165f09ce43ba27adaf2d2eaaabafee12b1f23670a4ef99d219ae3e48` |
| `brand/formyjob/PHASE_R03C4_REMAINING_VALIDATION_CHECKLIST.md` | `acd1ba13300314587cee9ee15ceba7039ed58c7675bc4cff0ab17ea87f4a0812` |
| `brand/formyjob/PHASE_R03C4_SCREEN_READER_MANUAL_GUIDE.md` | `10b0499b1ad9661039d8e1222d63dbbb41ceecf44b40932d7aa734c1f7862b94` |
| `brand/formyjob/PHASE_R03C_2_6_GATE_STATUS.md` (updated) | `8b1cc2520e6e0ec21b29af25eedeb2b15368f0c267dcab18a972ea9453470f17` |
| `brand/formyjob/PHASE_R03C_3_IMPLEMENTATION_PLAN.md` (updated) | `e07c6f0c76058144525c527718dc9ec1aef8c63fdef5ce9126dea91688b4f89d` |
| `brand/formyjob/PHASE_R03C4_EVIDENCE_MANIFEST.md` (this file) | Computed after finalization; a file cannot contain its own hash |

## 8. Temporary test artifacts

These files are outside the project and are not deliverables:

| File | Bytes | SHA-256 | Purpose |
|---|---:|---|---|
| `%TEMP%\opencode\r03c4-qa\harness.js` | 21,765 | `e16cc5245d27eb16b5ca38490c2a14cd6afd4a4e4f031336a7a6b06168e2ab36` | Chrome/Edge CDP harness, including Shift+Tab dispatch |
| `%TEMP%\opencode\r03c4-qa\content-check.py` | 10,609 | `7455760535dca7a3b080456b4441bafab842e11a8a0553151584056e5966bb53` | Content verification script |
| `%TEMP%\opencode\r03c4-qa\contrast-and-scan.py` | 9,090 | `26d852499320d463309e6214eef7c028e73882b13f5f5b78140e52386e09fad7` | Contrast and source-scan script |

Disposable browser profiles were created under `%TEMP%` and removed by the harness. The browser
processes were terminated after each run.

## 9. What the evidence does not prove

| Evidence | Does not prove |
|---|---|
| Nu HTML/CSS PASS | Accessibility, screen-reader output, or cross-browser behavior |
| Nu SVG FAIL | A page-rendering defect; the SVG is unreferenced |
| Chrome/Edge PASS | Firefox, WebKit, or independent-engine compatibility |
| Accessibility-tree JSON | Actual screen-reader announcements |
| Contrast calculations | Rendered color after browser extensions or forced-colors overrides; forced colors were separately emulated |
| Screenshots | Full interaction coverage or screen-reader output |
| Source scan | Legal rights, trademark clearance, or runtime security |
| Prior 200% zoom | A new R03C.4 execution; it is preserved prior evidence |

## 10. Integrity and safety confirmation

| Check | Result |
|---|---|
| Six R03C3 hashes | **MATCH** |
| 12 protected hashes | **MATCH** |
| Backup hash | **MATCH** |
| Git branch/status | `main` unborn; no project commits, staged files, or remotes; host-managed `refs/agents/...` checkpoints are outside project history |
| Source, mirror, backup modified | **NO** |
| Git staged/committed/pushed | **NO** |
| Deployment/publication | **NO** |
| DNS/TLS/hosting/provider change | **NO** |
| External upload | **NO** |
| New files outside approved locations | **NO** — evidence under `qa-evidence/R03C4/`; documents under `brand/formyjob/`; temp scripts outside the project |
| Preview server started by R03C.4 | **NO** |
| Pre-existing listener | `127.0.0.1:8765`, PID 16040 — observed before/during testing; not listening at final recheck; R03C.4 did not start or stop it |

## 11. References

- [R03C.4 technical QA closure report](PHASE_R03C4_TECHNICAL_QA_CLOSURE_REPORT.md)
- [R03C.4 remaining validation checklist](PHASE_R03C4_REMAINING_VALIDATION_CHECKLIST.md)
- [R03C.4 screen-reader manual guide](PHASE_R03C4_SCREEN_READER_MANUAL_GUIDE.md)
- [R03C gate status register](PHASE_R03C_2_6_GATE_STATUS.md)
- [R03C.3 implementation plan](PHASE_R03C_3_IMPLEMENTATION_PLAN.md)
- [R03C.3.2 QA verification report](local-preview/R03C3/R03C3_2_QA_VERIFICATION_REPORT.md)
- [R03C.3.3 owner visual approval record](local-preview/R03C3/R03C3_3_OWNER_VISUAL_APPROVAL_RECORD.md)
