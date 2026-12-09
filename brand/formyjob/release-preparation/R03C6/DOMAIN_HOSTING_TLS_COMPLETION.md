# R03C6 — Domain, Hosting, DNS and TLS Completion

## Status

**BLOCKED — NOT VERIFIED**

R03C6 performs no provider access and makes no DNS or TLS claim. Existing staging API
configuration remains unchanged.

## Host register

| Host | Intended role | Domain evidence | DNS | Hosting | TLS | API/CORS/health evidence | Status |
|---|---|---|---|---|---|---|---|
| `formyjob.my.id` | Root brand domain | Ownership not verified | Not verified | Not verified | Not verified | Not applicable | **BLOCKED** |
| `app.formyjob.my.id` | Static landing page | Root ownership and subdomain control not verified | Not verified | No authorized provider account verified | No public certificate evidence | Static host only | **BLOCKED** |
| `api.formyjob.my.id` | FastAPI backend | Root ownership and subdomain control not verified | Not verified | No Render/custom-domain service verified | No public certificate evidence | Health and CORS unavailable | **BLOCKED** |

## Existing backend requirements

The existing source contract requires:

- FastAPI entry point `app.main:app`;
- `/api/v1` base prefix;
- `/api/v1/health/live`;
- `/api/v1/health/ready`;
- PostgreSQL authoritative shared data;
- existing JWT issuer `TUNTAS` and audience `tuntas-api`;
- HTTPS for staging and release API targets;
- `--no-proxy-headers` for Uvicorn in the documented provider path.

These are source-contract observations, not live deployment evidence.

## CORS and health prerequisites

Before custom API HTTPS activation:

1. Verify the deployed API origin allowlist.
2. Confirm browser CORS permits only approved application origins.
3. Verify `/api/v1/health/live` over public HTTPS.
4. Verify `/api/v1/health/ready` performs the intended database readiness check.
5. Verify no secret or private database value appears in health responses or logs.
6. Record deployment revision and provider region.

## External verification procedure

Owner/operator authorization is required before:

- registrar or DNS provider login;
- provider dashboard access;
- custom-domain configuration;
- TLS issuance;
- hosting service creation;
- deployment or cutover;
- DNS record capture or mutation;
- CORS or health endpoint validation.

The following checks remain unavailable until that authorization is supplied:

- registrar ownership;
- active DNS record values;
- hosting provider status;
- frontend deployment revision;
- backend deployment revision;
- certificate subject, issuer, validity, and chain;
- public API health and CORS;
- public availability.

## Android preservation rule

Do not switch Android production API configuration to
`https://api.formyjob.my.id/api/v1/` until:

- `api.formyjob.my.id` is DNS-verified;
- HTTPS and certificate verification pass;
- public health endpoints pass;
- CORS and real API requests pass;
- the existing staging API configuration is separately superseded by owner authorization.
