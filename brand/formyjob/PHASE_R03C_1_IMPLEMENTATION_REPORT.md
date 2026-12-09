# PHASE R03C.1 — Implementation Report

| Field | Value |
|---|---|
| Phase | R03C.1 — Owner Decision Recording and Next-Step Planning |
| Report date | 2026-12-05 |
| Mode | Documentation, read-only inspection, and validation |
| Status | **DOCUMENTATION COMPLETE — IMPLEMENTATION GATES REMAIN OPEN** |
| Verdict | **READY FOR NEXT OWNER REVIEW** |
| R03C implementation | **NOT AUTHORIZED — NOT STARTED** |
| Source changes | **NONE** |
| Publication | **NONE** |

> This report covers the R03C.1 documentation and inspection work only. The verdict means the
> decision record, preparation plan, and evidence are ready for the owner to review. It does **not**
> mean the website is ready to implement, deploy, or publish. M-03, the remaining M-05 copy/SEO work,
> M-12 operations, M-18, and the change-control gates remain open.

## 1. Executive summary

R03C.1 recorded the owner decisions dated 2026-12-05, separated the approved boundaries from the
unapproved ones, inspected the remaining readiness areas, and produced an ordered R03C preparation
plan.

What changed:

- Three R03C.1 documents were added under `brand/formyjob/`.
- No existing file was modified, renamed, or deleted.
- No HTML, CSS, JavaScript, asset, mirror, Android, backend, database, `.env`, secret, provider, DNS,
  hosting, TLS, Git, or publication change was made.

What was recorded:

- M-04: the exact English tagline `Organize Work. Move Forward Together.` is approved. No Indonesian
  translation is authorized.
- M-05: the exact 179-character Indonesian description is approved. Other public terminology and the
  SEO short description remain pending.
- M-12: `formyjob.my.id` is selected as the host, with intended landing URL
  `https://formyjob.my.id/`. Ownership, DNS, hosting, TLS, and public availability remain unverified
  and not authorized for modification.
- Product FormyJob, Concept B, Android identity as a target only, JWT issuer `TUNTAS`, JWT audience
  `tuntas-api`, and static landing-page scope were confirmed.

What still blocks R03C implementation:

- M-03 asset and rights approval, including font provenance and wordmark outlining;
- the remaining M-05 copy, terminology, language strategy, and SEO description;
- M-12 ownership/DNS/hosting/TLS verification and the root-versus-`app` canonical decision;
- M-18 publication approval;
- a Git/version-control baseline and a tested website backup;
- the five measured accessibility/progressive-enhancement defects.

The final verdict is **READY FOR NEXT OWNER REVIEW**. Implementation remains blocked by the gates
listed in Section 9.

## 2. Scope and authority

### 2.1 In scope

- Record M-04, M-05, and M-12 exactly, including what is not approved.
- Create the R03C.1 owner decision record.
- Create the R03C.1 preparation plan with independent classification of assets, copy, domain, DNS,
  hosting, and publication.
- Inspect logo/font rights, wordmark outlining, favicon/OG status, remaining terminology, SEO
  description, canonical readiness, Git readiness, backup/rollback, and R03C.0 accessibility defects.
- Validate decision strings, relative links, historical hashes, and non-modification.
- Stop for owner review.

### 2.2 Out of scope and not performed

- R03C source implementation.
- R04 Android work and R05 domain/deployment work.
- Editing any website, mirror, brand, Android, backend, database, environment, or secret file.
- Initializing Git, committing, pushing, pulling, branching, or changing remotes.
- DNS, hosting, TLS, registrar, provider, or GitHub Pages changes.
- Publishing the site or these documents.
- Legal review of trademark, copyright, or font licensing.

### 2.3 Boundaries observed

| Boundary | Result |
|---|---|
| Read-only source inspection | Followed |
| No HTML/CSS/JS/asset edits | Followed |
| No release-mirror edits | Followed |
| No Android/backend/database edits | Followed |
| No `.env`/secret edits or disclosure | Followed |
| No provider dashboard access | Followed |
| No DNS/hosting/TLS changes | Followed; queries and HTTPS GETs only |
| No publication | Followed |
| No Git initialization/commit/push | Followed |
| No R03C/R04/R05 implementation | Followed |
| Preserve R03B and R03C.0 reports | Followed; hashes unchanged |

