# PHASE R03C.1 — Preparation Plan

| Field | Value |
|---|---|
| Phase | R03C.1 — Owner Decision Recording and Next-Step Planning |
| Plan date | 2026-12-05 |
| Status | **PLANNING ONLY — R03C IMPLEMENTATION NOT AUTHORIZED** |
| Decision basis | [`PHASE_R03C_1_OWNER_DECISION_RECORD.md`](PHASE_R03C_1_OWNER_DECISION_RECORD.md) |
| Technical baseline | [`PHASE_R03C_READINESS_REPORT.md`](PHASE_R03C_READINESS_REPORT.md) |
| Migration authority | [`../../docs/rebranding/PHASE_R02_1_CORRECTED_PLAN.md`](../../docs/rebranding/PHASE_R02_1_CORRECTED_PLAN.md) |
| Source changes in this phase | **None** |
| Next action | Owner review of this plan and the R03C.1 report |

> This plan prepares R03C. It does not authorize R03C. No HTML, CSS, JavaScript, asset, mirror,
> Android, backend, database, `.env`, secret, provider, DNS, hosting, TLS, Git, or publication action
> may be performed under this document alone. R03C source work begins only after the owner approves
> the entry gates in Section 10.

## 1. Purpose and authority

R03C.1 records the owner decisions dated 2026-12-05 and converts the R03C.0 technical audit into an
ordered implementation plan. It answers four questions:

1. What exactly is approved, and what is not?
2. Which concerns are independent and must not be conflated?
3. What still blocks a safe R03C website rebrand?
4. What sequence, evidence, and rollback must exist before the first source edit?

The plan is additive. It does not edit the historical R03B-DOCS package, the R03C.0 report, the
website, the release mirror, or any application source. The R03C.1 decision record controls the R03C
planning status of M-04, M-05, and M-12 only.

### 1.1 Documents read

- [`../../docs/rebranding/PHASE_R02_1_CORRECTED_PLAN.md`](../../docs/rebranding/PHASE_R02_1_CORRECTED_PLAN.md)
- [`PHASE_R03B_DOCS_CLOSURE_REPORT.md`](PHASE_R03B_DOCS_CLOSURE_REPORT.md)
- [`PHASE_R03C_READINESS_REPORT.md`](PHASE_R03C_READINESS_REPORT.md)
- [`documentation/OWNER_DECISION_RECORD.md`](documentation/OWNER_DECISION_RECORD.md)
- [`documentation/OWNER_APPROVAL_CHECKLIST.md`](documentation/OWNER_APPROVAL_CHECKLIST.md)
- [`documentation/TAGLINE_OPTIONS.md`](documentation/TAGLINE_OPTIONS.md)
- [`BRAND_GUIDELINES.md`](BRAND_GUIDELINES.md)
- [`BRAND_ASSET_MANIFEST.md`](BRAND_ASSET_MANIFEST.md)
- Supporting: [`documentation/NAMING_AND_TERMINOLOGY.md`](documentation/NAMING_AND_TERMINOLOGY.md),
  [`documentation/DEPLOYMENT_AND_DOMAIN_NOTES.md`](documentation/DEPLOYMENT_AND_DOMAIN_NOTES.md),
  [`documentation/PRODUCT_OVERVIEW.md`](documentation/PRODUCT_OVERVIEW.md),
  [`documentation/TECHNICAL_COMPATIBILITY.md`](documentation/TECHNICAL_COMPATIBILITY.md),
  [`validation/PHASE_R03A_1_GIT_READINESS_REPORT.md`](validation/PHASE_R03A_1_GIT_READINESS_REPORT.md),
  and the current website/mirror sources.

### 1.2 Boundaries observed during preparation

- Read-only inspection of source, assets, metadata, and DNS/live state.
- No source, asset, mirror, Android, backend, database, `.env`, secret, or provider change.
- No Git initialization, commit, push, pull, branch, or remote change.
- No DNS, hosting, TLS, registrar, or GitHub Pages change.
- No publication and no claim that any FormyJob host is live.
- No R03C implementation, R04, or R05 work.
- Historical R03B and R03C.0 reports preserved byte-for-byte.

## 2. Baseline and evidence

### 2.1 Repository baseline

