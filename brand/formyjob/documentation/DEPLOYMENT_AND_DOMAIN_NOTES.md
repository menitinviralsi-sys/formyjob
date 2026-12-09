# FormyJob Deployment and Domain Notes

**Status:** INTERNAL PLANNING — HOSTING/DOMAIN DECISIONS PENDING (2026-12-05)  
**Phase:** R03B-DOCS — Documentation Rebranding Preparation and Closure  
**Scope:** proposed topology and verification requirements only. No DNS, hosting, TLS, Render,
Supabase, Resend, GitHub, or deployment setting was changed. M-13 approves only the static landing
page scope; it does not authorize DNS, hosting, TLS, or publication.

## 1. Purpose

This document describes the intended FormyJob domain and deployment layout so that later branding
and infrastructure work has a clear target. It separates:

- domain registration;
- DNS records;
- hosting/service configuration;
- TLS/HTTPS certificates;
- backend deployment;
- frontend deployment;
- email sender-domain configuration.

These concerns are independent. A registered domain does not prove DNS is configured; DNS does not
prove a service is hosted; hosting does not prove TLS is valid; and a valid certificate does not
prove the application is deployed or healthy.

## 2. Verified versus planned state

| Item | Current evidence | Status |
|---|---|---|
| Root domain `formyjob.my.id` | Named as the proposed primary domain in R02/R02.1 | **PENDING (M-12) — ownership and DNS not verified** |
| Web target `app.formyjob.my.id` | Named as the proposed web target; M-13 approves static landing-page scope only | **SCOPE APPROVED — STATIC ONLY (M-13); hosting/TLS not verified (M-12/M-14)** |
| API target `api.formyjob.my.id` | Named as the proposed API target | **PENDING (M-14) — no Render custom domain or TLS verified** |
| Existing landing page | `website/` source exists; publication is documented as not independently verified | **NOT VERIFIED LIVE** |
| Existing application repository remote | Documented as `menitinviralsi-sys/tuntas`; remote tree state is a separate migration concern | **NOT RE-VERIFIED IN R03B-DOCS** |
| Render service | Deployment documentation describes a proposed service; no live service/health evidence from this workspace | **NOT VERIFIED — M-14 pending** |
| Supabase project | Owner-reported; no connection, TLS, CA, pooler, or migration check in R03B-DOCS | **NOT VERIFIED — M-15 pending** |
| Resend sender domain | Deployment documentation records pending verification | **NOT VERIFIED — M-16 pending** |
| Backend API prefix | `/api/v1` in existing source | **VERIFIED SOURCE CONTRACT** |
| Backend health paths | `/api/v1/health/live`, `/api/v1/health/ready` in existing source | **VERIFIED SOURCE CONTRACT** |

Do not convert a “proposed” or “not verified” row to “live” without captured provider and HTTP
evidence.

## 3. Proposed domain topology

| Purpose | Hostname | Intended function | Current status |
|---|---|---|---|
| Primary brand/root | `formyjob.my.id` | Canonical brand identity; may redirect to the static landing page | PENDING (M-12) |
| Web target | `app.formyjob.my.id` | Public static landing page entry point | SCOPE APPROVED — STATIC ONLY (M-13); hosting/TLS pending |
| API | `api.formyjob.my.id` | FastAPI backend and `/api/v1` routes | PENDING (M-14) |

The `app` and `api` labels are subdomains of `formyjob.my.id`. They are not separate domain
purchases. The owner must control the root domain and its DNS zone before either subdomain can be
configured (M-12).

### 3.1 What the web target is — and is not

The repository currently contains a static landing page under `website/` and a release mirror under
`github-pages-release/`. It does **not** contain a verified authenticated web application.

The owner approved the web scope on 2026-12-05 as **static landing page only** (M-13). This approves
the scope, not a host, DNS record, certificate, or publication date.

Therefore:

- `app.formyjob.my.id` may eventually host the approved static landing page;
- the existing static landing page can be published independently after M-12/M-14 approval;
- publishing the landing page does not create a web application;
- no authenticated web application is approved;
- no login, account, or API behavior should be claimed for the web target until a real client is
  implemented and tested in a separate approved phase.

## 4. DNS requirements

DNS changes are **PENDING** (M-12). The owner or DNS administrator must:

1. Confirm ownership and registrar access for `formyjob.my.id`.
2. Create the records required by the selected web and API hosts.
3. Use the record types and values mandated by those providers; do not guess.
4. Keep TTLs short enough for a controlled cutover and rollback.
5. Verify resolution from more than one network and resolver.
6. Confirm that both subdomains resolve to the intended targets, not to a parked page or an
   unrelated service.
7. Preserve existing records until the new targets pass verification.
8. Remove temporary verification records only after the provider confirms the domain.

The exact A, AAAA, CNAME, TXT, MX, SPF, DKIM, and DMARC values are provider-specific and are not
invented in this document. DNS records are not source code and must not contain credentials.

### 4.1 DNS verification examples

After the owner configures records, verification should use ordinary resolver tools, for example:

```powershell
Resolve-DnsName app.formyjob.my.id
Resolve-DnsName api.formyjob.my.id
```

The actual output must be captured. A successful command that returns an unexpected address is a
failure, not proof of configuration.

## 5. Hosting requirements

### 5.1 Web hosting

- A static host or approved web host capable of serving the approved `index.html` and assets.
- HTTPS enabled with a valid certificate for `app.formyjob.my.id`.
- No backend secrets, database URLs, API keys, or private configuration in the web root.
- Correct cache and content-type behavior for HTML, CSS, JavaScript, SVG, and PNG assets.
- A documented publish path and rollback copy of the previous release.

### 5.2 API hosting

API hosting and TLS are **PENDING** (M-14).

- The existing backend runtime is FastAPI under `backend/`.
- Render is the documented candidate host, but no live service is verified.
- The backend package remains `app`; the entry point remains `app.main:app`.
- The API prefix remains `/api/v1`.
- Health checks use `/api/v1/health/ready`.
- The service must receive PostgreSQL connectivity and all required secrets through provider secret
  storage, never through the repository.
- The public API host must use HTTPS.
- The documented start command must disable Uvicorn proxy-header rewriting with
  `--no-proxy-headers`; client IP trust must be verified against the actual edge path.

If Render is used, the proposed service settings are:

| Setting | Proposed value |
|---|---|
| Service name | `formyjob-api-staging` (requires M-14/M-17 approval) |
| Root directory | `backend` |
| Build command | `pip install .` |
| Start command | `python -m uvicorn app.main:app --host 0.0.0.0 --port $PORT --no-proxy-headers` |
| Health check path | `/api/v1/health/ready` |
| Environment | `APP_ENV=staging` |
| Region | Owner-selected free region, subject to latency review |
| Persistent disk | None on Render Free; filesystem is ephemeral |

These are documentation targets, not evidence that a service exists.

## 6. TLS and HTTPS requirements

- `app.formyjob.my.id` must present a certificate valid for that hostname.
- `api.formyjob.my.id` must present a certificate valid for that hostname.
- Certificate issuance and renewal must be owned by the hosting provider or an approved
  certificate-management process.
- HTTP should redirect to HTTPS, or be disabled where the host supports it.
- Android staging and release builds must use HTTPS; release builds must not allow cleartext.
- API clients must validate the certificate chain; staging database TLS must use the approved CA
  and `sslmode=verify-full`.
- A browser warning, an expired certificate, or a hostname mismatch is a failed cutover.

TLS configuration is provider-owned. No certificate, private key, or CA private material belongs in
this repository.

## 7. Component responsibilities

