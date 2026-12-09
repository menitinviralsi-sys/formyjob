# PHASE R03C.1 — Owner Decision Record

| Field | Value |
|---|---|
| Phase | R03C.1 — Owner Decision Recording and Next-Step Planning |
| Decision date | 2026-12-05 |
| Recorded | 2026-12-05 (UTC) |
| Status | **RECORDED — R03C IMPLEMENTATION NOT AUTHORIZED** |
| Decision source | Owner instruction dated 2026-12-05, transcribed for R03C.1 |
| Scope | M-04, M-05, M-12 host selection, and confirmed product/technical decisions |
| Precedence | Controls the R03C planning status of M-04, M-05, and M-12 only |
| Repository change | This record and the two R03C.1 planning/report documents only |

> This record captures owner decisions for R03C planning. It does not authorize HTML, CSS,
> JavaScript, asset, Android, backend, database, `.env`, secret, provider, DNS, hosting, TLS, Git, or
> publication changes. No R03C implementation, R04, or R05 has started.

## 1. Purpose and precedence

This is an additive R03C.1 record. It records the owner decisions dated 2026-12-05 without editing the
historical R03B-DOCS decision package or the R03C.0 readiness report.

The existing records below still show the status that was correct when they were written:

- [`documentation/OWNER_DECISION_RECORD.md`](documentation/OWNER_DECISION_RECORD.md)
- [`documentation/OWNER_APPROVAL_CHECKLIST.md`](documentation/OWNER_APPROVAL_CHECKLIST.md)
- [`documentation/TAGLINE_OPTIONS.md`](documentation/TAGLINE_OPTIONS.md)
- [`PHASE_R03C_READINESS_REPORT.md`](PHASE_R03C_READINESS_REPORT.md)

For R03C planning, this R03C.1 record controls the effective status of M-04, M-05, and M-12. The older
documents remain historical evidence and must not be edited, renamed, or treated as current approval
evidence for those three decisions. Reconciliation of the broader documentation package remains
subject to M-06/M-07 or a later explicitly approved documentation update.

## 2. Decision summary

| ID | Effective R03C.1 status | Recorded decision |
|---|---|---|
| M-01 | **APPROVED — CONFIRMED** | Product name is **FormyJob**. |
| M-02 / O-01 | **APPROVED — CONFIRMED** | Visual direction is **Concept B — Productivity & Connection**. Asset usage rights remain pending under M-03. |
| M-03 | **PENDING — UNCHANGED** | Logo, icon, wordmark, favicon, social asset, font, and usage rights are not approved. |
| M-04 | **APPROVED — EXACT TAGLINE** | The tagline is exactly `Organize Work. Move Forward Together.` No Indonesian translation is authorized. |
| M-05 | **PARTIALLY APPROVED — EXACT DESCRIPTION ONLY** | The named Indonesian description is approved. Other public terminology and the SEO short description remain pending. |
| M-06 | **PENDING** | Documentation publication and canonical replacement are not approved. |
| M-07 | **PENDING** | The general historical-documentation policy is not approved. |
| M-08 | **RESOLVED — HISTORICAL** | The historical R03B report remains preserved; the documentation phase remains R03B-DOCS. |
| M-09 | **APPROVED — TARGET ONLY** | Target Android identity is `id.mfahmifauzy.formyjob` with label `FormyJob`; it is not applied. |
| M-10 | **PENDING** | Android separate-installation and local-data policy remain unapproved. |
| M-11 | **APPROVED — KEEP** | JWT issuer remains `TUNTAS`; audience remains `tuntas-api`. |
| M-12 | **HOST SELECTION APPROVED — OPERATIONS PENDING** | `formyjob.my.id` is selected, with intended landing URL `https://formyjob.my.id/`. DNS, hosting, TLS, ownership verification, and public availability remain unverified and not authorized for modification. |
| M-13 | **APPROVED — STATIC ONLY** | Web scope remains the static landing page only. No authenticated web application is approved. |
| M-14 | **PENDING** | API hosting and TLS for `api.formyjob.my.id` remain unapproved and unverified. |
| M-15 | **PENDING** | Database backup and migration gates remain open. |
| M-16 | **PENDING** | Email sender domain and provider remain unapproved. |
| M-17 | **PENDING** | Provider display-name changes remain unapproved. |
| M-18 | **PENDING** | Git commit, push, repository rename, mirror synchronization, and publication remain unapproved. |
| M-19 | **PENDING** | AdMob and monetization remain separately gated. |
| O-01 | **APPROVED — CONFIRMED** | Concept B remains the approved visual direction, subject to M-03. |
| O-02 to O-08 | **PENDING — UNCHANGED** | No optional recommendation is approved by this record. |