## 3. Deliverables

| # | Document | Size | Lines | SHA-256 |
|---:|---|---:|---:|---|
| 1 | [`PHASE_R03C_1_OWNER_DECISION_RECORD.md`](PHASE_R03C_1_OWNER_DECISION_RECORD.md) | 18,506 bytes | 322 | `04C94678270474D55967C09AD164B85BAAB020723AD9306A4A935067686B15E8` |
| 2 | [`PHASE_R03C_1_PREPARATION_PLAN.md`](PHASE_R03C_1_PREPARATION_PLAN.md) | 32,824 bytes | 507 | `BEC3BBD69CFF5D7BC6455ECB987459B1069992FE74EE29E6B38E7A5DBE774CB0` |
| 3 | `PHASE_R03C_1_IMPLEMENTATION_REPORT.md` (this file) | — | — | Computed after final write; not self-embedded because the post-manifest covers this file |

The decision record is the controlling R03C.1 record for M-04, M-05, and M-12. The preparation plan
is subordinate to it. The historical R03B-DOCS package and the R03C.0 report were not edited and do
not gain new approval status from this phase.

## 4. Decision validation

### 4.1 M-04 tagline

| Check | Result |
|---|---|
| Exact string | `Organize Work. Move Forward Together.` |
| Character length | 37, including spaces and two periods |
| Capitalization | `Organize` / `Work` / `Move` / `Forward` / `Together` |
| Punctuation | Period after `Work` and after `Together` |
| Indonesian translation added | **No** |
| Status in record | **APPROVED** |
| Publication | **Not authorized** |

The record explicitly lists the historical and alternative taglines as unapproved, including the
R03A line, the current TUNTAS phrase, the brand-guideline Indonesian and English lines, all five
tagline options, and any new translation. Their presence as quoted historical evidence is not an
approval.

### 4.2 M-05 description

| Check | Result |
|---|---|
| Exact string | `FormyJob adalah platform yang sedang dikembangkan untuk membantu individu dan tim mengelola pekerjaan, proyek, tugas, serta tindak lanjut dalam satu alur kerja yang terorganisasi.` |
| Character length | 179, including spaces and punctuation |
| Development qualifier | `sedang dikembangkan` present and required |
| Status in record | **PARTIALLY APPROVED — exact sentence only** |
| SEO short description | **NOT APPROVED** |
| Other terminology | **PENDING** |
| Publication | **Not authorized** |

### 4.3 M-12 host selection

| Check | Result |
|---|---|
| Selected domain | `formyjob.my.id` |
| Intended landing URL | `https://formyjob.my.id/` |
| Status in record | **HOST SELECTION APPROVED — OPERATIONS PENDING** |
| Ownership | **Unverified** |
| DNS | **Unverified — SERVFAIL observed** |
| Hosting | **Unverified — no FormyJob host** |
| TLS | **Unverified — HTTPS failed** |
| Public availability | **Not authorized and not claimed** |
| Canonical change | **Not authorized** |

### 4.4 Confirmed decisions

| Decision | Recorded value | Validated |
|---|---|---|
| Product | FormyJob | Yes |
| Visual direction | Concept B — Productivity & Connection | Yes; direction only |
| Android identity | Target `id.mfahmifauzy.formyjob`, label `FormyJob` | Yes; target only, not applied |
| JWT issuer | `TUNTAS` | Yes; keep |
| JWT audience | `tuntas-api` | Yes; keep |
| Web scope | Static landing page only | Yes |
| Publication | Not authorized | Yes |

### 4.5 Pending decisions preserved

M-03, M-06, M-07, M-10, M-14, M-15, M-16, M-17, M-18, and M-19 remain pending. O-02 through O-08
remain pending. No pending decision was converted to approved by implication.

## 5. Inspection findings

### 5.1 Logo rights and font provenance