| Component | Responsibility | Must not do |
|---|---|---|
| Static web host | Serve approved public HTML/CSS/JS/assets over HTTPS | Hold API secrets or database credentials |
| Android client | Local UI and Room cache; call the API over HTTPS | Connect directly to PostgreSQL or store server secrets |
| FastAPI backend | Authentication, authorization, business rules, synchronization, health | Trust Android-side authorization or bypass database checks |
| Render | Run the backend process and route the API hostname | Be treated as a durable filesystem or automatic backup |
| Supabase/PostgreSQL | Authoritative shared data, identity, permissions, revisions | Be renamed or re-schema’d for branding |
| Resend | Deliver email through the approved HTTPS sender | Be used for live OTP before domain verification |
| DNS provider | Resolve the public names to the approved hosts | Be assumed configured from a domain name alone |
| GitHub | Source and release automation | Be treated as a secret store unless the specific secret feature is approved |

## 8. Supabase responsibilities and constraints

- PostgreSQL remains the server database; the schema and Alembic history must not change for
  branding.
- Supabase Free has no automatic managed backups. The separate encrypted backup design remains a
  mandatory gate before relying on the database for data that must be preserved.
- Database TLS must be verified with the approved CA and `sslmode=verify-full`.
- The session pooler may be required for IPv4 connectivity; this is not verified in R03B-DOCS.
- Database credentials and CA material belong only in provider secret storage.
- Changing the Supabase project display name is optional and separate from the database identity
  (M-17 pending).
- Backup, isolated restore, and any remote migration remain gated by M-15.
- No Supabase project, table, row, credential, or setting was changed in this phase.

## 9. Render responsibilities and constraints

- Render Free may sleep after idle time, has an ephemeral filesystem, and does not provide durable
  local disk or a general shell.
- It is not a backup mechanism.
- A custom domain must be added and verified in Render before `api.formyjob.my.id` can be claimed
  (M-12/M-14 pending).
- TLS for the custom domain must be issued and verified by Render.
- The service must be deployed from the correct repository, branch, and `backend` root.
- The remote Git tree must contain `backend/app/` before deployment; a working local directory does
  not compensate for an incomplete commit.
- Client-IP behavior must be verified through the real public request path; local tests are not
  sufficient.
- No Render service, environment variable, secret, custom domain, or deployment was changed in this
  phase.

## 10. Resend responsibilities and constraints

Email sender domain, provider, and delivery are **PENDING** (M-16).

- The FormyJob sender domain must be added to Resend and verified through the required DNS records.
- A sending-only API key restricted to the verified domain should be used.
- The sender address must match the verified domain.
- SPF, DKIM, and DMARC alignment must be checked before production email.
- Live OTP delivery must not be enabled until the sender domain and controlled test mailbox are
  verified.
- The Resend HTTPS endpoint remains `https://api.resend.com/emails`; branding does not change it.
- OTP purpose separation and verification behavior must remain unchanged.
- No email, domain, API key, or Resend setting was changed in this phase.

## 11. Required verification before production cutover

The following gates must pass in order. A later gate does not excuse skipping an earlier one.

### 11.1 Source and repository gates

- [ ] Owner-approved rebranding scope and phase order.
- [ ] Remote Git tree contains the canonical source, including `backend/app/` and `android/app/`.
- [ ] No secret, `.env`, keystore, private certificate, database dump, or generated artifact is
      tracked.
- [ ] The proposed documentation changes are reviewed separately from source changes.

### 11.2 Database and backup gates

- [ ] Supabase project identity, pooler host, and CA are confirmed.
- [ ] TLS verification succeeds with the approved CA and `sslmode=verify-full`.
- [ ] A real encrypted backup is created, uploaded, checksum-verified, and restored into an isolated
      database.
- [ ] The starting Alembic revision is recorded.
- [ ] A remote migration is explicitly approved and `current == heads` afterward.
- [ ] Existing data and authorization records are verified as intact.

### 11.3 API and hosting gates

