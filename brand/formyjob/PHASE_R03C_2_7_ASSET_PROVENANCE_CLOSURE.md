# PHASE R03C.2.7 — Asset Provenance Closure Review

| Field | Value |
|---|---|
| Project | FormyJob |
| Date | 2026-12-06 |
| Mode | Read-only candidate inspection and documentation |
| Rights status | **OWNER ACKNOWLEDGED — EVIDENCE NOT CLOSED** |
| Production use | **NOT AUTHORIZED BY THIS REVIEW** |

This is an evidence audit, not a legal opinion or a claim of copyright, license, or trademark
clearance. Owner design approval and Candidate B selection are recorded separately from creator
identity, assignment, and rights evidence.

## Evidence inspected

- [R03C.2.2 owner decision record](PHASE_R03C.2.2_OWNER_DECISION_RECORD.md)
- [R03C.2.2 asset approval checklist](approval-candidates/R03C.2.2/ASSET_APPROVAL_CHECKLIST.md)
- [R03C.2 provenance register](approval-candidates/R03C.2/ASSET_PROVENANCE_REGISTER.md)
- [R03C.2.3.1 Candidate B selection record](PHASE_R03C.2.3.1_OWNER_SELECTION_RECORD.md)
- [R03C.2.3 provenance update](approval-candidates/R03C.2.3/ASSET_PROVENANCE_UPDATE.md)
- [R03C.2.4 asset approval matrix](PHASE_R03C_2_4_ASSET_APPROVAL_MATRIX.md)
- [Brand asset manifest](BRAND_ASSET_MANIFEST.md)
- [Existing package generation script](validation/generate_assets.py)
- [Existing package validation script](validation/validate_assets.py)
- The actual candidate SVG, PNG, and ICO files listed below.

The actual files were read, parsed or decoded, and SHA-256 hashed. The generic validation script was
inspected but not executed; it writes `validation/VALIDATION_REPORT.md`.

## File-level evidence matrix

