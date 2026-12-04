# Phase 02D.5-A.14 — Free Cloud Deployment Report

**Date:** 2026-12-03  
**Final verdict: BLOCKED**

No provider account or resource was created. Safe local staging preparation was implemented, but
the cloud deployment, backup requirement, live OTP, physical E2E, and four-role workflow remain
unverified or blocked by owner-only actions and free-tier constraints.

## 1. Initial repository audit

Reviewed implementation status, development roadmap, decision log, prior staging/readiness reports,
backend settings and database session creation, Alembic migrations, health/authentication/
registration routes, OTP email sender, Android API build configuration, and the previous direct
device report.

Audit findings:

- The backend uses FastAPI, SQLAlchemy 2.x, psycopg 3, Pydantic settings, and Alembic. `/health/live`
  is process-only; `/health/ready` executes `SELECT 1` through the configured database session.
- Registration and invitation OTP challenges already have purpose-bound HMAC verifiers, expiry,
  attempt limits, resend cooldowns, and invitation grants. Email transport is a synchronous sender
  abstraction; before this change it supported SMTP only.
- An invitation-acceptance OTP was sent with purpose `INVITATION_ACCEPTANCE`, but the SMTP sender
  accepted only `REGISTRATION`. The official invitation OTP flow therefore failed at delivery.
- Staging Android URLs are already supplied at Gradle build time. The developer-only
  `android/local.properties` currently contains a LAN URL; it was not changed or used to produce a
  staging artifact.
- Existing migration revisions use PostgreSQL features including UUID, JSONB, and partial indexes.
  No extension-creation statement was found. The source Alembic head is
  `c3e4f5a6b7c8`; this does not prove a remote database is at that revision.
- The project has no configured Resend key, verified sending domain, Supabase project, Render
  service, staging database URL, or staging credentials.

## 2. Candidate architecture and compatibility

The owner's proposed **Render Free + Supabase Free + Resend Free** combination is technically
plausible for a test-only staging environment, subject to owner-controlled setup and the blockers
below. This report does not treat the candidates as authorization to create accounts or resources.

| Component | Compatibility and verified limitations |
|---|---|
| Render Free / FastAPI | Supports Python web services, managed TLS, environment secrets, secret files, and health checks. The service must bind to `0.0.0.0:$PORT`. A free service sleeps after 15 minutes idle, takes about a minute to wake, has 750 workspace instance-hours/month and an ephemeral filesystem, and may be suspended for high external-database traffic or usage limits. Its regional outbound IP ranges are shared by all services in that region. Free blocks outbound SMTP on 25/465/587; HTTPS API calls to Resend avoid that restriction. |
| Supabase Free / PostgreSQL | PostgreSQL, psycopg, SQLAlchemy, and Alembic are protocol-compatible. Supabase recommends the shared session pooler for persistent IPv4-only backends; the direct endpoint is IPv6 by default. SSL enforcement and project-level IP network restrictions are documented. The network-restrictions page does not state a Free-plan exclusion, but availability and enforcement in an actual Free project remain unverified. A public endpoint with an IP allowlist is **not private networking**. Allowing Render's shared regional CIDRs does not identify this particular service; the unique database password must remain in Render's backend secret store. Free includes 500 MB database quota and 5 GB egress, can pause after one week of inactivity, and does not provide automatic backups or downloadable managed backups. |
| Resend Free / OTP | The REST API uses HTTPS. A verified sender domain and API key are required. The Free plan allows 100 emails/day and 3,000/month, with a 10 request/second account rate limit. Quota exhaustion stops sends; no automatic retry or paid upgrade is configured. A sending-only key can be restricted to the verified domain. |

Supabase's documented network restrictions apply to Postgres and its pooler, but not its HTTPS APIs.
The eventual Supabase project must have SSL enforcement enabled and its database/pooler restricted
to the Render service's currently assigned regional outbound CIDRs. Render's list is shared and
must be rechecked when its documented ranges change. Do not describe this arrangement as a private
network or a service-specific network identity.

Android is a native Java/XML client, so browser CORS restrictions do not apply. No wildcard CORS
policy was added. The application must continue to call only the public FastAPI HTTPS endpoint.

