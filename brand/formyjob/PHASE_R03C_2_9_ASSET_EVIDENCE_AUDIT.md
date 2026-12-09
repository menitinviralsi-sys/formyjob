# PHASE R03C.2.9 — Asset Evidence Audit

| Field | Value |
|---|---|
| Project | FormyJob |
| Audit date | 2026-12-06 |
| Mode | Read-only file, record, and generation-source inspection |
| Rights status | **EVIDENCE OPEN — OWNER INPUT REQUIRED** |
| Production use | **NOT AUTHORIZED BY THIS AUDIT** |

This audit records verifiable files and existing written evidence. Owner selection or approval of a
design is not proof of creator identity, copyright ownership, assignment, license, or trademark
clearance. Candidate assets were not changed.

## 1. File-level inventory

Paths are relative to `brand/formyjob/`. SHA-256 values below were recomputed read-only on
2026-12-06 for the D1/D2/D4 candidate set and selected D5 candidate; approval status is stated
separately for each group.

| Group | Actual file path | SHA-256 |
|---|---|---|
| D1 primary symbol | `approval-candidates/R03C.2/logo/formyjob-symbol-candidate.svg` | `5E7255BEB4EC42415C92E550F7E9563681B9271610977CD061D13E4D0A0ECC1A` |
| D2 light variant | `approval-candidates/R03C.2/logo/formyjob-symbol-light-candidate.svg` | `FB59B29CE93A508776292C0ADE80DE424F818CDE47EDAB30B4BAAD9784FE093A` |
| D2 dark variant | `approval-candidates/R03C.2/logo/formyjob-symbol-dark-candidate.svg` | `A7E0BF1D37A289CACAE17A6ED085461F505BB8988CF3E6C3E39D1AAB32EF8823` |
| D2 monochrome variant | `approval-candidates/R03C.2/logo/formyjob-symbol-monochrome-candidate.svg` | `B0A957CC5DF605E96219DF9DBB089E6EA8248DCBBBAD4422D7687AC2D2B860DF` |
| D4 favicon | `approval-candidates/R03C.2/favicon/favicon-16.png` | `A10C34D4DD6DA19EEFF1B6578241BE5C7BA250119A064A95DD3CC554A5511D39` |
| D4 favicon | `approval-candidates/R03C.2/favicon/favicon-32.png` | `B49BF4B83142BE446C4C6C60E28AD382DF69C48F4095410C8AE6EAB4B50D57DB` |
| D4 favicon | `approval-candidates/R03C.2/favicon/favicon-48.png` | `0AB46DCEE6AEA335E7DBB2D1D7BF309FDCC6C42543628E7B0950959DA62F2FB7` |
| D4 touch icon | `approval-candidates/R03C.2/favicon/apple-touch-icon-candidate.png` | `51841EF3725B5BCD5AC8AA3B1FCEAC52D6E1C7E1F77F36B629E3BA2100FC639B` |
| D4 favicon group | `approval-candidates/R03C.2/favicon/icon-192-candidate.png` | `BF1C222E2B5FF324F770A0DBCD6857179A9A0BBE52AFAA1D36D912638A95F247` |
| D4 favicon group | `approval-candidates/R03C.2/favicon/icon-512-candidate.png` | `7CFBB3E58C8326700DC5ECD87964094234C25893C00D46AD64BB09D19AF6AD84` |
| D4 favicon | `approval-candidates/R03C.2/favicon/favicon.ico` | `6F45D02976D1427CD8CBEDEDBF27422F126A1CB580681C163B9DCB676F04BF13` |
| D5 social image | `approval-candidates/R03C.2.3/formyjob-og-concept-b-dark-flow.png` | `F9813D058855469CD1F5115F024D014B838005BE2E7922ECCA6788B96B30258A` |

The separately classified paths
`approval-candidates/R03C.2/icons/formyjob-192-candidate.png` and
`approval-candidates/R03C.2/icons/formyjob-512-candidate.png` are **PENDING SCOPE CONFIRMATION**.
They are not automatically included in D4 even though their bytes match corresponding favicon
group files.

## 2. Provenance and rights evidence matrix

