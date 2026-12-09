# PHASE R03C.2.9 — Owner Input Checklist

| Field | Value |
|---|---|
| Project | FormyJob |
| Date | 2026-12-06 |
| Purpose | Gather missing evidence without collecting credentials or changing provider state |
| Status | **OWNER INPUT REQUIRED — NO PRIVATE CREDENTIALS SHOULD BE SHARED** |

This checklist is for the owner or an authorized operator to complete. Do not send passwords,
recovery codes, access tokens, payment details, private keys, or unrestricted account screenshots to
this repository or chat. Sensitive agreements and personal details should remain in an
owner-controlled, access-restricted location; record only a safe reference and review status here.

## 1. Asset authorship and rights

| Asset / decision | Owner input required | Status |
|---|---|---|
| D1 primary symbol | Identify the human creator(s); provide a dated, attributable source/working record; state how the creator relates to the project. | **OWNER INPUT REQUIRED** |
| D2 symbol variants | Identify who made each light/dark/monochrome variant and whether it is derived from D1; provide dated source/change records. | **OWNER INPUT REQUIRED** |
| D3 HTML wordmark | Confirm that the approved scope remains the SVG-symbol-plus-HTML-text format only. If a custom/outlines/font asset is desired, identify its creator and provide the specific license/assignment. | **OWNER INPUT REQUIRED** for any new artwork/font; current format approval remains scoped. |
| D4 favicon PNG/ICO | Identify the source symbol and human creator(s); provide candidate-specific generation source or reproducibility record, software/version, and hash mapping. | **OWNER INPUT REQUIRED** |
| D5 Candidate B — Dark Flow | Identify creators of the base symbol and composition; provide the generator script/source, environment/version/run evidence, and signed rights documentation. | **OWNER INPUT REQUIRED**; not production-authorized. |
| D6 rights decision | Provide written assignment, commercial-use license, or permission from each relevant rights holder, covering web use and derivatives/raster outputs. Identify any third-party material, fonts, or templates and retain their license terms. | **OWNER INPUT REQUIRED** |
| D7 trademark | Complete the official search and professional review, or document an owner risk decision that does not claim legal clearance. | **PENDING** |

Evidence should identify the exact asset paths and SHA-256 values in the
[asset evidence audit](PHASE_R03C_2_9_ASSET_EVIDENCE_AUDIT.md). A design approval, repository
timestamp, file metadata, or generator-library license is not a substitute for creator/rights
evidence. Do not commit confidential contracts or personal data merely to prove that a document
exists.

## 2. Trademark-search owner actions

- [ ] Run the exact and similarity searches in the official DJKI PDKI portal when it is accessible.
- [ ] Record search date/time, portal URL, exact query string, status/class filters, and official
  record IDs; retain evidence in a controlled location.
- [ ] Review spelling, spacing, punctuation, and phonetic variants, plus relevant live, pending,
  refused, expired, cancelled, and otherwise status-marked records.
- [ ] Review likely Nice Classes 9 and 42, and assess Class 35 only if the product owner itself
  offers the covered business/administrative services.
- [ ] Use WIPO Global Brand Database only as supplementary research; record its coverage and query
  details.
- [ ] Obtain Indonesian trademark counsel's view on confusing similarity, registrability,
  applicant/owner identity, class wording, and filing/use risk.

No search was completed in this phase because the official DJKI and WIPO search pages presented
automated access challenges. See
[Trademark Research](PHASE_R03C_2_9_TRADEMARK_RESEARCH.md).

## 3. Domain and hosting owner/authorized-operator checklist

The owner reports purchasing `formyjob.my.id`; this has not been independently verified.
`app.formyjob.my.id` and `api.formyjob.my.id` remain reserved for later.

| Check | Owner/authorized-operator action | Status |
|---|---|---|
| Registrar identity | Record registrar name and domain status/expiry from the owner-controlled account. Do not provide login or payment information. | **OWNER INPUT REQUIRED** |
| Account access | Owner confirms privately that the authorized account can manage the domain and renew it. No credential disclosure. | **OWNER INPUT REQUIRED** |
| Authoritative nameservers | Record exact authoritative NS values from the registrar and compare them with the active DNS provider. | **NOT VERIFIED** |
| DNS zone control | Confirm that an authorized operator can view/export the current zone; retain a redacted read-only snapshot privately before any future approved operation. | **NOT VERIFIED** |
| GitHub Pages repository | Confirm repository owner, repository name, publishing source/workflow, and account/organization domain-verification status in the owner-controlled account. | **NOT VERIFIED** |
| Custom-domain verification | Inspect the actual Pages custom-domain and verification state; record exact hostname and status. | **NOT VERIFIED** |
| Required DNS values | Copy record type, host/name, value/target, and TTL only from current Pages settings/instructions. Never infer or use guessed IPs/targets. | **NOT RECORDED** |
| TLS/HTTPS | After separately authorized configuration, verify Pages certificate readiness, hostname coverage, chain, expiry, HTTPS enforcement, and redirects. | **NOT VERIFIED** |
| Apex and `www` | Owner decides whether `www.formyjob.my.id` is supported and redirected to the selected root host; do not configure implicitly. | **OWNER DECISION REQUIRED** |

The 2026-12-06 read-only DNS query to `1.1.1.1` returned `DNS server failure` for all requested
NS/A/AAAA/CNAME/TXT queries on the apex and `www`. This is **NOT VERIFIED**, not evidence of domain
non-ownership or failed purchase. The previous R03C.2.8 checks to `8.8.8.8` and the system-default
resolver also returned server failures. See the
[domain readiness register](PHASE_R03C_2_7_DOMAIN_READINESS.md).

## 4. Local-only amendment and implementation approvals

Before any source modification, the owner must separately decide:

- [ ] Approve or reject the proposed R03C.0 local-only entry-gate amendment.
- [ ] If approved, approve the exact local-only scope and acknowledge that trademark status remains
  pending and that internal use is not legal clearance.
- [ ] Explicitly authorize the R03C.3 source-modification work after reviewing its conditions.
- [ ] Confirm unresolved-rights assets are excluded unless their rights evidence is closed and the
  exact asset use is separately approved.
- [ ] Confirm publication, deployment, DNS, TLS, custom-domain metadata, release-mirror, commit,
  and push authorization remain separate decisions.

M-20 continues to approve the exact title value only. It does not satisfy these implementation or
publication approvals.

## Additive owner decision response — R03C.2.10 (2026-12-06)

The owner has since recorded:

- R03C.2.9 local-implementation amendment: **APPROVED**, with the safeguards in the
  [R03C.2.10 owner decision record](PHASE_R03C_2_10_OWNER_DECISION_RECORD.md).
- Local use of the text `FormyJob` while trademark review is pending: **ACCEPTED** only for the
  restricted `127.0.0.1` context. This is not trademark or legal clearance or public-use permission.
- Separate R03C.3 source implementation authorization: **NOT GRANTED — PENDING**.

This dated response supersedes only the checklist's prior open owner-decision items for the
amendment and local name-risk acceptance. Asset rights, trademark review, operational domain
evidence, source implementation authorization, and M-18 remain open or unauthorized as recorded
above and in the current [gate status](PHASE_R03C_2_6_GATE_STATUS.md).