| Item | Observed value |
|---|---|
| Baseline manifest | 1,046 files before the three R03C.1 documents |
| Baseline manifest SHA-256 | `2A794380F8FD97676DA5EBF381DAF910ECF88C706D32B12F668AF49B168C7347` |
| Website HTML | `3C9E42284E393653C47DB6917AEEAFA9DD92A1CC8ADEC2C6B7A4CF59F4D148F4` |
| Website CSS | `F1431FD8D9F69392F999BFA4861F76CA91D7E5FF40BB6F1092764C52C544D000` |
| Website JavaScript | `0475B005C942AFEE744AD8E70C4F5E7F8B63AA14003C64C908FCDF8851446491` |
| Website favicon | `90BAA27776DFA45727EF81FE10A946EB1055D421FB220FD7978833FCA595641B` |
| Website OG image | `788A822624A2C59414E2BBBD0BC78011BBA3C10668DCB7AC03C65635F4F79C6A` |
| Release mirror | Byte-identical to the website for all five published files |
| Current live host | `https://menitinviralsi-sys.github.io/` returns 200; all five fetched files match local hashes |
| FormyJob host | No A record via local resolver, Cloudflare DoH, or Google DoH; HTTPS fails |
| Git repository | No `.git` in `C:\Project\TUNTAS`; `git rev-parse` exits 128 |
| Brand package | 71 files at inspection time; no LICENSE, NOTICE, or font file |

### 2.2 Decision baseline

| Decision | R03C.1 status |
|---|---|
| M-01 product name | **APPROVED** — FormyJob |
| M-02 visual concept | **APPROVED** — Concept B, direction only |
| M-03 assets and rights | **PENDING** |
| M-04 tagline | **APPROVED** — exact text only |
| M-05 description and terminology | **PARTIALLY APPROVED** — exact description only |
| M-12 host | **SELECTED** — `formyjob.my.id`; operations unverified |
| M-13 web scope | **APPROVED** — static landing page only |
| M-18 publication | **PENDING** |
| R03C implementation | **NOT AUTHORIZED** |

## 3. Exact approval boundaries

The authoritative record is
[`PHASE_R03C_1_OWNER_DECISION_RECORD.md`](PHASE_R03C_1_OWNER_DECISION_RECORD.md). The summary below
is a planning aid, not a replacement.

### 3.1 M-04 — tagline

| Approved | Not approved |
|---|---|
| Exact English text `Organize Work. Move Forward Together.` | Indonesian translation, bilingual variant, paraphrase, or punctuation change |
| Use as final tagline copy in a later approved R03C implementation | Logo lockup, font, color, size, gradient, animation, or final placement composition |
| Consideration for H1 and metadata title after separate composition approval | Final `<title>`, OG title, Twitter title, closing line, or footer composition |
| — | Any source change or publication |

### 3.2 M-05 — description and copy

| Approved | Not approved |
|---|---|
| Exact 179-character Indonesian description, including `sedang dikembangkan` | SEO short description or meta description |
| Use as product description copy in a later approved R03C implementation | Page title, H1 composition, section headings, feature copy, CTAs, navigation labels, footer, or alt text |
| — | Public terminology beyond the approved sentence, including language strategy for an English tagline beside Indonesian body copy |
| — | Any availability, release, login, app-store, pricing, customer, certification, or partnership claim |

The approved description is:

```text
FormyJob adalah platform yang sedang dikembangkan untuk membantu individu dan tim mengelola pekerjaan, proyek, tugas, serta tindak lanjut dalam satu alur kerja yang terorganisasi.
```

### 3.3 M-12 — host selection

| Approved | Not approved |
|---|---|
| Selected domain `formyjob.my.id` | Domain ownership, registrar access, transfer, or delegation |
| Intended landing URL `https://formyjob.my.id/` | DNS record creation or modification |
| Static landing page use under M-13 | Hosting selection, binding, deployment, or provider configuration |
| — | TLS issuance, renewal, or configuration |
| — | Public availability or any “live” claim |
| — | Canonical, OG URL, sitemap, `robots.txt`, or `CNAME` changes |
| — | Root/`www`/`app` redirect strategy or API/email host changes |

### 3.4 Confirmed decisions

