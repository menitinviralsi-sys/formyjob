# PHASE R03C.2.4 — Final Brand Asset & Public Copy Gate Preparation

| Field | Value |
|---|---|
| Project | FormyJob |
| Date | 2026-12-06 |
| Mode | Documentation, read-only inspection, and approval preparation |
| Verdict | **READY FOR FINAL OWNER BRAND REVIEW** |
| Source implementation | **NOT AUTHORIZED** |

This verdict means the approval-preparation package is ready for owner review. It does not mean all
asset rights, public copy, SEO, trademark, hosting, or publication gates are approved or complete.

## 1. Owner decisions reconciled

The existing records were preserved and cross-checked. No earlier decision was replaced.

| Decision | Current recorded status |
|---|---|
| Brand name | FormyJob — approved product identity; not trademark clearance |
| Visual direction | Concept B — Productivity & Connection |
| Main symbol | **OWNER APPROVED** for the exact primary SVG candidate only |
| Light/dark/monochrome variations | **OWNER APPROVED** for the three exact SVG variants in the owner record |
| HTML text wordmark | **OWNER APPROVED — FORMAT ONLY**: SVG symbol + HTML text `FormyJob`; browser/system rendering; no bundled font |
| Favicon PNG/ICO group | **OWNER APPROVED** for the exact favicon-path PNGs and ICO listed in the checklist |
| Separate web icon PNGs | **PENDING SCOPE CONFIRMATION**, despite same-size files having matching bytes in the separate favicon directory |
| Social image | **OWNER SELECTED — NOT PRODUCTION AUTHORIZED**: Candidate B |
| Candidate A | **NOT SELECTED — RETAINED AS HISTORICAL ALTERNATIVE** |
| Tagline | **APPROVED — EXACT**: `Organize Work. Move Forward Together.`; no translation |
| Product description | **APPROVED — EXACT**; retained as written in the public-copy approval document |
| Public language | Indonesian primary; exact approved English tagline is the explicit exception |
| Domain / host | `formyjob.my.id` selected; DNS, hosting and TLS remain unverified and unmodified |
| Hosting platform | GitHub Pages selected; no configuration or publication performed |
| Website scope | Static landing page only |

D6 remains **OWNER ACKNOWLEDGED — EVIDENCE NOT CLOSED**. D7 trademark/name clearance remains
**PENDING**. M-03 remains **PARTIALLY APPROVED / BLOCKED**. M-05 remains **OPEN — NO CHANGE**.
M-18 and R03C.3 remain **NOT AUTHORIZED**.

The dated additive gate entry is in
[`PHASE_R03C.2.2_GATE_STATUS.md`](PHASE_R03C.2.2_GATE_STATUS.md). The R03C.3 plan also has an
additive gate note; its prior plan text and historical phase reports were not replaced.

## 2. Asset review and provenance findings

The full file-level matrix, dimensions, hashes, approval boundaries, fonts and provenance limits are
in [`PHASE_R03C_2_4_ASSET_APPROVAL_MATRIX.md`](PHASE_R03C_2_4_ASSET_APPROVAL_MATRIX.md).

Key findings:

- The owner-approved primary and three variant assets are exact R03C.2 SVG files. The previous
  decision did not grant blanket approval to their PNG derivatives.
- The wordmark decision approves a presentation format only. It does not approve a particular
  font file, system-font license, or trademark status.
- The seven listed favicon-path files (six PNGs and ICO with 16/32/48 embedded sizes) are approved
  as the D4 group. This is not a publication grant.
- The separate `icons/formyjob-192-candidate.png` and
  `icons/formyjob-512-candidate.png` are **PENDING SCOPE CONFIRMATION**. Their SHA-256 values match
  same-sized files in `favicon/`, but their separate paths and owner scope are preserved.
- Candidate B is `approval-candidates/R03C.2.3/formyjob-og-concept-b-dark-flow.png`, 1200 x 630,
  RGB, SHA-256
  `F9813D058855469CD1F5115F024D014B838005BE2E7922ECCA6788B96B30258A`. It is selected, not
  production-authorized. Candidate A remains retained and unselected.
- The provenance register describes the symbol as project-generated manual SVG paths and circles.
  Complete creator/assignment evidence was not found in the reviewed records. No legal rights,
  third-party licensing, copyright or trademark clearance is claimed.
- Candidate B and the approved symbol/favicons have no embedded text-font dependency. The approved
  HTML wordmark uses browser/system text; no external font is bundled. Earlier R03C.2 social
  candidates depended on system-font rendering and are not selected.

The separate [trademark and rights checklist](PHASE_R03C_2_4_TRADEMARK_AND_RIGHTS_CHECKLIST.md)
identifies evidence and owner action without providing legal advice.

## 3. Public copy proposals

The complete page-copy package is
[`PHASE_R03C_2_4_PUBLIC_COPY_APPROVAL.md`](PHASE_R03C_2_4_PUBLIC_COPY_APPROVAL.md).

It preserves the approved exact English tagline and exact 179-character Indonesian product
description. Proposed items are individually marked **PROPOSED — PENDING OWNER APPROVAL** and cover:

- Page title, hero placement, short introduction and navigation.
- Personal Workspace and Team Workspace.
- Matter/Pekerjaan, Task/Tugas and Follow-up/Tindak Lanjut.
- Offline-first and synchronization explanations with the current incomplete runtime/end-to-end
  verification caveat.
