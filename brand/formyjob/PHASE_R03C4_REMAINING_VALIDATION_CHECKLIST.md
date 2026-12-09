# PHASE R03C.4 — Remaining Validation Checklist

| Field | Value |
|---|---|
| Project | FormyJob |
| Phase | R03C.4 — Technical QA Closure |
| Date | 2026-12-07 |
| Target | `brand/formyjob/local-preview/R03C3/` |
| QA verdict | **ACTION REQUIRED — VALIDATION REMAINS OPEN** |
| Remaining items closed by this checklist | **NONE** |
| Owner decision required | **YES — separate decision request below** |
| Publication | **NOT AUTHORIZED** |
| M-18 | **CLOSED — NOT AUTHORIZED** |

This checklist records the validation that R03C.4 could not complete with the tools already
installed. It does not close any item, does not approve an exception on the owner's behalf, and
does not authorize publication, deployment, source changes, installation, or external upload.

## 1. Current validation state

| Area | R03C.4 status | Evidence basis |
|---|---|---|
| Six-file local implementation integrity | **PASS** | All six R03C3 SHA-256 values match the R03C.3 baseline |
| Protected website/release mirror | **PASS** | All 12 protected SHA-256 values match |
| Backup archive | **PASS** | SHA-256 `be1de600…e259` matches |
| Approved title, tagline, product and SEO description | **PASS** | `content-verification.json` |
| 18 approved copy sections | **PASS** | 18/18 exact matches in `content-verification.json` |
| Six navigation labels and destinations | **PASS** | 6/6 resolved; no duplicate IDs |
| Responsive layout at nine widths | **PASS** | Chrome and Edge, 320–1920 px, no horizontal overflow |
| Keyboard, skip link, mobile menu, Escape focus return | **PASS** | Chrome and Edge CDP runs |
| Reduced motion and forced colors | **PASS** | Chrome and Edge emulation |
| No-JS and blocked-`main.js` content visibility | **PASS** | Chrome and Edge, 18/18 sections visible |
| Contrast from implemented CSS tokens | **PASS** | 27/27 text and non-text pairs |
| Formal HTML conformance | **PASS** | Nu Html Checker: `{"messages":[]}` |
| Formal CSS validation | **PASS** | Nu Html Checker: `{"messages":[]}` |
| Formal SVG validation | **FAIL — unreferenced legacy asset** | One `aria-label` error in `assets/favicon.svg`; not referenced by the page |
| Chrome compatibility | **PASS** | Chrome 158.0.8127.108 |
| Microsoft Edge compatibility | **PASS** | Edge 158.0.4370.61; Chromium-based, not an independent engine |
| Firefox compatibility | **NOT TESTED** | Not installed; installation is prohibited |
| WebKit compatibility | **NOT TESTED** | No engine or Playwright browser cache installed |
| axe or equivalent automated audit | **NOT TESTED** | No installed automation entry point |
| Lighthouse accessibility audit | **NOT TESTED** | No local Lighthouse CLI or supported headless entry point; DevTools panel was not driven |
| Screen-reader verification | **NOT TESTED** | Narrator cannot be safely automated/audio-verified; NVDA absent |
| Actual 200% browser zoom | **PASS — prior evidence preserved** | R03C.3.2; not rerun in R03C.4 |
| M-03 asset rights/provenance | **OPEN** | Unchanged |
| Trademark/name clearance | **PENDING** | Unchanged |
| Publication/deployment | **NOT AUTHORIZED** | Unchanged |

## 2. Remaining validation items

### R03C4-V1 — Automated accessibility audit (axe or equivalent)

| Field | Value |
|---|---|
| Status | **NOT TESTED** |
| Blocker | No axe-core package, axe browser extension, axe CLI, Lighthouse CLI, or equivalent local audit entry point is installed. A cached `axe-core` tarball exists in the npm cache, but extracting or installing it would violate the no-install/no-download restriction. |
| What was checked | `Get-Command axe`, `Get-Command lighthouse`, global npm root, project and global Node resolution, Chrome and Edge extension directories, Chrome application files, and the Python package list |
| What would close it | A genuinely executed audit with recorded tool name and version, exact configuration, page URL, complete findings, and triage of each finding |
| Constraints | Do not install a package or extension without separate owner authorization. Manual accessibility-tree and keyboard checks are not axe-equivalent and cannot close this item. |
| Owner action | Either accept the limitation for the local milestone or authorize a later, separately scoped audit environment |

