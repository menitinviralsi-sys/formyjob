# FormyJob Deployment Readiness

This assessment describes the backend previously identified as TUNTAS. FormyJob is the current
product-facing name. Provider resources and domain settings remain unchanged.

**Assessment date:** 2026-12-04  
**Scope:** private application repository, the separate static landing page, backend staging on the
proposed free tier, database, email, backup, and the Android staging dependency.
**Overall verdict:** **The canonical application source passes its local verification suite, but the
private GitHub repository still has an incomplete tracked tree because the repair commit has not been
pushed. Cloud staging remains BLOCKED.** The landing page is in a separate public repository and is
owner-reported as published; this workspace did not publish or independently verify it.

This assessment uses only these status terms: **IMPLEMENTED**, **VERIFIED**, **READY**, **BLOCKED**,
**NOT TESTED**. A provider dashboard badge, an owner statement, or a source-code inspection is not
treated as deployment verification.

## 1. Readiness summary

| Area | Status | Basis |
|---|---|---|
| Landing page source | **IMPLEMENTED** | Static HTML/CSS/JS, all required sections, local assets, responsive layout; kept separate from the application repository |
| Landing page local verification | **VERIFIED** | 61/61 automated checks; axe WCAG A/AA clean; 320–1440 px overflow matrix; no-JS and reduced-motion checks |
| Landing page publication | **NOT TESTED** | Owner reports it is published at `https://menitinviralsi-sys.github.io/`; this workspace did not deploy or independently verify the live page or assets |
| Application source package | **VERIFIED** | 440 tracked files in the curated package; required paths present; no secret or generated artifact; see the Phase 02E.1 report |
| Private GitHub application repository | **BLOCKED — INCOMPLETE UPLOAD** | `origin/main` tracks 175 files; `backend/app/`, `android/app/`, and one evidence README are missing. A local repair commit tracks 440 files and is one commit ahead, but it has not been pushed |
| Backend source | **IMPLEMENTED** | FastAPI `app.main:app`, `/api/v1` router, health endpoints, staging validation, Resend sender, Cloudflare client-IP resolver |
| Backend unit tests | **VERIFIED** | 53/53 passed, one existing Starlette/httpx deprecation warning |
| Backend full suite | **VERIFIED** | 158/158 passed against an isolated, Alembic-migrated PostgreSQL 19 database |
| Python compile check | **VERIFIED** | `compileall -q app tests` exit 0 |
| Alembic source graph | **VERIFIED** | Single source head `c3e4f5a6b7c8`; clean upgrade from an empty isolated PostgreSQL 19 database |
| Render Web Service | **BLOCKED** | Account is owner-reported; no service exists per owner report; no deployment or health check was performed |
| Supabase project | **BLOCKED** | Owner-reported healthy; no connection, TLS, CA, pooler, or network-policy verification from this workspace |
| Remote database migration | **NOT TESTED** | No remote database connection, `alembic current`, or `upgrade` was run |
| Resend domain | **BLOCKED** | Owner-reported PENDING; no verified sender or live delivery |
| OTP / invitation email | **NOT TESTED** | No live message, OTP, or invitation was sent |
| Client IP resolver | **IMPLEMENTED, locally VERIFIED; remote NOT TESTED** | Cloudflare `CF-Connecting-IP` resolver, spoof/duplicate-header tests, persisted OTP limits on PostgreSQL 19, Uvicorn `--no-proxy-headers` probe; no deployed request |
| Encrypted off-site backup | **PREPARED, NOT EXECUTED** | Workflow/scripts exist; no real Supabase export, upload, checksum verification, decryption, or isolated restore |
| Android JVM suite | **VERIFIED** | 33 tests, 0 failures, 0 errors, 0 skipped from a forced `--rerun-tasks` execution |
| Android staging APK | **NOT TESTED** | No Render HTTPS hostname; no staging build, install, or authenticated workflow |
| Git branch/remote/push state | **PARTIALLY VERIFIED** | Remote clone identity, branch, and commit match; tracked tree is incomplete; repair commit is local only and unpushed |

## 2. Evidence

