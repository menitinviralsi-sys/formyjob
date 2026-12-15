# FormyJob Brand Asset Manifest

## Current website and Android application assets — 2026-12-15

The application-specific production resources follow the current brief documented
in `BRAND_GUIDELINES.md`. The SVGs are scalable source artwork; raster derivatives
are generated for compatibility and sharing.

| Location | Assets |
|---|---|
| `web/public/brand/` | Light/dark horizontal SVG logos, light/dark symbol SVGs, SVG/ICO favicon, Apple/PWA icons, and Open Graph PNG |
| `android/app/src/main/res/drawable/` | Adaptive foreground, solid navy background, and monochrome vector |
| `android/app/src/main/res/mipmap-*/` | Density-specific legacy launcher icons |
| `android/app/src/main/res/font/` | Plus Jakarta Sans variable font |

These are local application assets; they do not alter historical owner approvals,
asset-provenance records, trademark status, or publication authorization.

## Concept Assets

| File | Format | Dimensions | Usage | Status |
|---|---|---|---|---|
| `concepts/concept-a/concept.svg` | SVG | 512 viewBox | Concept A proposal | Valid XML |
| `concepts/concept-b/concept.svg` | SVG | 512 viewBox | Recommended Concept B proposal | Valid XML |
| `concepts/concept-c/concept.svg` | SVG | 512 viewBox | Concept C proposal | Valid XML |

## Logo SVG

| File | Format | Dimensions | Usage | Status |
|---|---|---|---|---|
| `logo/svg/formyjob-symbol.svg` | SVG | 512 viewBox | Standalone symbol | Valid XML |
| `logo/svg/formyjob-horizontal-light.svg` | SVG | 720 x 160 | Light background primary logo | Valid XML |
| `logo/svg/formyjob-horizontal-dark.svg` | SVG | 720 x 160 | Dark background primary logo | Valid XML |
| `logo/svg/formyjob-stacked.svg` | SVG | 280 x 330 | Stacked logo | Valid XML |
| `logo/svg/formyjob-monochrome.svg` | SVG | 720 x 160 | Monochrome logo | Valid XML |

## Logo PNG

| File | Format | Dimensions | Usage | Status |
|---|---|---|---|---|
| `logo/png/formyjob-symbol.png` | PNG RGBA | 1024 x 1024 | Standalone transparent symbol | Valid; transparency |
| `logo/png/formyjob-horizontal-light.png` | PNG RGBA | 1440 x 320 | Transparent/light horizontal logo | Valid; transparency |
| `logo/png/formyjob-horizontal-dark.png` | PNG RGBA | 1440 x 320 | Dark horizontal logo preview | Valid |
| `logo/png/formyjob-stacked.png` | PNG RGBA | 560 x 660 | Stacked logo | Valid; transparency |
| `logo/png/formyjob-monochrome.png` | PNG RGBA | 1024 x 1024 | Monochrome symbol | Valid; transparency |

## Website Assets

| File | Format | Dimensions | Usage | Status |
|---|---|---|---|---|
| `website/favicon/favicon.svg` | SVG | 64 viewBox | Modern browser favicon | Valid XML |
| `website/favicon/favicon.ico` | ICO | 16/32/48/64 | Legacy browser favicon | Valid |
| `website/favicon/favicon-512.png` | PNG | 512 x 512 | Source favicon | Valid |
| `website/favicon/icon-16.png` | PNG | 16 x 16 | Favicon | Valid |
| `website/favicon/icon-32.png` | PNG | 32 x 32 | Favicon | Valid |
| `website/favicon/icon-48.png` | PNG | 48 x 48 | Favicon | Valid |
| `website/favicon/apple-touch-icon.png` | PNG | 180 x 180 | Apple touch icon | Valid |
| `website/favicon/icon-192.png` | PNG | 192 x 192 | Web/PWA icon | Valid |
| `website/favicon/icon-512.png` | PNG | 512 x 512 | Web/PWA icon | Valid |
| `website/icons/formyjob-192.png` | PNG | 192 x 192 | Web icon | Valid |
| `website/icons/formyjob-512.png` | PNG | 512 x 512 | Web icon | Valid |
| `website/social/formyjob-og-1200x630.png` | PNG | 1200 x 630 | Open Graph image | Valid |
| `website/social/formyjob-social-preview.png` | PNG | 1200 x 630 | Social sharing preview | Valid |

## Android Asset Package

| File | Format | Dimensions | Usage | Status |
|---|---|---|---|---|
| `android/foreground/foreground-mdpi.png` | PNG RGBA | 48 x 48 | mdpi foreground proposal | Valid |
| `android/foreground/foreground-hdpi.png` | PNG RGBA | 72 x 72 | hdpi foreground proposal | Valid |
| `android/foreground/foreground-xhdpi.png` | PNG RGBA | 96 x 96 | xhdpi foreground proposal | Valid |
| `android/foreground/foreground-xxhdpi.png` | PNG RGBA | 144 x 144 | xxhdpi foreground proposal | Valid |
| `android/foreground/foreground-xxxhdpi.png` | PNG RGBA | 192 x 192 | xxxhdpi foreground proposal | Valid |
| `android/background/background-108.png` | PNG RGBA | 108 x 108 | Adaptive background source | Valid |
| `android/background/background-512.png` | PNG RGBA | 512 x 512 | Large background preview | Valid |
| `android/monochrome/monochrome-mdpi.png` | PNG RGBA | 48 x 48 | mdpi monochrome proposal | Valid |
| `android/monochrome/monochrome-hdpi.png` | PNG RGBA | 72 x 72 | hdpi monochrome proposal | Valid |
| `android/monochrome/monochrome-xhdpi.png` | PNG RGBA | 96 x 96 | xhdpi monochrome proposal | Valid |
| `android/monochrome/monochrome-xxhdpi.png` | PNG RGBA | 144 x 144 | xxhdpi monochrome proposal | Valid |
| `android/monochrome/monochrome-xxxhdpi.png` | PNG RGBA | 192 x 192 | xxxhdpi monochrome proposal | Valid |
| `android/monochrome/monochrome-512.png` | PNG RGBA | 512 x 512 | Monochrome source preview | Valid |
| `android/previews/formyjob-launcher-light.png` | PNG RGB | 800 x 500 | Light launcher preview | Valid |
| `android/previews/formyjob-launcher-dark.png` | PNG RGB | 800 x 500 | Dark launcher preview | Valid |

## Presentation

| File | Format | Dimensions | Usage | Status |
|---|---|---|---|---|
| `presentation/formyjob-brand-presentation.png` | PNG RGB | 1600 x 900 | Brand presentation master | Valid |
| `presentation/formyjob-brand-presentation-preview.png` | PNG RGB | 1600 x 900 | Presentation preview copy | Valid |

## Documentation and Validation

| File | Format | Usage | Status |
|---|---|---|---|
| `README.md` | Markdown | Package overview | Complete |
| `BRAND_GUIDELINES.md` | Markdown | Brand system | Complete |
| `BRAND_DECISIONS.md` | Markdown | Concept evaluation | Complete |
| `validation/generate_assets.py` | Python | Reproducible asset generation | Executed |
| `validation/validate_assets.py` | Python | Reproducible structural validation | Executed |
| `validation/VALIDATION_REPORT.md` | Markdown | Validation evidence | PASS |