| Finding | Evidence | Status |
|---|---|---|
| No license or notice file | 0 LICENSE/NOTICE/COPYING/OFL/TTF/OTF/WOFF/WOFF2 files under `brand/formyjob/` | **Missing** |
| SVG wordmark font | Four SVGs use `<text>` with `Segoe UI,Inter,Arial,sans-serif` | **Unresolved** |
| PNG generator font | `validation/generate_assets.py` loads Windows Segoe UI/Arial; falls back to PIL default | **Unresolved** |
| Inter usage | Referenced as a fallback; no font file bundled | No redistribution observed; usage review still required |
| Third-party artwork | R03A report states none was used | Claimed, not independently proven |
| Trademark clearance | Not recorded | **Pending owner/legal risk** |
| Asset approval | M-03 pending | **Blocking** |

No brand asset may be copied into `website/` or the mirror under the current state. The absence of a
font file does not by itself prove that rasterized glyphs or SVG font references are cleared for
public use. This report records the gap; it does not give legal advice.

### 5.2 Outlined wordmark requirement

| Asset | Text nodes | Consequence |
|---|---:|---|
| `formyjob-horizontal-light.svg` | 1 | Font-dependent live text |
| `formyjob-horizontal-dark.svg` | 1 | Font-dependent live text |
| `formyjob-monochrome.svg` | 1 | Font-dependent live text |
| `formyjob-stacked.svg` | 2 | Wordmark plus unapproved `ORGANIZE WORK` fragment |
| `formyjob-symbol.svg` | 0 | Vector-only; safe from font substitution |

None of the five SVGs has a `<title>` element. A public lockup therefore needs either an outlined
wordmark from a cleared font, or the symbol plus HTML text with an approved accessible name. The
stacked asset must not ship with `ORGANIZE WORK`; that fragment is not the approved tagline.

### 5.3 Favicon and social image

| Asset | Finding | Status |
|---|---|---|
| Brand favicon | Concept B, 64 viewBox, `aria-label="FormyJob"`, no text | Structurally valid; M-03 pending |
| Website favicon | Old TUNTAS checkmark, `aria-label="TUNTAS"` | Old brand |
| Brand OG image | 1200 × 630, 42,437 bytes; contains `Atur pekerjaan. Jaga tindak lanjut.`, `app.formyjob.my.id`, `Work & business management` | **Not publishable** |
| Website OG image | 1200 × 630, 150,703 bytes; old TUNTAS image | Old brand |
| Apple touch icon | Missing; 404 | Pending |
| Web manifest | Missing; 404 | Pending |
| `robots.txt` / `sitemap.xml` | Missing; 404 | Optional; host decision needed |

The brand OG image combines three separate unapproved/unverified items: an unapproved tagline, an
unverified host, and a broader descriptor. It cannot be treated as an approved asset merely because
its dimensions are correct.

### 5.4 Remaining public terminology

M-05 approves one sentence only. The following remain pending: page title composition, H1, section
headings, feature names, CTAs, navigation labels, footer/copyright, closing copy, alt text,
`Matter`/`Task`/`Follow-up`/`Workspace` public usage, synchronization wording, the language strategy
for an English tagline on an Indonesian page, and any availability or release claim.

The protected technical terms remain unchanged: `/api/v1`, `app.main:app`, `tuntas_local_cache`,
Room version 7 and migrations 1–7, `TUNTAS` / `tuntas-api`, PostgreSQL identifiers, and existing
provider-neutral secret names.

### 5.5 SEO description

| Item | Value |
|---|---|
| Current meta description | Old TUNTAS text, 180 characters |
| Approved M-05 sentence | 179 characters |
| Approved as SEO description | **No** |
| Current title | 47 characters, old brand and tagline |
| Candidate title with approved tagline | 48 characters — candidate only |
| Target meta length | 150–160 characters |
| Decision needed | Separate SEO short description and final metadata composition |

### 5.6 Canonical root-domain readiness

| Gate | Observation |
|---|---|
| Host selected | Yes: `formyjob.my.id` |
| Ownership proven | No |
| DNS resolves | No — SERVFAIL via local, Cloudflare, and Google resolvers |
| Hosting verified | No |
| TLS verified | No — HTTPS failed |
| Redirect strategy | Unresolved between root, `www`, and `app` |
| Current canonical | `https://menitinviralsi-sys.github.io/` |
| Safe to change canonical | **No** |