| Area | Confirmed value | Current source state |
|---|---|---|
| Product | FormyJob | Website still says TUNTAS |
| Visual direction | Concept B | Assets not approved |
| Android identity | Target `id.mfahmifauzy.formyjob`, label `FormyJob` | Source remains `id.mfahmifauzy.tuntas`, label `TUNTAS` |
| JWT issuer | `TUNTAS` | Matches |
| JWT audience | `tuntas-api` | Matches |
| Website scope | Static landing page only | Current site is static |
| Publication | Not authorized | Current TUNTAS page remains live on GitHub Pages |

## 4. Independent classification

The following concerns are independent. Approval or verification of one does not imply any other.
This table is the controlling R03C.1 classification.

| # | Concern | Current status | Evidence | Consequence for R03C |
|---:|---|---|---|---|
| 1 | **Brand concept** | **APPROVED** (M-02) | Owner decision | Direction may guide design; assets still blocked |
| 2 | **Logo, icon, wordmark, favicon, social asset use** | **PENDING** (M-03) | No rights record, no asset approval | No brand asset may enter `website/` or the mirror |
| 3 | **Font and asset provenance** | **UNRESOLVED** | No LICENSE/NOTICE/font file; system fonts used by generator | Raster/SVG text assets are proposals, not cleared deliverables |
| 4 | **Tagline copy** | **APPROVED** (M-04) | Exact string recorded | May be used as copy in a later approved implementation |
| 5 | **Description copy** | **APPROVED** (M-05, exact sentence) | Exact string recorded | May be used as description copy; not as SEO description |
| 6 | **Remaining public copy and terminology** | **PENDING** (M-05) | Naming map and R03C.0 claim matrix | Title, H1, body, CTAs, footer, alt text cannot be finalized |
| 7 | **SEO short description** | **PENDING** (M-05) | Approved sentence not approved for SEO | Metadata cannot be finalized |
| 8 | **Domain selection** | **APPROVED** (M-12) | Owner decision | Target name fixed |
| 9 | **Domain ownership** | **UNVERIFIED** | No registrar evidence | Cutover and canonical change blocked |
| 10 | **DNS** | **UNVERIFIED — NOT AUTHORIZED** | SERVFAIL on local, Cloudflare, Google | No FormyJob host reachable; no live claim |
| 11 | **Hosting** | **UNVERIFIED — NOT AUTHORIZED** | No provider evidence; current host is GitHub Pages | No FormyJob deployment target verified |
| 12 | **TLS** | **UNVERIFIED — NOT AUTHORIZED** | No certificate can be observed without a host | HTTPS readiness unproven |
| 13 | **Canonical URL** | **CURRENT HOST ONLY** | Canonical is `https://menitinviralsi-sys.github.io/` | Must not point to an unverified FormyJob host |
| 14 | **Git/version-control baseline** | **NOT READY** | No `.git`; exit 128 | No reliable diff, commit, or source rollback |
| 15 | **Website backup/rollback** | **NOT READY** | No website backup archive or release tag found | No approved restore artifact for pre-edit state |
| 16 | **Publication** | **NOT AUTHORIZED** (M-18) | Mirror not to be modified; GitHub settings untouched | No upload, mirror sync, DNS cutover, or announcement |
| 17 | **R03C implementation** | **NOT AUTHORIZED** | This plan and decision record | No source or asset edit |
| 18 | **R04 Android / R05 deployment** | **NOT AUTHORIZED** | Phase boundaries | No Android or deployment work |

### 4.1 Common conflation errors to avoid

| Incorrect inference | Correct position |
|---|---|
| “M-12 approved the host, so the site is live.” | Only the name and intended URL are approved. No host resolved and no deployment exists. |
| “M-04 approved the tagline, so the H1 and title are approved.” | Only the tagline string is approved. Placement and composition remain open. |
| “M-05 approved the description, so metadata copy is approved.” | The sentence is not approved as an SEO description. |
| “M-02 approved Concept B, so the logo files are approved.” | Concept direction only. M-03 covers asset-level rights. |
| “The mirror matches the website, so it is a backup.” | The mirror is a publication artifact, not a versioned backup. |
| “The domain is selected, so canonical can change.” | Canonical must stay on the verified live host until DNS, hosting, and TLS are proven. |

## 5. Inspection findings

### 5.1 Logo rights and font provenance

