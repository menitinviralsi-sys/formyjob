# PHASE R03C.2.5 — Final Brand and Copy Gate Register

| Field | Value |
|---|---|
| Project | FormyJob |
| Date | 2026-12-06 |
| Mode | Documentation and owner approval preparation |
| Register status | **READY FOR FINAL OWNER COPY REVIEW** |
| Source implementation | **NOT AUTHORIZED** |

This dated register records the current decisions without rewriting earlier reports. Approval of
copy, a design direction, or an asset selection is not blanket rights clearance, production
authorization, implementation approval, or publication approval.

## Current owner and operational gates

| Gate | Current status | Exact scope and remaining boundary |
|---|---|---|
| M-01 — Product name | **APPROVED** | Product name is `FormyJob`. This does not establish trademark availability, registration, or legal clearance. |
| M-02 — Visual direction | **APPROVED** | Concept B — Productivity & Connection. Concept approval does not close individual asset rights. |
| M-03 — Asset & Rights | **PARTIALLY APPROVED / BLOCKED** | Owner-approved groups are limited to the identified primary SVG symbol, three SVG variations, HTML text wordmark format, and listed favicon PNG/ICO group. Creator/assignment and other provenance evidence remain open. Separate web icons remain pending scope confirmation. Candidate B is selected but not production-authorized. Trademark clearance remains pending. |
| M-04 — Tagline | **APPROVED — EXACT** | `Organize Work. Move Forward Together.` Keep English, exact punctuation, and wording; do not translate. |
| M-05 — Public copy & SEO | **PARTIALLY APPROVED — REMAINING COPY OPEN** | The exact product description and exact SEO Option 2 below are owner-approved. All other landing-page headings, navigation, explanatory copy, CTA labels, footer wording, and placement decisions remain **PROPOSED — PENDING OWNER APPROVAL**. |
| M-09 — Android identity | **APPROVED — TARGET ONLY** | Target application ID / namespace / Java package: `id.mfahmifauzy.formyjob`; target label: `FormyJob`. Not applied; no source migration is authorized here. |
| M-10 — Local-data policy | **PENDING** | Separate installation and preservation/transfer policy for existing TUNTAS local data remain unapproved. M-09 does not resolve M-10. |
| M-11 — JWT preservation | **APPROVED — KEEP** | Preserve issuer `TUNTAS` and audience `tuntas-api`. No backend configuration change is authorized. |
| M-12 — Root host & hosting | **SELECTED / OPERATIONALLY BLOCKED** | Root host `formyjob.my.id` and GitHub Pages are selected. DNS, custom-domain/hosting configuration, TLS, and public readiness remain unverified and unmodified. |
| M-13 — Website scope | **APPROVED — STATIC LANDING PAGE ONLY** | No authenticated web application, login, registration, or product dashboard is authorized by this scope. |
| M-14 — API deployment & TLS | **PENDING** | API provider, deployment, hostname, and TLS are not approved/verified by the website-host decision. |
| M-18 — Release & publication | **NOT AUTHORIZED** | No commit, push, publication, deployment, or cutover approval is implied. |
| R03C.3 — Source implementation | **NOT AUTHORIZED** | R03C.2.5 prepares copy and gates only; it does not permit website source edits. |

## Exact copy decisions

### Tagline — approved exact

```text
Organize Work. Move Forward Together.
```

### Product description — approved exact, 179 characters

```text
FormyJob adalah platform yang sedang dikembangkan untuk membantu individu dan tim mengelola pekerjaan, proyek, tugas, serta tindak lanjut dalam satu alur kerja yang terorganisasi.
```

### SEO description — approved exact, 111 characters

```text
FormyJob membantu individu dan tim mengatur pekerjaan, tugas, proyek, serta tindak lanjut secara terorganisasi.
```

SEO Option 2 is now **OWNER APPROVED**. It is separate from, and does not replace or shorten, the
approved product description. The exact copy, section order, and status of each proposal are in
[`PHASE_R03C_2_5_PUBLIC_COPY_FINAL.md`](PHASE_R03C_2_5_PUBLIC_COPY_FINAL.md).

## Asset and rights sub-gates

