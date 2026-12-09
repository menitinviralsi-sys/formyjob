# R03C.2 Implementation Asset Mapping

**Status:** MAP ONLY — NOT AUTHORIZED FOR IMPLEMENTATION

This document maps candidate assets and copy slots only. It does not copy or modify website source.

## Asset mapping

| Future slot | Candidate | Approval dependency |
|---|---|---|
| Standalone symbol | `logo/formyjob-symbol-candidate.svg` | M-03 asset rights |
| Light logo surface | `logo/formyjob-symbol-light-candidate.svg` | M-03 and palette review |
| Dark logo surface | `logo/formyjob-symbol-dark-candidate.svg` | M-03 and palette review |
| Monochrome mark | `logo/formyjob-symbol-monochrome-candidate.svg` | M-03 |
| Favicon SVG | No final SVG candidate exists in this package; create from an approved symbol only | M-03 |
| Favicon PNG/ICO | `favicon/*`, `favicon/favicon.ico` | M-03 and size review |
| Apple touch icon | `favicon/apple-touch-icon-candidate.png` | M-03 |
| Web icons | `icons/formyjob-192-candidate.png`, `icons/formyjob-512-candidate.png` | M-03 |
| Open Graph | `social/formyjob-og-candidate-1200x630.png` | M-03, M-04, M-05, final host strategy |
| Social preview | `social/formyjob-social-preview-candidate.png` | M-03, M-04, M-05, final host strategy |

The candidate favicon directory does not include an SVG. Favicon SVG remains blocked until the owner
approves a final mark and an implementation slot is authorized.

## Copy mapping

| Future website slot | Approved/proposed source |
|---|---|
| Page title | Select title and exact composition in `PUBLIC_COPY_DECK.md` |
| Hero heading | Select one hero heading or approve composition of exact tagline |
| Hero description | Exact approved Indonesian M-05 description |
| Feature cards | Proposed text in `PUBLIC_COPY_DECK.md`; owner approval required |
| Personal Workspace | Proposed text only |
| Team Workspace | Proposed text only |
| Matter/Task/Follow-up labels | Proposed public wording only; protected technical terms remain unchanged |
| Offline-first section | Proposed text only; must retain status limitations |
| Synchronization section | Proposed text only; full runtime acceptance remains unverified |
| Status disclaimer | Proposed text only |
| CTA labels | Proposed text only |
| Footer | Proposed text only |
| SEO description | Select one of five options in `SEO_DESCRIPTION_OPTIONS.md` |
| OG title | Exact approved tagline plus approved name; composition not final |
| OG image alt | Final composition must receive owner-approved accessible text |

## Canonical and metadata boundary

- Primary intended landing host: `formyjob.my.id`.
- Reserved: `app.formyjob.my.id`, `api.formyjob.my.id`.
- Do not add those hosts to candidate assets.
- Do not edit canonical or social metadata in this phase.
- Keep existing canonical metadata until DNS, hosting and TLS are verified.
- No CNAME, DNS, sitemap, `robots.txt`, redirect or provider change is authorized here.
