# PHASE R03C.2.7 — Domain and GitHub Pages Readiness

| Field | Value |
|---|---|
| Project | FormyJob |
| Date | 2026-12-06 |
| Hosting selection | GitHub Pages |
| Intended root host | `formyjob.my.id` |
| Operational status | **NOT VERIFIED — NO CHANGES AUTHORIZED** |

This is a read-only readiness checklist. It does not verify ownership, DNS resolution, GitHub Pages
settings, hosting, TLS, or public availability. No registrar, DNS, GitHub, hosting, or TLS console
was accessed, and no public DNS lookup was performed.

## Current evidence

| Item | Evidence reviewed | Status |
|---|---|---|
| Intended public URL | Owner decision and R03C.2.6 records name `https://formyjob.my.id/` | **SELECTED — NOT OPERATIONALLY VERIFIED** |
| Hosting choice | Owner selected GitHub Pages | **SELECTED — REPOSITORY SETTINGS NOT INSPECTED** |
| Domain registration/registrant | No registrar record or owner evidence was inspected | **UNVERIFIED** |
| Authoritative nameservers and DNS zone | No registrar or DNS-provider evidence; no public lookup | **UNVERIFIED** |
| GitHub Pages custom domain and publishing source | No GitHub settings/dashboard access | **UNVERIFIED** |
| DNS values required for this Pages repository | Not available from actual Pages settings | **NOT RECORDED — DO NOT GUESS** |
| Domain verification | No GitHub verification state or DNS TXT evidence | **UNVERIFIED** |
| HTTPS enforcement/TLS | No Pages state or browser certificate evidence | **UNVERIFIED** |
| Public availability | Not tested; prior local website documentation says publication was not verified | **UNVERIFIED** |
| Documented default Pages URL for rollback | `https://menitinviralsi-sys.github.io/` appears in the existing website README and publishing instructions | **DOCUMENTED FALLBACK TARGET — CURRENT LIVE STATUS UNVERIFIED** |

The selected root host and GitHub Pages are decisions, not evidence that DNS, hosting, or TLS is
configured. The documented default URL is not asserted to be live.

## Owner/authorized-operator checklist

Do not perform these operations under this documentation-only phase. The checklist is for a
separately approved operational change.

### 1. Registrar and authority

- [ ] Confirm the legal registrant/owner of `formyjob.my.id` and the authorized account operator.
- [ ] Confirm renewal/expiry and registrar access using the owner-controlled account; do not place
  credentials, recovery codes, or screenshots containing secrets in this repository.
- [ ] Record the authoritative nameservers and identify which provider controls the active DNS
  zone. Confirm delegation from registrar records and the provider's zone view.
- [ ] Preserve a read-only export or screenshot of the current zone before any separately approved
  change; redact account identifiers or secrets.

### 2. GitHub Pages repository and domain verification

- [ ] Identify the exact public website repository and publishing source. Existing project
  instructions name `menitinviralsi-sys/menitinviralsi-sys.github.io`; verify this in the
  owner-controlled GitHub account before acting.
- [ ] Verify `formyjob.my.id` at the applicable GitHub account or organization level using the
  exact TXT record GitHub displays. Retain the verification date and result. Do not invent or
  prefill a TXT value.
- [ ] Before connecting DNS, review GitHub's current domain-verification and custom-domain guidance
  to reduce domain-takeover risk.
- [ ] In the selected repository's **Settings → Pages**, inspect its publishing source, current
  default URL, existing custom-domain value, and HTTPS status.
- [ ] Only after a separate owner authorization, record the exact DNS records requested by the
  actual Pages settings and current provider instructions: record type, host/name, value/target,
  TTL, source screen, and capture time. No values are recorded in this document because the live
  settings were not inspected.
- [ ] If publishing from a branch, preserve the correct root `CNAME` state as directed by Pages.
  If a custom Actions workflow is used, follow that workflow's current custom-domain behavior.

### 3. DNS ownership and resolution

- [ ] Have the authorized DNS operator compare the live zone with the exact values captured from
  Pages settings; do not copy stale values from an old report or assume one provider's records
  apply to another.
- [ ] Check for conflicting, parked, wildcard, or stale records, including any existing apex,
  `www`, verification TXT, and CAA records. Avoid wildcard DNS unless an owner-approved security
  review specifically requires it.
- [ ] After a separately approved DNS change, resolve the relevant A, AAAA, CNAME, and TXT names
  from independent resolvers/networks and compare actual answers with the expected values. Record
  resolver, time, answer, and any propagation discrepancy.
- [ ] Do not treat successful resolution alone as proof that the right GitHub repository serves the
  domain.

### 4. Apex and `www` strategy

- [ ] Keep `formyjob.my.id` as the selected canonical host unless the owner changes that decision.
- [ ] Owner must decide whether `www.formyjob.my.id` should be supported and redirected to the
  apex. Do not configure `www` implicitly.