### R03C4-V2 — Firefox compatibility

| Field | Value |
|---|---|
| Status | **NOT TESTED** |
| Blocker | No Firefox executable, App Paths entry, Start Menu entry, or Appx package was found. |
| What would close it | A real Firefox launch against the loopback page, recorded version, and the same content, overflow, navigation, and keyboard checks used in R03C.4 |
| Constraints | Do not install Firefox. Chrome and Edge share the Chromium engine and do not establish Firefox compatibility. |
| Owner action | Accept the limitation or authorize a later Firefox test where the browser already exists |

### R03C4-V3 — WebKit/Safari compatibility

| Field | Value |
|---|---|
| Status | **NOT TESTED** |
| Blocker | No WebKit engine, Safari executable, Playwright browser cache (`ms-playwright` absent), or WebKit build was found. A cached Playwright package exists, but its browser binaries are absent and installing them is prohibited. |
| What would close it | A real WebKit or Safari launch against the loopback page with recorded engine version and the same checks used in R03C.4 |
| Constraints | Do not install a WebKit build or Playwright browser. Chromium results do not establish WebKit compatibility. |
| Owner action | Accept the limitation or authorize a later WebKit test in a suitable environment |

### R03C4-V4 — Screen-reader verification

| Field | Value |
|---|---|
| Status | **NOT TESTED** |
| Blocker | Windows Narrator `10.0.26100.8972` is installed but cannot be safely automated or audio-verified in this non-interactive session without changing the owner's desktop session. NVDA is not installed. |
| What would close it | A manual run using [`PHASE_R03C4_SCREEN_READER_MANUAL_GUIDE.md`](PHASE_R03C4_SCREEN_READER_MANUAL_GUIDE.md), with the actual announcements recorded, tester name, date, screen-reader version, voice, and pass/fail per test |
| Constraints | Do not treat the browser accessibility tree, DOM inspection, or this guide as screen-reader evidence. Do not launch Narrator automatically on the owner's behalf. |
| Owner action | Perform the manual guide or accept the limitation |

### R03C4-V5 — Owner acceptance of remaining limitations

| Field | Value |
|---|---|
| Status | **OPEN — OWNER DECISION NOT RECORDED** |
| What would close it | A documented owner decision using the request in §4, recorded in a separate owner decision record |
| Boundary | Acceptance of these limitations would permit the verdict **TECHNICAL QA COMPLETE WITH ACCEPTED LIMITATIONS** for the local milestone. It would not close M-03, trademark, M-12, or M-18, and would not authorize publication. |
| Owner action | Choose option A or B in §4, or provide an explicit alternative |

### R03C4-V6 — Unreferenced legacy `favicon.svg` conformance error

| Field | Value |
|---|---|
| Status | **FAIL — ASSET-LEVEL, NON-BLOCKING FOR THE PAGE** |
| Finding | Nu Html Checker reports: `Attribute “aria-label” not allowed on element “svg” at this point.` |
| Scope | `brand/formyjob/local-preview/R03C3/assets/favicon.svg`, which `index.html` does not reference. The page has no icon link and the accessibility tree contains no SVG. |
| Why it is non-blocking | The page's HTML validation is clean and the asset is deliberately excluded from the rendered page. It is not an M-03 rights closure and does not become production-authorized by being present in the folder. |
| What would close it | A separately authorized asset correction followed by revalidation, or an explicit owner decision to leave the unreferenced asset unchanged |
| Constraints | R03C.4 is read-only. Do not edit the SVG in this phase. Do not treat the error as a page-level HTML failure. |
| Owner action | Decide whether to defer, correct later, or remove later under a separate authorized scope |

### R03C4-V7 — Publication/release validation

