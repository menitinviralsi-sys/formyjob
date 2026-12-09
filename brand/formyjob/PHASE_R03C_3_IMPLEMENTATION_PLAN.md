# R03C.3 — Static Landing-Page Rebrand Implementation Plan

| Field | Value |
|---|---|
| Phase | R03C.3 — Static Landing-Page Rebrand Implementation |
| Status | **PLANNING ONLY — NOT AUTHORIZED** |
| Prerequisite | Explicit owner authorization after R03C.2.1 review |

## A. HTML branding and content

- Replace TUNTAS presentation branding only after M-03 artwork approval.
- Preserve the existing section order and static architecture.
- Keep the public page free of login, registration, dashboard or app-download controls unless separately approved.
- Preserve historical status transparency and avoid production-readiness claims.

## B. Indonesian navigation and copy

- Primary navigation labels must use Indonesian.
- Keep `Personal Workspace`, `Team Workspace`, `Task`, `Matter`, `Follow-up` and `Offline-first` with
  Indonesian explanatory labels where appropriate.
- Remove or replace unapproved terminology only through an approved copy deck.

## C. Approved English tagline

Use exactly:

```text
Organize Work. Move Forward Together.
```

No translation or modified punctuation is permitted.

## D. Approved description

Use exactly the approved 179-character Indonesian product description. Do not shorten it to create
meta or feature copy.

## E. Symbol SVG and HTML wordmark

- Use an owner-approved standalone symbol SVG.
- Render `FormyJob` as HTML text.
- Do not add a live-text SVG wordmark or bundled external font.
- Supply accessible SVG naming and text alternatives.

## F. Favicon and social metadata

- Copy only owner-approved favicon assets.
- Generate a final 1200 x 630 OG image only after asset and copy approval.
- Do not embed an unverified hostname.
- Keep canonical metadata unchanged until DNS, hosting and TLS verification.
- Add or remove manifests, touch icons and social metadata only under an approved implementation step.

## G. Concept B palette

- Preserve the navy, blue and cyan Concept B system.
- Recalculate every changed text/background and interactive combination.
- Do not use the `#5B9DFF` focus ring on light surfaces.

## H. Five accessibility corrections

1. Replace the light-surface focus ring with a token meeting 3:1 against adjacent surfaces.
2. Revalidate focus contrast on white and `#F4F7FB`.
3. Replace the primary button gradient or ensure every stop preserves 4.5:1 white-text contrast.
4. Darken card-index text to at least 4.5:1.
5. Remove or reverse partial-JavaScript reveal failure.

## I. JavaScript progressive enhancement

- Keep reveal content visible without JavaScript.
- Add enhancement state only after the script is loaded and initialized successfully.
- Test blocked, delayed and failed `main.js`.
- Preserve reduced-motion and forced-colors behavior.

## J. SEO metadata

- Use an explicitly owner-approved SEO description.
- The R03C.2.1 selected candidate is only a recommendation and is not implementation copy.
- Finalize title, canonical, OG and Twitter composition only after copy and host approval.

## K. Responsive layout

- Preserve existing section order and anchors.
- Test at 320, 360, 390, 414, 768, 1024, 1280, 1440 and 1920 px.
- Test no horizontal overflow and no text clipping.

## L. Keyboard navigation

- Verify skip link, mobile menu, Escape behavior, focus return and visible focus.
- Verify no keyboard trap and logical DOM order.

## M. Reduced-motion behavior

- Preserve visible content and suppressed or short animations.
- Re-run with `prefers-reduced-motion: reduce`.

## N. Forced-colors behavior

- Recheck hero, controls, links, focus and status surfaces.
- Do not convey meaning with color alone.

## O. Browser testing

Required future test matrix:

- Chrome desktop and mobile viewport emulation.
- Firefox and Safari where available.
- No-JS and blocked-JS modes.
- Accessibility tree.
- Axe or equivalent automated accessibility validation.
- Contrasts measured from final CSS tokens.
- Final asset dimension and XML/PNG/ICO checks.

## P. Rollback strategy

- Preserve the external pre-implementation backup.
- Keep the original mirror unchanged until publication approval.
- Restore `website/` and `github-pages-release/` from verified archive if a source or local QA rollback is needed.
- Do not use destructive Git operations or force-push.
- Do not change DNS or hosting until a separate live cutover and rollback procedure is approved.

## Current owner-decision gate update — 2026-12-06

The plan remains **NOT AUTHORIZED FOR SOURCE IMPLEMENTATION**.

Current gates are recorded in
[`PHASE_R03C.2.2_GATE_STATUS.md`](PHASE_R03C.2.2_GATE_STATUS.md). The symbol/variant/favicon
approvals are limited to listed candidate files and do not close M-03 or authorize website
integration. Social assets require revision; separately classified web icon PNGs remain pending
scope confirmation; rights evidence and trademark clearance remain open. M-05 remains open for all
copy beyond the exact approved tagline and product description. M-12 operational verification and
M-18 publication authorization remain open.

