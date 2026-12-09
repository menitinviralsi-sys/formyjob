# R03C.2.3 Asset Provenance Update

**Status:** PROPOSED — PENDING OWNER APPROVAL  
**Created:** 2026-12-06  
**Scope:** Isolated social-image proposals and their comparison preview only.

This provenance update does not close rights evidence, provide legal advice, grant publication
eligibility, or clear the FormyJob name or mark for trademark use.

## Source inputs

| Input | SHA-256 | Use |
|---|---|---|
| `../R03C.2/logo/formyjob-symbol-candidate.svg` | `5E7255BEB4EC42415C92E550F7E9563681B9271610977CD061D13E4D0A0ECC1A` | Approved standalone symbol geometry used in both proposals |
| `../R03C.2/social/formyjob-og-candidate-1200x630.png` | `E5591505FC96EF38F20B2A88EF15BF5ED1B982306F4267F35D8058906664E9E4` | Inspected original; not reused or modified |
| `../R03C.2/social/formyjob-social-preview-candidate.png` | `E5591505FC96EF38F20B2A88EF15BF5ED1B982306F4267F35D8058906664E9E4` | Inspected original; not reused or modified |

The two original social PNGs were present and their SHA-256 hashes were identical. Visual inspection
showed the same system-font-dependent tagline treatment in both. The new alternatives do not reuse
either original raster.

## New assets

| Filename | Original source / geometry origin | Creator and generation process | Font dependency | Third-party dependency | License evidence | SHA-256 | Technical validation | Owner status |
|---|---|---|---|---|---|---|---|---|
| `formyjob-og-concept-a-light-network.png` | Approved R03C.2 standalone symbol SVG; surrounding network geometry newly composed for this proposal | Generated locally with Python and Pillow 13.0.0. The approved SVG's original node, connector, tile and completion-mark geometry was translated into Pillow drawing primitives and composited with original geometric network shapes | None; no text or font rendering | Pillow used as a local image-generation library; not embedded. No external images, services or web assets | No third-party artwork or font used. The existing symbol's ownership/provenance evidence remains open; no legal or trademark clearance claimed | `3963B0D631535EDBA95BC2B38B56F12BB45BABA812DDE0EB1BFAECEEB9FAC999` | PNG; RGB; 1200 x 630; readable; nonblank; zero PNG text/metadata chunks; visually reviewed | **PROPOSED — PENDING OWNER APPROVAL** |
| `formyjob-og-concept-b-dark-flow.png` | Approved R03C.2 standalone symbol SVG; surrounding flow geometry newly composed for this proposal | Generated locally with Python and Pillow 13.0.0. The approved SVG's original node, connector, tile and completion-mark geometry was translated into Pillow drawing primitives and composited with original geometric flow shapes | None; no text or font rendering | Pillow used as a local image-generation library; not embedded. No external images, services or web assets | No third-party artwork or font used. The existing symbol's ownership/provenance evidence remains open; no legal or trademark clearance claimed | `F9813D058855469CD1F5115F024D014B838005BE2E7922ECCA6788B96B30258A` | PNG; RGB; 1200 x 630; readable; nonblank; zero PNG text/metadata chunks; visually reviewed | **PROPOSED — PENDING OWNER APPROVAL** |
| `SOCIAL_IMAGE_COMPARISON_PREVIEW.png` | The two new candidate PNGs above | Generated locally with Pillow by placing the original-size candidate images side by side with a neutral 30 px divider | None; no labels or font rendering | Pillow used locally; no external images or services | A review composite only; it creates no additional rights or publication grant | `517EEE57DB84620C2D9A0CDC53EAA847414E08420BFD39005978D7C7C98BBE1D` | PNG; RGB; 2430 x 630; readable; nonblank; zero PNG text/metadata chunks; visually reviewed | **REFERENCE PREVIEW — NOT A PRODUCTION ASSET** |

## Owner selection update — 2026-12-06

The owner selected **Candidate B — Dark Flow**:

- Selected file: `formyjob-og-concept-b-dark-flow.png`
- Dimensions: 1200 x 630 pixels; RGB
- SHA-256: `F9813D058855469CD1F5115F024D014B838005BE2E7922ECCA6788B96B30258A`
- Status: **OWNER SELECTED — CANDIDATE B**
- Production authorization: **NOT AUTHORIZED**

Candidate A is **NOT SELECTED — RETAINED AS HISTORICAL ALTERNATIVE**. This selection does not close
rights/provenance evidence or trademark clearance. Rights/provenance remains
**OWNER ACKNOWLEDGED — EVIDENCE NOT CLOSED**; trademark remains **PENDING**.

### Rendering and rights notes

- The symbol geometry was taken from the owner-approved primary symbol candidate, not from either
  original social raster. The new connector paths, background shapes, rings and node arrangements
  were drawn for these proposals.
- The symbol was rasterized by reproducing the SVG's listed coordinates, fills and strokes in Pillow
  primitives. It was not converted from the SVG by a dedicated SVG renderer.
- The proposals use the documented FormyJob palette: `#071827`, `#0B1F3A`, `#18375F`, `#2F6FED`,
  `#78A4FF`, `#35C6B5`, `#F7F9FC`, `#FFFFFF` and `#DCE3EC`.
- Neither proposal contains a wordmark, tagline, product description, claim, hostname or external
  link. Therefore, no system-font-dependent text or unapproved translation is embedded.
- This generation record does not establish ownership, license rights or trademark clearance for the
  underlying FormyJob symbol. D6 remains **OWNER ACKNOWLEDGED — EVIDENCE NOT CLOSED**; D7 remains
  **PENDING**.