- [ ] Render service builds from the correct commit and root directory.
- [ ] `/api/v1/health/live` returns the expected alive response over HTTPS.
- [ ] `/api/v1/health/ready` performs a successful database check.
- [ ] OpenAPI exposes the expected routes and metadata.
- [ ] Authentication, workspace authorization, and a real API request succeed.
- [ ] Client-IP resolution ignores forged `X-Forwarded-For` and uses the trusted edge value.
- [ ] No secret appears in logs, responses, or build output.

### 11.4 Domain and TLS gates

- [ ] `formyjob.my.id` ownership is confirmed.
- [ ] `app.formyjob.my.id` resolves to the approved web host.
- [ ] `api.formyjob.my.id` resolves to the approved API host.
- [ ] Both hostnames present valid, non-expired certificates with the correct names.
- [ ] HTTPS is enforced.
- [ ] Existing service URLs remain available until the new ones pass.

### 11.5 Web and Android gates

- [ ] Web title, metadata, canonical URL, favicon, and social image match the approved brand.
- [ ] Web has no secrets and no false “live” claims.
- [ ] Android staging build targets `https://api.formyjob.my.id/api/v1/`.
- [ ] Cleartext is disabled outside approved debug/test exceptions.
- [ ] Android authenticates and performs a real request over HTTPS.
- [ ] A clean install and a separate-installation test are recorded.
- [ ] Offline/online synchronization and conflict behavior are tested.

### 11.6 Email gates

- [ ] Resend domain is verified.
- [ ] Sender-only key is stored in provider secret storage.
- [ ] Controlled test message is delivered.
- [ ] OTP values are not logged or exposed.
- [ ] Registration and invitation flows are tested without sending live OTP to unintended users.

## 12. Rollback considerations

| Area | Rollback approach | Do not |
|---|---|---|
| Source | Revert the specific rebranding commit through normal review | Force-push or rewrite unrelated history |
| Web | Restore the previous static release | Delete the old release before the new one passes |
| API | Redeploy the previous backend revision | Run Alembic downgrade for a branding rollback |
| DNS | Restore the previous records and TTLs | Delete the old target before the new one is verified |
| TLS | Keep the previous certificate/host active until the new one is valid | Publish with a certificate warning |
| Android | Keep the old TUNTAS APK and install identity | Clear TUNTAS data or assume automatic transfer |
| Database | Preserve data and credentials; restore only from a verified backup if an approved change fails | Rename or recreate the database for branding |
| Email | Keep the previous verified sender until the new one is tested | Send live OTP through an unverified domain |

The existing deployment documentation remains authoritative for operational procedures:
[`DEPLOYMENT_RUNBOOK.md`](../../../docs/deployment/DEPLOYMENT_RUNBOOK.md) and
[`DEPLOYMENT_READINESS.md`](../../../docs/deployment/DEPLOYMENT_READINESS.md).

## 13. Related documents

- [Product overview](./PRODUCT_OVERVIEW.md)
- [Naming and terminology](./NAMING_AND_TERMINOLOGY.md)
- [Technical compatibility](./TECHNICAL_COMPATIBILITY.md)
- [Owner decision record](./OWNER_DECISION_RECORD.md)
- [Owner approval checklist](./OWNER_APPROVAL_CHECKLIST.md)
- [Tagline options](./TAGLINE_OPTIONS.md)
- [Closure report](../PHASE_R03B_DOCS_CLOSURE_REPORT.md)
- [R02.1 corrected plan](../../../docs/rebranding/PHASE_R02_1_CORRECTED_PLAN.md)
- [Deployment runbook](../../../docs/deployment/DEPLOYMENT_RUNBOOK.md)
- [Deployment readiness](../../../docs/deployment/DEPLOYMENT_READINESS.md)
- [Environment variables](../../../docs/deployment/ENVIRONMENT_VARIABLES.md)