- [ ] If the owner selects both, configure each domain in the Pages/DNS flow according to current
  GitHub guidance and confirm the intended one-way redirect. Avoid two competing canonical hosts.
- [ ] Confirm redirects for HTTP/HTTPS and apex/`www`; record the final canonical URL only after
  end-to-end verification.

### 5. TLS and HTTPS

- [ ] Wait for GitHub Pages to report the custom domain and certificate as ready; do not infer TLS
  readiness from DNS alone.
- [ ] Confirm the certificate covers the approved hostname, has a valid chain, is not expired, and
  is served consistently.
- [ ] Enable HTTPS enforcement only when the Pages setting permits it and HTTPS has been tested.
- [ ] Verify HTTP-to-HTTPS behavior and all approved host redirects without browser warnings.
- [ ] Record the check date, hostname, certificate subject/issuer/expiry, and Pages HTTPS setting.
  Never export or commit private key material.

### 6. Rollback and cutover

- [ ] Keep the documented default URL `https://menitinviralsi-sys.github.io/` available as the
  intended fallback until the custom domain passes DNS, Pages, TLS, content, and accessibility
  acceptance. Confirm its live state and repository configuration before relying on it.
- [ ] Preserve the current publication branch/release and the verified local
  [website backup report](PHASE_R03C_2_1_BACKUP_REPORT.md) and hash manifest.
- [ ] Prepare a rollback record that identifies which Pages setting and DNS records would be
  restored, who can perform them, and the verification steps. Do not delete the previous target
  before the new path passes.
- [ ] Run cutover and rollback only under separate explicit owner authorization. No cutover or
  rollback operation is authorized here.

## Operational references

- [GitHub Pages custom-domain overview](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site)
- [GitHub Pages custom-domain management](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/managing-a-custom-domain-for-your-github-pages-site)
- [GitHub Pages domain verification](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/verifying-your-custom-domain-for-github-pages)
- [GitHub Pages custom-domain and HTTPS troubleshooting](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/troubleshooting-custom-domains-and-github-pages)
- [Existing website publishing instructions](../../github-pages-release/PUBLISH_TO_GITHUB.md)
- [Existing website README](../../website/README.md)
- [R03C.2.6 gate status](PHASE_R03C_2_6_GATE_STATUS.md)

The GitHub documentation was consulted for the checklist only. No account or repository settings
were accessed or changed.

## Read-only DNS check addendum — R03C.2.8 (2026-12-06)

Public DNS resolution was attempted without modifying DNS, registrar, hosting, GitHub Pages, or
TLS settings. `Resolve-DnsName` queries were made for `NS`, `A`, `AAAA`, `CNAME`, and `TXT` on both
`formyjob.my.id` and `www.formyjob.my.id`.

| Resolver | Local check time (UTC+07:00) | UTC time | Result |
|---|---|---|---|
| `1.1.1.1` | 2026-12-06 02:13:23–02:13:31 | 2026-12-05 19:13:23–19:13:31 | All 10 name/type queries returned `DNS server failure`; no record answers. |
| `8.8.8.8` | 2026-12-06 02:14:23–02:15:04 | 2026-12-05 19:14:23–19:15:04 | All 10 name/type queries returned `DNS server failure`; no record answers. |
| System-default resolver | 2026-12-06 02:14:23–02:15:04 | 2026-12-05 19:14:23–19:15:04 | All 10 name/type queries returned `DNS server failure`; no record answers. |

The resolver was explicitly selected for the first two checks; the system-default resolver is
recorded as configured by the host. No TXT values were returned. This result is a resolver/query
failure, not evidence that the domain is unregistered, misconfigured, or not owned. Domain purchase
and ownership remain owner-reported and were not independently verified.

### Operational status after the check

| Item | Status |
|---|---|
| NS/A/AAAA/CNAME/TXT answers for apex and `www` | **NOT VERIFIED — DNS SERVER FAILURE** |
| Registrar identity and owner-controlled access | **OWNER INPUT REQUIRED / NOT VERIFIED** |
| Authoritative nameservers and DNS-zone control | **NOT VERIFIED** |
| GitHub Pages repository and custom-domain configuration | **NOT VERIFIED — NO SETTINGS ACCESSED** |
| Exact DNS values requested by the selected Pages settings | **NOT RECORDED — DO NOT GUESS** |
| Domain verification and HTTPS/TLS | **NOT VERIFIED** |
| Public availability and apex/`www` redirect behavior | **NOT VERIFIED** |
| DNS, hosting, TLS, or publication changes | **NONE — NOT AUTHORIZED** |

The remaining evidence checklist above still applies. Obtain the registrar name and owner-controlled
access evidence, actual GitHub Pages custom-domain and verification state, exact DNS values shown by
those settings, and HTTPS/TLS evidence after any separately authorized operations. Do not infer
domain ownership or readiness from this failed lookup.

See the [R03C.2.8 implementation report](PHASE_R03C_2_8_IMPLEMENTATION_REPORT.md).
