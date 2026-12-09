# PHASE R03C.2.4 — Asset Approval and Provenance Matrix

**Status:** PREPARED FOR OWNER REVIEW — NOT PUBLICATION AUTHORIZATION  
**Date:** 2026-12-06

This matrix reconciles the owner decisions with the exact R03C.2 candidate paths. Approval of a
format or one directory group does not automatically approve similarly named exports elsewhere.
Rights evidence and trademark clearance are separate gates.

## Asset-level matrix

| Asset group | Actual files, format and observed dimensions | Owner status and exact scope | Font / rendering dependency | Provenance and rights status |
|---|---|---|---|---|
| Primary symbol | [`logo/formyjob-symbol-candidate.svg`](approval-candidates/R03C.2/logo/formyjob-symbol-candidate.svg) — SVG, 512 viewBox; SHA-256 `5E7255BEB4EC42415C92E550F7E9563681B9271610977CD061D13E4D0A0ECC1A` | **OWNER APPROVED** under D1 for this SVG only | No embedded text or font dependency | R03C.2 provenance register describes manually drawn project-generated paths/circles. Creator/assignment evidence is not closed; D6 is not legal clearance. |
| Primary symbol raster derivative | [`logo/formyjob-symbol-candidate.png`](approval-candidates/R03C.2/logo/formyjob-symbol-candidate.png) — PNG RGBA, 1024 x 1024; SHA-256 `AFFBF10D95E23FD75BCEFB4D4A114C520BAD28EF402AD994814CF48215DE6DDD` | **NOT INCLUDED IN D1 SVG SCOPE**; do not infer approval of this derivative for production | No font dependency | R03C.2 register identifies Pillow rasterization from original geometry; ownership/provenance evidence remains open. |
| Light, dark and monochrome symbol variants | [`logo/formyjob-symbol-light-candidate.svg`](approval-candidates/R03C.2/logo/formyjob-symbol-light-candidate.svg) — SHA-256 `FB59B29CE93A508776292C0ADE80DE424F818CDE47EDAB30B4BAAD9784FE093A`; [`logo/formyjob-symbol-dark-candidate.svg`](approval-candidates/R03C.2/logo/formyjob-symbol-dark-candidate.svg) — `A7E0BF1D37A289CACAE17A6ED085461F505BB8988CF3E6C3E39D1AAB32EF8823`; [`logo/formyjob-symbol-monochrome-candidate.svg`](approval-candidates/R03C.2/logo/formyjob-symbol-monochrome-candidate.svg) — `B0A957CC5DF605E96219DF9DBB089E6EA8248DCBBBAD4422D7687AC2D2B860DF`; each SVG has a 512 viewBox. | **OWNER APPROVED** under D2 for the three listed SVG variants | No embedded text or font dependency | Declared project-generated variants; underlying ownership evidence remains open. |
| Variant PNG derivatives | [`logo/formyjob-symbol-light-candidate.png`](approval-candidates/R03C.2/logo/formyjob-symbol-light-candidate.png) and `logo/formyjob-symbol-candidate.png` — PNG RGBA, 1024 x 1024, each SHA-256 `AFFBF10D95E23FD75BCEFB4D4A114C520BAD28EF402AD994814CF48215DE6DDD`; [`logo/formyjob-symbol-dark-candidate.png`](approval-candidates/R03C.2/logo/formyjob-symbol-dark-candidate.png) — `FA87E283FCEB17CC511BD3E1AD3A5E82EF3B7F07D03E6009CA0CE7F94ACEDEBC`; [`logo/formyjob-symbol-monochrome-candidate.png`](approval-candidates/R03C.2/logo/formyjob-symbol-monochrome-candidate.png) — `37983C9A2CEC427A075BFE53A0B9F5E2E74C9C2DC227534E5BB72F35F1E9F895` | **NOT EXPLICITLY INCLUDED IN D1/D2 SVG APPROVAL SCOPE**; owner scope confirmation is required before production use | No font dependency | Pillow-generated raster derivatives; no third-party artwork declared, but rights evidence is not closed. |
| HTML text wordmark | No standalone wordmark file; approved lockup is the symbol SVG followed by HTML text `FormyJob` | **OWNER APPROVED — FORMAT ONLY** under D3 | Browser/system text rendering; no bundled external font. No specific system font file/license was approved. | The wordmark format decision does not close name/trademark or symbol ownership questions. |
| Favicon PNG/ICO group | [`favicon/favicon-16.png`](approval-candidates/R03C.2/favicon/favicon-16.png) — 16 x 16, SHA-256 `A10C34D4DD6DA19EEFF1B6578241BE5C7BA250119A064A95DD3CC554A5511D39`; `favicon-32.png` — 32 x 32, `B49BF4B83142BE446C4C6C60E28AD382DF69C48F4095410C8AE6EAB4B50D57DB`; `favicon-48.png` — 48 x 48, `0AB46DCEE6AEA335E7DBB2D1D7BF309FDCC6C42543628E7B0950959DA62F2FB7`; `apple-touch-icon-candidate.png` — 180 x 180, `51841EF3725B5BCD5AC8AA3B1FCEAC52D6E1C7E1F77F36B629E3BA2100FC639B`; `icon-192-candidate.png` — 192 x 192, `BF1C222E2B5FF324F770A0DBCD6857179A9A0BBE52AFAA1D36D912638A95F247`; `icon-512-candidate.png` — 512 x 512, `7CFBB3E58C8326700DC5ECD87964094234C25893C00D46AD64BB09D19AF6AD84`; [`favicon/favicon.ico`](approval-candidates/R03C.2/favicon/favicon.ico) — ICO with 16/32/48 images, `6F45D02976D1427CD8CBEDEDBF27422F126A1CB580681C163B9DCB676F04BF13` | **OWNER APPROVED** under D4 for these six PNGs and this ICO only; approval is not production/publication authorization | No font dependency | R03C.2 records identify raster outputs from the project symbol. Rights/provenance evidence remains open. |
| Separate web icon PNGs | [`icons/formyjob-192-candidate.png`](approval-candidates/R03C.2/icons/formyjob-192-candidate.png) — PNG RGBA, 192 x 192, SHA-256 `BF1C222E2B5FF324F770A0DBCD6857179A9A0BBE52AFAA1D36D912638A95F247`; [`icons/formyjob-512-candidate.png`](approval-candidates/R03C.2/icons/formyjob-512-candidate.png) — PNG RGBA, 512 x 512, `7CFBB3E58C8326700DC5ECD87964094234C25893C00D46AD64BB09D19AF6AD84` | **PENDING SCOPE CONFIRMATION**. These paths remain separate even though their bytes match same-sized PNGs under `favicon/`. | No font dependency | Raster derivatives; no separate rights closure. Do not infer favicon approval by matching hash or dimensions. |
| Social image Candidate B | [`formyjob-og-concept-b-dark-flow.png`](approval-candidates/R03C.2.3/formyjob-og-concept-b-dark-flow.png) — PNG RGB, 1200 x 630; SHA-256 `F9813D058855469CD1F5115F024D014B838005BE2E7922ECCA6788B96B30258A` | **OWNER SELECTED — NOT PRODUCTION AUTHORIZED**. Candidate A is **NOT SELECTED — RETAINED AS HISTORICAL ALTERNATIVE**. | No text or font; generated as geometric artwork and a rasterized symbol | Candidate B selection does not establish ownership/license evidence or trademark clearance. D6 remains **OWNER ACKNOWLEDGED — EVIDENCE NOT CLOSED**. |
| Trademark/name | No availability search, registration or legal opinion evidence was reviewed for this preparation | **PENDING** under D7 | Not applicable | Product-name approval is not trademark availability, registration, or legal clearance. See the [separate checklist](PHASE_R03C_2_4_TRADEMARK_AND_RIGHTS_CHECKLIST.md). |

