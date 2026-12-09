# TUNTAS Deployment Runbook

**Last updated:** 2026-12-04  
**Execution status:** local source repair and backup/client-IP preparation only. No cloud resource,
remote database, email domain, or Android staging artifact was created, changed, or deployed by this
task. No live URL was verified.

This runbook describes the manual steps for the proposed free-tier setup and the separate static
landing page. It does not authorize those steps. Obtain explicit owner approval before creating,
changing, or deleting any provider resource, before running a remote migration, and before pushing
the website.

## 1. Current state and evidence boundary

| Component | State used in this runbook | Evidence |
|---|---|---|
| Landing page source | IMPLEMENTED and locally VERIFIED; separate from this repository | 61/61 local checks, axe WCAG A/AA clean |
| Landing page publication | Owner-reported published; NOT INDEPENDENTLY VERIFIED | Separate `menitinviralsi-sys.github.io` repository; no live check was performed by this workspace |
| Backend source | IMPLEMENTED and locally VERIFIED | 155/155 tests on isolated PostgreSQL 19, `compileall` clean, source Alembic head `c3e4f5a6b7c8` |
| Private GitHub application repository | **INCOMPLETE UPLOAD; REPAIR COMMIT PENDING PUSH** | Remote tree tracks 175 files versus 440 in the source package; `.gitignore` `app/` ignored canonical `backend/app/` and `android/app/`. A local repair commit restores the 440-file tree but has not been pushed. |
| Render account | Owner-reported; no Web Service reported | Cannot verify account or service from this workspace |
| Supabase project | Owner-reported healthy | No connection, SSL, network-policy, or migration check was performed from this workspace |
| Resend domain | Owner-reported PENDING | No live email, OTP, or invitation delivery was tested |
| Encrypted off-site backup | PREPARED, NOT EXECUTED | Workflow/scripts and secret checklist exist; no export, upload, checksum verification, decryption, or restore test |
| Client IP resolver | IMPLEMENTED and locally VERIFIED; remote behavior NOT TESTED | Cloudflare `CF-Connecting-IP` resolver, spoof tests, Uvicorn `--no-proxy-headers` probe; no deployed request |
| Android staging artifact | NOT TESTED | No staging service URL exists; no staging APK was built |

“Owner-reported” is not verification. Do not convert any row to VERIFIED without captured command
output, HTTP evidence, or provider-console evidence.

## 2. Guardrails

Before any execution step:

1. Confirm explicit approval for the exact provider, resource, and action.
2. Confirm the free plan only. Do not add a payment method, upgrade a plan, or enable a paid add-on.
3. Do not store secrets in source, documentation, screenshots, issue trackers, or chat.
4. Do not use production data. Staging must use test data only.
5. Do not run a remote migration until the backup gate in section 9 is resolved and approved.
6. Do not deploy OTP routes until trusted-proxy handling is verified.
7. Do not describe the system or website as LIVE before independent HTTP verification.

## 3. Local preflight

From the repository root:

```powershell
Set-Location .\backend
.\.venv\Scripts\python.exe -m pytest tests/unit -ra
.\.venv\Scripts\python.exe -m compileall -q app tests
.\.venv\Scripts\python.exe -m alembic -c alembic.ini heads
```

Expected current source evidence:

- Backend unit tests: 53 passed, 0 failed, one existing Starlette/httpx deprecation warning
- Full backend suite against isolated PostgreSQL 19: 158 passed, 0 failed (migrated schema, not
  `create_all`)
- `compileall`: exit 0
- Alembic source heads: `c3e4f5a6b7c8 (head)`

The integration suite requires an isolated PostgreSQL 19 target at `127.0.0.1:5433`, database
`TUNTAS_TEST`, user `tuntas_test`. A local Docker example is:

```powershell
docker run -d --name tuntas-phase-02e2-pg `
  -e POSTGRES_USER=tuntas_test `
  -e POSTGRES_PASSWORD=tuntas_test_local_only `
  -e POSTGRES_DB=TUNTAS_TEST `
  -p 127.0.0.1:5433:5432 postgres:19-alpine
$env:DATABASE_URL='postgresql+psycopg://tuntas_test:tuntas_test_local_only@127.0.0.1:5433/TUNTAS_TEST'
$env:TUNTAS_TEST_DATABASE_URL=$env:DATABASE_URL
.\.venv\Scripts\python.exe -m alembic -c alembic.ini upgrade head
.\.venv\Scripts\python.exe -m pytest -ra
```

Never point this procedure at a shared, staging, or production database.

For the Android JVM suite:

```powershell
Set-Location .\android
.\gradlew.bat testDebugUnitTest --rerun-tasks --no-daemon --console=plain
```

Expected current evidence: 33 tests, 0 failures, 0 errors, 0 skipped. Do not accept an `UP-TO-DATE`
result as fresh test evidence.

The source Alembic head is **not** proof that any remote database is at that revision.

## 4. Website publication — GitHub Pages

The landing page is published from a **separate public repository**, not from the application
repository:

- Repository: `menitinviralsi-sys/menitinviralsi-sys.github.io`
- URL: <https://menitinviralsi-sys.github.io/>
- Publish root: `index.html` and `assets/` directly at the repository root
- Source package: maintained separately from the application source; it is intentionally excluded
  from this repository

The landing-page publication package, its source, and its upload guide are not part of the
application repository. Do not recreate or re-upload the landing page during an application source
import. If publication changes are required, use the separate package and repository with explicit
approval:

1. Obtain approval to publish or modify the landing page.
2. Clone the website repository to a directory separate from the application repository.
3. Put `index.html` and the complete `assets/` directory directly at the repository root.
4. Preview the copied files with a local static server and repeat the smoke checks.
5. Review the diff; commit only the site files.
6. Push without force to the website repository only.
7. In the website repository, open **Settings → Pages**, choose **Deploy from a branch**, branch
   `main`, folder `/(root)`, and save.
8. Wait for the Pages deployment to succeed.
9. Open the live URL in a fresh browser session and verify:
   - `/` returns the page over HTTPS
   - `/assets/css/styles.css` returns CSS
   - `/assets/js/main.js` returns JavaScript
   - `/assets/favicon.svg` returns SVG
   - `/assets/og-image.png` returns a 1200×630 PNG
   - Navigation, mobile menu, and all in-page links work
   - The console has no errors and mobile width has no horizontal overflow

Do not change the application repository's remote or visibility. Do not copy backend files, `.env`
files, test data, or repository metadata into the website repository.

**Current publication status: owner-reported published; NOT INDEPENDENTLY VERIFIED by this
workspace.** Do not treat the application repository upload as a website deployment.

## 5. Supabase staging database

Owner-reported state: a Supabase project exists and is healthy. This workspace has no project
connection, credential, CA file, or network evidence.

Owner/manual steps:

1. Confirm the project is an isolated, test-data-only Free project.
2. Confirm database SSL enforcement is enabled.
3. Confirm whether database network restrictions are available on the Free plan. Do not assume they
   are available.
4. Obtain the project CA certificate and store it as a Render secret file.
5. Use the shared **session** pooler for Render's IPv4 egress. Record the pooler hostname and the
   `postgres.<PROJECT_REF>` user shape.
6. URL-encode the database password before placing it in `DATABASE_URL`.
7. Set `sslmode=verify-full` and make `sslrootcert` match the actual Render mount path.
8. Only after a Render service exists, restrict database and pooler ingress to that service's current
   regional outbound CIDR ranges if the plan supports it. Recheck the ranges when the provider
   changes them.
9. Do not describe this as private networking. It is a public endpoint with TLS and, at most, an IP
   allowlist shared with other services in the region.
10. Never place the database password in Android, the website, documentation, or this runbook.

The direct Supabase endpoint is IPv6 by default on Free; do not plan around a paid IPv4 add-on.
Supabase Free has a 500 MB database quota, 5 GB egress, and may pause after one week of inactivity.
It does **not** provide automatic backups.

## 6. Resend email

Owner-reported state: the sending domain is still PENDING.

Owner/manual steps:

1. Add the sending domain or subdomain in Resend.
2. Add the required DNS records and wait for verification.
3. Create a sending-only API key restricted to the verified domain.
4. Store the key only in the Render secret configuration.
5. Set `EMAIL_PROVIDER=resend`, `EMAIL_FROM_ADDRESS`, and `RESEND_API_KEY`.
6. Do not send a live OTP until the trusted-proxy gate is resolved.
7. Use a controlled test mailbox; never print or log the OTP.

Resend is called at the fixed HTTPS endpoint `https://api.resend.com/emails`, with a 10-second
timeout and redirects rejected. Free-plan quota exhaustion stops delivery; there is no automatic
retry or paid upgrade. Render Free blocks outbound SMTP on ports 25/465/587, so HTTPS Resend is the
compatible free path.

**Current email status: NOT TESTED.** Domain verification is owner-reported as PENDING. No live
message was sent by this task.

# FormyJob Deployment Runbook

This runbook describes the backend previously identified as TUNTAS. FormyJob is the current
product-facing name. Compatibility identifiers and API contracts remain unchanged in R03B.

The approved proposed domains are `formyjob.my.id`, `app.formyjob.my.id`, and
`api.formyjob.my.id`; they are not assumed configured or verified by this document.

## 7. Render backend service

Owner-reported state: a Render account exists, but no Web Service has been created.

**Repository gate:** do not create the Render service against the current remote tree. The remote
Git tree currently tracks only 175 files and omits `backend/app/`, `android/app/`, and one evidence
README because `.gitignore` contained `app/`. A Render build from that commit installs a package with
no FastAPI application. Push the local repair commit (or an equivalent commit with the corrected
`.gitignore`) and verify that `backend/app/main.py` exists in the remote tree before connecting
Render. A working local directory does not repair a missing Git-tracked file.

Settings to use when explicitly authorized:

| Setting | Value |
|---|---|
| Service name | `tuntas-api-staging` |
| Repository | private application repository, branch `main` |
| Root directory | `backend` |
| Build command | `pip install .` |
| Start command | `python -m uvicorn app.main:app --host 0.0.0.0 --port $PORT --no-proxy-headers` |
| Health check path | `/api/v1/health/ready` |
| Environment | `APP_ENV=staging` |
| Region | Singapore, if the owner confirms it is the nearest free region |
| Python | 3.11 or newer; use the provider's supported runtime and record the exact version |
| Persistent disk | None. Render Free has an ephemeral filesystem. |

Required secret configuration:

- `DATABASE_URL` with verified TLS and the mounted CA path
- `JWT_SECRET_KEY` (at least 32 characters)
- `OTP_VERIFIER_PEPPER` (at least 32 characters)
- `RESEND_API_KEY` and `EMAIL_FROM_ADDRESS` only after the sending domain is verified
- A Render secret file containing the Supabase CA certificate at the path used by
  `DATABASE_URL`
- Pool sizing suitable for Free, for example `DATABASE_POOL_SIZE=2`,
  `DATABASE_MAX_OVERFLOW=0`, `DATABASE_POOL_TIMEOUT=15`
- `CLIENT_IP_SOURCE=cloudflare`, `CLIENT_IP_HEADER=CF-Connecting-IP`,
  `CLIENT_IP_REQUIRE_HEADER=true`
- Leave `TRUSTED_PROXY_IPS` empty unless the actual immediate peer network is independently
  verified

`--no-proxy-headers` is mandatory in the start command. Render sets `FORWARDED_ALLOW_IPS=*` for
Python services. A local Uvicorn probe confirmed that the default proxy-header handling replaces
`request.client` with a caller-supplied `X-Forwarded-For` value, while `--no-proxy-headers` keeps the
socket peer and leaves the `CF-Connecting-IP` header intact for the application resolver.

Use the variable reference in [`ENVIRONMENT_VARIABLES.md`](./ENVIRONMENT_VARIABLES.md). Do not paste
values into this runbook.

After the first deploy, before enabling email:

1. Confirm the deployed commit is the repaired commit, not `64df546`.
2. Confirm `GET /openapi.json` lists the health, authentication, registration, matter, task,
   follow-up, sync, and workspace routes.
