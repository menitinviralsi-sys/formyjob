# Domain and Deployment Final Plan

## Final infrastructure disposition

**NOT VERIFIED — NO LIVE INFRASTRUCTURE CHANGE**

## Topology

| Host | Planned role | Final status |
|---|---|---|
| `formyjob.my.id` | Root/canonical domain | Proposed; ownership unverified |
| `app.formyjob.my.id` | Static landing-page host | Proposed; hosting/DNS/TLS unverified |
| `api.formyjob.my.id` | FastAPI API host | Proposed; provider/DNS/TLS/health/CORS unverified |

## Domain and DNS

Only the owner or authorized registrar/DNS administrator may verify ownership and apply
provider-issued records. R03C8 defines no A, AAAA, CNAME, TXT, MX, SPF, DKIM or DMARC value.

## Hosting

- static host: GitHub Pages or an approved equivalent;
- backend: existing FastAPI source candidate, documented for Render as the proposed provider;
- repository/revision: exact commit and immutable artifact must be approved;
- no public mirror synchronization or deployment occurs here.

## TLS

Require valid certificates for both public hostnames, HTTPS-only behavior, canonical redirects,
current chain/expiry and verified renewal ownership.

## Supabase

Preserve PostgreSQL as the authoritative shared-data source. Before deployment, the authorized
database owner must verify project identity, pooler path, TLS CA, migration/head state, encrypted
backup and isolated restore. No migration is authorized by R03C8.

## Resend

Verify the sender domain with DNS, align SPF/DKIM/DMARC, store a restricted sending key only in
provider secret storage and perform controlled tests. Live OTP/email delivery is excluded.

## Android

- preserve the existing TUNTAS application identity and Room compatibility;
- preserve JWT issuer `TUNTAS` and audience `tuntas-api`;
- preserve existing staging API configuration;
- switch Android API configuration only after the API host, HTTPS, health and real authenticated
  request pass;
- R04 package migration remains separately authorized.

## Rollback

Preserve prior static artifacts and DNS values. Stop cutover on mismatch; restore the prior artifact,
DNS values and provider target; reverify HTTPS; preserve failed evidence; do not force-push or
rewrite history.
