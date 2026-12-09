# Dependency and Gate Matrix — Canonical Website Integration

| Field | Value |
|---|---|
| Project | FormyJob |
| Document date | 2026-12-08 |
| Status | **PROPOSED — PENDING OWNER APPROVAL** |
| Mode | Documentation and read-only reconciliation |
| Gate changes made by this document | **NONE** |
| Implementation authorized | **NO** |
| Publication authorized | **NO** |

> This matrix records current dependencies. It does not close, waive, downgrade, or upgrade any gate.
> A gate changes only through a dated owner decision supported by evidence.

## 1. Current gate register

| Gate | Actual status | What it blocks | Evidence still needed | Closed by this package? |
|---|---|---|---|---|
| M-01 — Product name | **APPROVED** | Nothing further for the name value | Trademark clearance is separate | No change |
| M-02 — Visual direction | **APPROVED** | Nothing further for direction | Asset rights are separate | No change |
| M-03 — Asset rights/provenance | **OPEN** | Public use of unresolved logo/symbol/favicon/social assets | Creator/assignment/license evidence; candidate-specific provenance; production asset set | **NO** |
| M-04 — Tagline | **APPROVED — EXACT** | Nothing for the tagline text | None for the exact value | No change |
| M-05 — Public copy and SEO | **APPROVED FOR THE REVIEWED 18-SECTION PACKAGE** | Copy outside the package | Separate approval for anything beyond it | No change |
| M-09 — Android identity | **APPROVED — TARGET ONLY** | Any Android implementation claim | Separate R04 authorization | No change |
| M-10 — Local-data policy | **PENDING** | R04 clean-install / existing-data policy | Separate-installation and local-data decision | **NO** |
| M-11 — JWT preservation | **APPROVED — KEEP JWT** | Any JWT identity change | None; change would need separate approval | No change |
| M-12 — Root host / domain | **SELECTED — OPERATIONALLY UNVERIFIED** | Canonical URL, `CNAME`, DNS, hosting, TLS claims | Registrar/ownership, zone control, Pages settings, TLS, public readiness | **NO** |
| M-13 — Website scope | **APPROVED — STATIC ONLY** | Authenticated web app scope | None for static scope | No change |
| M-14 — API deployment/TLS | **PENDING** | API hostname, deployment, TLS claims | Provider, deployment, hostname, certificate evidence | **NO** |
| M-15 — Backup/migration evidence | **PENDING** | Production database change/restore claims | Backup, restore, and remote migration evidence | **NO** |
| M-16 — Email sender domain | **PENDING** | Resend sender/domain claims | Domain verification and delivery evidence | **NO** |
| M-17 — Provider display names | **PENDING** | Provider rename/display changes | Owner/provider action | **NO** |
| M-18 — Publication/release | **CLOSED — NOT AUTHORIZED** | Commit, push, mirror sync, deploy, release, publication | Separate owner authorization plus applicable gates | **NO** |
| M-19 — AdMob/monetization | **PENDING** | Any AdMob integration | Separate approval; out of scope here | No change |
| M-20 — HTML page title | **APPROVED — VALUE ONLY** | Nothing for the title value | HTML/metadata implementation authorization | No change |
| Trademark/name clearance | **PENDING** | Public use of the FormyJob name | Public trademark review/clearance or documented public-risk decision | **NO** |
| D5 — Candidate B | **OWNER SELECTED — NOT PRODUCTION AUTHORIZED** | Open Graph/Twitter integration | Rights evidence and production authorization | **NO** |
| Favicon SVG | **FAIL — DEFERRED; NO SOURCE CHANGE AUTHORIZED** | Favicon integration | Separate authorization and revalidation | **NO** |

## 2. Dependency sequence — Option A

**PROPOSED — PENDING OWNER APPROVAL**

| Order | Dependency | Prerequisite | Status |
|---|---|---|---|
| 1 | Owner selects Option A | This package reviewed | **NOT DONE** |
| 2 | Phase charter approved | Option A selected | **NOT DONE** |
| 3 | Phase number/title approved | Charter approved | **NOT DONE** — R03C.5/R03C.6 must not be assumed |
| 4 | Change-control method approved | Backup, manifest, isolated copy, restore | **NOT DONE** |
| 5 | Canonical implementation authorized | Steps 1–4 plus separate owner authorization | **NOT DONE** |
| 6 | Source integration in `website/` | Step 5 | **NOT DONE** |
| 7 | Content, accessibility, responsive, exclusion QA | Step 6 | **NOT DONE** |
| 8 | Owner canonical review/acceptance | Step 7 evidence | **NOT DONE** |
| 9 | Public-host and publication gates | M-03, trademark, M-12/M-14, M-18 as applicable | **OPEN / UNVERIFIED** |
| 10 | Publication or mirror sync | Separate M-18 authorization | **NOT AUTHORIZED** |