3. Confirm `/api/v1/health/live` and `/api/v1/health/ready` answer over HTTPS.
4. Send a request with a forged `X-Forwarded-For` and a real `CF-Connecting-IP`, and confirm the
   application rate-limits by the Cloudflare value. This can be observed through a controlled OTP
   request only after the email gates in section 6 are resolved.

Render Free service behavior to plan for:

- Sleeps after 15 minutes of idle time; the next request has a cold-start delay
- 750 workspace instance-hours per month
- Ephemeral filesystem
- No shell access, scheduled one-off jobs, or durable local disk
- Outbound SMTP ports 25/465/587 are blocked
- Regional outbound IP ranges are shared with other services
- Usage or external-database traffic limits can suspend the service

## 8. Database migration gate

Do not run this section until:

- the Supabase project, project-ref identity, pooler hostname, and TLS settings are confirmed,
- a real encrypted backup has been uploaded and restored into an isolated database (section 9),
- the starting revision has been read from the actual staging database,
- and a remote migration is explicitly approved by the owner.

Read-only inspection commands, using a temporary shell that already contains the owner-controlled
`DATABASE_URL` (never paste the value into a log or this document):

```powershell
Set-Location .\backend
.\.venv\Scripts\python.exe -m alembic -c alembic.ini current
.\.venv\Scripts\python.exe -m alembic -c alembic.ini heads
```

Record the exact `current` revision before applying anything. Apply only with explicit approval:

```powershell
.\.venv\Scripts\python.exe -m alembic -c alembic.ini upgrade head
```

Then verify `current` matches `heads`, record the output, and check the public table count. A fresh
database starts with no `alembic_version` table and no application tables; that is different from a
database that is already partially migrated. Never assume the starting state.

Never run `alembic downgrade` against a remote database without a verified backup, an approved
rollback plan, and explicit approval.

**Current remote migration status: NOT TESTED.** No Supabase connection or migration was attempted.

## 9. Backup readiness — mandatory gate

Supabase Free has no automatic backups or downloadable managed backups. The current project rule
requires encrypted off-site backups, so deployment to a database that holds any data that must be
preserved is **BLOCKED** until a real backup and isolated restore succeed.

Prepared implementation (not executed):

- `.github/workflows/database-backup.yml` runs daily at 02:17 UTC and on manual dispatch.
- `scripts/backup/backup-supabase.sh` exports the `public` schema with
  `pg_dump --format=custom --schema=public --no-owner --no-privileges` through the Supabase session
  pooler, verifies `sslmode=verify-full`, encrypts with an `age` public key, writes a SHA-256
  checksum, uploads both assets to a private GitHub Release, downloads the uploaded asset again, and
  verifies the checksum before retention pruning.
- `.github/workflows/database-restore-test.yml` is manual-only, requires the protected
  `backup-restore` environment, and runs `scripts/backup/restore-supabase.sh` against an ephemeral
  PostgreSQL 19 service container. The restore script refuses any host other than `127.0.0.1` or
  `localhost`, checks the checksum before decryption, restores with `--clean --if-exists`, and
  verifies the Alembic revision and public table count.
- Default retention is 14 dated backups (28 assets including checksums).
- The unencrypted dump is shredded after encryption and by the exit trap.

Required secrets and the design rationale are in
[`../../scripts/backup/README.md`](../../scripts/backup/README.md). The proposed destination is a
private GitHub Release named `db-backups`; it is free but shares the GitHub account boundary with the
source. Cloudflare R2 is an alternative only if the owner accepts its subscription checkout. No
destination has been approved yet.

Why the gate is still open:

- No real Supabase export has been performed, so session-pooler compatibility with `pg_dump` is
  unverified.
- No encrypted artifact has been uploaded, downloaded, checksum-verified, decrypted, or restored.
- The age key pair, destination, and backup credential have not been created or approved.
- Render Free itself cannot run the export: it has no durable disk, shell, or scheduled one-off
  jobs.
- A credential used by a separate CI runner is an additional credential boundary; it must be
  read-only, dedicated to backup, and owner-approved.