| Asset / decision | Current status | Production boundary |
|---|---|---|
| Primary symbol SVG | **OWNER APPROVED — exact listed SVG only** | Approval is scoped to the listed candidate; M-03 rights evidence remains open. |
| Light, dark, monochrome SVG variants | **OWNER APPROVED — exact listed SVG variants only** | Do not infer approval of PNG derivatives. |
| Wordmark | **OWNER APPROVED — FORMAT ONLY** | Standalone SVG symbol plus HTML text `FormyJob`; browser/system text; no bundled external font. |
| Favicon PNG/ICO group | **OWNER APPROVED — exact checklist group** | Approval does not grant blanket publication or integration authority. |
| Separate web icon PNGs, 192/512 | **PENDING SCOPE CONFIRMATION** | Do not infer approval from identical hashes or dimensions in the separate favicon directory. |
| Social image D5 | **OWNER SELECTED — CANDIDATE B; NOT PRODUCTION AUTHORIZED** | Candidate B — Dark Flow: `approval-candidates/R03C.2.3/formyjob-og-concept-b-dark-flow.png`. Candidate A is not selected and remains a historical alternative. |
| Rights/provenance D6 | **OWNER ACKNOWLEDGED — EVIDENCE NOT CLOSED** | Acknowledgement is not proof of ownership, third-party licensing, copyright clearance, trademark clearance, or completed provenance evidence. |
| Trademark/name | **PENDING** | No availability search, registration, or formal legal clearance is claimed. |

The complete file-level asset list and provenance limits are in the
[R03C.2.4 asset approval matrix](PHASE_R03C_2_4_ASSET_APPROVAL_MATRIX.md).

## R03C.3 readiness assessment — planning only

### Local preparation / possible future implementation

- The exact approved tagline, product description, and SEO description can be copied without
  alteration into a future, isolated local implementation after explicit R03C.3 source authorization.
- The approved symbol SVG, approved SVG variations, approved favicon group, and HTML wordmark
  **format** are identified. Their approval scope does not close M-03 rights/provenance or authorize
  production integration.
- Candidate B is not eligible for production OG metadata while it remains
  **OWNER SELECTED — NOT PRODUCTION AUTHORIZED**.
- The separate 192/512 web icons and unapproved raster derivatives are not eligible for integration
  without scope confirmation/approval.
- The SEO description text may be prepared in local, non-published metadata after implementation is
  separately authorized. The page title remains proposed. Do not change the live canonical, OG
  image, or production metadata under this phase.
- The current TUNTAS page and `github-pages-release/` must remain unchanged and continue to be the
  preserved baseline. Do not copy FormyJob assets into either location.

### Publication / operational readiness

**NOT READY — BLOCKED.** M-03 remains partially blocked; remaining website copy is pending; M-12
DNS/hosting/TLS verification is outstanding; M-14 API deployment/TLS is pending; and M-18 release,
publication, deployment, and cutover are not authorized. R03C.3 source implementation is not
authorized by R03C.2.5.

### Preservation and rollback

- Verified pre-implementation archive:
  `C:\Project\TUNTAS-backups\R03C-pre-implementation\R03C-pre-implementation.zip`
- Verified checksum manifest:
  `C:\Project\TUNTAS-backups\R03C-pre-implementation\SHA256SUMS.txt`
- The archive contains 12 files covering `website/` and `github-pages-release/`; its recorded
  SHA-256 is `be1de600942d228e62a23106aedebbfd4056fe3e645d71c50ce5d61f07cee259`.
- For a separately authorized local implementation, retain the archive unchanged. If rollback is
  approved, restore to an isolated recovery location first, verify every file against the manifest,
  then restore only the explicitly approved target files. Do not use archive extraction as a
  publication or deployment step.

### Mandatory future validation

Before any later source/release decision, follow the checks in the
[R03C.3 implementation plan](PHASE_R03C_3_IMPLEMENTATION_PLAN.md), including:

- exact approved strings and owner-approved remaining copy;
- approved asset paths, SVG/PNG/ICO validity, dimensions, and no unauthorized derivatives;
- preserve the existing static architecture and section order; provide accessible SVG naming and
  text alternatives;
- responsive widths 320, 360, 390, 414, 768, 1024, 1280, 1440, and 1920 px, with no overflow or
  clipped text;
- all five accessibility corrections, measured contrast, skip-link/mobile-menu keyboard behavior,
  Escape and focus return, logical DOM order, reduced motion, and forced-colors behavior;
- no-JavaScript, blocked/delayed/failed-JavaScript visibility and progressive enhancement;
- Chrome desktop/mobile and Firefox/Safari where available; accessibility-tree review and axe or
  equivalent automated checks;
- working navigation/CTA destinations, link and metadata checks, and a secret scan;
- re-hashing all website and release-mirror files against the verified baseline;
- independent DNS, hosting, TLS, and publication gates before any live canonical/cutover action.

No source or accessibility validation was run as part of this documentation-only phase.

## Change-control note — R03C.2.5

This register is the dated update for the owner’s 2026-12-06 copy decision. It does not rewrite
historical reports. The earlier M-05 “SEO Option 2 pending” wording in prior dated snapshots is
historical; this register records Option 2 as approved while keeping all remaining website copy open.