The current canonical remains the only verified live URL. Root host selection does not resolve the
R02.1 `app.formyjob.my.id` target or authorize a canonical switch.

### 5.7 Git and version-control readiness

| Check | Result |
|---|---|
| `.git` at project root | Absent |
| `git rev-parse --show-toplevel` | Exit 128 — not a repository |
| `.gitignore` | Present |
| Separate private clone | Present at `C:\Project\TUNTAS-private-clone`, clean `main`, tracking `origin/main` |
| Authentication | Not verified in this phase; previously unavailable |
| Website change baseline | None |
| Diff/revert capability | Not available from the workspace |

R03C needs an owner-approved change-control choice before edits: initialize a repository, use the
private clone/worktree after authentication and sync, or explicitly accept manifest-only control
with a separate backup.

### 5.8 Website backup and rollback

| Check | Result |
|---|---|
| Website backup archive | None found |
| Release snapshot/tag | None recorded |
| Mirror as backup | Not acceptable; it is the publication artifact |
| Live files | Re-fetchable and hash-matching, but not a controlled restore process |
| Restore test | Not performed |

A timestamped archive, per-file hashes, clean-extract verification, and a documented restore command
are required before the first source edit. The mirror must remain unchanged until M-18.

### 5.9 Accessibility and progressive-enhancement defects

| ID | Defect | Measurement | Requirement |
|---|---|---:|---:|
| A11Y-01 | Focus outline on white | 2.72:1 | ≥ 3:1 |
| A11Y-02 | Focus outline on `#F4F7FB` | 2.53:1 | ≥ 3:1 |
| A11Y-03 | White on gradient light end `#2F7CFF` | 3.85:1 | ≥ 4.5:1 |
| A11Y-04 | Card index `#64748B` at 11 px | 4.43:1 | ≥ 4.5:1 |
| A11Y-05 | Blocked `main.js` | 13/13 reveal items hidden | Content available without JS |

These defects are technical, not approval items, and are part of the R03C definition of done. No
browser, screen-reader, zoom, text-spacing, or print re-test was run in R03C.1; the R03C.0 audit
remains the source of the measurements. The plan requires the full regression pass during R03C.

## 6. Historical report preservation

| Report | SHA-256 | Status |
|---|---|---|
| `docs/rebranding/PHASE_R03B_IMPLEMENTATION_REPORT.md` | `D34F3310ED3A2A691334FA260FCD26D5C80A38710FFD9662CBBC04932E60A950` | Unchanged |
| `brand/formyjob/PHASE_R03B_DOCS_IMPLEMENTATION_REPORT.md` | `A9F28D9F9677C5F5D04670A5D6E5F0354067A19AD8BC351AA02EFC7A3939ED2D` | Unchanged |
| `brand/formyjob/PHASE_R03B_DOCS_CLOSURE_REPORT.md` | `D16D27392EDCF1E538557B698F4054F5B1246CDD93AE70D67DA20641CA8C5CCD` | Unchanged |
| `brand/formyjob/PHASE_R03C_READINESS_REPORT.md` | `2EA2257CC23D78844969EADC65C03C5275E5F3FB4A2F0B3B2ECFEE84E84E8DC1` | Unchanged |
| `brand/formyjob/PHASE_R03A_IMPLEMENTATION_REPORT.md` | `50A47640C34C09CB1C3BDE9A0C6B905910F232105EB3EA400E0711D0D760482E` | Unchanged |
| `brand/formyjob/validation/PHASE_R03A_1_GIT_READINESS_REPORT.md` | `12812C8338B94EBBC1491CE4472A6A96DEAF73839C39F446A4CABBF73E2F3DD0` | Unchanged |

The R03C.0 report is 74,838 bytes and 897 lines, matching the hash recorded at the end of that phase.
The R03B-DOCS closure report is 12,226 bytes and 225 lines. No historical report was edited,
renamed, overwritten, or deleted.

## 7. Source and configuration non-modification

### 7.1 Manifest comparison