| Asset group | Owner decision | Source code / generation record | Generator software and dependencies | Font dependency | Creator and rights documentation | Missing evidence |
|---|---|---|---|---|---|---|
| D1 — Main standalone SVG symbol | **OWNER APPROVED — exact SVG candidate only** | The SVG itself is the current inspectable vector source. The existing register describes manually drawn paths/circles. No separate editable source or candidate-specific authoring history was found. | No generator software/version is recorded for this SVG. The file is self-contained; no external resource reference was found in the prior technical audit. | None found in the SVG. | No human creator identity, dated authorship statement, assignment, license, or permission document was found. “Project-generated” in the old register is an unverified source description, not proof of ownership. | **OWNER INPUT REQUIRED:** identify creator(s), provide dated attributable working/source evidence, and provide signed rights/assignment/permission documentation. |
| D2 — Light/dark/monochrome SVG variants | **OWNER APPROVED — three listed SVG candidates only** | The three SVGs are available source files. Existing records describe them as variants of the primary geometry; no candidate-specific generator or change history was found. | No generator software/version recorded. No third-party runtime dependency evidenced. | None found in the SVGs. | Creator identity and written assignment/license/permission evidence are absent. | **OWNER INPUT REQUIRED:** identify who authored each variant and establish the rights chain for the underlying symbol and variant work. |
| D3 — HTML wordmark treatment | **APPROVED — SVG symbol + HTML text `FormyJob` FORMAT ONLY** | No standalone FormyJob HTML wordmark asset or separate live-text/outlined SVG wordmark is included in this approval. This is a format decision, not an implemented website source file. | No wordmark generator recorded. The R03C.3 plan calls for browser-rendered HTML text. | No specific font file/license approved. Brand guidelines mention Segoe UI and Inter; no Inter font file is bundled with these candidates. A guideline reference is not license evidence for a particular font file. | No separate wordmark creator or name/trademark clearance evidence. | **OWNER INPUT REQUIRED** if custom lettering, an outlined wordmark, or a specific font file is later proposed. Trademark remains **PENDING**. |
| D4 — Favicon PNG/ICO group | **OWNER APPROVED — exact listed candidate paths only** | Raster/downsample and ICO generation are described in the R03C.2 register, but no candidate-specific generator script, environment lock, or run log reproducing these exact files was found. | Existing register names PIL/Pillow as a generation tool; no version is evidenced for these exact candidates. The generic `validation/generate_assets.py` writes different package paths under `website/`, `logo/`, `android/`, and `presentation/`, not the isolated `approval-candidates/R03C.2/favicon/` files. Pillow is a tool dependency, not an embedded asset or proof of artwork rights. | No font dependency or text was found in the approved candidate PNG/ICO files in the prior audit. | No human creator identity, signed assignment, license, or permission evidence found. | **OWNER INPUT REQUIRED:** identify creator(s), provide source/generator evidence mapped to hashes, and provide written rights evidence. Separate `icons/` web-icon paths remain pending. |
| D5 — Candidate B Dark Flow social image | **OWNER SELECTED — NOT PRODUCTION AUTHORIZED** | Actual file is the Candidate B PNG listed above. The R03C.2.3 provenance record describes geometric composition and raster recreation of the approved symbol; no candidate-specific generator source or run log was found. | The R03C.2.3 record reports Python and Pillow 13.0.0. This reported version is not independently reproducible from available source code. No external image/service dependency was recorded. | No text/font dependency recorded for Candidate B. | No human creator identity or written assignment/license/permission evidence found for the underlying symbol or composition. Owner selection does not authorize production use. | **OWNER INPUT REQUIRED:** identify creator(s), supply the generation source and environment/run record, and provide rights evidence. Production authorization remains separate. |

## 3. Filesystem metadata and evidence limits

Filesystem timestamps were inspected. Examples include the primary SVG at
`2026-12-05T17:02:41.0863088Z`, the 16 px favicon at
`2026-12-05T17:03:03.0423981Z`, and Candidate B at
`2026-12-05T17:56:23.4341817Z`. These are mutable filesystem metadata, not authenticated creation
dates and not evidence of who created the artwork.

The generic `validation/generate_assets.py` source was inspected. It uses Python and Pillow and
selects Windows Segoe UI/Arial font files with a default-font fallback for some generated package
assets. It does not write the isolated R03C.2 SVG, favicon, or R03C.2.3 Candidate B candidate paths.
No bundled font file or font license record was found for the reviewed candidate groups. The
Pillow software license does not convey copyright in the generated logo or composition.

No candidate was edited, optimized, re-exported, or replaced during this audit. No legal copyright,
license, trademark, or ownership clearance is claimed.

## 4. Decision status

- D1 primary symbol: **OWNER APPROVED — SCOPED CANDIDATE**; rights **EVIDENCE OPEN — OWNER INPUT REQUIRED**.
- D2 variants: **OWNER APPROVED — LISTED SVGs ONLY**; rights **EVIDENCE OPEN — OWNER INPUT REQUIRED**.
- D3 wordmark: **APPROVED — FORMAT ONLY**; no font file or separate wordmark artwork approved.
- D4 favicon PNG/ICO: **OWNER APPROVED — LISTED CANDIDATES ONLY**; rights **EVIDENCE OPEN — OWNER INPUT REQUIRED**.
- D5 Candidate B: **OWNER SELECTED — NOT PRODUCTION AUTHORIZED**.
- D6: **OWNER ACKNOWLEDGED — EVIDENCE NOT CLOSED**.
- D7 trademark: **PENDING**.

## References

- [R03C.2.7 provenance closure review](PHASE_R03C_2_7_ASSET_PROVENANCE_CLOSURE.md)
- [R03C.2 provenance register](approval-candidates/R03C.2/ASSET_PROVENANCE_REGISTER.md)
- [R03C.2.3 provenance update](approval-candidates/R03C.2.3/ASSET_PROVENANCE_UPDATE.md)
- [R03C.2.2 owner decision record](PHASE_R03C.2.2_OWNER_DECISION_RECORD.md)
- [Brand asset manifest](BRAND_ASSET_MANIFEST.md)
- [Generic asset generator](validation/generate_assets.py)