| Candidate | Actual file and SHA-256 | Geometry / generation evidence | Font and third-party dependency | Owner status and unresolved rights |
|---|---|---|---|---|
| Main standalone symbol | `approval-candidates/R03C.2/logo/formyjob-symbol-candidate.svg` — `5E7255BEB4EC42415C92E550F7E9563681B9271610977CD061D13E4D0A0ECC1A` | Valid self-contained SVG, `viewBox="0 0 512 512"`. The file contains rounded tile, connector paths, nodes, and completion-mark geometry. The R03C.2 register describes it as manually drawn project geometry; the SVG is the available source file. | No rendered text/font elements or external references were found. SVG `<title>` and `<desc>` are accessible descriptions, not font-rendered artwork. | **OWNER APPROVED — MAIN SYMBOL ONLY.** The file and prior register do not identify the human creator, creation record, or assignment/licence chain. |
| Light variation | `approval-candidates/R03C.2/logo/formyjob-symbol-light-candidate.svg` — `FB59B29CE93A508776292C0ADE80DE424F818CDE47EDAB30B4BAAD9784FE093A` | Valid 512 viewBox SVG; uses the primary symbol geometry and light-surface palette. | No rendered text/font elements or external references found. | **OWNER APPROVED — LISTED SVG ONLY.** Creator and rights evidence remain open. |
| Dark variation | `approval-candidates/R03C.2/logo/formyjob-symbol-dark-candidate.svg` — `A7E0BF1D37A289CACAE17A6ED085461F505BB8988CF3E6C3E39D1AAB32EF8823` | Valid 512 viewBox SVG; contrast-oriented tile and node colors. | No rendered text/font elements or external references found. | **OWNER APPROVED — LISTED SVG ONLY.** Creator and rights evidence remain open. |
| Monochrome variation | `approval-candidates/R03C.2/logo/formyjob-symbol-monochrome-candidate.svg` — `B0A957CC5DF605E96219DF9DBB089E6EA8248DCBBBAD4422D7687AC2D2B860DF` | Valid 512 viewBox SVG; one-color treatment with white/brand-ink paths. | No rendered text/font elements or external references found. | **OWNER APPROVED — LISTED SVG ONLY.** Creator and rights evidence remain open. |
| Favicon 16 PNG | `approval-candidates/R03C.2/favicon/favicon-16.png` — 16 × 16 RGBA — `A10C34D4DD6DA19EEFF1B6578241BE5C7BA250119A064A95DD3CC554A5511D39` | Readable, nonblank raster. R03C.2 records describe these as symbol raster/downsample outputs; no candidate-specific generator script was found. | No font dependency or PNG text chunk found. | **OWNER APPROVED — D4 FAVICON GROUP, EXACT FILE.** Asset ownership evidence remains open. |
| Favicon 32 PNG | `approval-candidates/R03C.2/favicon/favicon-32.png` — 32 × 32 RGBA — `B49BF4B83142BE446C4C6C60E28AD382DF69C48F4095410C8AE6EAB4B50D57DB` | Readable, nonblank raster; generator is described in the register but not reproducible from a candidate-specific script. | No font dependency or PNG text chunk found. | **OWNER APPROVED — D4 FAVICON GROUP, EXACT FILE.** Rights evidence remains open. |
| Favicon 48 PNG | `approval-candidates/R03C.2/favicon/favicon-48.png` — 48 × 48 RGBA — `0AB46DCEE6AEA335E7DBB2D1D7BF309FDCC6C42543628E7B0950959DA62F2FB7` | Readable, nonblank raster; generator is described in the register but not reproducible from a candidate-specific script. | No font dependency or PNG text chunk found. | **OWNER APPROVED — D4 FAVICON GROUP, EXACT FILE.** Rights evidence remains open. |
| Apple touch icon PNG | `approval-candidates/R03C.2/favicon/apple-touch-icon-candidate.png` — 180 × 180 RGBA — `51841EF3725B5BCD5AC8AA3B1FCEAC52D6E1C7E1F77F36B629E3BA2100FC639B` | Readable, nonblank raster; source register describes a symbol raster output. | No font dependency or PNG text chunk found. | **OWNER APPROVED — D4 FAVICON GROUP, EXACT FILE.** Rights evidence remains open. |
| Favicon-group 192 PNG | `approval-candidates/R03C.2/favicon/icon-192-candidate.png` — 192 × 192 RGBA — `BF1C222E2B5FF324F770A0DBCD6857179A9A0BBE52AFAA1D36D912638A95F247` | Readable, nonblank raster. | No font dependency or PNG text chunk found. | **OWNER APPROVED — D4 FAVICON GROUP, EXACT PATH ONLY.** Does not approve the separately classified web-icon scope. |
| Favicon-group 512 PNG | `approval-candidates/R03C.2/favicon/icon-512-candidate.png` — 512 × 512 RGBA — `7CFBB3E58C8326700DC5ECD87964094234C25893C00D46AD64BB09D19AF6AD84` | Readable, nonblank raster. | No font dependency or PNG text chunk found. | **OWNER APPROVED — D4 FAVICON GROUP, EXACT PATH ONLY.** Does not approve the separately classified web-icon scope. |
| Favicon ICO | `approval-candidates/R03C.2/favicon/favicon.ico` — embedded 16, 32, and 48 px frames — `6F45D02976D1427CD8CBEDEDBF27422F126A1CB580681C163B9DCB676F04BF13` | Readable; actual embedded frame sizes are 16 × 16, 32 × 32, and 48 × 48. | No font dependency. | **OWNER APPROVED — D4 FAVICON GROUP, EXACT FILE.** Rights evidence remains open. |
| Social image Candidate B — Dark Flow | `approval-candidates/R03C.2.3/formyjob-og-concept-b-dark-flow.png` — 1200 × 630 RGB — `F9813D058855469CD1F5115F024D014B838005BE2E7922ECCA6788B96B30258A` | Readable, nonblank, visually reviewed. The R03C.2.3 record describes locally drawn geometric flow shapes and a raster recreation of the approved symbol; no candidate-specific generation script is present in the inspected project tree. | No font dependency; no PNG text chunk or visible embedded text found. No external image or font reference is embedded. | **OWNER SELECTED — NOT PRODUCTION AUTHORIZED.** The selection record does not establish creator assignment or artwork rights. |

### Separately classified web icons

These are different paths, even though their bytes currently match the same-sized favicon-group PNGs:

| Pending file | Actual evidence | Status |
|---|---|---|
| `approval-candidates/R03C.2/icons/formyjob-192-candidate.png` | 192 × 192 RGBA; SHA-256 `BF1C222E2B5FF324F770A0DBCD6857179A9A0BBE52AFAA1D36D912638A95F247`; hash matches the favicon-group 192 PNG | **PENDING SCOPE CONFIRMATION** |
| `approval-candidates/R03C.2/icons/formyjob-512-candidate.png` | 512 × 512 RGBA; SHA-256 `7CFBB3E58C8326700DC5ECD87964094234C25893C00D46AD64BB09D19AF6AD84`; hash matches the favicon-group 512 PNG | **PENDING SCOPE CONFIRMATION** |

Matching hashes do not merge the separate approval scopes.

## Provenance and generation findings

1. **Original geometry:** The approved primary SVG is an inspectable source artifact. The existing
   register says its paths and circles were manually created for R03C.2, but no creator identity,
   dated creation log, source-control history, commissioning record, assignment, or licence was
   found. A file's presence and owner design approval are not proof of copyright ownership.
2. **Software:** The R03C.2.3 provenance record states Python and Pillow 13.0.0 for Candidate B.
   The inspected `validation/generate_assets.py` is a broader R03A package generator: it writes
   different package paths, uses Pillow, and contains Windows Segoe UI/Arial font selection for
   text-bearing assets. It does not generate the isolated R03C.2 candidate paths. No separate
   R03C.2/R03C.2.3 source script, environment lock, or run log was found to independently reproduce
   these exact candidate files. The reported Pillow version is therefore documented provenance,
   not independently verified generator evidence.
3. **Fonts:** The approved symbol SVGs contain no rendered text or font dependency. The inspected
   favicon PNG/ICO and Candidate B have no font dependency. The old package generator's font
   fallback does not establish that a font was used for these text-free candidates.
4. **Third parties and licences:** No external references were found in the candidate SVGs; no
   third-party image or font dependency is recorded for Candidate B or the favicon group. Pillow is
   a generation-time tool named in prior records, not an embedded asset dependency, and its own
   software licence would not prove ownership of the generated artwork. No rights/assignment
   evidence for the underlying symbol or compositions was found.
5. **Root Concept B artwork:** The separate
   `concepts/concept-b/concept.svg` is not the same file as the approved R03C.2 symbol candidate.
   The visual direction decision does not establish a creator or rights chain for either asset.

## Required evidence to close D6 / M-03

- Identify each human creator and the source of each original geometry/composition.
- Obtain dated, attributable creation records or original editable files and establish who owns the
  work.
- If created for the project by a contractor, employee, or third party, retain the signed
  assignment/licence or other applicable written rights evidence, including commercial web use and
  derivative/raster rights.
- If any external material, tool-generated artwork, font, or template was used, identify its exact
  source and preserve applicable licence terms and notices.
- Reconcile the candidate-specific source and generation process with the actual SHA-256 inventory.
- Record the owner's explicit rights/provenance decision only after reviewing the evidence.

Trademark/name availability is separate and remains **PENDING**. No legal copyright, licence, or
trademark clearance is claimed here.

## Current decisions

- Main symbol and listed SVG variations: **OWNER APPROVED — SCOPED CANDIDATES**.
- HTML wordmark: **APPROVED — SVG SYMBOL + HTML TEXT `FormyJob` FORMAT ONLY**.
- Favicon PNG/ICO group: **OWNER APPROVED — LISTED FILES ONLY**.
- Separate web icons: **PENDING SCOPE CONFIRMATION**.
- Candidate B: **OWNER SELECTED — NOT PRODUCTION AUTHORIZED**.
- D6: **OWNER ACKNOWLEDGED — EVIDENCE NOT CLOSED**.
- M-03: **PARTIALLY APPROVED / RIGHTS EVIDENCE OPEN**.
- Trademark: **PENDING**.

## Related records

- [R03C.2.6 gate status](PHASE_R03C_2_6_GATE_STATUS.md)
- [R03C.2.4 asset approval matrix](PHASE_R03C_2_4_ASSET_APPROVAL_MATRIX.md)
- [R03C.2.2 owner decision record](PHASE_R03C.2.2_OWNER_DECISION_RECORD.md)
- [R03C.2.3.1 owner selection record](PHASE_R03C.2.3.1_OWNER_SELECTION_RECORD.md)
- [Brand guidelines](BRAND_GUIDELINES.md)