Steps 1–8 do not imply steps 9–10. Canonical source integration and publication are separate
authorizations.

## 3. Dependency sequence — Option B

**PROPOSED — PENDING OWNER APPROVAL**

| Order | Dependency | Prerequisite | Status |
|---|---|---|---|
| 1 | Owner selects Option B | This package reviewed | **NOT DONE** |
| 2 | R03C local-only closure recorded | Option B selected | **NOT DONE** |
| 3 | Local preview retained as reference | Closure record | **NOT DONE** |
| 4 | Canonical `website/` remains TUNTAS | Closure record | Current state preserved |
| 5 | Release mirror remains unchanged | Closure record | Current state preserved |
| 6 | Public rebrand formally deferred | Closure record | **NOT DONE** |
| 7 | R04 / R05 considered independently | Their own gates | **NOT STARTED** |

## 4. Canonical host conflict

### 4.1 Recorded conflict

| Record | Host | Context |
|---|---|---|
| R02.1 corrected plan, sections 1 and 4 | `formyjob.my.id` (primary), `app.formyjob.my.id` (web application), `api.formyjob.my.id` (API) | Planned web application host; canonical URLs point to `app.` |
| R02.1 section 5.4 | Canonical URLs for `app.formyjob.my.id` | Website branding scope |
| Later M-12 records and R03C.2.7–R03C.2.8 | `https://formyjob.my.id/` | Selected root host for the static landing page and GitHub Pages |
| R03C readiness audit | `https://formyjob.my.id/` or `https://app.formyjob.my.id/` — both **NOT VERIFIED** | Canonical-host decision left open pending M-12/M-14 |

The conflict is real and unresolved. It must not be hidden by choosing a canonical URL in source.

### 4.2 Proposed reconciliation

**PROPOSED — PENDING OWNER APPROVAL**

| Host | Proposed role | Current evidence |
|---|---|---|
| `https://formyjob.my.id/` | Static landing page and canonical host | Selected; DNS/TLS/hosting **NOT VERIFIED** |
| `https://api.formyjob.my.id/` | API host | Planned; M-14 **PENDING** |
| `https://app.formyjob.my.id/` | Reserved/unused unless the owner later directs otherwise | No approved use |

Rationale: the approved website scope is a static landing page with no authenticated web application
(M-13). A separate `app.` host is therefore not required for the landing page, while `api.` remains
the natural API host. This is a proposal, not an operational fact.

### 4.3 Host claims that must not be made

- Do not claim `formyjob.my.id`, `app.formyjob.my.id`, or `api.formyjob.my.id` resolves.
- Do not claim ownership, registrar control, or DNS control is verified.
- Do not claim TLS certificates exist or renew.
- Do not claim GitHub Pages or Render custom domains are configured.
- Do not set a canonical URL, Open Graph URL, sitemap, or `CNAME` based on this proposal.
- SERVFAIL is not NXDOMAIN and is not proof of non-ownership either.

## 5. Public-use prerequisites

Before any public FormyJob page may be published, all applicable items need evidence and explicit
owner authorization:

| Area | Prerequisite | Current status |
|---|---|---|
| Assets | M-03 rights/provenance closed for the exact production asset set | **OPEN** |
| Trademark | Public-use review or documented public-risk decision | **PENDING** |
| Social image | Candidate B production authorization, or exclusion retained | **NOT AUTHORIZED** |
| Favicon/icons | Separate scope approval and validation | **FAIL — DEFERRED** |
| Copy/metadata | Exact approved strings only; no invented claims | **APPROVED WITHIN SCOPE** |
| Host | M-12 ownership, DNS, hosting, TLS verification | **UNVERIFIED** |
| API | M-14 provider/deployment/TLS evidence | **PENDING** |
| Backup | M-15 evidence where applicable | **PENDING** |
| Email | M-16 sender-domain evidence where applicable | **PENDING** |
| Providers | M-17 display-name decisions | **PENDING** |
| Publication | M-18 separate authorization | **CLOSED — NOT AUTHORIZED** |

Local D2 acceptance is limited to localhost. It is not a public-use trademark decision and must not
be cited as one.

## 6. R04 boundary — Android identity

R04 is defined but **NOT STARTED** and **NOT AUTHORIZED**.

### 6.1 Scope if later authorized

- Android application identity migration to `id.mfahmifauzy.formyjob` (target identity).
- Namespace and Java package migration.
- Manifest, resources, launcher assets, and class/package identities.
- Gradle API base URL properties and Room schema export path handling.
- Separate application installation.
- Room compatibility and clean-install policy.
- Controlled-device verification.