| Check | Baseline | Final | Result |
|---|---:|---:|---|
| Repository file count | 1,046 | 1,049 | +3 |
| Added files | — | 3 R03C.1 documents | Exactly as required |
| Modified files | — | 0 | Pass |
| Deleted files | — | 0 | Pass |
| Baseline manifest SHA-256 | `2A794380F8FD97676DA5EBF381DAF910ECF88C706D32B12F668AF49B168C7347` | — | Reference |
| Final manifest SHA-256 | — | Captured after final write; not embedded | Compared in validation |

The final manifest covers every file except the excluded build, cache, IDE, VCS, and dependency
directories. The final count and hash were captured only after this report was written. The manifest
hash is not embedded here because this report is included in the manifest; embedding it would create
a self-reference.

### 7.2 Website and mirror hashes

| Path | SHA-256 | Result |
|---|---|---|
| `website/index.html` | `3C9E42284E393653C47DB6917AEEAFA9DD92A1CC8ADEC2C6B7A4CF59F4D148F4` | Unchanged |
| `website/assets/css/styles.css` | `F1431FD8D9F69392F999BFA4861F76CA91D7E5FF40BB6F1092764C52C544D000` | Unchanged |
| `website/assets/js/main.js` | `0475B005C942AFEE744AD8E70C4F5E7F8B63AA14003C64C908FCDF8851446491` | Unchanged |
| `website/assets/favicon.svg` | `90BAA27776DFA45727EF81FE10A946EB1055D421FB220FD7978833FCA595641B` | Unchanged |
| `website/assets/og-image.png` | `788A822624A2C59414E2BBBD0BC78011BBA3C10668DCB7AC03C65635F4F79C6A` | Unchanged |
| `github-pages-release/index.html` | `3C9E42284E393653C47DB6917AEEAFA9DD92A1CC8ADEC2C6B7A4CF59F4D148F4` | Unchanged |
| `github-pages-release/assets/css/styles.css` | `F1431FD8D9F69392F999BFA4861F76CA91D7E5FF40BB6F1092764C52C544D000` | Unchanged |
| `github-pages-release/assets/js/main.js` | `0475B005C942AFEE744AD8E70C4F5E7F8B63AA14003C64C908FCDF8851446491` | Unchanged |
| `github-pages-release/assets/favicon.svg` | `90BAA27776DFA45727EF81FE10A946EB1055D421FB220FD7978833FCA595641B` | Unchanged |
| `github-pages-release/assets/og-image.png` | `788A822624A2C59414E2BBBD0BC78011BBA3C10668DCB7AC03C65635F4F79C6A` | Unchanged |

### 7.3 Other non-modification evidence

| Area | Evidence |
|---|---|
| Android | No file changed; source still `id.mfahmifauzy.tuntas`, label `TUNTAS` |
| Backend | No file changed; JWT defaults still `TUNTAS` / `tuntas-api`; display name still `FormyJob API` |
| Database/migrations | No change |
| `.env` / secrets | No file read into output, modified, or created |
| Release mirror | Byte-identical to the website; not synchronized or published |
| Git | No `.git` created; no commit, push, or remote change |
| DNS/hosting/TLS | No change; DNS queries and HTTPS GETs only |
| Publication | No upload, no GitHub Pages change, no live FormyJob claim |
| Live TUNTAS page | Still returns 200 and matches local hashes |

## 8. Validation results

### 8.1 Markdown structure

| Document | H1 | H2 | H3 | Fenced-code balance | Tables |
|---|---:|---:|---:|---|---:|
| Owner decision record | 1 | 10 | 12 | Balanced | 101 |
| Preparation plan | 1 | 12 | 18 | Balanced | 264 |
| Implementation report | 1 | 11 | 26 | None present | 230 |

No heading level is skipped. Every table has a header separator. No document contains a TODO
placeholder, unresolved decision token intended as copy, or publishable draft tagline.

### 8.2 Relative links

All relative Markdown links in the three R03C.1 documents were resolved against their containing
directory. Result: **0 broken links**. External URLs were not treated as repository links and were
not fetched except for the read-only host checks described in Section 5. Links to the two sibling
R03C.1 documents resolve because all three files exist in `brand/formyjob/`.

### 8.3 Exact-string checks