A manual snapshot, a local dump, or an untested workflow is **not** a backup. Until the workflow has
produced a real artifact and the restore workflow has succeeded, the backup status remains
**PREPARED, NOT EXECUTED** and the migration gate stays closed.

## 10. Health and smoke verification

Only after a Render service exists and the deployment is approved:

```powershell
$base = "https://<render-service>.onrender.com"
Invoke-RestMethod -Uri "$base/api/v1/health/live" -Method Get
Invoke-RestMethod -Uri "$base/api/v1/health/ready" -Method Get
```

Expected responses:

- `/api/v1/health/live` → `{"status":"alive"}`
- `/api/v1/health/ready` → `{"status":"ready"}` after a successful `SELECT 1`; otherwise HTTP 503
  with `{"detail":"Database is unavailable"}`

Also verify:

```powershell
Invoke-WebRequest -Uri "$base/openapi.json" -Method Get | Select-Object StatusCode
Invoke-WebRequest -Uri "$base/api/v1/health/ready" -Method Get -Headers @{
  "CF-Connecting-IP" = "198.51.100.20"
  "X-Forwarded-For" = "203.0.113.99"
} | Select-Object StatusCode
```

Directly setting `CF-Connecting-IP` from an operator machine does not prove Render or Cloudflare
behavior. A real deployed request must originate through the public hostname. Confirm from the
response and rate-limit behavior that the forged `X-Forwarded-For` was not used. Do not enable live
OTP delivery for this probe.

A local health check is not remote deployment evidence. A cold start may delay the first response.
Record the timestamp, HTTP status, response body, and service revision. Do not treat a Render
dashboard “Live” badge alone as application verification.

## 11. Android staging artifact

Do not build a staging APK until a real HTTPS Render hostname exists and deployment is approved.
The opt-in build command from the existing Android configuration is:

```powershell
Set-Location .\android
.\gradlew.bat :app:assembleDebug --no-configuration-cache --console=plain `
  -PtuntasStagingBuild=true `
  -PTUNTAS_API_BASE_URL=https://<render-service>.onrender.com/api/v1/
```

The staging guard rejects HTTP, IP literals, loopback, `.local`, and `.internal` hosts and disables
cleartext traffic. Record the APK package identity, size, build timestamp, and SHA-256. Installation
and authenticated workflow testing require separate device approval.

**Current staging artifact status: NOT TESTED.** No staging service URL or staging APK exists.

## 12. Rollback and incident actions

- **Website:** revert the offending commit in the website repository and let Pages redeploy. Do not
  force-push.
- **Render:** roll back to the previous successful deploy or suspend the service. Do not delete data
  as a rollback shortcut.
- **Database:** application rollback does not imply schema rollback. Do not run `downgrade` without
  a verified backup and explicit approval.
- **Secret exposure:** stop the affected service, rotate the credential in the provider, update the
  secret store, and document the incident. This task did not rotate or expose any secret.
- **Email failure:** disable the affected path or keep it closed; do not retry quota-exhausted sends
  indefinitely and do not upgrade the plan automatically.
- **Proxy/rate-limit uncertainty:** keep OTP routes closed until the peer trust configuration is
  verified.

## 13. Evidence to capture after any execution

For each step, record:

- Date/time and operator
- Provider, resource ID/name, plan, and region
- Exact command or console action (without secrets)
- Exit code and sanitized output
- HTTP status and response body for health checks and OpenAPI
- The resolved client IP behavior for the real and spoofed headers, with secrets redacted
- Migration revision before and after, plus the public table count
- Deployed revision/commit, and the tracked-file count of the remote tree
- Backup asset name, encrypted size, SHA-256, upload/download result, restore revision, and restored
  table count; never the dump contents
- Android package identity, APK SHA-256, install result, and a sanitized request/response proving
  staging connectivity
- Rollback decision and result

Until that evidence exists, the corresponding status remains **NOT TESTED** or **BLOCKED**, not
VERIFIED or LIVE. Do not record a successful backup from a workflow that has not produced and
restored a real artifact.