## Font and rendering summary

- The owner-approved wordmark is HTML text and may use a browser/system font. No external font
  package is required or approved by that format decision.
- The inspected SVG symbol variants contain no text/font markup. Their raster derivatives and
  favicon assets also contain no text.
- Candidate B is a geometric, text-free PNG and has no font dependency.
- The earlier R03C.2 social originals used Windows system-font tagline rendering; their provenance
  record says the font license evidence was not recorded. They are not selected.
- The brand guidelines mention Inter and the SIL Open Font License, but no Inter font file is
  bundled in these approved R03C.2 assets. That guideline is not a license grant for other fonts.

## Artwork provenance and legal boundary

The R03C.2 provenance register describes the symbol as project-generated manual SVG paths and
circles. The reviewed records do not provide a complete creator/assignment chain or independent
rights evidence. D6 is **OWNER ACKNOWLEDGED — EVIDENCE NOT CLOSED**; this is not proof of ownership,
third-party licensing, copyright clearance, trademark clearance, or publication authorization.

The selected social image remains **OWNER SELECTED — NOT PRODUCTION AUTHORIZED**. D7 remains
**PENDING**. M-03 remains **PARTIALLY APPROVED / BLOCKED**.

## Evidence references

- [R03C.2.2 owner decision record](PHASE_R03C.2.2_OWNER_DECISION_RECORD.md)
- [R03C.2.2 asset approval checklist](approval-candidates/R03C.2.2/ASSET_APPROVAL_CHECKLIST.md)
- [R03C.2 provenance register](approval-candidates/R03C.2/ASSET_PROVENANCE_REGISTER.md)
- [R03C.2.3.1 Candidate B selection record](PHASE_R03C.2.3.1_OWNER_SELECTION_RECORD.md)
- [R03C.2.3 provenance update](approval-candidates/R03C.2.3/ASSET_PROVENANCE_UPDATE.md)
- [Brand asset manifest](BRAND_ASSET_MANIFEST.md)

