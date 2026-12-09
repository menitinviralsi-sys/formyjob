# R03C.2 Asset Provenance Register

**Status:** RIGHTS UNKNOWN — OWNER APPROVAL REQUIRED

This register documents provenance only. It does not provide trademark, copyright, font, or license
clearance.

## Classification definitions

| Classification | Meaning |
|---|---|
| ORIGINAL PROJECT-GENERATED | Geometry or raster output created from original project instructions and no third-party artwork |
| SYSTEM-FONT-DEPENDENT | Output or SVG depends on a system font or an unbundled font fallback |
| THIRD-PARTY LICENSE VERIFIED | Third-party dependency has documented rights evidence |
| RIGHTS UNKNOWN | Provenance or permission evidence is incomplete |
| OWNER APPROVAL REQUIRED | Rights status is not enough to publish; owner approval is still needed |

## Asset register

| File name | Creator/source | Generation method | Third-party dependency | Font dependency | License evidence | Ownership/permission status | Publication eligibility |
|---|---|---|---|---|---|---|---|
| `logo/formyjob-symbol-candidate.svg` | R03C.2 project-generated geometry | Manual original SVG paths and circles | None | None | None needed for geometry if ownership is confirmed | ORIGINAL PROJECT-GENERATED; OWNER APPROVAL REQUIRED | **NOT ELIGIBLE** |
| `logo/formyjob-symbol-light-candidate.svg` | R03C.2 project-generated geometry | Manual original SVG paths and circles | None | None | None for geometry | ORIGINAL PROJECT-GENERATED; OWNER APPROVAL REQUIRED | **NOT ELIGIBLE** |
| `logo/formyjob-symbol-dark-candidate.svg` | R03C.2 project-generated geometry | Manual original SVG paths and circles | None | None | None for geometry | ORIGINAL PROJECT-GENERATED; OWNER APPROVAL REQUIRED | **NOT ELIGIBLE** |
| `logo/formyjob-symbol-monochrome-candidate.svg` | R03C.2 project-generated geometry | Manual original SVG paths and circles | None | None | None for geometry | ORIGINAL PROJECT-GENERATED; OWNER APPROVAL REQUIRED | **NOT ELIGIBLE** |
| `logo/formyjob-symbol-candidate.png` | R03C.2 raster generation | PIL draw from original geometry | PIL runtime; no embedded third-party artwork | None | PIL license not sufficient as brand license | ORIGINAL PROJECT-GENERATED; OWNER APPROVAL REQUIRED | **NOT ELIGIBLE** |
| `logo/formyjob-symbol-light-candidate.png` | R03C.2 raster generation | PIL draw from original geometry | PIL runtime | None | PIL license not sufficient as brand license | ORIGINAL PROJECT-GENERATED; OWNER APPROVAL REQUIRED | **NOT ELIGIBLE** |
| `logo/formyjob-symbol-dark-candidate.png` | R03C.2 raster generation | PIL draw from original geometry | PIL runtime | None | PIL license not sufficient as brand license | ORIGINAL PROJECT-GENERATED; OWNER APPROVAL REQUIRED | **NOT ELIGIBLE** |
| `logo/formyjob-symbol-monochrome-candidate.png` | R03C.2 raster generation | PIL draw from original geometry | PIL runtime | None | PIL license not sufficient as brand license | ORIGINAL PROJECT-GENERATED; OWNER APPROVAL REQUIRED | **NOT ELIGIBLE** |
| `favicon/favicon-16.png` | R03C.2 raster generation | Downsample of original candidate symbol | PIL runtime | None | No font license; no third-party artwork | ORIGINAL PROJECT-GENERATED; OWNER APPROVAL REQUIRED | **NOT ELIGIBLE** |
| `favicon/favicon-32.png` | R03C.2 raster generation | Downsample of original candidate symbol | PIL runtime | None | No font license; no third-party artwork | ORIGINAL PROJECT-GENERATED; OWNER APPROVAL REQUIRED | **NOT ELIGIBLE** |
| `favicon/favicon-48.png` | R03C.2 raster generation | Downsample of original candidate symbol | PIL runtime | None | No font license; no third-party artwork | ORIGINAL PROJECT-GENERATED; OWNER APPROVAL REQUIRED | **NOT ELIGIBLE** |
| `favicon/apple-touch-icon-candidate.png` | R03C.2 raster generation | 180 px output of original candidate symbol | PIL runtime | None | No font license; no third-party artwork | ORIGINAL PROJECT-GENERATED; OWNER APPROVAL REQUIRED | **NOT ELIGIBLE** |
| `favicon/icon-192-candidate.png` | R03C.2 raster generation | 192 px output of original candidate symbol | PIL runtime | None | No font license; no third-party artwork | ORIGINAL PROJECT-GENERATED; OWNER APPROVAL REQUIRED | **NOT ELIGIBLE** |
| `favicon/icon-512-candidate.png` | R03C.2 raster generation | 512 px output of original candidate symbol | PIL runtime | None | No font license; no third-party artwork | ORIGINAL PROJECT-GENERATED; OWNER APPROVAL REQUIRED | **NOT ELIGIBLE** |
| `favicon/favicon.ico` | R03C.2 generation | PIL ICO with embedded 16/32/48 outputs | PIL runtime | None | No font license; no third-party artwork | ORIGINAL PROJECT-GENERATED; OWNER APPROVAL REQUIRED | **NOT ELIGIBLE** |
| `icons/formyjob-192-candidate.png` | R03C.2 raster generation | 192 px output of original candidate symbol | PIL runtime | None | No font license; no third-party artwork | ORIGINAL PROJECT-GENERATED; OWNER APPROVAL REQUIRED | **NOT ELIGIBLE** |
| `icons/formyjob-512-candidate.png` | R03C.2 raster generation | 512 px output of original candidate symbol | PIL runtime | None | No font license; no third-party artwork | ORIGINAL PROJECT-GENERATED; OWNER APPROVAL REQUIRED | **NOT ELIGIBLE** |
| `social/formyjob-og-candidate-1200x630.png` | R03C.2 raster generation | PIL original geometry plus Windows Segoe UI text | PIL runtime | SYSTEM-FONT-DEPENDENT for tagline rendering | Segoe UI license evidence not recorded | RIGHTS UNKNOWN; OWNER APPROVAL REQUIRED | **NOT ELIGIBLE** |
| `social/formyjob-social-preview-candidate.png` | R03C.2 raster generation | PIL original geometry plus Windows Segoe UI text | PIL runtime | SYSTEM-FONT-DEPENDENT for tagline rendering | Segoe UI license evidence not recorded | RIGHTS UNKNOWN; OWNER APPROVAL REQUIRED | **NOT ELIGIBLE** |