| Check | Command / method | Result | Date |
|---|---|---|---|
| Website automated suite | Playwright Core + axe-core against `http://127.0.0.1:8090/` | 61/61 passed, exit 0 | 2026-12-04 |
| Website accessibility | axe WCAG 2.0/2.1 A/AA after reveals visible | 0 violations | 2026-12-04 |
| Website responsive layout | 1440, 1280, 1024, 820, 768, 540, 390, 360, 320 px | No horizontal overflow; nav states correct | 2026-12-04 |
| Website metadata/assets | Playwright DOM and HTTP checks | Title, description, canonical, Open Graph, Twitter card, favicon present; all local assets 2xx; no external runtime resources | 2026-12-04 |
| Website no-JS fallback | JavaScript disabled context | Content visible, no overflow | 2026-12-04 |
| Website reduced motion | `prefers-reduced-motion: reduce` context | Content visible; animations suppressed | 2026-12-04 |
| Backend unit tests | `.\.venv\Scripts\python.exe -m pytest tests/unit -ra` | 53 passed, 1 existing deprecation warning | 2026-12-04 |
| Backend full suite | `.\.venv\Scripts\python.exe -m pytest -ra` on `127.0.0.1:5433/TUNTAS_TEST` | 158 passed, 3 warnings, 0 failed; migrated schema | 2026-12-04 |
| Python compile | `.\.venv\Scripts\python.exe -m compileall -q app tests` | Exit 0 | 2026-12-04 |
| Alembic source head | `.\.venv\Scripts\python.exe -m alembic -c alembic.ini heads` | `c3e4f5a6b7c8 (head)`, exit 0 | 2026-12-04 |
| Alembic isolated upgrade | `alembic upgrade head` against PostgreSQL 19.0 | All revisions applied; `current == heads`; 23 public tables | 2026-12-04 |
| Client-IP unit/API tests | `pytest tests/unit/test_client_ip.py tests/unit/test_registration_client_ip_api.py` | Spoof, missing, malformed, duplicate, IPv4-mapped, IPv6, direct-peer, and trusted-peer cases pass | 2026-12-04 |
| Uvicorn proxy probe | Local probe with `FORWARDED_ALLOW_IPS=*` | Default rewrites `request.client` to spoofed XFF; `--no-proxy-headers` keeps the socket peer and preserves `CF-Connecting-IP` | 2026-12-04 |
| OTP rate-limit persistence | PostgreSQL integration tests including concurrent first insert | Limits commit before expected exceptions; concurrent enforcement passes | 2026-12-04 |
| Remote repository tree | Local clone of `menitinviralsi-sys/tuntas` | `main` at `64df546`; 175 tracked files; missing canonical `backend/app/` and `android/app/` | 2026-12-04 |
| Local repair commit | `.gitignore` fixed to `/app/` plus 265 staged files | 440 tracked files; 1 commit ahead of `origin/main`; no forbidden files | 2026-12-04 |
| Backup scripts | Bash syntax check | `backup-supabase.sh` and `restore-supabase.sh` parse cleanly | 2026-12-04 |
| Android JVM tests | `.\gradlew.bat testDebugUnitTest --rerun-tasks --no-daemon --console=plain` | 33 tests, 0 failures, 0 errors, 0 skipped; 13 suites | 2026-12-04 |
| Repository package structure | Required-path, forbidden-file, root-structure, and hash audit | 440 files; 0 errors; 325 non-doc source hashes matched | 2026-12-04 |
| Repository package privacy/secret audit | Credential-format, assignment, path, phone, serial, and Markdown-link checks | 0 high-confidence credentials; 0 privacy markers; 0 broken local links | 2026-12-04 |
| Remote health | Not executed | No service URL | — |
| Remote Supabase connection | Not executed | No approved connection/credential boundary | — |
| Live Resend delivery | Not executed | Domain owner-reported PENDING | — |
| Backup export/upload/restore | Not executed | No real export, destination credential, or restore | — |

The Android XML results are the source of the 33-test count. The earlier `UP-TO-DATE` Gradle result
was discarded and is not evidence.

## 3. Blocking conditions

### B1 — The remote Git tree is still incomplete

The private repository `origin/main` tracks only 175 files. The canonical source package has 440.
The root cause was the `.gitignore` rule `app/`, which ignored every directory named `app`, including
`backend/app/` (the FastAPI package) and `android/app/` (the application module). A local repair
commit with `/app/` and the 265 missing files exists in the clone, but it is unpushed. Render builds
from the Git tree, so deploying the current remote commit would install a backend package with no
`app.main` module. **This alone blocks deployment.**