| Check | Result |
|---|---|
| Approved tagline appears exactly as recorded | Pass |
| Approved description appears exactly as recorded | Pass |
| Description length is 179 | Pass |
| Tagline length is 37 | Pass |
| Host and intended URL match M-12 | Pass |
| JWT issuer/audience match the confirmed decision | Pass |
| No new Indonesian tagline translation introduced | Pass |
| Historical alternatives are labeled unapproved | Pass |

### 8.4 Secret scan

The three new documents were scanned for private-key blocks, provider token prefixes, AWS access-key
patterns, long bearer tokens, credential assignments, and populated environment values. Result:
**0 credential-pattern hits**. The documents contain only decision values, hashes, paths, and public
hostnames. No `.env` content, password, token, key, or secret is reproduced.

### 8.5 Non-modification validation

| Check | Result |
|---|---|
| Exactly three files added | Pass |
| Zero modified files | Pass |
| Zero deleted files | Pass |
| Website hashes unchanged | Pass |
| Mirror hashes unchanged | Pass |
| Historical report hashes unchanged | Pass |
| No `.git` created | Pass |
| No DNS/hosting/TLS change | Pass |
| No publication | Pass |

### 8.6 Checks not performed

| Check | Reason |
|---|---|
| axe-core / Lighthouse / screen-reader / browser matrix | Not part of R03C.1; measurements come from R03C.0 |
| 200% zoom, text spacing, print/PDF | Not run |
| Legal review of rights, fonts, trademark | Outside agent authority |
| Registrar ownership / DNS zone inspection | Requires owner/provider access; not authorized |
| TLS certificate inspection | No FormyJob host resolves |
| Git authentication test | Not authorized; clone left untouched |
| Backup restore drill | No approved backup archive exists yet |

These gaps are recorded as open gates, not as passes.

## 9. Unresolved gates

| Gate | Status | Blocks |
|---|---|---|
| M-03 asset and rights approval | **OPEN** | Logo, icon, wordmark, favicon, social image, font treatment |
| M-05 remaining copy and terminology | **OPEN** | Title, H1, body, CTAs, footer, alt text, language strategy |
| M-05 SEO short description | **OPEN** | Meta/OG/Twitter description |
| M-12 ownership | **OPEN** | Any FormyJob host claim |
| M-12 DNS/hosting/TLS | **OPEN** | Canonical switch, deployment, live verification |
| Root-versus-`app` host strategy | **OPEN** | Canonical/OG/redirect composition |
| Git/version-control baseline | **OPEN** | Diff, commit, revert |
| Website backup and restore test | **OPEN** | Safe pre-edit rollback |
| A11Y-01…A11Y-05 | **OPEN** | R03C definition of done |
| M-18 publication | **OPEN** | Mirror sync, upload, live release |
| R03C implementation | **NOT AUTHORIZED** | All source/asset work |
| R04 Android / R05 deployment | **NOT AUTHORIZED** | Android and deployment phases |

## 10. Deviations and limitations

| Item | Treatment |
|---|---|
| No source change was requested or made | No deviation |
| DNS returned SERVFAIL rather than NXDOMAIN | Recorded as “unverified,” not as proof of non-ownership |
| Current TUNTAS page is live while website README says NOT PUBLISHED | Preserved as a historical documentation conflict; not edited |
| Private clone authentication not tested | Recorded as open; no Git action taken |
| No formal legal/font/trademark review | Recorded as owner risk; no clearance claimed |
| Self-referential report hash | Not embedded; final manifest covers it |
| R03C.0 accessibility evidence reused | Clearly labeled; R03C must re-run the regression |

No instruction boundary was violated. No feature was removed. No architecture or technology decision
was changed.

## 11. Verdict

**READY FOR NEXT OWNER REVIEW**

The R03C.1 decision record, preparation plan, and this report are complete and internally validated.
The approved strings are recorded exactly, the independent gate classification is explicit, the
historical reports are preserved, and no source or configuration file changed.

This verdict does **not** authorize R03C implementation. The next step is owner review of:

1. this report and the preparation plan;
2. the M-03 asset/rights and wordmark decision;
3. the remaining M-05 copy, terminology, language, and SEO description;
4. the M-12 operations and canonical host strategy;
5. the Git/change-control and backup/restore baseline.

**Stop here and wait for owner approval.**