| Check | Finding | Status |
|---|---|---|
| Asset authorship | R03A report states the assets were generated locally and no third-party artwork was used | Claimed, not independently proven |
| License/notice files | None under `brand/formyjob/` — no LICENSE, NOTICE, COPYING, OFL, TTF, OTF, WOFF, or WOFF2 | **Missing** |
| SVG wordmark font | Four SVGs use `<text>` with `font-family="Segoe UI,Inter,Arial,sans-serif"` | **Unresolved** |
| PNG raster font | `validation/generate_assets.py` loads Windows `segoeui.ttf`, `segoeuib.ttf`, `arial.ttf`, `arialbd.ttf`; falls back to PIL default | **Unresolved** |
| Inter font | Referenced only as a web fallback; no Inter file is bundled | No redistribution, but naming/usage still needs review |
| Trademark/name clearance | Not recorded; M-01 approves the name, not availability | **Pending owner/legal risk** |
| Asset approval | M-03 remains pending | **Blocking** |

**Assessment.** The package has a plausible in-house origin, but it has no formal rights or
provenance record, no font license record, and no asset-by-asset approval. System-font rasterization
and SVG text references require owner/legal confirmation before public use. R03C must not copy any
brand asset into `website/` or the mirror under the current state. This plan does not provide legal
advice and does not convert the R03A statement into a license.

### 5.2 SVG outlined wordmark requirement

| Asset | Text nodes | Finding |
|---|---:|---|
| `formyjob-horizontal-light.svg` | 1 | Wordmark is live `<text>`, not outlined |
| `formyjob-horizontal-dark.svg` | 1 | Wordmark is live `<text>`, not outlined |
| `formyjob-monochrome.svg` | 1 | Wordmark is live `<text>`, not outlined |
| `formyjob-stacked.svg` | 2 | Wordmark plus `ORGANIZE WORK` fragment, both live text |
| `formyjob-symbol.svg` | 0 | Pure vector; no font dependency |

Consequences:

- Rendering depends on the viewer having Segoe UI, Inter, or Arial; metrics, weight, and letter
  spacing can differ across Windows, macOS, Linux, Android, and browser SVG engines.
- The stacked asset contains `ORGANIZE WORK`, a fragment that is not the approved tagline and must not
  be published as a final lockup.
- None of the five SVGs contains a `<title>` element. If an SVG is used as an image rather than inline
  markup, it needs an approved accessible name or `alt`.
- An outlined wordmark, or a symbol-plus-HTML-text treatment, is required before the logo can be
  treated as a stable public asset.

**Required before asset approval:** outline the wordmark from a cleared font, or use the symbol with
HTML text; remove the `ORGANIZE WORK` fragment; record the font source and license; test at 160 px
minimum, 320 px viewport, high-DPI, and with fonts unavailable.

### 5.3 Favicon and social image

| Asset | Observation | Status |
|---|---|---|
| `brand/formyjob/website/favicon/favicon.svg` | Concept B mark, 64 viewBox, `aria-label="FormyJob"`, no text | Valid, but M-03 pending |
| `website/assets/favicon.svg` | Old TUNTAS checkmark and gradient, `aria-label="TUNTAS"` | Old brand; must not ship in R03C |
| `brand/formyjob/website/social/formyjob-og-1200x630.png` | 1200 × 630, 42,437 bytes; contains `Atur pekerjaan. Jaga tindak lanjut.`, `app.formyjob.my.id`, and `Work & business management` | **Not publishable** |
| `website/assets/og-image.png` | 1200 × 630, 150,703 bytes; old TUNTAS social image | Old brand |
| Apple touch icon | Absent; `/apple-touch-icon.png` and `/assets/apple-touch-icon.png` return 404 | Missing |
| Web manifest | Absent; `/site.webmanifest` returns 404 | Missing |
| `robots.txt` / `sitemap.xml` | Absent; both return 404 | Optional; host decision needed |

The FormyJob OG proposal is the highest-risk asset: it contains an unapproved Indonesian tagline, an
unverified hostname, and a broader “Work & business management” descriptor than the reviewed
positioning. It must be regenerated only after M-03, M-04 composition, M-05, and M-12 operations are
settled. The current page references the GitHub Pages OG URL, which matches the current host but not
the selected FormyJob host.

