# R03C6 — Asset Provenance and Rights

## Classification rule

- **VERIFIED — eligible for publication:** Documentary source, creator/assignment, and license
  evidence exist.
- **OWNER CONFIRMATION REQUIRED:** Scoped owner approval exists but provenance or legal evidence is
  incomplete.
- **REPLACE:** A proposed asset cannot be used until independently attributable source and rights
  evidence exists.
- **EXCLUDE:** The asset is unsuitable or explicitly excluded for release.

No candidate is classified as VERIFIED because selection or project-generation descriptions are not
ownership evidence.

## Asset register

| Filename / asset | Format | Purpose | Original source | Creator/provenance evidence | License/ownership evidence | Publication permission | Final disposition |
|---|---|---|---|---|---|---|---|
| `formyjob-symbol-candidate.svg` | SVG | Primary standalone symbol | Project-generated geometry in R03C.2 | D1 scope recorded; no human creator or attributable source record | None | Owner approval exists only for format scope | **OWNER CONFIRMATION REQUIRED** |
| `formyjob-symbol-light-candidate.svg` | SVG | Light symbol variant | Project-generated geometry | D2 scope recorded; no attributable source record | None | Scoped owner approval | **OWNER CONFIRMATION REQUIRED** |
| `formyjob-symbol-dark-candidate.svg` | SVG | Dark symbol variant | Project-generated geometry | D2 scope recorded; no attributable source record | None | Scoped owner approval | **OWNER CONFIRMATION REQUIRED** |
| `formyjob-symbol-monochrome-candidate.svg` | SVG | Monochrome symbol variant | Project-generated geometry | D2 scope recorded; no attributable source record | None | Scoped owner approval | **OWNER CONFIRMATION REQUIRED** |
| Four symbol PNG derivatives | PNG | Raster symbol variants | PIL rasterization from project geometry | Source descriptions exist; no candidate-specific generation log | None | Not explicitly production-authorized | **EXCLUDE** |
| HTML text wordmark `FormyJob` | Browser text | Symbol plus wordmark lockup | D3 format approval | No standalone creation/source record | No font file/license record | Format approval only | **OWNER CONFIRMATION REQUIRED** |
| `favicon-16.png`, `favicon-32.png`, `favicon-48.png`, `apple-touch-icon-candidate.png` | PNG | Browser favicon and touch icon | PIL raster/downsample of project symbol | Candidate-specific generation log absent | None | D4 scoped approval only | **OWNER CONFIRMATION REQUIRED** |
| `icon-192-candidate.png`, `icon-512-candidate.png`, `favicon.ico` | PNG/ICO | PWA, legacy favicon and touch/icon uses | PIL generation from project symbol | No signed assignment or attributable generation record | None | D4 scoped approval; PWA scope separate | **EXCLUDE** until scope and provenance close |
| `formyjob-192-candidate.png`, `formyjob-512-candidate.png` | PNG | Separate web/PWA icons | PIL raster derivatives | Scope pending; no separate rights evidence | None | Not production-authorized | **OWNER CONFIRMATION REQUIRED** |
| `formyjob-og-concept-b-dark-flow.png` | PNG | Candidate social image | Python/Pillow geometric composition | Candidate exists; no attributable creator or candidate-specific generation log | None | Owner selected, explicitly not production-authorized | **EXCLUDE** |
| R03C.2 social originals | PNG | Historical/social candidates | PIL plus Windows Segoe UI text | Third-party/system-font dependency evidence incomplete | Segoe UI license evidence not recorded | Not production-authorized | **EXCLUDE** |
| R03C.3 legacy `assets/favicon.svg` | SVG | Deferred favicon | Existing copied asset | Nu HTML/SVG finding; no rights evidence | None | Deferred; no modification or integration authorized | **EXCLUDE** |
| R03C.3 legacy `assets/og-image.png` | PNG | Legacy social image | Existing copied asset | Asset provenance absent | None | Excluded from local implementation metadata | **EXCLUDE** |
| R03C.3 HTML/CSS/JavaScript | HTML/CSS/JS | Isolated local landing-page copy | R03C.3 working copy | R03C.4 source hashes exist, but working-copy path is absent in this workspace | Copy approval is separate from asset ownership | Local only; no publication authorization | **EXCLUDE** from publication until final release artifact exists |

## Replacement position

No replacement asset was generated in R03C6. The project can replace unverified assets only with
new original assets backed by a dated source record, attributable creator record, and signed or
documentary permission. A newly generated asset must receive separate visual and legal review.

## Required owner evidence

1. Creator identity and original work records.
2. Signed assignment or commercial-use permission for every published asset.
3. Candidate-specific file-to-generation mapping and reproducible source.
4. Font or third-party asset licenses.
5. Explicit M-03 approval for the exact publication set.

Preserved originals remain untouched.
