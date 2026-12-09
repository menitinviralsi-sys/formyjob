# R03C.5 — Domain and Deployment Plan

## Status

**PROPOSED ONLY — NOT CONFIGURED — NOT VERIFIED**

This document defines a future plan. It is not evidence that a domain is registered, hosted,
deployed, or secured.

## Proposed domain topology

| Host | Proposed role | Current status |
|---|---|---|
| `formyjob.my.id` | Static public website | Selected; DNS ownership, registrar control, hosting, TLS, and public availability unverified |
| `app.formyjob.my.id` | Proposed authenticated application host | Target only; no deployment or provider configuration |
| `api.formyjob.my.id` | Proposed API host | Target only; M-14 and API deployment/TLS remain pending |

This R03C.5 package addresses the static website only. It does not authorize Android/API
deployment or changes to the existing JWT or authentication contracts.

## Hosting architecture

The existing gate documents selected GitHub Pages for static hosting, but the provider settings,
repository target, custom-domain configuration, and public certificate are not verified.

A future authorized cutover could use:

1. A reviewed static release artifact from an explicitly approved source.
2. GitHub Pages or an equivalent provider with a verified custom-domain configuration.
3. HTTPS serving through a provider-managed or verified certificate.
4. A separate verified API host if and when API deployment is authorized.
5. Independent monitoring and rollback records for the static site.

No provider configuration or repository synchronization is performed by R03C.5.

## DNS requirements

Before cutover, documentary evidence must establish:

- Registrar or DNS account ownership.
- Authorization by the owner for the chosen DNS account.
- The selected apex and any future subdomain records.
- GitHub Pages or other hosting verification records.
- CNAME or A/AAAA record values supplied by the verified provider.
- TTL and expected propagation behavior.
- A rollback record containing prior DNS values.
- No conflicting records for the canonical host.

Read-only DNS checks performed earlier may show server failures or stale results. They do not prove
registrar control or public readiness.

## TLS requirements

Before public use:

- Issue or verify a certificate for `formyjob.my.id`.
- Verify HTTPS in a real public network.
- Confirm HTTP-to-HTTPS redirection.
- Confirm the canonical host does not redirect unpredictably.
- Confirm mixed-content and asset URLs are HTTPS or relative.
- Record certificate issuer, expiration, and verification date.
- Do not claim TLS PASS from localhost or provider registration alone.

## Deployment dependencies

All of the following must be resolved in an explicitly authorized future release phase:

- Approved release source and immutable artifact inventory.
- Closed M-03 rights/provenance and trademark clearance.
- Explicit M-18 publication authorization.
- Owner-approved domain and provider selections.
- Verified DNS ownership and provider configuration.
- Verified TLS and canonical host.
- Post-deployment smoke tests and rollback evidence.
- Updated public metadata only after host verification.
- Security review of public files and no credential exposure.

## Pre-cutover sequence

1. Review and approve the release package.
2. Verify source, copy, asset, rights, and publication approvals.
3. Verify registrar/DNS ownership and provider settings.
4. Configure hosting and HTTPS in the approved environment.
5. Deploy a reviewed artifact to the target.
6. Execute public-network smoke and rollback tests.
7. Record the actual provider, host, certificate, and evidence.

This sequence does not authorize DNS or cutover and does not start R03C.6.

## Rollback considerations

- Retain the existing protected website and release-mirror baselines unchanged.
- Retain the verified pre-implementation backup archive identified in R03C.3/R03C.4 evidence.
- If a cutover is later approved, preserve the prior public artifact and DNS values.
- Restore or roll back with a provider-supported, reviewed procedure.
- Do not use destructive Git reset/checkout operations or force-push.
- Do not roll DNS without a tested prior value and owner-approved rollback window.
- Preserve publication history and evidence even after rollback.

## Owner decisions required

- Confirm or revise the root-domain topology.
- Approve the hosting provider and repository/organization control.
- Approve the static-site cutover and publication scope.
- Provide rights/trademark evidence required for M-03/D7.