Proposed next work is the isolated, non-website
[R03C.2.3 preparation phase](PHASE_R03C.2.3_PREPARATION_PLAN.md). It must not be interpreted as
authorization to start this R03C.3 plan.

## Current gate update — R03C.2.4 (2026-12-06)

The exact previously approved tagline and product description remain unchanged. Candidate B is
**OWNER SELECTED — NOT PRODUCTION AUTHORIZED**; Candidate A remains an unselected historical
alternative. M-03 remains **PARTIALLY APPROVED / BLOCKED**, D6 remains **OWNER ACKNOWLEDGED —
EVIDENCE NOT CLOSED**, and D7 remains **PENDING**.

The Indonesian public copy and SEO Option 2 prepared in
[`PHASE_R03C_2_4_PUBLIC_COPY_APPROVAL.md`](PHASE_R03C_2_4_PUBLIC_COPY_APPROVAL.md) and
[`PHASE_R03C_2_4_SEO_FINAL_RECOMMENDATION.md`](PHASE_R03C_2_4_SEO_FINAL_RECOMMENDATION.md) are
proposals only. M-05 remains **OPEN — NO CHANGE**. M-12 remains operationally blocked, M-18 remains
**NOT AUTHORIZED**, and this plan remains **NOT AUTHORIZED FOR SOURCE IMPLEMENTATION**.

See the [R03C.2.4 implementation report](PHASE_R03C_2_4_IMPLEMENTATION_REPORT.md). This addendum
does not authorize website source changes, deployment, DNS, hosting, TLS or publication.

## Current gate update — R03C.2.5 (2026-12-06)

The owner has approved the exact SEO Option 2 description:

```text
FormyJob membantu individu dan tim mengatur pekerjaan, tugas, proyek, serta tindak lanjut secara terorganisasi.
```

The approved exact tagline and 179-character product description remain unchanged. M-05 is
**PARTIALLY APPROVED — REMAINING COPY OPEN**: the full page headings, navigation, feature
explanations, CTA labels, footer, and copy placement remain **PROPOSED — PENDING OWNER APPROVAL**.

M-03 remains **PARTIALLY APPROVED / BLOCKED**. D5 Candidate B remains **OWNER SELECTED — NOT
PRODUCTION AUTHORIZED**; rights/provenance evidence and trademark clearance remain open. M-12
remains **SELECTED / OPERATIONALLY BLOCKED**; M-14 remains pending and M-18 remains **NOT
AUTHORIZED**.

The complete proposed page copy and current gate details are recorded in
[`PHASE_R03C_2_5_PUBLIC_COPY_FINAL.md`](PHASE_R03C_2_5_PUBLIC_COPY_FINAL.md) and
[`PHASE_R03C_2_5_FINAL_GATE_REGISTER.md`](PHASE_R03C_2_5_FINAL_GATE_REGISTER.md). This plan remains
**NOT AUTHORIZED FOR SOURCE IMPLEMENTATION**. The update does not authorize edits to the website or
release mirror, metadata publication, DNS, hosting, TLS, deployment, or cutover.

## Current gate update — R03C.2.6 (2026-12-06)

The owner approved the 18-section copy package in
[`PHASE_R03C_2_5_PUBLIC_COPY_FINAL.md`](PHASE_R03C_2_5_PUBLIC_COPY_FINAL.md), subject to the exact
Offline-first paragraph and six navigation targets recorded in
[`PHASE_R03C_2_6_OWNER_COPY_APPROVAL_RECORD.md`](PHASE_R03C_2_6_OWNER_COPY_APPROVAL_RECORD.md).
M-05 is now **APPROVED FOR THE REVIEWED 18-SECTION COPY PACKAGE**. The HTML page title remains
**PENDING OWNER APPROVAL**.

This copy approval does not close M-03 rights/provenance, authorize Candidate B for production,
verify M-12 DNS/hosting/TLS, or authorize publication. The R03C.0 section 14.1 entry conditions
remain unmet; the R03C.2.6 assessment records the current blockers. The plan remains
**NOT AUTHORIZED FOR SOURCE IMPLEMENTATION**. No source, mirror, asset, metadata, provider, DNS,
hosting, TLS, deployment, or publication change is authorized by this dated note.

## Current gate update — R03C.2.8 / M-20 (2026-12-06)

The product owner approved the exact HTML page title:

```text
FormyJob: Platform Pengelolaan Pekerjaan dan Proyek
```

M-20 supersedes the R03C.2.7 proposed/pending title status for this exact value only. It does not
authorize applying the title to HTML or metadata, editing source, or starting R03C.3. The previously
approved 18-section copy, tagline, product description, SEO description, navigation mapping, and
Offline-first paragraph remain unchanged.