### 5.4 Remaining public terminology

M-05 approves one sentence. Everything below remains pending or protected:

| Category | Terms / decisions still open |
|---|---|
| Product nouns | Whether public copy uses `Matter`, `Task`, `Follow-up`, `Workspace`, `project`, `platform`, `workflow` |
| Workspace labels | `Personal Workspace`, `Team Workspace`, and their public capitalization/translation |
| Synchronization language | Current `sinkronisasi hybrid` is not a defined product term; replacement wording pending |
| Broad descriptors | `Work & business management` flagged as potentially overbroad; approval or replacement pending |
| Language strategy | English tagline inside an Indonesian page; whether `<html lang>` remains `id` |
| Navigation and CTAs | Section labels, button labels, and anchor text |
| Feature names | Six capability card names and descriptions |
| Status panel | Development-stage wording, categories, and “bukan rilis publik” treatment |
| Closing and footer | Closing line, footer description, copyright wording, removal of old English tagline |
| Metadata | Title composition, author, OG/Twitter copy, image alt text |
| Claims | No login, registration, download, app-store, pricing, customer, certification, or live-host claim |

Protected technical terms that must not be renamed for branding include `Matter`, `Task`, `Follow-up`,
workspace roles, status enums, `/api/v1`, `app.main:app`, `tuntas_local_cache`, Room 7 and migrations
1–7, JWT `TUNTAS` / `tuntas-api`, PostgreSQL identifiers, and provider-neutral secret names.

### 5.5 SEO description and metadata

| Field | Current state | R03C requirement |
|---|---|---|
| `<title>` | `TUNTAS — Kelola setiap urusan. Pastikan tuntas.` (47 characters) | FormyJob plus approved composition; target ≤ 60 characters |
| Meta description | Old TUNTAS text, 180 characters | Approved SEO description; target 150–160 characters |
| Approved M-05 sentence | 179 characters | Not approved as SEO; cannot be used as-is without a separate decision |
| Candidate title using approved tagline | `FormyJob — Organize Work. Move Forward Together.` (48 characters) | Candidate only; composition not approved |
| Author | `TUNTAS` | Pending |
| OG/Twitter title and description | Old TUNTAS copy | Pending M-05 |
| OG/Twitter image | Old TUNTAS image | Blocked by M-03/M-05/M-12 |
| OG/Twitter image alt | TUNTAS text; Twitter alt absent | Pending |
| Canonical / OG URL | `https://menitinviralsi-sys.github.io/` | Keep until FormyJob host is verified |
| Theme color | `#081426` | Candidate `#0B1F3A`; palette approval pending M-03 |
| Favicon | Old TUNTAS SVG; no PNG/ICO fallback | Blocked by M-03 |
| Apple touch icon / manifest / robots / sitemap | Missing | Optional; decide before publication |
| JSON-LD | Absent | Optional; only verifiable entity data |

The 179-character approved description is a product description, not a search snippet. A separate
SEO short description, target length, and final metadata composition must be approved before R03C
metadata can be called final.

### 5.6 Canonical root-domain readiness

| Gate | Observation | Ready? |
|---|---|---|
| Domain selected | `formyjob.my.id` approved as host selection | Yes |
| Intended URL fixed | `https://formyjob.my.id/` | Yes, as intent only |
| Ownership verified | No registrar or ownership evidence | **No** |
| DNS resolves | SERVFAIL via local resolver, Cloudflare DoH, and Google DoH for root, `www`, `app`, `api` | **No** |
| Hosting exists | No FormyJob host serves content | **No** |
| TLS valid | HTTPS request fails; no certificate observed | **No** |
| Redirect strategy | R02.1 targets `app.formyjob.my.id`; M-12 selects the root; root/`www`/`app` relationship unresolved | **No** |
| Rollback path | No DNS/hosting rollback evidence | **No** |
| Canonical safe to change | Current canonical is the only verified live URL | **No — keep current canonical** |

Root selection creates a planning question that R03C.1 does not resolve: whether the landing page
ultimately lives at the root, at `app`, or at the root with `app` reserved for a future application.
That choice affects canonical, OG URL, redirects, and the future web-app boundary. It requires an
explicit owner decision plus DNS/hosting/TLS evidence before metadata changes.

