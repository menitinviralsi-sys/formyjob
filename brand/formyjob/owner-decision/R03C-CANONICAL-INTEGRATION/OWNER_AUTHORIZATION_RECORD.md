# PHASE R03C-CI — Owner Authorization Record

| Field | Value |
|---|---|
| Project | FormyJob |
| Phase | **R03C-CI — Canonical Website Local Integration** |
| Record date | 2026-12-08 |
| Owner authorization | **APPROVED — OPTION A** |
| Mode | **AUTHORIZED LOCAL SOURCE IMPLEMENTATION** |
| Source modification | **AUTHORIZED — four files only** |
| Publication / deployment | **NOT AUTHORIZED** |
| Git commit / push / remote changes | **NOT AUTHORIZED** |
| Release-mirror synchronization | **NOT AUTHORIZED** |
| Record status | Additive preparation record; historical decision documents unchanged |

## 1. Exact authorization used

The owner explicitly approved OPTION A with this instruction:

> Proceed with the new R03C-CI phase to integrate the approved FormyJob landing page into the
> canonical `website/` source locally.

The owner also approved this restriction set:

1. Do not modify `github-pages-release/`.
2. Do not commit or push.
3. Do not publish or deploy.
4. Do not change DNS, TLS, GitHub Pages settings, hosting or providers.
5. Exclude unresolved production assets.
6. Keep trademark clearance pending.
7. Preserve all approved design and copy.
8. Do not redesign the website.
9. Keep the Android, backend, database and application architecture untouched.

This is an authorization for local source integration only. It is not a production-release,
publication, deployment, or trademark-rights authorization.

## 2. Authorized implementation scope

| Surface | Authorization |
|---|---|
| `website/index.html` | **AUTHORIZED** — replace with the approved R03C3 implementation |
| `website/assets/css/styles.css` | **AUTHORIZED** — replace with the approved R03C3 implementation |
| `website/assets/js/main.js` | **AUTHORIZED** — replace with the approved R03C3 implementation |
| `website/README.md` | **AUTHORIZED** — rewrite to describe FormyJob source, local preview, verification, and unpublished status |
| Loopback-only local preview (`127.0.0.1`) | **AUTHORIZED** |
| Local content, browser, accessibility, and integrity QA | **AUTHORIZED** |
| Additive owner-review documents and QA evidence in `brand/formyjob/owner-decision/R03C-CANONICAL-INTEGRATION/` | **AUTHORIZED** |
| Phase-specific backup outside the repository | **AUTHORIZED** |

No other source file was authorized for modification.

## 3. Excluded assets and metadata

| Item | Status under this authorization |
|---|---|
| D1/D2 logo and symbol candidates | **EXCLUDED** — rights/provenance open; text-only wordmark used |
| `website/assets/favicon.svg` (legacy TUNTAS asset) | **PRESERVED BYTE-FOR-BYTE, UNREFERENCED** |
| `website/assets/og-image.png` (legacy TUNTAS image) | **PRESERVED BYTE-FOR-BYTE, UNREFERENCED** |
| Candidate B — Dark Flow social image | **OWNER SELECTED — NOT PRODUCTION AUTHORIZED; NOT USED** |
| New web icons / Apple touch icons | **NOT AUTHORIZED** |
| PWA manifest / service worker | **NOT AUTHORIZED** |
| Sitemap / CNAME / robots policy | **NOT AUTHORIZED** |
| Unapproved fonts or bundled font packages | **NOT AUTHORIZED** |
| Social/Open Graph images | **NOT AUTHORIZED** |
| Canonical URL / `og:url` / `og:image` / Twitter image | **NOT AUTHORIZED** |
| API endpoints or absolute host-availability claims | **NOT AUTHORIZED** |

## 4. Governing approvals and constraints

- **Owner acceptance:** `brand/formyjob/PHASE_R03C4_OWNER_ACCEPTANCE_AND_MILESTONE_CLOSURE.md` — local
  milestone closure and owner acceptance of the R03C3 presentation.
- **Visual approval:** `brand/formyjob/local-preview/R03C3/R03C3_3_OWNER_VISUAL_APPROVAL_RECORD.md` —
  owner-approved visual presentation; no redesign authorized.
- **Copy approval:** `brand/formyjob/PHASE_R03C_2_6_OWNER_COPY_APPROVAL_RECORD.md` — all 18 landing-page
  copy sections approved.
- **Title decision M-20:** `FormyJob: Platform Pengelolaan Pekerjaan dan Proyek`.
- **Tagline M-04:** `Organize Work. Move Forward Together.` — English retained.
- **Candidate B selection:** `brand/formyjob/PHASE_R03C.2.3.1_OWNER_SELECTION_RECORD.md` — selected
  but not production authorized.
- **Trademark:** D2 risk acceptance applies only to restricted local evaluation; public trademark
  rights remain unresolved.
- **Gates:** M-03 **OPEN**, trademark **PENDING**, D5 **NOT PRODUCTION AUTHORIZED**, favicon
  **FAIL — DEFERRED**, M-10 **PENDING**, M-12 **UNVERIFIED**, M-18 **CLOSED — NOT AUTHORIZED**.

## 5. Explicit non-authorizations recorded

The following remain **NOT AUTHORIZED** and were not performed:

- Publishing, deploying, or serving the page beyond loopback local preview.
- Synchronizing or modifying `github-pages-release/`.
- Git staging, commit, push, pull, remote creation/change, merge, or reset.
- DNS, TLS, GitHub Pages, hosting, Render, Supabase, or Resend changes.
- Android, Gradle, backend, database, Alembic, Room, API-contract, or JWT changes.
- Modification of the legacy `app/` project.
- Creating production credentials, admin accounts, or secrets.
- Publication of social images or unresolved brand assets.
- Starting R04 or R05.

## 6. Interpretation

Where the authorization text, the decision package, and the historical QA records differ, the
narrower instruction controls. The seven original decision-package documents and all historical
R03A, R03B, R03C.0–R03C.4 reports remain unchanged as historical records; this record and the three
sibling R03C-CI documents are additive phase evidence only.

**Authorization outcome:** the local integration described above was executed within this scope.
Anything beyond local source integration and owner-review preparation remains unapproved.