M-03 rights/provenance remains open; Candidate B remains **OWNER SELECTED — NOT PRODUCTION
AUTHORIZED**; trademark remains **PENDING**. M-12 operational readiness remains **NOT VERIFIED**:
read-only DNS queries returned server failures, and registrar control, GitHub Pages settings, TLS,
and public availability have not been verified. M-18 publication remains **NOT AUTHORIZED**.

R03C.3 remains **NOT AUTHORIZED FOR SOURCE IMPLEMENTATION**. The R03C.0 entry conditions remain
unwaived, and separate explicit owner authorization for source modification is still required. See
the [R03C.2.8 implementation report](PHASE_R03C_2_8_IMPLEMENTATION_REPORT.md) and
[updated gate status](PHASE_R03C_2_6_GATE_STATUS.md).

## Current owner-decision gate update — R03C.2.10 (2026-12-06)

The R03C.2.9 local-only amendment is **APPROVED** with the safeguards in the
[R03C.2.10 owner decision record](PHASE_R03C_2_10_OWNER_DECISION_RECORD.md). The owner has also
**ACCEPTED** local use of the text `FormyJob` while trademark review is pending, only for a
restricted preview on `127.0.0.1`. This is not trademark/legal clearance, registration,
availability, or permission for public use. Trademark and asset-rights/provenance remain
**PENDING / OPEN**.

**R03C.2.9 AMENDMENT: APPROVED**

**R03C.3 SOURCE IMPLEMENTATION: NOT AUTHORIZED — WAITING FOR SEPARATE EXPLICIT OWNER AUTHORIZATION**

This amendment decision does not authorize implementation, create the future
`brand/formyjob/local-preview/R03C3/` working copy, or permit source changes. The owner must
separately authorize the exact R03C.3 source scope before any working copy or source modification.
M-18 and all publication, deployment, mirror synchronization, DNS/TLS, and provider actions remain
closed/not authorized. See the [current gate status](PHASE_R03C_2_6_GATE_STATUS.md).

## Current status update — R03C.3 local-only authorization and implementation (2026-12-06)

This dated update supplements the earlier planning and gate history. The owner separately and
explicitly authorized the R03C.3 source scope on 2026-12-06. Work was performed only in the
isolated `brand/formyjob/local-preview/R03C3/` working copy. The previously approved R03C.2.9
amendment and D2 localhost-only text risk acceptance remain in force; neither authorizes public use
or production release.

| Item | Current status |
|---|---|
| R03C.2.9 amendment | **APPROVED** |
| D2 local FormyJob text risk | **ACCEPTED — localhost only; not trademark/legal clearance** |
| R03C.3 source implementation | **AUTHORIZED — LOCAL-ONLY** |
| Local implementation | **PRESENT IN ISOLATED COPY** |
| R03C.3 completion | **NOT COMPLETE — QA/OWNER REVIEW OPEN** |
| M-03 rights/provenance and trademark | **OPEN / PENDING** |
| M-18 release/publication | **CLOSED — NOT AUTHORIZED** |

The approved title, SEO description, tagline, product description, all 18 approved copy sections,
six navigation mappings, and approved Offline-first refinement are implemented in the local copy.
Unresolved visual assets remain excluded. The original website and release mirror remain unchanged.

Responsive widths and loopback preview behavior were checked; the report records the full test
matrix and limitations. Formal HTML conformance, cross-browser testing, actual browser zoom,
automated axe, and independent screen-reader review remain outstanding. Do not mark the phase
complete or treat this local copy as a release candidate until the remaining review gates close.

This status update does not authorize R04/R05 work, asset-rights closure, trademark claims,
publication metadata, mirror synchronization, Git writes, DNS/TLS/provider changes, deployment, or
publication. See the [R03C.3 implementation report](PHASE_R03C_3_IMPLEMENTATION_REPORT.md) and
[current gate status](PHASE_R03C_2_6_GATE_STATUS.md).

## QA closure update — R03C.3.1 (2026-12-06)

The R03C.3.1 work remains within the isolated R03C3 working copy. The implementation was not
changed because no source defect was found.

The review package includes desktop, mobile, mobile navigation-open, mobile navigation-closed and
genuinely JavaScript-disabled screenshots in the R03C3 evidence directory. The
[R03C.3.1 QA report](PHASE_R03C_3_1_QA_REPORT.md) and
[owner review checklist](local-preview/R03C3/OWNER_REVIEW_CHECKLIST.md) record the exact results.

Verified as pass: genuine JavaScript-disabled rendering, blocked script, initialization exception,
Chromium layout, keyboard navigation, reduced motion, forced colors, contrast and navigation
structure. The exact 200% browser zoom state, formal HTML conformance, local axe automation,
independent cross-browser testing and screen-reader validation remain open or unavailable.