### B2 — Encrypted off-site backup is unresolved

Supabase Free provides no automatic backups. The project requires encrypted off-site backups. A
prepared GitHub Actions workflow now exports, encrypts with `age`, uploads to a private GitHub
Release, verifies the uploaded checksum, and prunes old assets, and a separate manual workflow
restores into an ephemeral PostgreSQL 19 container. However, no real export, upload, checksum
verification, decryption, or restore has run, the destination and key pair are not approved, and
`pg_dump` through the Supabase session pooler is unverified. **This alone blocks a remote migration
and any staging data that must be preserved.**

### B3 — Render trusted-proxy/client-IP behavior is unverified on the provider

The application now resolves the client IP from Cloudflare's overwritten `CF-Connecting-IP` header,
rejects duplicate or malformed values, ignores `X-Forwarded-For`, and fails closed in staging when the
header is missing. The documented start command adds `--no-proxy-headers` because Render sets
`FORWARDED_ALLOW_IPS=*`. Local unit, API, PostgreSQL, and Uvicorn probe evidence exists, but no request
has traversed the real Render/Cloudflare path. Do not expose OTP routes until a deployed request
proves the header is present and a forged `X-Forwarded-For` value is ignored.

### B4 — Resend sending domain is pending

The sender domain is owner-reported as PENDING. No sender-only key has been verified, and no live
email has been delivered. Registration and invitation OTP flows must remain unclaimed until a
controlled delivery test succeeds.

### B5 — No Render Web Service or remote health evidence

The Render account is owner-reported, but no Web Service exists per the owner report. There is no
service URL, deployment revision, or `/api/v1/health/live` or `/api/v1/health/ready` evidence. Local
health tests do not establish remote readiness.

### B6 — Supabase TLS, pooler, and network controls are unverified

The project is owner-reported healthy, but this workspace has not confirmed:

- the project ref, shared session-pooler hostname, or IPv4 connectivity,
- `sslmode=verify-full` behavior against the real endpoint,
- the CA certificate file and its actual Render mount path,
- SSL enforcement,
- availability and correctness of Free-plan network restrictions,
- the current Render regional outbound CIDRs.

No remote migration was attempted. The source head `c3e4f5a6b7c8` does not prove the remote schema
is current.

### B7 — GitHub authentication is unavailable to this workspace

`git ls-remote` fails because no HTTPS credential is available to the terminal, SSH has no key, and
the authenticated GitHub Desktop session is not exposed as a CLI credential. The repair commit cannot
be pushed from this workspace without owner action. The repository's private visibility is consistent
with an unauthenticated 404 but was not independently authenticated.

### B8 — Android staging depends on a real Render hostname

The staging build guard rejects HTTP, IP literals, loopback, `.local`, and `.internal` hosts. No Render
HTTPS hostname exists, so no staging APK can be built, installed, or exercised. JVM tests alone do not
prove end-to-end readiness.

## 4. Owner actions required

1. **Push the repair commit:** authenticate GitHub Desktop or provide a push-capable credential, push
   the local repair commit to `main`, then verify the remote tree has 440 tracked files and contains
   `backend/app/main.py` and `android/app/`. Never force-push.
2. **Backup decision:** approve a destination (private GitHub Releases is prepared; Cloudflare R2 is
   an alternative requiring a subscription checkout), create the `age` key pair, store
   `AGE_PUBLIC_KEY` and `AGE_IDENTITY` in the approved secret locations, provide a read-only
   `SUPABASE_BACKUP_DATABASE_URL` and the `SUPABASE_CA_CERT` to the backup environment, then run the
   backup and restore workflows and capture evidence.
3. **Client IP:** after deployment, run a real request through the public HTTPS hostname with a forged
   `X-Forwarded-For` and confirm the Cloudflare value is used; record the evidence.
4. **Resend:** finish domain verification and create a domain-restricted sending key; store it only
   in Render.
5. **Supabase:** confirm the project ref, SSL enforcement, CA mount path, session-pooler connectivity,
   and network restrictions; record the actual evidence.
6. **Render:** create the Web Service with the documented root, build, start, and health settings;
   record the service URL and deployment revision.