### 5.7 Git and version-control readiness

| Check | Finding |
|---|---|
| Repository at `C:\Project\TUNTAS` | No `.git` directory; `git rev-parse --show-toplevel` exits 128 |
| `.gitignore` | Present at the project root |
| Global Git identity | Configured per R03A.1; not changed |
| Separate private clone | `C:\Project\TUNTAS-private-clone` exists, on `main`, tracking `origin/main`, clean at inspection |
| Authentication | Previously unavailable per R03A.1; not tested or changed in R03C.1 |
| Commit baseline for website | None in this workspace |
| Diff/rollback capability | Not available from the workspace |

R03C cannot produce a trustworthy change diff or revert a bad edit without a version-control
baseline. The owner must choose one of these before implementation:

1. authorize initialization of a repository at the project root with an initial baseline commit;
2. authorize use of the existing private clone/worktree as the implementation location after
   confirming authentication and syncing the current canonical tree;
3. explicitly accept hash-manifest-only change control with a separate backup (weaker; must be
   documented).

This plan does not recommend silently initializing Git or using the clone without approval.

### 5.8 Website backup and rollback requirements

| Check | Finding |
|---|---|
| Backup archive in repository | None found |
| Temporary website backup | None found under the approved temp directory |
| Release mirror | Byte-identical to source, but it is a publication artifact, not a versioned backup |
| Live host as backup | The current TUNTAS GitHub Pages files can be re-fetched and match local hashes; this is evidence, not a controlled restore process |
| Release tag or snapshot | None recorded |
| Restore test | Not performed |

Minimum backup baseline before the first R03C edit:

1. Capture a timestamped archive of `website/` and `github-pages-release/` outside the repository.
2. Record SHA-256 for every file plus the archive hash.
3. Record the current live URLs and the five fetched hashes.
4. Verify the archive can be extracted into a clean directory and hash-compared.
5. Define the restore command and the owner approval needed to use it.
6. Keep the mirror unchanged until publication approval; do not treat it as the rollback copy.

Without these steps, R03C has no demonstrated path to restore the pre-edit site.

### 5.9 R03C.0 accessibility and progressive-enhancement defects

These are technical defects, not approval items. They are part of the R03C definition of done.

| ID | Defect | Measurement | Requirement |
|---|---|---:|---|
| A11Y-01 | Focus outline `#5B9DFF` on white | 2.72:1 | ≥ 3:1 non-text |
| A11Y-02 | Same outline on `#F4F7FB` surface | 2.53:1 | ≥ 3:1 |
| A11Y-03 | White text on primary gradient light end `#2F7CFF` | 3.85:1 | ≥ 4.5:1 normal text |
| A11Y-04 | Card index `#64748B` at 11 px on `#F4F7FB` | 4.43:1 | ≥ 4.5:1 |
| A11Y-05 | Blocked `main.js` hides 13/13 reveal items | 13/13 hidden | Content available without JS |

Required remediation:

1. Use a two-tone or context-specific focus indicator reaching ≥ 3:1 on white, `#F4F7FB`, and navy.
2. Use a solid approved blue or a gradient whose lightest stop keeps white text ≥ 4.5:1.
3. Darken or enlarge the 11 px card index; revalidate the muted token.
4. Remove the inline `js` dependency or add a failure-safe reveal path; no-JS and blocked-JS must both
   show all content.
5. Preserve reduced-motion and forced-colors behavior.

Unrun checks remain: axe-core, Lighthouse, NVDA/JAWS/TalkBack, Firefox/Safari, real device, 200% zoom,
text spacing, and print/PDF. The prior axe and 61/61 local-suite results are historical evidence, not
an R03C regression pass.

Minor observations, optional unless the owner requires them: 42 × 42 px mobile toggle (passes 24 × 24,
below 44 × 44 best practice), status list built from `div`s, header SVG with both `role="img"` and
`aria-hidden`, focus-ring clipping inside rounded cards after a palette change.

## 6. R03C scope and definition of done

R03C is an identity and copy migration of the existing static landing page, not a redesign and not a
new product site. When authorized, its scope is:

- update website metadata and brand references;
- apply approved copy to existing slots;
- apply approved palette and asset files;
- fix the five accessibility defects;
- keep the existing section order, anchors, responsive behavior, and static architecture;
- update website documentation;
- synchronize the mirror only under M-18;
- publish only under a separate approval.

