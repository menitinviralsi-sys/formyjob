# Asset Publication Decision

## Decision rule

Allowed dispositions are **APPROVED**, **REJECTED**, **DEFERRED**, and **OWNER EVIDENCE REQUIRED**.
No asset is APPROVED for public release unless origin, ownership and license evidence are complete.

## Exact asset inventory and disposition

| Asset path | Intended use | Origin evidence | Ownership/license evidence | Permission | Disposition |
|---|---|---|---|---|---|
| `approval-candidates/R03C.2/logo/formyjob-symbol-candidate.{svg,png}` | Primary symbol | Project-generated/R03C.2; SVG plus PIL raster | None establishes creator or assignment | D1 format approval only | OWNER EVIDENCE REQUIRED |
| `approval-candidates/R03C.2/logo/formyjob-symbol-{light,dark,monochrome}-candidate.{svg,png}` | Symbol variants | Project-generated/R03C.2 | None establishes creator or assignment | D2 variant approval only | OWNER EVIDENCE REQUIRED |
| `approval-candidates/R03C.2/favicon/*` | Browser favicon/PWA | PIL downsample/raster | None establishing assignment or commercial right | D4 scoped approval only | DEFERRED |
| `approval-candidates/R03C.2/icons/formyjob-{192,512}-candidate.png` | Separate web/PWA icons | PIL derivatives | No complete ownership evidence | Scope pending | DEFERRED |
| `approval-candidates/R03C.2/social/formyjob-og-candidate-1200x630.png` | Social preview candidate | PIL and Segoe UI text | Font/system dependency unverified | Not production-authorized | REJECTED |
| `approval-candidates/R03C.2/social/formyjob-social-preview-candidate.png` | Social preview candidate | PIL and Segoe UI text | Font/system dependency unverified | Not production-authorized | REJECTED |
| `approval-candidates/R03C.2.3/formyjob-og-concept-a-light-network.png` | Social alternative | Python/Pillow and underlying symbol | Underlying symbol rights remain open | Proposed only | OWNER EVIDENCE REQUIRED |
| `approval-candidates/R03C.2.3/formyjob-og-concept-b-dark-flow.png` | Social Candidate B | Python/Pillow and underlying symbol | Underlying symbol rights remain open | Owner selected; production not authorized | DEFERRED |
| `approval-candidates/R03C.2.3/SOCIAL_IMAGE_COMPARISON_PREVIEW.png` | Internal comparison | Pillow review composite | No independent publication grant | Reference only | REJECTED |
| `approval-candidates/R03C.2.2/*` | Internal preview sheets | Existing candidate composites | Rights inherit underlying assets | Reference only | REJECTED |
| `concepts/concept-{a,b,c}/concept.svg` | Brand-history concepts | Project proposals | No publication assignment evidence | Concept only | REJECTED |
| `logo/svg/*` and `logo/png/*` | Future brand lockups | R03C.2A-style package with system-font fallbacks | No signed creator/assignment evidence | Internal only | OWNER EVIDENCE REQUIRED |
| `website/favicon/*` | Future browser/PWA assets | Generated package assets | Symbol rights and font evidence remain open | No production authorization | DEFERRED |
| `website/icons/*` | Future PWA assets | Generated package assets | Symbol rights remain open | No production authorization | DEFERRED |
| `website/social/*` | Future social metadata | Generated package assets and system font | Font/license and symbol rights remain open | No production authorization | DEFERRED |
| `android/*` | Future Android launcher package | Generated local package assets | Symbol rights remain open | R04 migration pending | DEFERRED |
| `presentation/*` | Internal presentation | Pillow presentation package | Font/system dependency and symbol rights open | Internal only | REJECTED |
| `owner-decision/R03C-CANONICAL-INTEGRATION/qa-evidence/**/*.png` | QA evidence | Captures of local QA | Evidence screenshots; not brand assets | QA reference only | REJECTED |

## Exact asset families and historical paths

The following directories remain preserved and excluded from a public release set:

- `brand/formyjob/concepts/`
- `brand/formyjob/approval-candidates/`
- `brand/formyjob/logo/`
- `brand/formyjob/android/`
- `brand/formyjob/presentation/`
- `brand/formyjob/owner-decision/R03C-CANONICAL-INTEGRATION/qa-evidence/`

No standalone `.ttf`, `.otf`, `.woff`, or `.woff2` font file is bundled. System-font-dependent
assets therefore receive no font-license clearance in R03C8.