R03C.3 implementation remains **IMPLEMENTED IN ISOLATED COPY**; R03C.3 QA and owner review remain
open. M-18 remains closed and production release is unauthorized. No R04 or R05 work is authorized.

## Owner visual approval update — R03C.3.3 (2026-12-07)

The owner has recorded **OWNER APPROVED — VISUAL PRESENTATION** for the local R03C3 preview:

> "Tampilan web FormyJob sudah bagus dan saya menyetujui tampilan visualnya."

The exact scope and exclusions are recorded in the
[R03C.3.3 owner visual approval record](local-preview/R03C3/R03C3_3_OWNER_VISUAL_APPROVAL_RECORD.md).

| Item | R03C.3.3 status |
|---|---|
| Visual presentation | **OWNER APPROVED — VISUAL PRESENTATION** |
| Approved visual scope | Overall visual design, Concept B color presentation, typography and visual hierarchy, desktop layout, mobile layout, section composition, navigation appearance, button and card appearance |
| Requested visual redesign | **NONE** |
| Technical QA | **PARTIALLY COMPLETE** |
| Remaining technical validation | **OPEN** |
| Copy and navigation decisions | **UNCHANGED** |
| M-03 rights/provenance and trademark | **OPEN / PENDING** — unchanged |
| Production publication | **NOT AUTHORIZED** |
| M-18 release/publication | **CLOSED — NOT AUTHORIZED** |
| Source changes in R03C.3.3 | **NONE** |

This is a documentation-only update. The owner's approval covers visual presentation only. It does
not close formal HTML conformance, automated axe auditing, Firefox/WebKit compatibility,
screen-reader testing, asset-rights/provenance, trademark, M-12 operational verification, or M-18.
It does not authorize R03C.4, source changes, mirror synchronization, Git writes, deployment,
DNS/TLS or hosting changes, social-image production use, or publication. No plan item, source
file, or test result was changed by this update.

## Technical QA closure update — R03C.4 (2026-12-07)

R03C.4 was separately authorized as read-only technical QA and documentation. It did not modify the
six R03C3 source files, the 12 protected website/release-mirror files, the backup, or any Android,
backend, database, environment, or provider configuration.

| Item | R03C.4 status |
|---|---|
| QA verdict | **ACTION REQUIRED — VALIDATION REMAINS OPEN** |
| Local implementation integrity | **PASS** — six source, 12 protected, and backup hashes match |
| Visual presentation | **OWNER APPROVED — VISUAL PRESENTATION** — unchanged |
| Approved copy | **VERIFIED 18/18** — exact title, tagline, product description, SEO description |
| Responsive layout | **PASS** — Chrome and Edge at nine widths from 320 to 1920 px |
| Keyboard and mobile navigation | **PASS** — skip link, tab order, Enter/Space, Escape focus return |
| Reduced motion and forced colors | **PASS** — newly executed in Chrome and Edge |
| No-JS and blocked `main.js` | **PASS** — 18/18 copy sections visible |
| Contrast | **PASS** — 27/27 implemented token pairs |
| Formal HTML | **PASS** — Nu Html Checker `{"messages":[]}` |
| Formal CSS | **PASS** — Nu Html Checker `{"messages":[]}` |
| Formal SVG | **FAIL — unreferenced legacy asset** — one `aria-label` error in `assets/favicon.svg` |
| Chrome / Edge | **PASS** — Chromium-based only |
| Firefox / WebKit | **NOT TESTED** — unavailable and not installable under the phase restrictions |
| axe / Lighthouse automation | **NOT TESTED** — no installed local automation entry point |
| Screen reader | **NOT TESTED** — manual guide delivered, not executed |
| Owner acceptance of limitations | **OPEN** — separate owner decision required |
| M-03 / trademark | **OPEN / PENDING** — unchanged |
| M-18 publication | **CLOSED — NOT AUTHORIZED** |

The plan remains implemented only in the isolated local copy. R03C.5, R03C.6, R04, and R05 were not
started. No source edit, mirror synchronization, Git write, deployment, DNS/TLS/provider change, or
publication occurred. The remaining validation and the exact owner decision request are recorded in
the [R03C.4 remaining validation checklist](PHASE_R03C4_REMAINING_VALIDATION_CHECKLIST.md).

See the [R03C.4 technical QA closure report](PHASE_R03C4_TECHNICAL_QA_CLOSURE_REPORT.md),
[evidence manifest](PHASE_R03C4_EVIDENCE_MANIFEST.md),
[screen-reader manual guide](PHASE_R03C4_SCREEN_READER_MANUAL_GUIDE.md), and
[updated gate register](PHASE_R03C_2_6_GATE_STATUS.md).