### 6.2 Current Android state that must not be modified now

| Item | Current value |
|---|---|
| Namespace | `id.mfahmifauzy.tuntas` |
| applicationId | `id.mfahmifauzy.tuntas` |
| App label | `TUNTAS` |
| Room database | `tuntas_local_cache` |
| Room version | `7` |
| Room migrations | `1–7` preserved |
| Version code/name | `1` / `1.0` |

### 6.3 R04 prerequisites

| Prerequisite | Status |
|---|---|
| M-09 target identity approved | **APPROVED — TARGET ONLY** |
| M-10 local-data policy | **PENDING** |
| Clean-install/no-transfer policy accepted | **NOT DONE** |
| Room 7 and migrations 1–7 preservation plan | **NOT DONE** |
| Controlled Android test device | **NOT DONE** |
| Separate installation/no data-transfer acknowledgement | **NOT DONE** |
| Final API hostname for release testing | **NOT VERIFIED** |

R04 must not change Room version, database name, migrations, JWT issuer/audience, API routes, or
authorization behavior. It is not advanced by this package.

## 7. R05 boundary — Domain, hosting, TLS, providers

R05 is defined but **NOT STARTED** and **NOT AUTHORIZED**.

### 7.1 Scope if later authorized

- Root-domain DNS ownership and records.
- Web and API hosting targets.
- TLS certificate issuance/renewal.
- GitHub Pages custom domain.
- Render API custom domain.
- Resend sender domain.
- Provider display names and configuration.

### 7.2 R05 prerequisites and statuses

| Prerequisite | Status |
|---|---|
| Owner control of `formyjob.my.id` | **NOT VERIFIED** |
| DNS provider access | **NOT VERIFIED** |
| Web hosting provider access | **NOT VERIFIED** |
| GitHub Pages custom-domain configuration | **NOT VERIFIED** (M-12) |
| Render custom-domain/TLS support | **PENDING** (M-14) |
| Resend domain/DNS access | **PENDING** (M-16) |
| Provider display-name decisions | **PENDING** (M-17) |
| Backup/restore evidence where applicable | **PENDING** (M-15) |
| Publication authorization | **CLOSED — NOT AUTHORIZED** (M-18) |

R05 is owner/provider activity, not source implementation. No credential value may enter the
repository. R05 is not advanced by this package.

## 8. Items marked NOT VERIFIED

| Item | Status | Note |
|---|---|---|
| `formyjob.my.id` ownership/control | **NOT VERIFIED** | Owner-reported purchase only |
| DNS records for any FormyJob host | **NOT VERIFIED** | Prior read-only checks returned SERVFAIL |
| GitHub Pages custom domain | **NOT VERIFIED** | No provider access |
| TLS for FormyJob hosts | **NOT VERIFIED** | No certificate evidence |
| Render API hostname/deployment | **NOT VERIFIED** | M-14 pending |
| Resend sender domain | **NOT VERIFIED** | M-16 pending |
| Backup/restore of production data | **NOT VERIFIED** | M-15 pending |
| Firefox/WebKit/screen-reader behavior | **NOT TESTED** | Accepted only for the local milestone |
| axe/Lighthouse automation | **NOT TESTED** | Accepted only for the local milestone |
| 200% zoom rerun in R03C.4 | **NOT RERUN** | Prior R03C.3.2 pass preserved |

## 9. Gate independence statement

No gate in this matrix is closed, changed, or made conditional by appearing here. In particular:

- Option A does not close M-03, trademark, M-12, M-14, or M-18.
- Option B does not close them either; it defers the public rebrand.
- R03C.4’s limitation acceptance does not convert any `NOT TESTED`, `NOT RERUN`, or `FAIL` to `PASS`.
- Canonical source integration, if later authorized, does not authorize publication.
- A successful local preview does not verify any host.

## 10. References

- [Decision document](CANONICAL_INTEGRATION_DECISION.md)
- [Proposed phase charter](PROPOSED_PHASE_CHARTER.md)
- [Owner approval checklist](OWNER_APPROVAL_CHECKLIST.md)
- [Current gate status](../../PHASE_R03C_2_6_GATE_STATUS.md)
- [Corrected migration plan](../../../../docs/rebranding/PHASE_R02_1_CORRECTED_PLAN.md)
- [R03C.4 owner acceptance](../../PHASE_R03C4_OWNER_ACCEPTANCE_AND_MILESTONE_CLOSURE.md)
- [R03C.2.7 domain readiness](../../PHASE_R03C_2_7_DOMAIN_READINESS.md)
