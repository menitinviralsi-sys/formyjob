# TUNTAS Deployment Readiness

**Assessment date:** 2026-12-04  
**Scope:** private application repository preparation, the separate static landing page, backend
staging on the proposed free tier, database, email, backup, and the Android staging dependency.  
**Overall verdict:** **The canonical application source is READY for manual private GitHub upload.
Cloud staging remains NOT READY.** The landing page is in a separate public repository and is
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
| Application source package | **VERIFIED** | `github-source-release/` contains curated canonical source/docs with sensitive and generated files excluded; see the Phase 02E.1 report |
| Private GitHub application repository | **READY** | Manual GitHub Desktop import procedure prepared for the existing private repository; no commit, push, or remote verification occurred |
| Backend source | **IMPLEMENTED** | FastAPI `app.main:app`, `/api/v1` router, health endpoints, staging validation, Resend sender |
| Backend unit tests | **VERIFIED** | 32/32 passed, one existing Starlette/httpx deprecation warning |
| Python compile check | **VERIFIED** | `compileall -q app tests` exit 0 |
| Alembic source graph | **VERIFIED** | Single source head `c3e4f5a6b7c8`, exit 0; no database connection |
| Render Web Service | **BLOCKED** | Account is owner-reported; no service exists per owner report; no deployment or health check was performed |
| Supabase project | **BLOCKED** | Owner-reported healthy; no connection, TLS, CA, or network-policy verification from this workspace |
| Remote database migration | **NOT TESTED** | No remote database connection, `alembic current`, or `upgrade` was run |
| Resend domain | **BLOCKED** | Owner-reported PENDING; no verified sender or live delivery |
| OTP / invitation email | **NOT TESTED** | No live message, OTP, or invitation was sent |
| Trusted proxy / client IP | **NOT TESTED** | Render peer forwarding and correct `TRUSTED_PROXY_IPS` values are unknown |
| Encrypted off-site backup | **BLOCKED** | Design only; no runner, destination, credential boundary, or restore test; Supabase Free has no automatic backups |
| Android JVM suite | **VERIFIED** | 33 tests, 0 failures, 0 errors, 0 skipped from a forced `--rerun-tasks` execution |
| Android staging APK | **NOT TESTED** | No Render HTTPS hostname; no staging build, install, or authenticated workflow |
| Git branch/remote/push state | **NOT TESTED** | The workspace has no `.git`; Git is unavailable; the target repository's current contents, visibility, and history were not independently verified |

## 2. Evidence

| Check | Command / method | Result | Date |
|---|---|---|---|
| Website automated suite | Playwright Core + axe-core against `http://127.0.0.1:8090/` | 61/61 passed, exit 0 | 2026-12-04 |
| Website accessibility | axe WCAG 2.0/2.1 A/AA after reveals visible | 0 violations | 2026-12-04 |
| Website responsive layout | 1440, 1280, 1024, 820, 768, 540, 390, 360, 320 px | No horizontal overflow; nav states correct | 2026-12-04 |
| Website metadata/assets | Playwright DOM and HTTP checks | Title, description, canonical, Open Graph, Twitter card, favicon present; all local assets 2xx; no external runtime resources | 2026-12-04 |
| Website no-JS fallback | JavaScript disabled context | Content visible, no overflow | 2026-12-04 |
| Website reduced motion | `prefers-reduced-motion: reduce` context | Content visible; animations suppressed | 2026-12-04 |
| Backend unit tests | `.\.venv\Scripts\python.exe -m pytest tests/unit -ra` | 32 passed, 1 existing deprecation warning | 2026-12-04 |
| Python compile | `.\.venv\Scripts\python.exe -m compileall -q app tests` | Exit 0 | 2026-12-04 |
| Alembic source head | `.\.venv\Scripts\python.exe -m alembic -c alembic.ini heads` | `c3e4f5a6b7c8 (head)`, exit 0 | 2026-12-04 |
| Android JVM tests | `.\gradlew.bat testDebugUnitTest --rerun-tasks --no-daemon --console=plain` | 33 tests, 0 failures, 0 errors, 0 skipped; 13 suites | 2026-12-04 |
| Repository package structure | Required-path, forbidden-file, root-structure, and hash audit | 440 files; 0 errors; 325 non-doc source hashes matched | 2026-12-04 |
| Repository package privacy/secret audit | Credential-format, assignment, path, phone, serial, and Markdown-link checks | 0 high-confidence credentials; 0 privacy markers; 0 broken local links | 2026-12-04 |
| Remote health | Not executed | No service URL | — |
| Remote Supabase connection | Not executed | No approved connection/credential boundary | — |
| Live Resend delivery | Not executed | Domain owner-reported PENDING | — |
| Backup export/restore | Not executed | No approved runner or destination | — |