Official provider references checked on 2026-12-03:

- [Render free limitations](https://render.com/docs/free)
- [Render web services and public binding](https://render.com/docs/web-services)
- [Render outbound IP ranges](https://render.com/docs/outbound-ip-addresses)
- [Render environment variables and secret files](https://render.com/docs/configure-environment-variables)
- [Supabase database network restrictions](https://supabase.com/docs/guides/platform/network-restrictions)
- [Supabase PostgreSQL connection methods and IP versions](https://supabase.com/docs/guides/database/connecting-to-postgres)
- [Supabase SSL enforcement and verification modes](https://supabase.com/docs/guides/platform/ssl-enforcement)
- [Supabase free-plan limits](https://supabase.com/pricing)
- [Supabase database backups](https://supabase.com/docs/guides/platform/backups)
- [Resend send-email API](https://resend.com/docs/api-reference/emails/send-email)
- [Resend free quotas](https://resend.com/docs/knowledge-base/account-quotas-and-limits)
- [Resend domain verification](https://resend.com/docs/add-a-domain)
- [Resend API key permissions](https://resend.com/docs/create-an-api-key)

## 3. Free-tier backup blocker and documented workflow

Supabase Free has no automatic backups or downloadable managed backups. Supabase documents
`pg_dump` exports as a user-managed alternative. An encrypted off-site backup would need to:

1. Run `pg_dump` against the staging database over verified TLS using the approved session/direct
   connection method.
2. Encrypt the dump with an age recipient public key before it leaves the protected backup
   workspace.
3. Upload only the encrypted artifact to an owner-controlled private object-storage destination.
4. Verify the uploaded artifact checksum and retain the agreed number of dated copies.
5. Periodically decrypt and restore into a separate disposable test database, never over the
   staging database.

This workflow is **documented as a design, not implemented or executed**. The database password
must exist only in backend secret configuration. Render Free has no one-off jobs, shell access, or
persistent local disk for a reliable scheduled export. Running `pg_dump` from an operator machine
or a separate CI/backup runner would place a PostgreSQL credential outside the backend secret
configuration; that is not authorized. No off-site storage account or backup runner is selected.
Therefore the encrypted off-site backup requirement is currently **BLOCKED**. Do not treat a
manual snapshot, local dump, or untested procedure as a backup.

## 4. Files created and modified

Created:

- `backend/.env.staging.example` — placeholder-only staging variables; it contains no usable
  credentials.
- `backend/tests/unit/test_email.py` — mocked Resend transport and OTP-purpose regression tests.
- This report.

Modified:

- `backend/app/core/config.py` — hides the database URL in object representations; staging and
  production require `sslmode=verify-full`, an existing CA certificate, sufficiently long JWT
  and OTP secrets, and a complete selected email-provider configuration.
- `backend/app/services/email.py` — adds a fixed-host, HTTPS-only Resend sender, rejects redirects,
  keeps provider errors generic, and supports both registration and invitation-acceptance OTP
  purposes for SMTP and Resend.
- `backend/tests/unit/test_config.py` — tests verified TLS, required Resend settings, and secret
  redaction.
- `backend/.env.example` and `backend/README.md` — document provider configuration and staging
  safeguards.
- `android/app/build.gradle.kts` — adds an opt-in staging build guard that requires an HTTPS DNS
  hostname, rejects IP and local endpoints, and disables cleartext traffic for that staging debug
  build. Existing local debug behavior and release URL configuration are preserved.
- `docs/IMPLEMENTATION_STATUS.md`, `docs/DEVELOPMENT_ROADMAP.md`, and `docs/DECISION_LOG.md` —
  record A.14 preparation, current blockers, and the non-binding provider-candidate status.

No API contract, database schema, migration, authentication policy, token handling, business rule,
or synchronization behavior was changed. No provider account, resource, secret, domain, or user
account was created.

## 5. Security configuration

- Staging/production settings fail closed without 32-character JWT and OTP-verifier secrets.
- The database URL is excluded from `Settings` representations. Staging/production additionally
  require `sslmode=verify-full` and a CA certificate file that exists at startup.
- Resend credentials are excluded from settings representations and are used only in the backend.
  Requests go to the fixed `https://api.resend.com/emails` endpoint; redirects are rejected, and
  provider response bodies, API keys, and OTP values are not included in sender error messages.
- `.env.staging.example` contains placeholders only. Real values belong only in the Render secret
  configuration; the database URL must never enter Android configuration.
- `tuntasStagingBuild=true` prevents staging debug builds from using HTTP, IP literals, loopback,
  `.local`, or `.internal` hosts, and sets `usesCleartextTraffic=false`. A staging URL was not
  available, so no staging APK was built.
- OTP expiry, purpose separation, rate/attempt controls, and grant semantics were not weakened.
- Render's proxy-to-client IP behavior has not been verified. The current source trusts
  `X-Forwarded-For` only when the immediate peer is explicitly listed in `TRUSTED_PROXY_IPS`;
  that variable is blank in the staging template. Do not trust all proxies or deploy the OTP
  routes until the correct Render proxy peer addresses/trust configuration are established and
  rate-limit behavior is verified.

## 6. Database and migration status

Supabase PostgreSQL is compatible at the driver/SQL-dialect level. Runtime should use the Supabase
shared session pooler over IPv4, a small SQLAlchemy pool, and certificate-verified TLS. The direct
database endpoint is IPv6-only on Free by default; the IPv4 add-on is paid and is not assumed.

No Supabase project exists in this workspace, and no database URL/password was available. No
connection, Alembic upgrade/downgrade, integration test, or database write was attempted. The
Windows PostgreSQL database was not contacted or modified. The test Docker daemon was unavailable
(`dockerDesktopLinuxEngine` pipe not found), so the isolated PostgreSQL integration suite and
migration round-trip could not run. `alembic heads` passed as a source-only check and reported
`c3e4f5a6b7c8 (head)`; it is not remote migration evidence.

## 7. Backend deployment and health status

**Not deployed.** There is no Render account/service, Supabase project, environment secret, service
URL, or verified database network policy in this environment. No deployment command was run.

Prepared Render settings:

- Root directory: `backend`
- Build command: `pip install .`
- Start command: `python -m uvicorn app.main:app --host 0.0.0.0 --port $PORT`
- Health check: `/api/v1/health/ready`
- Environment: `APP_ENV=staging`

`/health/live` and `/health/ready` were not queried on a deployed service. A local ready check was
not run because application database credentials are absent.

## 8. OTP delivery status

Resend HTTPS sending is implemented and unit-tested with a mocked transport only. No request was
sent to Resend and no OTP was generated or delivered. The owner must verify a sending domain and
create a sending-only API key restricted to that domain. Do not place that key in Android, source,
reports, or chat.

## 9. Android staging APK identity and SHA-256

**No A.14 staging APK was built**, so no staging APK package identity, size, timestamp, or SHA-256
is available. A prior local-configuration debug APK in the A.13 report has SHA-256
`692DAD46D5AE0559E433ADFCADE373A9B1A488153D3B47149ABDCCB229860B7C`; it is not a staging
artifact and was not rebuilt or installed during A.14.

The staging build command, once a real Render HTTPS hostname exists, is:

```powershell
.\gradlew.bat :app:assembleDebug --no-configuration-cache --console=plain `
  -PtuntasStagingBuild=true `
  -PTUNTAS_API_BASE_URL=https://<render-service>.onrender.com/api/v1/
```

No emulator, harness, ADB install, or physical-device action was performed in this phase.

## 10. Four-role test results

`OWNER`, `MANAGER`, `SPV`, and `STAFF` are workspace organization positions, not global roles.
No test account or invitation was created.

| Role / check | Result |
|---|---|
| OWNER registration, workspace creation, authorization | BLOCKED — no staging API/database or verified OTP delivery |
| MANAGER invitation, acceptance, authorization | BLOCKED — same |
| SPV invitation, acceptance, authorization | BLOCKED — same |
| STAFF invitation, acceptance, authorization | BLOCKED — same |
| Workspace isolation and allowed/denied action matrix | NOT TESTED |
| Business CRUD for each position | NOT TESTED |

No permissions were inferred from UI/source existence and no fake account data was used.

## 11. Physical-device test results

No new physical-device installation or workflow test was performed. Prior A.13 evidence verifies
the normal APK installation and display of Login and Registration screens only. Login, OTP,
dashboard, workspace selection, Matter/Task/FollowUp CRUD, personnel permissions, profile/logout,
offline outbox, and sync remain unverified against staging.

## 12. Network-independence results

**NOT TESTED.** The API has no public Render URL. No phone request was made over Wi-Fi or cellular.
Laptop-local health checks do not prove network-independent access.

## 13. Defects and corrections

- Fixed invitation OTP email rejection: the sender now accepts the existing
  `INVITATION_ACCEPTANCE` purpose in addition to `REGISTRATION`; purpose-specific subjects remain
  distinct. Regression tests cover both.
- Added fail-fast staging TLS/certificate and Resend configuration checks.
- Added Android staging URL validation and cleartext disablement.
- No live provider, database, network, or physical-device defect was reproduced. Resend delivery
  and Supabase migration compatibility remain unverified.

## 14. Test evidence

| Check | Result |
|---|---|
| Backend unit tests | **32 passed**, 1 existing Starlette/httpx deprecation warning |
| Python compile check | **Passed** (`compileall -q app tests`) |
| Alembic source heads | **Passed**; `c3e4f5a6b7c8 (head)`; no database connection |
| Android JVM tests | **33 passed**, 0 failures/errors/skips; `:app:testDebugUnitTest --rerun-tasks` |
| Staging Gradle URL guard | **Passed**; rejected HTTP LAN URL, HTTPS loopback IP, and `.local` hostname; accepted HTTPS DNS hostname |
| Staging cleartext setting | **Passed**; processed staging manifest has `usesCleartextTraffic="false"` |
| PostgreSQL integration and migration up/down | **BLOCKED**; Docker daemon unavailable; no database used |
| Render/Supabase health, DB SSL/network ACL, Resend email | **NOT TESTED**; no account or service |
| Android staging build/install and physical workflow | **NOT TESTED**; no service hostname/authorized deployment |
| Four-role and cross-network E2E | **NOT TESTED** |

The JVM suite did not use an emulator or instrumentation.

## 15. Remaining blockers and exact owner actions

1. **Authorize provider account/resource setup explicitly.** Create the free accounts/projects
   yourself or authorize a later provisioning step; this phase created none. Do not add a payment
   method or upgrade.
2. In Supabase, create an isolated **test-data-only** Free project. Confirm database network
   restrictions are available on that Free project; enable SSL enforcement; obtain the CA
   certificate and use the IPv4 shared session-pooler connection. After a Render service exists,
   restrict Postgres and pooler ingress to the service's current regional outbound CIDRs. This
   remains a public, CIDR-allowlisted endpoint, not a private network.
3. In Resend, verify a domain/subdomain you control by adding its DNS records, then create a
   sending-only API key restricted to that domain. Enter the key only in Render's secret settings.
4. **Resolve the backup requirement before deploying:** Supabase Free has no managed backup.
   The proposed `pg_dump` → age encryption → private off-site object storage → checksum/restore
   workflow needs a reliable runner. Render Free has no scheduled one-off jobs or durable disk,
   and running a dump externally would place a PostgreSQL credential outside backend secret
   configuration. Select a compatible database with included backups or explicitly approve a
   compliant backup-runner/credential boundary; do not silently bypass the current rule.
5. Verify Render's actual proxy/client-IP forwarding and configure trusted proxy peers for
   `TRUSTED_PROXY_IPS`. Do not deploy OTP routes with guessed proxy addresses or trust-all
   forwarding.
6. Only after these prerequisites are satisfied: place all secrets/CA file in Render's secret
   configuration, deploy and verify `/api/v1/health/ready`, perform a staging-only migration,
   build the normal debug APK with the real HTTPS URL, then execute the authorized physical and
   four-role E2E matrix.

**Project status remains Phase 02D.5 IN PROGRESS / BLOCKED — NOT COMPLETE.** No later phase was
opened.