- Development-status disclaimer, CTA labels, closing section and footer.
- Proposed social-sharing metadata use of the already-approved exact product description.

No proposed copy advertises registration, pricing, testimonials, statistics, app downloads,
certifications, release promises, or evidence/review features that remain unimplemented. CTA labels
are proposals only; no nonfunctional buttons were created. M-05 remains open.

## 4. SEO recommendation

All five options were re-evaluated and counted from the exact source strings. Character counts are
112, 111, 112, 108 and 95 respectively; each is under 160 characters.

Copilot recommends **Option 2**:

> FormyJob membantu individu dan tim mengatur pekerjaan, tugas, proyek, serta tindak lanjut secara terorganisasi.

Verified length: **111 characters**. It names FormyJob, represents the approved product scope, and
does not claim public availability or completed unverified features. It remains
**PROPOSED — PENDING OWNER APPROVAL**. No metadata was changed.

The full candidate text, comparisons and risks are in
[`PHASE_R03C_2_4_SEO_FINAL_RECOMMENDATION.md`](PHASE_R03C_2_4_SEO_FINAL_RECOMMENDATION.md).

## 5. Trademark, font and rights gates

- Product name decision: approved identity only.
- Trademark availability and registration: **PENDING / NOT VERIFIED**; no search, registration or
  legal opinion is claimed.
- Logo creator/assignment and original artwork rights: evidence remains open.
- D6: **OWNER ACKNOWLEDGED — EVIDENCE NOT CLOSED**.
- Font licensing: no external font bundled; no specific system font is approved or cleared.
- Candidate B: owner-selected only, not authorized for production.

See the
[trademark and rights checklist](PHASE_R03C_2_4_TRADEMARK_AND_RIGHTS_CHECKLIST.md) for evidence
requirements and owner actions.

## 6. Validation evidence

| Check | Result |
|---|---|
| Candidate B file exists and matches the selected exact filename | **PASS** |
| Candidate B image decoding | **PASS** — readable PNG |
| Candidate B format and dimensions | **PASS** — RGB, 1200 x 630 |
| Candidate B SHA-256 | **PASS** — matches the owner selection record and provenance record |
| Candidate A | **PASS** — file remains present, hash unchanged, retained as historical alternative |
| Approved exact tagline and product description | **PASS** — copied unchanged from owner-approved records |
| SEO candidate counts | **PASS** — independently recalculated; all five below 160 characters |
| Pending M-03/M-05/M-12/M-18/D6/D7 gates | **PASS** — none promoted to approved/closed |
| Actual logo, favicon and separate web-icon files | **PASS** — readable/parseable; observed dimensions and hashes recorded in the matrix |
| ICO entries | **PASS** — embedded sizes 16 x 16, 32 x 32 and 48 x 48 |
| Relative links in new/updated documents | **PASS** — verified after document creation |
| Secret-pattern scan of created Markdown | **PASS** — no matches; no secret values were accessed |
| Historical decision and phase reports | **PRESERVED** — no historical report was rewritten; current gate/plan changes are dated addenda |
| Website and release mirror | **PASS** — all 12 files match the pre-existing backup SHA-256 manifest; 0 mismatches |

No website asset, HTML, CSS, JavaScript, metadata, release mirror, Android/backend/database file,
secret, provider, DNS, hosting or TLS setting was modified. No Git remote, staging, commit, push,
pull, reset or rebase action occurred. No asset was published.

## 7. Files created or updated

### Created

- [`PHASE_R03C_2_4_ASSET_APPROVAL_MATRIX.md`](PHASE_R03C_2_4_ASSET_APPROVAL_MATRIX.md)
- [`PHASE_R03C_2_4_PUBLIC_COPY_APPROVAL.md`](PHASE_R03C_2_4_PUBLIC_COPY_APPROVAL.md)
- [`PHASE_R03C_2_4_SEO_FINAL_RECOMMENDATION.md`](PHASE_R03C_2_4_SEO_FINAL_RECOMMENDATION.md)
- [`PHASE_R03C_2_4_TRADEMARK_AND_RIGHTS_CHECKLIST.md`](PHASE_R03C_2_4_TRADEMARK_AND_RIGHTS_CHECKLIST.md)
- This report.

### Updated additively

- [`PHASE_R03C.2.2_GATE_STATUS.md`](PHASE_R03C.2.2_GATE_STATUS.md)
- [`PHASE_R03C_3_IMPLEMENTATION_PLAN.md`](PHASE_R03C_3_IMPLEMENTATION_PLAN.md)

Prior R03C.2.2 and R03C.2.3 decision records, candidate assets and historical reports remain
preserved.

## 8. Remaining owner decisions

1. Approve, revise or reject the proposed Indonesian public copy.
2. Select or reject SEO Option 2.
3. Confirm scope for the separate 192/512 web icons.
4. Provide or authorize collection of creator/assignment and rights evidence.
5. Decide whether to seek jurisdiction-specific trademark availability advice/registration.
6. Separately authorize any future source implementation, publication, or operational hosting work.

No item above is implied approved by this preparation package.

## 9. Final verdict

**READY FOR FINAL OWNER BRAND REVIEW**

This is readiness for owner review only. M-03 remains blocked in part, M-05 remains open, Candidate B
is not production-authorized, operational hosting gates remain unverified, and R03C.3 website
implementation is **NOT AUTHORIZED**.