The Android XML results are the source of the 33-test count. The earlier `UP-TO-DATE` Gradle result
was discarded and is not evidence.

## 3. Blocking conditions

### B1 — Encrypted off-site backup is unresolved

Supabase Free provides no automatic backups. The project requires encrypted off-site backups, but no
runner, off-site destination, encryption identity, retention policy, or restore test exists. Render
Free has no durable disk or scheduled one-off jobs. A credential placed on an external runner would
cross the approved secret boundary. **This alone blocks remote staging.**

### B2 — Render trusted-proxy/client-IP behavior is unverified

OTP registration and invitation resend decisions use a source IP. The source trusts
`X-Forwarded-For` only when the immediate peer appears in `TRUSTED_PROXY_IPS`; otherwise it uses the
peer address. Render's actual peer addresses and forwarding behavior have not been established.
Deploying OTP routes with guessed values or trust-all forwarding is prohibited.

### B3 — Resend sending domain is pending

The sender domain is owner-reported as PENDING. No sender-only key has been verified, and no live
email has been delivered. Registration and invitation OTP flows must remain unclaimed until a
controlled delivery test succeeds.

### B4 — No Render Web Service or remote health evidence

The Render account is owner-reported, but no Web Service exists per the owner report. There is no
service URL, deployment revision, or `/api/v1/health/live` or `/api/v1/health/ready` evidence. Local
health tests do not establish remote readiness.

### B5 — Supabase TLS and network controls are unverified

The project is owner-reported healthy, but this workspace has not confirmed:

- the shared session-pooler hostname or IPv4 connectivity,
- `sslmode=verify-full` behavior against the real endpoint,
- the CA certificate file and its actual Render mount path,
- SSL enforcement,
- availability and correctness of Free-plan network restrictions,
- the current Render regional outbound CIDRs.

No remote migration was attempted. The source head `c3e4f5a6b7c8` does not prove the remote schema
is current.

### B6 — Application repository upload requires manual GitHub Desktop

The application workspace has no `.git` directory and no Git executable on PATH or in standard
install locations. The existing private repository has to be cloned and updated through GitHub
Desktop. This workspace prepared a curated source package and a step-by-step import procedure but
did not commit or push. The remote repository's visibility, current files, and README were not
independently verified.

The landing page is a separate repository and is not part of this upload. Its owner-reported
publication does not make the application repository ready for cloud deployment.

### B7 — Application repository/remote state is unknown

Whether the local Android/backend source is committed or pushed to the private GitHub repository
cannot be verified. Do not assume Render will see the current local source until the owner confirms
the target branch, uploaded tree, and successful render build. The source package is ready, but
"ready to upload" is not evidence that an upload occurred.

## 4. Owner actions required

1. **Backup decision:** approve a compliant free backup mechanism, or explicitly change the backup
   requirement under the project's decision process. Do not add a paid service silently.
2. **Trusted proxy:** capture Render's observed client/peer behavior and provide the correct
   `TRUSTED_PROXY_IPS` values; then test OTP rate limiting.
3. **Resend:** finish domain verification and create a domain-restricted sending key; store it only
   in Render.
4. **Render:** create the Web Service with the documented root, build, start, and health settings;
   record the service URL and deployment revision.
5. **Supabase:** confirm SSL enforcement, CA mount path, session-pooler connectivity, and network
   restrictions; record the actual evidence.