No new decision ID is introduced, and no pending decision is converted to approved by implication.

## 3. Exact approved copy

### 3.1 M-04 — approved tagline

| Field | Recorded value |
|---|---|
| Status | **APPROVED** |
| Exact text | `Organize Work. Move Forward Together.` |
| Language | English |
| Character length | 37 characters, including spaces and the two periods |
| Capitalization | Capital `O` in `Organize`, capital `W` in `Work`, capital `M` in `Move`, capital `F` in `Forward`, capital `T` in `Together` |
| Punctuation | Period after `Work` and period after `Together` |
| Indonesian translation | **NOT AUTHORIZED — do not invent or add one** |
| Publication status | Copy approved; publication remains separately gated |

The exact approved string is:

```text
Organize Work. Move Forward Together.
```

Do not paraphrase, translate, shorten, reorder, change capitalization, add a third sentence, or append
a different separator. The tagline is not the same as any of the five historical options in
[`documentation/TAGLINE_OPTIONS.md`](documentation/TAGLINE_OPTIONS.md).

### 3.2 M-05 — approved description

| Field | Recorded value |
|---|---|
| Status | **PARTIALLY APPROVED — this description only** |
| Exact text | The sentence reproduced below |
| Language | Indonesian |
| Character length | 179 characters, including spaces and punctuation |
| Development qualifier | `sedang dikembangkan` is part of the approved sentence and must not be removed |
| SEO use | **NOT APPROVED as an SEO short description** |
| Publication status | Copy approved; publication remains separately gated |

The exact approved description is:

```text
FormyJob adalah platform yang sedang dikembangkan untuk membantu individu dan tim mengelola pekerjaan, proyek, tugas, serta tindak lanjut dalam satu alur kerja yang terorganisasi.
```

Do not edit this sentence in R03C.1. The approved description is not a substitute for the still-pending
SEO short description, page title, headings, calls to action, navigation labels, footer copy, image alt
text, or other public terminology.

### 3.3 Superseded or unapproved tagline variants

The following must not be presented as the approved FormyJob tagline:

- R03A tagline: `Every Matter. Followed Through.`
- Current TUNTAS H1 and title phrase: `Kelola setiap urusan. Pastikan tuntas.`
- Current closing phrase: `Setiap urusan berharga.`
- Brand-guideline Indonesian line: `Atur pekerjaan. Jaga tindak lanjut.`
- Brand-guideline English line: `Organize work. Keep progress moving.`
- Tagline options A through E in [`documentation/TAGLINE_OPTIONS.md`](documentation/TAGLINE_OPTIONS.md), all marked **PROPOSED — PENDING OWNER SELECTION**
- Any Indonesian translation of the new tagline

Their appearance in historical documents, current website source, or generated assets is evidence of
the old state, not approval.

## 4. M-04 approval boundaries

### 4.1 Approved

- The exact English tagline text in Section 3.1.
- The tagline may be used as the final tagline copy in a later approved R03C implementation.
- The tagline may be considered for the H1 and metadata title only after the owner approves the exact
  surrounding composition and placement.

### 4.2 Not approved

- An Indonesian translation or bilingual variant.
- A different punctuation or capitalization style.
- A tagline lockup with a logo, symbol, icon, or wordmark asset.
- A specific font, color, size, gradient, or animation.
- The exact page `<title>`, meta description, Open Graph title, Twitter title, closing line, or footer
  line as a final composition.
- Any source change, asset change, mirror synchronization, or publication.

Approval of the tagline is not approval of an asset, a page design, or a public release.

## 5. M-05 approval boundaries

### 5.1 Approved

- Only the exact Indonesian description in Section 3.2.
- The description may be used as approved product description copy in a later approved R03C
  implementation.
- The `sedang dikembangkan` qualifier is approved and must remain intact.

### 5.2 Pending

The following remain pending and must not be treated as approved:

- SEO short description and meta description.
- Exact page title composition.
- Hero H1 composition and line breaks.
- Section headings and body copy.
- Feature names and feature descriptions.
- Calls to action, navigation labels, and link labels.
- Footer copy, closing copy, and copyright wording.
- Author metadata, Open Graph copy, Twitter copy, and image alt text.
- Language strategy for mixing the approved English tagline with Indonesian body copy.
- Public terminology, including how `Matter`, `Task`, `Follow-up`, `Workspace`, `offline-first`,
  `synchronization`, `project`, `platform`, and similar terms appear.
- Any claim about availability, release status, production readiness, login, registration, dashboard,
  app-store availability, pricing, customers, certifications, or partnerships.

### 5.3 SEO description is still unresolved