7. **Migration:** approve and run the remote migration only after the repair is pushed, the backup and
   restore pass, the connection is verified, and the starting revision is recorded.
8. **Landing page:** the owner reports publication in the separate
   `menitinviralsi-sys.github.io` repository. If independent confirmation is required, verify the
   live URL and all assets over HTTPS. Do not combine it with the application repository.
9. **Android staging:** after the Render URL exists and deployment is approved, build the staging APK
   and record its SHA-256 before any device test.

## 5. Go / no-go

| Decision | Result |
|---|---|
| Push the application source repair to the private GitHub repository | **READY but NOT EXECUTED.** The local repair commit tracks 440 files; GitHub authentication is required. |
| Publish the static landing page from this workspace | **OUT OF SCOPE.** It belongs to the separate `menitinviralsi-sys.github.io` repository; the owner reports it is published. |
| Deploy backend staging now | **NO-GO.** The remote tree is incomplete, the backup gate is open, provider client-IP behavior is unverified, Resend is pending, and Supabase is unverified. |
| Run a remote migration now | **NO-GO.** No verified remote connection, real backup/restore, starting revision, or explicit approval. |
| Claim the landing page is live | **NOT VERIFIED BY THIS WORKSPACE.** The owner reports publication, but no live check was performed here. |
| Claim the application repository was fully uploaded | **NO.** The remote tree tracks 175 files; the repair is local only. |
| Claim email/OTP delivery is ready | **NO.** Domain is pending and no live delivery was tested. |
| Claim automatic backups exist | **NO.** Supabase Free has no automatic backups; the prepared workflow has not run. |
| Claim Phase 02D.5 is complete | **NO.** It remains in progress and blocked by the gates above. |

## 6. Conditions for changing status

- **Private application repository VERIFIED:** only after the repair commit is pushed, the repository
  remains private, the remote tracked tree matches the 440-file package, `backend/app/main.py` and
  `android/app/` are present, and no secret/signing/build artifact is tracked.
- **Landing page VERIFIED LIVE:** only after an independent check confirms GitHub Pages deployment
  success and the page plus all assets return HTTP 200 over HTTPS in a fresh session. This applies to
  the separate public repository, not the application source upload.
- **Render READY:** only after a service exists, the deployment succeeds, `/live` returns
  `{"status":"alive"}`, and `/ready` returns `{"status":"ready"}` against the intended database.
- **Client IP VERIFIED:** only after a real deployed request proves `CF-Connecting-IP` is used and a
  forged `X-Forwarded-For` is ignored.
- **Database READY:** only after verified TLS, confirmed CA path, confirmed network policy, and
  `alembic current` equals the approved head.
- **Email READY:** only after domain verification, a controlled send to a test mailbox, and
  confirmation that OTP values are not logged.
- **Backup READY:** only after a real encrypted export succeeds, its uploaded checksum is verified,
  and a restore into an isolated disposable database succeeds with the expected revision and tables.
- **Android staging READY:** only after an approved staging APK is built, installed, and exercised
  against the deployed API; JVM tests alone do not prove end-to-end readiness.

## 7. Scope and references

This assessment did not create or modify any Supabase, Render, Resend, GitHub, or Android resource.
It did not run a remote migration, send email, reset a password, delete data, push, or deploy. It
created a local repair commit and prepared backup workflow/scripts only. The separate landing page
was not rebuilt or re-uploaded.

- [`../reports/PHASE_02E_1_REPOSITORY_PREPARATION_REPORT.md`](../reports/PHASE_02E_1_REPOSITORY_PREPARATION_REPORT.md)
- [`DEPLOYMENT_RUNBOOK.md`](./DEPLOYMENT_RUNBOOK.md)
- [`ENVIRONMENT_VARIABLES.md`](./ENVIRONMENT_VARIABLES.md)
- [`../../scripts/backup/README.md`](../../scripts/backup/README.md)
- [`../reports/PHASE_02D_5A_14_FREE_CLOUD_DEPLOYMENT_REPORT.md`](../reports/PHASE_02D_5A_14_FREE_CLOUD_DEPLOYMENT_REPORT.md)
- [`../IMPLEMENTATION_STATUS.md`](../IMPLEMENTATION_STATUS.md)