6. **Migration:** approve and run the remote migration only after the backup and connection gates
   pass; record `current` and `heads`.
7. **Private application repository:** follow
   [`GITHUB_DESKTOP_IMPORT.md`](./GITHUB_DESKTOP_IMPORT.md) to clone the existing private
   `menitinviralsi-sys/tuntas` repository, review the remote README, copy the contents of
   `github-source-release/` into the clone, review every changed file, commit, and push normally.
   Never force-push or create a replacement repository. Verify the repository remains private and
   that the expected root tree is present.
8. **Landing page:** the owner reports publication in the separate
   `menitinviralsi-sys.github.io` repository. If independent confirmation is required, verify the
   live URL and all assets over HTTPS. Do not combine it with the application repository.
9. **Android staging:** after the Render URL exists and deployment is approved, build the staging APK
   and record its SHA-256 before any device test.

## 5. Go / no-go

| Decision | Result |
|---|---|
| Upload the application source to the private GitHub repository | **READY** through the prepared manual GitHub Desktop procedure; not executed by this workspace. |
| Publish the static landing page from this workspace | **OUT OF SCOPE.** It belongs to the separate `menitinviralsi-sys.github.io` repository; the owner reports it is published. |
| Deploy backend staging now | **NO-GO.** Backup, trusted proxy, Resend, Supabase verification, and Render service gates are open. |
| Run a remote migration now | **NO-GO.** No approved remote connection or backup gate. |
| Claim the landing page is live | **NOT VERIFIED BY THIS WORKSPACE.** The owner reports publication, but no live check was performed here. |
| Claim the application repository was uploaded | **NO.** The package is prepared, but no commit or push occurred. |
| Claim email/OTP delivery is ready | **NO.** Domain is pending and no live delivery was tested. |
| Claim automatic backups exist | **NO.** Supabase Free has no automatic backups; only an unimplemented design exists. |

## 6. Conditions for changing status

- **Private application repository VERIFIED:** only after the curated source is committed to the
  existing private repository, the repository remains private, the root tree matches the package,
  and no secret/signing/build artifact is present.
- **Landing page VERIFIED LIVE:** only after an independent check confirms GitHub Pages deployment
  success and the page plus all assets return HTTP 200 over HTTPS in a fresh session. This applies to
  the separate public repository, not the application source upload.
- **Render READY:** only after a service exists, the deployment succeeds, `/live` returns
  `{"status":"alive"}`, and `/ready` returns `{"status":"ready"}` against the intended database.
- **Database READY:** only after verified TLS, confirmed CA path, confirmed network policy, and
  `alembic current` equals the approved head.
- **Email READY:** only after domain verification, a controlled send to a test mailbox, and
  confirmation that OTP values are not logged.
- **Backup READY:** only after a scheduled encrypted export succeeds, its checksum is verified, and
  a restore into a disposable test database succeeds.
- **Android staging READY:** only after an approved staging APK is built, installed, and exercised
  against the deployed API; JVM tests alone do not prove end-to-end readiness.

## 7. Scope and references

This assessment did not create or modify any Supabase, Render, Resend, GitHub, or Android resource.
It did not run a remote migration, send email, reset a password, delete data, commit, push, or
deploy. It created a local source package only; the separate landing page was not rebuilt or
re-uploaded.

- [`../reports/PHASE_02E_1_REPOSITORY_PREPARATION_REPORT.md`](../reports/PHASE_02E_1_REPOSITORY_PREPARATION_REPORT.md)
- [`DEPLOYMENT_RUNBOOK.md`](./DEPLOYMENT_RUNBOOK.md)
- [`ENVIRONMENT_VARIABLES.md`](./ENVIRONMENT_VARIABLES.md)
- [`../reports/PHASE_02D_5A_14_FREE_CLOUD_DEPLOYMENT_REPORT.md`](../reports/PHASE_02D_5A_14_FREE_CLOUD_DEPLOYMENT_REPORT.md)
- [`../IMPLEMENTATION_STATUS.md`](../IMPLEMENTATION_STATUS.md)