| Field | Value |
|---|---|
| Status | **NOT APPLICABLE / NOT AUTHORIZED** |
| Reason | No deployment, DNS, TLS, hosting, mirror synchronization, Git write, or publication is authorized. Publication readiness is outside R03C.4. |
| Boundary | **M-18 remains CLOSED — NOT AUTHORIZED.** This checklist does not request or imply publication approval. |

## 3. Not required to close R03C.4

The following are separate gates and are not technical QA validation items:

- M-03 asset rights/provenance — **OPEN**.
- Trademark/name clearance — **PENDING**.
- M-12 domain/hosting/DNS/TLS operational verification — **UNVERIFIED**.
- M-18 publication/release — **CLOSED — NOT AUTHORIZED**.
- Android R04 and deployment R05 — **NOT STARTED**.

## 4. Owner decision request

The owner is asked to record one of the following. This request is prepared by the QA process; the
owner must make the decision. The QA process does not select an option on the owner's behalf.

**Option A — Accept the documented limitations for the local milestone:**

> Saya menerima hasil QA teknis R03C.4 dan sisa keterbatasan yang tercatat, yaitu audit aksesibilitas otomatis (axe/Lighthouse), pengujian Firefox, pengujian WebKit, dan verifikasi pembaca layar, untuk milestone pratinjau lokal ini. Persetujuan ini tidak menyatakan publikasi disetujui dan tidak menutup M-03, trademark, M-12, atau M-18.

If Option A is recorded, the R03C.4 verdict may be updated in a separate additive record to
**TECHNICAL QA COMPLETE WITH ACCEPTED LIMITATIONS**. That update must still keep publication
**NOT AUTHORIZED** and M-03/trademark **OPEN/PENDING**.

**Option B — Require further validation before acceptance:**

> Saya belum menerima sisa keterbatasan tersebut. Lanjutkan validasi yang masih kurang, atau sediakan lingkungan yang mengizinkan pengujian tersebut, sebelum QA teknis dinyatakan selesai.

If Option B is recorded, R03C.4 remains **ACTION REQUIRED — VALIDATION REMAINS OPEN**.

**Separate asset decision — R03C4-V6:**

> Saya memutuskan aset `assets/favicon.svg` yang tidak direferensikan: (a) dibiarkan unchanged untuk saat ini, atau (b) diperbaiki/dihapus dalam fase terpisah yang diotorisasi.

No option authorizes installation by itself, source modification, mirror synchronization, Git
writes, deployment, DNS/TLS/hosting changes, or publication.

## 5. Recorded owner decision

| Field | Entry |
|---|---|
| Owner name | |
| Decision | Option A / Option B / explicit alternative |
| Exact statement | |
| Date and time | |
| Asset decision for R03C4-V6 | Defer / Correct later / Remove later |
| Signature or recorded confirmation | |

## 6. Exit criteria

R03C.4 can leave **ACTION REQUIRED — VALIDATION REMAINS OPEN** only when one of these is true:

1. All four NOT TESTED items are executed with real evidence and no unresolved failure remains; or
2. The owner records Option A, accepting the documented limitations for the local milestone.

Even after either path:

- M-03 remains **OPEN** unless rights evidence is separately recorded.
- Trademark remains **PENDING** unless separate evidence is recorded.
- M-18 remains **CLOSED — NOT AUTHORIZED**.
- Publication, deployment, mirror synchronization, Git writes, and DNS/TLS/provider changes remain
  unauthorized.
- R03C.5, R03C.6, R04, and R05 are not started.

## 7. References

- [R03C.4 technical QA closure report](PHASE_R03C4_TECHNICAL_QA_CLOSURE_REPORT.md)
- [R03C.4 evidence manifest](PHASE_R03C4_EVIDENCE_MANIFEST.md)
- [R03C.4 screen-reader manual guide](PHASE_R03C4_SCREEN_READER_MANUAL_GUIDE.md)
- [R03C.3.3 owner visual approval record](local-preview/R03C3/R03C3_3_OWNER_VISUAL_APPROVAL_RECORD.md)
- [R03C.3.2 QA verification report](local-preview/R03C3/R03C3_2_QA_VERIFICATION_REPORT.md)
- [R03C gate status register](PHASE_R03C_2_6_GATE_STATUS.md)