R03C is done only when all of the following are evidenced:

| # | Done criterion | Evidence |
|---:|---|---|
| 1 | M-03 asset set approved with rights/provenance record | Owner record plus asset list |
| 2 | M-05 copy deck approved, including SEO description and language strategy | Approved copy deck |
| 3 | M-12 operational gates closed or canonical explicitly kept on GitHub Pages | Registrar/DNS/hosting/TLS evidence or owner decision |
| 4 | Git or approved change-control baseline exists | Commit hash or signed manifest/backup record |
| 5 | Website backup archived and restore-tested | Archive hash plus clean-extract comparison |
| 6 | No unapproved tagline, asset, host, or claim appears | String/asset audit |
| 7 | A11Y-01 through A11Y-05 pass | Measured contrast plus no-JS/blocked-JS runs |
| 8 | Metadata lengths and canonical are correct for the approved host | Metadata extract |
| 9 | No-JS, blocked-JS, reduced-motion, and forced-colors checks pass | Captured results |
| 10 | Responsive matrix passes at 320, 360, 390, 414, 768, 1024, 1280, 1440, 1920 px | Screenshots/overflow checks |
| 11 | Mirror is byte-identical only after M-18 | Hash comparison |
| 12 | Owner reviews and approves the local result before publication | Owner sign-off |

## 7. R03C implementation sequence (not authorized)

| Step | Work | Precondition | Output |
|---:|---|---|---|
| 0 | Owner reviews R03C.1 | This plan and report | Approval or change requests |
| 1 | Close M-03 asset/rights decision | Asset-by-asset review | Approved asset set with provenance |
| 2 | Close M-05 copy and SEO decision | Copy deck review | Approved title, description, body, CTAs, alt text, language strategy |
| 3 | Close or explicitly defer M-12 operations | Ownership/DNS/hosting/TLS evidence | Canonical strategy: keep GitHub Pages or verified FormyJob host |
| 4 | Establish change control | Owner choice in Section 5.7 | Git baseline or approved manifest control |
| 5 | Create and test website backup | Archive and restore procedure | Timestamped archive plus hashes |
| 6 | Prepare copy deck and asset mapping | Steps 1–5 | Slot-by-slot mapping to A-01…A-14 |
| 7 | Implement technical defect fixes | Step 6 | A-04, A-07, A-08, A-09, A-11 changes |
| 8 | Implement identity, copy, palette, and asset changes | Steps 1–7 | A-01…A-14 |
| 9 | Local QA and accessibility regression | Step 8 | Evidence against Section 6 |
| 10 | Owner review of local site | Step 9 | Written approval |
| 11 | Mirror synchronization | M-18 and Step 10 | Byte-identical mirror |
| 12 | Publication | Separate owner approval and verified rollback | Live evidence; no premature claim |

Steps 7–8 must not begin before Steps 1–5 are complete. Step 11 is a publication-sync step, not a
local source edit. Step 12 is outside R03C.1 and outside this plan's authority.

## 8. Validation plan for a future R03C implementation

| Area | Check | Pass condition |
|---|---|---|
| Decisions | Exact tagline, description, host, JWT values | Strings match the R03C.1 record exactly |
| Copy | No old/unapproved tagline, no translation, no invented claim | Zero hits for superseded strings; claim matrix review |
| Assets | Only approved files; SVG parses; raster dimensions correct | Manifest match; 1200 × 630 OG; favicon sizes render |
| Wordmark | Outlined or HTML text; no `ORGANIZE WORK` fragment | Font-independent render at 160 px and 320 px viewport |
| Metadata | Title ≤ 60, description 150–160, canonical self-referential | Extracted values match approved copy |
| Host | Canonical/OG only on verified host | DNS + TLS + HTTP evidence, or current GitHub Pages retained |
| Accessibility | A11Y-01…05 | ≥ 3:1 focus, ≥ 4.5:1 text, 13/13 content without JS |
| Responsive | 320–1920 px | No horizontal overflow; layout preserved |
| Progressive enhancement | No-JS, blocked-JS, reduced motion, forced colors | Content visible and readable in all four |
| Security | No secret, token, `.env`, key, or private URL | Secret scan clean |
| Mirror | Byte-identical after M-18 | Per-file SHA-256 match |
| Rollback | Restore archive and previous release | Clean restore verified before publication |