The approved description is 179 characters. It is not approved as the SEO short description. The
current page's meta description is 180 characters and belongs to the TUNTAS page. A separate SEO
description, target length, and final metadata composition must be approved before R03C metadata can
be finalized.

## 6. M-12 approval boundaries

### 6.1 Approved host selection

| Item | Approved value |
|---|---|
| Selected domain | `formyjob.my.id` |
| Intended landing page URL | `https://formyjob.my.id/` |
| Scope | Static landing page only, under M-13 |

This is a host selection and intended-URL decision. It is not evidence that the domain is owned,
delegated, hosted, reachable, or protected by a valid certificate.

### 6.2 Not approved

- Registrar access, domain ownership verification, or transfer.
- Apex, `www`, `app`, or `api` DNS record creation or modification.
- Web hosting selection, binding, deployment, or provider configuration.
- TLS certificate issuance, renewal, or configuration.
- Public availability or a claim that `https://formyjob.my.id/` is live.
- Canonical, Open Graph, Twitter, sitemap, `robots.txt`, or `CNAME` changes.
- Redirect behavior between `formyjob.my.id`, `www.formyjob.my.id`, and `app.formyjob.my.id`.
- API hosting or TLS for `api.formyjob.my.id`; M-14 remains pending.
- Email sender-domain DNS or provider changes; M-16 remains pending.
- GitHub Pages custom-domain configuration, repository changes, or publication.

### 6.3 Observed operational state

| Check | Observed on 2026-12-05 |
|---|---|
| Local resolver for `formyjob.my.id` | DNS server failure |
| Local resolver for `www.formyjob.my.id` | DNS server failure |
| Local resolver for `app.formyjob.my.id` | DNS server failure |
| Local resolver for `api.formyjob.my.id` | DNS server failure |
| Cloudflare DNS-over-HTTPS | SERVFAIL, no A answer for all four names |
| Google DNS-over-HTTPS | SERVFAIL, no A answer for all four names |
| HTTPS request to `https://formyjob.my.id/` | Failed; no host reachable |
| Current verified public host | `https://menitinviralsi-sys.github.io/` serves the current TUNTAS page |
| FormyJob page live | **No** |

SERVFAIL is not authoritative proof that a name can never exist or that the owner does not control
it. It does establish that no live FormyJob host was available for verification and that no FormyJob
hostname may be described as live.

### 6.4 Relationship to the R02.1 plan

The R02.1 corrected plan names `formyjob.my.id` as the primary domain and `app.formyjob.my.id` as the
web-application target. The R03C.1 decision selects the root domain for the static landing page. It
does not resolve the future root-versus-`app` redirect strategy and does not approve an authenticated
web application. The static landing page and the future web-application target remain separate
concerns.

The current canonical URL remains `https://menitinviralsi-sys.github.io/` until the owner approves and
verifies a different host. Changing canonical metadata to the intended FormyJob URL before DNS,
hosting, and TLS verification would create a canonical target that does not resolve.

## 7. Confirmed product and technical decisions

| Area | Confirmed decision | Current observed source state |
|---|---|---|
| Product name | FormyJob | Website still uses TUNTAS; no source change |
| Visual direction | Concept B — Productivity & Connection | Direction only; assets and rights remain under M-03 |
| Android identity | Target `id.mfahmifauzy.formyjob`, label `FormyJob` | Current source remains `id.mfahmifauzy.tuntas`, label `TUNTAS`, root project `TUNTAS` |
| Android data policy | Separate-installation policy remains pending under M-10 | No package migration, no Room change |
| JWT issuer | `TUNTAS` | Backend default and examples still use `TUNTAS` |
| JWT audience | `tuntas-api` | Backend default and examples still use `tuntas-api` |
| Web scope | Static landing page only | Current site is static HTML/CSS/JS; no web application |
| Release mirror | Must not be modified without publication approval | Mirror is byte-identical to the current website for published files |
| Historical reports | Preserve R03B and R03C.0 evidence | Reports remain unchanged |

Protected identifiers that must not be changed by R03C include `tuntas_local_cache`, Room version 7,
Room migrations 1-7, `/api/v1`, `app.main:app`, the JWT issuer and audience, PostgreSQL identifiers,
and existing provider-neutral secret names.

## 8. Historical-record relationship