## Existing R03A dependency findings

The prior R03A package contains live-text SVG wordmarks, Windows Segoe UI/Arial raster generation,
and no bundled font or license/notice file. Those existing assets remain unchanged and are not
publication approvals for R03C.2.

## Evidence review addendum — R03C.2.8 (2026-12-06)

This review supplements the register without treating earlier source descriptions as verified
authorship or legal ownership. The owner decisions, creator identity, rights evidence, trademark
status, and production authorization are separate records.

| Item | Owner approval | Creator / author evidence | Creation date and source evidence | Assignment / license evidence | Reproducibility and open action |
|---|---|---|---|---|---|
| D1 — Primary standalone symbol | **OWNER APPROVED — exact primary SVG candidate only** | No human creator identity is recorded in the reviewed owner records, manifest, SVG, or provenance notes. | Source file: `logo/formyjob-symbol-candidate.svg`; SHA-256 `5E7255BEB4EC42415C92E550F7E9563681B9271610977CD061D13E4D0A0ECC1A`. Filesystem `CreationTimeUtc` observed as `2026-12-05T17:02:41.0863088Z`; this is filesystem metadata, not authenticated artwork-creation evidence. | No signed assignment, license, or permission evidence found. | SVG is available as the current geometry source. The register describes manually drawn paths/circles, but no attributable creation record or source-control history establishes who created it. **EVIDENCE OPEN — OWNER INPUT REQUIRED.** |
| D2 — Light, dark, monochrome SVG variants | **OWNER APPROVED — three listed SVG variants only** | No human creator identity is recorded. | Source files are the three listed `logo/formyjob-symbol-*-candidate.svg` variants. Their filesystem timestamps are 2026-12-05 UTC metadata; they do not establish artwork creation dates. | No signed assignment, license, or permission evidence found. | Existing files and the primary SVG are available, but no candidate-specific change history or attributable generation record is recorded. **EVIDENCE OPEN — OWNER INPUT REQUIRED.** |
| D3 — SVG symbol + HTML text wordmark | **OWNER APPROVED — FORMAT ONLY**, exact HTML text `FormyJob` | No separate wordmark creator is documented; no standalone live-text or outlined wordmark SVG is included in this approval. | The approved lockup is the symbol SVG plus browser-rendered HTML text; no separate wordmark asset or font file is identified. | No specific browser/system font file or license is approved. Brand guidelines mention Segoe UI and Inter (SIL Open Font License), but no Inter font file is bundled and that note is not proof of a license for another font or asset. | R03C.0 requested an outlined wordmark or an approved symbol-plus-text lockup; D3 records the latter format. No source implementation is authorized. **EVIDENCE OPEN — OWNER INPUT REQUIRED** for any separately created wordmark artwork or chosen font asset. |
| D4 — Favicon PNG/ICO group | **OWNER APPROVED — exact listed favicon candidates only** | No human creator identity is recorded. | Source files are the listed PNGs and `favicon/favicon.ico`; the provenance register describes Pillow raster/downsample generation. Example filesystem timestamp: `favicon-16.png` created `2026-12-05T17:03:03.0423981Z` (filesystem metadata only). | No signed assignment, license, or permission evidence found. Pillow's tool license does not establish rights to the artwork. | No candidate-specific generator script, environment lock, or run log was found in the reviewed evidence. **EVIDENCE OPEN — OWNER INPUT REQUIRED.** Separate `icons/` web-icon paths remain **PENDING SCOPE CONFIRMATION** and are not authorized by D4. |
| D5 — Social image Candidate B — Dark Flow | **OWNER SELECTED — NOT PRODUCTION AUTHORIZED** | No human creator identity is recorded for the composition or underlying symbol. | Source file: `../R03C.2.3/formyjob-og-concept-b-dark-flow.png`; SHA-256 `F9813D058855469CD1F5115F024D014B838005BE2E7922ECCA6788B96B30258A`. The provenance record states Python and Pillow 13.0.0; filesystem timestamps (`CreationTimeUtc` `2026-12-05T17:56:23.4341817Z`, `LastWriteTimeUtc` `2026-12-05T17:56:37.9407598Z`) are not proof of creator or actual creation date. | No signed assignment, license, or permission evidence found. | No candidate-specific generation script, environment lock, or run log was found. Existing records describe a text-free geometric composition with no font dependency; the generic R03A generator does not produce this candidate path. **EVIDENCE OPEN — OWNER INPUT REQUIRED.** |
| D6 — Rights/provenance evidence | **OWNER ACKNOWLEDGED — EVIDENCE NOT CLOSED** | No evidence package identifies and attributes all creators. | No complete dated original-work/source record is available for the listed artwork. | No written assignment, commercial-use license, or permission chain was found. | Owner input required: identify each creator; provide dated attributable working/source records; provide applicable signed assignment/license/permission covering web/commercial use and derivatives; identify any third-party material, tools, or fonts used; and map the source/generation evidence to the exact candidate files. |
| D7 — Trademark/name status | **PENDING** | Not applicable to artwork authorship. | No official search-result or registration evidence is recorded in the reviewed workspace documents. | No legal opinion or trademark clearance evidence found. | Keep status **PENDING** until supported by authoritative search evidence or a documented owner risk decision. Do not claim the mark is available, registered, or cleared. |

### Evidence interpretation and limits

- The prior register's “project-generated” and “manual original” descriptions are recorded
  descriptions, not independent proof of creator identity, assignment, or ownership.
- Filesystem timestamps are mutable metadata and are not presented as authenticated creation dates.
- The generic `validation/generate_assets.py` script and the brand manifest describe broader
  package assets; no candidate-specific script was found that reproduces the isolated R03C.2
  favicon or Candidate B files from source.
- No candidate file was edited, optimized, re-exported, or replaced during this review.
- Rights remain **EVIDENCE OPEN — OWNER INPUT REQUIRED**; no legal copyright, font, license, or
  trademark clearance is claimed.

See the [R03C.2.7 provenance closure review](../../PHASE_R03C_2_7_ASSET_PROVENANCE_CLOSURE.md)
and [R03C.2.8 implementation report](../../PHASE_R03C_2_8_IMPLEMENTATION_REPORT.md).