## 9. Risks

| ID | Risk | Severity | Mitigation | Gate |
|---|---|---|---|---|
| P-01 | Asset rights or font licensing cannot be proven | High | Approve assets individually; outline wordmark from cleared font; record provenance | M-03 |
| P-02 | An unapproved tagline, host, or descriptor ships in the OG image | High | Regenerate social image only after copy/host approval; remove `app.formyjob.my.id` until verified | M-03/M-04/M-05/M-12 |
| P-03 | Canonical points to a non-resolving host | High | Keep current canonical until DNS/hosting/TLS evidence exists | M-12/M-18 |
| P-04 | Copy finalization stalls on terminology or SEO | High | Approve a complete copy deck before edits; do not improvise in source | M-05 |
| P-05 | No diff/rollback for a bad edit | High | Establish Git or approved manifest control plus tested backup | Owner decision |
| P-06 | Palette change regresses contrast | Medium | Token-level contrast tests; two-tone focus ring | R03C QA |
| P-07 | JS failure hides content again | High | Failure-safe reveal; no-JS and blocked-JS tests | R03C QA |
| P-08 | Root-versus-`app` canonical ambiguity causes rework | Medium | Decide the landing host strategy before metadata edits | M-12 |
| P-09 | Mirror drifts or is published prematurely | High | No mirror edit before M-18; hash compare | M-18 |
| P-10 | Documentation claims the site is live | Medium | Keep `NOT PUBLISHED`/not-verified wording until live evidence exists | M-06/M-18 |
| P-11 | A “helpful” feature expands scope | Medium | Enforce static-only scope; reject login, download, pricing, analytics, AdMob | M-13/M-19 |

## 10. Owner decisions needed before R03C implementation

| # | Decision | Why it blocks |
|---:|---|---|
| 1 | Approve or reject this R03C.1 plan and the implementation report | Authorizes the next planning step only |
| 2 | Approve M-03 asset set and rights/provenance record, including font treatment and wordmark outlining | Without it, no visual asset can ship |
| 3 | Approve remaining M-05 copy: title, headings, body, CTAs, footer, terminology, language strategy, alt text | Without it, copy cannot be finalized |
| 4 | Approve a separate SEO short description (target 150–160 characters) | Without it, metadata cannot be final |
| 5 | Resolve the landing host strategy: root, `app`, or root-with-`app` reserved; keep GitHub Pages canonical or migrate | Prevents a canonical pointing at an unverified host |
| 6 | Authorize ownership/DNS/hosting/TLS verification (not modification) and later modification as a separate step | M-12 operations remain unverified |
| 7 | Choose the change-control baseline: initialize Git, use the clean private clone, or accept manifest-only control | No reliable diff/rollback today |
| 8 | Approve the backup location, retention, and restore test | No tested rollback today |
| 9 | Approve R03C implementation entry and its definition of done | R03C is not authorized |
| 10 | Keep M-18 publication, R04 Android, and R05 deployment separately gated | They are outside R03C.1 |

## 11. Current gate summary

| Gate | State |
|---|---|
| Owner decision recording | **COMPLETE — this phase** |
| Preparation planning | **COMPLETE — this document** |
| M-03 assets and rights | **OPEN** |
| M-05 remaining copy and SEO | **OPEN** |
| M-12 ownership/DNS/hosting/TLS | **OPEN — unverified, not authorized** |
| Canonical host strategy | **OPEN** |
| Git/version-control baseline | **OPEN** |
| Website backup and restore test | **OPEN** |
| Accessibility remediation | **PLANNED — not started** |
| R03C implementation | **NOT AUTHORIZED** |
| Mirror synchronization / publication | **NOT AUTHORIZED (M-18)** |
| R04 Android | **NOT AUTHORIZED** |
| R05 deployment | **NOT AUTHORIZED** |

## 12. Stop point

This plan stops at preparation. No source, asset, mirror, Android, backend, database, `.env`, secret,
provider, DNS, hosting, TLS, Git, or publication change was made.

**Stop here for owner review and explicit approval before any R03C implementation.**