| Document | R03C.1 treatment |
|---|---|
| [`documentation/OWNER_DECISION_RECORD.md`](documentation/OWNER_DECISION_RECORD.md) | Historical R03B-DOCS record; still says M-04 revision required, M-05 pending, M-12 pending. Do not edit. |
| [`documentation/OWNER_APPROVAL_CHECKLIST.md`](documentation/OWNER_APPROVAL_CHECKLIST.md) | Historical approval state; not current for M-04/M-05/M-12. Do not edit. |
| [`documentation/TAGLINE_OPTIONS.md`](documentation/TAGLINE_OPTIONS.md) | Historical five-option proposal; selection record remains blank. Do not edit. |
| [`BRAND_GUIDELINES.md`](BRAND_GUIDELINES.md) | Still contains old tagline and description copy. Not current for M-04/M-05. Do not use as approved copy. |
| [`PHASE_R03C_READINESS_REPORT.md`](PHASE_R03C_READINESS_REPORT.md) | Historical technical audit; its M-04/M-05/M-12 approval statuses are superseded for R03C planning by this record. Technical findings remain valid. |
| [`PHASE_R03B_DOCS_CLOSURE_REPORT.md`](PHASE_R03B_DOCS_CLOSURE_REPORT.md) | Historical closure report; preserved byte-for-byte. |
| [`../../docs/rebranding/PHASE_R03B_IMPLEMENTATION_REPORT.md`](../../docs/rebranding/PHASE_R03B_IMPLEMENTATION_REPORT.md) | Historical R03B report; preserved byte-for-byte. |

No historical report is edited, renamed, overwritten, or deleted by this record.

## 9. Remaining gates and non-authorization

| Gate | Status | What it still blocks |
|---|---|---|
| M-03 asset and rights approval | **PENDING** | Logo, symbol, wordmark, favicon, social image, font, and asset use |
| M-05 remaining copy and SEO description | **PENDING** | Final title, body copy, terminology, SEO description, alt text, and language strategy |
| M-12 ownership/DNS/hosting/TLS | **PENDING** | Canonical activation, host cutover, and any live FormyJob claim |
| M-14 API hosting/TLS | **PENDING** | Any API hostname or API availability claim |
| M-18 Git/publication | **PENDING** | Commit, push, mirror synchronization, repository rename, and publication |
| M-06/M-07 documentation publication | **PENDING** | Publishing this package or replacing canonical documentation |
| Git/version-control baseline | **NOT READY** | Change tracking and reliable source rollback |
| Website backup baseline | **NOT READY** | Pre-edit restore evidence and release rollback |
| R03C implementation | **NOT AUTHORIZED** | Any source, asset, mirror, or publication action |
| R04 Android | **NOT AUTHORIZED** | Android identity, package, Room, or resource work |
| R05 domain/deployment | **NOT AUTHORIZED** | DNS, hosting, TLS, provider, and deployment work |

This record does not authorize:

- editing `website/index.html`, CSS, JavaScript, SVG, PNG, or any website asset;
- editing or synchronizing `github-pages-release/`;
- copying any brand asset into the website, Android, backend, or mirror;
- changing Android, backend, database, migrations, `.env`, secrets, or provider settings;
- changing DNS, hosting, TLS, domains, or GitHub Pages;
- initializing Git, committing, pushing, pulling, or renaming a repository;
- selecting a different tagline, inventing a translation, or finalizing pending copy;
- publishing the site or this document;
- starting R03C implementation, R04, or R05.

## 10. Verification and related documents

Verification of this record is recorded in
[`PHASE_R03C_1_IMPLEMENTATION_REPORT.md`](PHASE_R03C_1_IMPLEMENTATION_REPORT.md), including exact-string
checks, relative-link validation, historical-report hashes, and the no-source-change manifest
comparison.

Related documents:

- [R03C.1 preparation plan](PHASE_R03C_1_PREPARATION_PLAN.md)
- [R03C.1 implementation report](PHASE_R03C_1_IMPLEMENTATION_REPORT.md)
- [R03C.0 readiness report](PHASE_R03C_READINESS_REPORT.md)
- [R03B-DOCS closure report](PHASE_R03B_DOCS_CLOSURE_REPORT.md)
- [Owner decision record](documentation/OWNER_DECISION_RECORD.md)
- [Owner approval checklist](documentation/OWNER_APPROVAL_CHECKLIST.md)
- [Tagline options](documentation/TAGLINE_OPTIONS.md)
- [Naming and terminology](documentation/NAMING_AND_TERMINOLOGY.md)
- [Deployment and domain notes](documentation/DEPLOYMENT_AND_DOMAIN_NOTES.md)
- [Brand guidelines](BRAND_GUIDELINES.md)
- [Brand asset manifest](BRAND_ASSET_MANIFEST.md)
- [R02.1 corrected plan](../../docs/rebranding/PHASE_R02_1_CORRECTED_PLAN.md)
- [Current website source](../../website/index.html)
- [Current website README](../../website/README.md)
- [Release mirror instructions](../../github-pages-release/PUBLISH_TO_GITHUB.md)
- [R03A.1 Git readiness report](validation/PHASE_R03A_1_GIT_READINESS_REPORT.md)

**Stop here for owner review.**
