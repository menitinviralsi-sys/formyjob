# R03C.5 — Publication Checklist

## Current disposition

**NO-GO — M-18 CLOSED, NOT AUTHORIZED**

Every line below is an owner or operational gate. Checking a technical item does not authorize
publication.

## Gate criteria

| Area | Gate / evidence required | Current status | Required owner or operator decision |
|---|---|---|---|
| Scope | Static landing page only; no authenticated web app | **PASS — scope definition** | Confirm no new public application behavior is included |
| Visual | Local visual presentation owner-approved | **PASS — local scope** | Confirm no production redesign is required |
| Copy | 18 approved sections, exact tagline and exact product description | **PASS — documented** | Confirm exact copy remains unchanged |
| SEO | 111-character approved SEO description; no unapproved metadata | **PARTIAL** | Approve live metadata placement and host |
| HTML | Formal local conformance | **PASS — local** | Revalidate final release artifact |
| CSS | Formal local conformance | **PASS — local** | Revalidate final release artifact |
| JavaScript | No-JS/blocked-JS resilience and local interaction | **PASS — local** | Revalidate final release artifact |
| Chromium | Chrome and Edge local QA | **PASS — local** | Revalidate public target if later authorized |
| Firefox | Independent Firefox QA | **NOT TESTED** | Owner acceptance or separately authorized execution |
| WebKit/Safari | Independent WebKit/Safari QA | **NOT TESTED** | Owner acceptance or separately authorized execution |
| Accessibility automation | axe or equivalent | **NOT TESTED** | Owner acceptance or separately authorized audit |
| Lighthouse | Accessibility audit | **NOT TESTED** | Owner acceptance or separately authorized audit |
| Screen reader | Manual screen-reader verification | **NOT TESTED** | Owner acceptance or separately performed verification |
| Zoom | 200% browser zoom | **PASS — prior evidence** | Revalidate the release artifact if source changes |
| Favicon | Deferred legacy SVG | **PARTIAL** | Keep unchanged until a separate favicon authorization |
| Asset rights | M-03 documentary provenance and rights | **BLOCKED** | Provide documentary evidence and owner approval |
| Trademark | D7 name clearance | **BLOCKED** | Obtain authoritative clearance or record an explicit owner decision |
| Domain | Registrar/DNS ownership | **BLOCKED** | Verify ownership and approve provider/account |
| Hosting | Production static hosting | **BLOCKED** | Select and verify an authorized provider |
| TLS | Public certificate and redirects | **BLOCKED** | Configure and verify HTTPS |
| Canonical metadata | Public canonical URL and social metadata | **BLOCKED** | Approve exact host and metadata |
| Security | No credentials, public auth bypass, or unsafe public configuration | **NOT TESTED in production** | Run a public-artifact security scan |
| Monitoring | Availability, uptime, and incident response | **NOT TESTED** | Define owner and operator responsibilities |
| Rollback | Prior artifact and DNS/provider rollback | **NOT TESTED** | Test and record a rollback procedure |
| Publication | M-18 release authorization | **BLOCKED / NOT AUTHORIZED** | Obtain explicit owner publication approval |

## Technical go/no-go

**GO** may be considered only after:

- the final release artifact matches an immutable reviewed source;
- source and protected-mirror hashes are recorded;
- all technical PASS items are rerun against the final artifact;
- every unresolved NOT TESTED item has owner acceptance or fresh evidence;
- no deferred favicon or excluded asset is silently integrated.

**NO-GO** remains the required state for R03C.5.

## Legal and branding go/no-go

**GO** requires:

- documentary asset rights/provenance evidence closed for M-03;
- trademark/name clearance closed or formally dispositioned by the owner;
- exact approved copy preserved;
- no unsupported trademark or ownership claim;
- social and favicon scope separately approved.

## Operational go/no-go

**GO** requires:

- registrar/DNS ownership documented;
- hosting target verified;
- TLS and canonical redirects verified from a public network;
- public smoke test completed;
- rollback procedure rehearsed or demonstrably documented;
- monitoring and incident owner recorded.

## Required owner decisions

1. Approve or reject R03C.5 release-preparation completion.
2. Decide whether to close M-03 and provide/accept documentary rights evidence.
3. Decide whether to clear or defer trademark/name review.
4. Confirm or revise `formyjob.my.id` as the production host.
5. Confirm hosting provider and account ownership before later cutover.
6. Decide whether deferred favicon handling remains unchanged.
7. Explicitly authorize R03C.6 before R03C.6 starts.
8. Grant separate M-18 publication approval only after all operational and legal gates pass.
