# FormyJob Environment Variables

FormyJob was previously identified as TUNTAS. This reference documents the current backend and
deployment environment configuration. Resend is the primary email provider; Cloudflare Email
Sending and SMTP remain optional alternatives.

**Last updated:** 2026-12-14
**Scope:** backend staging/production configuration and the separate public landing page.  
**Rule:** this document lists variable names and functions only. It never contains a real secret,
token, password, API key, connection string, or account identifier.

The backend reads configuration through `app.core.config.Settings` (Pydantic Settings). The
canonical placeholder templates are:

- `backend/.env.example` for local development
- `backend/.env.staging.example` for the proposed free-tier staging environment

Provider identity references are recorded in
[`PROVIDER_IDENTITY.md`](./PROVIDER_IDENTITY.md).

Neither template is a substitute for the hosting provider's secret store. Do not commit a populated
`.env`, and do not paste real values into documentation, chat, screenshots, issues, or the website.

## 1. Application identity and runtime

| Variable | Required | Function and constraints |
|---|---|---|
| `APP_NAME` | No | FastAPI display name. Default: `FormyJob API`. Must not be empty. |
| `APP_ENV` | No | One of `development`, `test`, `staging`, `production`. Default: `development`. `staging` and `production` enable fail-closed validation described below. |
| `APP_HOST` | No | Application-level host setting. Default: `127.0.0.1`. It is not the bind address used by the documented Render start command. |
| `APP_PORT` | No | Application-level port (1–65535). Default: `8000`. It is not the port used by the documented Render start command; Render supplies `$PORT`. |

The documented Render start command binds explicitly and disables Uvicorn's proxy-header
rewriting:

```text
python -m uvicorn app.main:app --host 0.0.0.0 --port $PORT --no-proxy-headers
```

`--no-proxy-headers` is deliberate. Render sets `FORWARDED_ALLOW_IPS=*` for Python services; without
the flag, Uvicorn trusts the caller-controlled `X-Forwarded-For` chain and rewrites
`request.client`. The application resolves the client IP from `CF-Connecting-IP` instead, as
described in section 4.

## 2. Database

| Variable | Required | Function and constraints |
|---|---|---|
| `DATABASE_URL` | **Yes** | PostgreSQL URL for SQLAlchemy with the psycopg 3 driver. No default. Must begin with `postgresql://` or `postgresql+psycopg://`. The application normalizes the former to the latter. |
| `DATABASE_ECHO` | No | SQL echo flag. Default: `false`. SQL echo is forced off in `staging` and `production` regardless of this value. |
| `DATABASE_POOL_SIZE` | No | SQLAlchemy pool size. Default: `5`, minimum `1`. |
| `DATABASE_MAX_OVERFLOW` | No | SQLAlchemy max overflow. Default: `10`, minimum `0`. |
| `DATABASE_POOL_TIMEOUT` | No | Pool checkout timeout in seconds. Default: `30`, minimum `1`. |

Staging/production database rules enforced at startup:

1. `sslmode` must be exactly `verify-full`.
2. `sslrootcert` must point to a CA certificate file that exists at process startup.
3. The URL must remain a PostgreSQL URL using psycopg 3.

The staging template uses a Supabase shared **session pooler** shape:

```text
postgresql+psycopg://postgres.<PROJECT_REF>:<URL_ENCODED_PASSWORD>@<SUPABASE_SESSION_POOLER_HOST>:5432/postgres?sslmode=verify-full&sslrootcert=<CA_FILE_PATH>
```

That is a placeholder shape, not a credential. The actual host, project reference, password, and
mounted CA path must be provided only in the hosting provider's secret configuration. The CA path in
`DATABASE_URL` must match the path where the provider actually mounts the certificate file. A
convention such as `/etc/secrets/supabase-ca.crt` is not proof that the file exists.

Supabase's direct database endpoint is IPv6 by default on Free; the shared session pooler is the
documented IPv4-compatible path for a Render backend. This is a public endpoint with TLS and, if
configured, an IP allowlist — not private networking.

## 3. Authentication and OTP controls

| Variable | Required | Function and constraints |
|---|---|---|
| `JWT_SECRET_KEY` | **Yes in staging/production** | JWT signing secret. Must contain at least 32 non-whitespace characters in `staging`/`production`; startup fails otherwise. Default is empty. |
| `JWT_ISSUER` | No | JWT issuer claim. Default: `TUNTAS`. |
| `JWT_AUDIENCE` | No | JWT audience claim. Default: `tuntas-api`. |
| `ACCESS_TOKEN_TTL_MINUTES` | No | Access-token lifetime. Default: `15`; range 1–1440. |
| `REFRESH_TOKEN_TTL_DAYS` | No | Refresh-token lifetime. Default: `30`; range 1–365. |
| `LOGIN_MAX_ATTEMPTS` | No | Login attempt limit. Default: `5`; range 1–100. |
| `LOGIN_ATTEMPT_WINDOW_MINUTES` | No | Attempt counting window. Default: `15`; range 1–1440. |
| `LOGIN_LOCKOUT_MINUTES` | No | Lockout duration. Default: `15`; range 1–1440. |
| `REGISTRATION_OTP_DIGITS` | No | Registration OTP length. Default: `8`; range 6–10. |
| `REGISTRATION_OTP_EXPIRATION_SECONDS` | No | Registration OTP lifetime. Default: `300`; range 60–3600. |
| `REGISTRATION_OTP_MAX_ATTEMPTS` | No | OTP verification attempt limit. Default: `5`; range 1–20. |
| `REGISTRATION_OTP_RESEND_COOLDOWN_SECONDS` | No | OTP resend cooldown. Default: `60`; range 10–3600. |
| `INVITATION_EXPIRATION_SECONDS` | No | Invitation lifetime. Default: `604800`; range 300–2592000. |
| `OTP_VERIFIER_PEPPER` | **Yes in staging/production** | Server-side pepper for OTP verifier hashes. Must contain at least 32 non-whitespace characters in `staging`/`production`; startup fails otherwise. Default is empty. |

`JWT_SECRET_KEY` and `OTP_VERIFIER_PEPPER` are secrets. They must be generated with a cryptographic
random source and stored only in the provider's secret store. They must not be reused across
environments or committed to source control.

## 4. Client IP and trusted proxies

| Variable | Required | Function and constraints |
|---|---|---|
| `CLIENT_IP_SOURCE` | **Yes in staging/production** | `direct` (development/test default) or `cloudflare`. Staging and production must use `cloudflare`; startup fails otherwise. |
| `CLIENT_IP_HEADER` | No | Must be `CF-Connecting-IP`. The validator normalizes case. Default: `CF-Connecting-IP`. |
| `CLIENT_IP_REQUIRE_HEADER` | **Yes in staging/production** | Must be `true`; a missing header causes HTTP 400 on OTP routes. Default: `false`. |
| `TRUSTED_PROXY_IPS` | No | Optional comma-separated immediate-peer allowlist. Default: empty. When non-empty, the socket peer must match one of the networks or the request is rejected. It does not select an `X-Forwarded-For` entry. |

Behavior in `app.core.client_ip.resolve_client_ip`:

- `direct` uses the ASGI socket peer and ignores all forwarding headers. This is for local
  development and tests.
- `cloudflare` requires exactly one `CF-Connecting-IP` header, validates it as a single IP address,
  and uses it. `X-Forwarded-For` is never consulted because Render appends to a caller-controlled
  chain instead of replacing it. Duplicate or comma-separated header values are rejected.
- Public Render traffic passes through Cloudflare, which writes and overwrites
  `CF-Connecting-IP` on the request. The documented start command disables Uvicorn proxy-header
  rewriting so spoofed `X-Forwarded-For` values cannot become `request.client`.
- Leave `TRUSTED_PROXY_IPS` empty on Render unless the actual immediate peer network is
  independently verified. The staging template leaves it empty. Do not use a wildcard or guessed
  proxy address.
- The resolved value is used for IP rate limiting, not for authentication. Do not expose OTP routes
  until a deployed request proves the header is present and a spoofed `X-Forwarded-For` value is
  ignored.

This resolver was verified locally with unit/API tests and a Uvicorn probe. The real Render header
behavior and rate-limit persistence against Supabase remain **NOT TESTED**.

## 5. Email delivery

| Variable | Required | Function and constraints |
|---|---|---|
| `EMAIL_PROVIDER` | No | `resend`, `cloudflare`, or `smtp`. Default: `resend`. |
| `EMAIL_FROM_ADDRESS` | Required for Resend or Cloudflare in staging/production | Sender value passed unchanged to the selected REST provider. For Resend, use an address on a verified domain; this project uses `no-reply@formyjob.my.id`. |
| `RESEND_API_KEY` | Required for Resend in staging/production | Resend API key with Sending access, stored as a secret and read only by the backend. Resend does not require `CLOUDFLARE_API_TOKEN`. |
| `CLOUDFLARE_API_TOKEN` | Required for Cloudflare in staging/production | Cloudflare API token with Email Sending: Edit permission. Secret, read only by the backend; never put it in the website or Android app. |
| `SMTP_HOST` | Required for SMTP in staging/production | SMTP server hostname. |
| `SMTP_PORT` | No | SMTP port. Default: `587`; range 1–65535. |
| `SMTP_USERNAME` | Required for SMTP in staging/production | Authenticated SMTP username. |
| `SMTP_PASSWORD` | Required for SMTP in staging/production | Authenticated SMTP password. Secret. |
| `SMTP_FROM_EMAIL` | Required for SMTP in staging/production | Sender address for SMTP. |
| `SMTP_USE_TLS` | Required for SMTP in staging/production | Must be `true` in staging/production. Default: `true`. |

Staging/production fail-closed rules:

- With `EMAIL_PROVIDER=resend`, both `RESEND_API_KEY` and `EMAIL_FROM_ADDRESS` are required.
- With `EMAIL_PROVIDER=cloudflare`, both `CLOUDFLARE_API_TOKEN` and `EMAIL_FROM_ADDRESS` are required.
- With `EMAIL_PROVIDER=smtp`, `SMTP_HOST`, `SMTP_USERNAME`, `SMTP_PASSWORD`,
  `SMTP_FROM_EMAIL`, and `SMTP_USE_TLS=true` are required.

Resend transport facts from source:

- Fixed endpoint: `https://api.resend.com/emails`
- HTTPS POST with Bearer authentication, JSON payload, 10-second timeout, and redirects rejected
- The response must contain an email ID; HTTP failures and invalid responses are rejected
- HTTP error bodies are parsed safely; status, provider error name, and a sanitized message are logged without API keys, complete email addresses, or OTPs
- Supports both `REGISTRATION` and `INVITATION_ACCEPTANCE` OTP purposes
- Outgoing verification and invitation subjects/bodies identify the product as `FormyJob`; the configured sender value is passed through unchanged.

Cloudflare remains an alternative using its fixed account-scoped HTTPS endpoint. The provider
configuration, sender/domain and live delivery have not been verified from this workspace. Unit
tests use mocks and do not send real email. The earlier Resend HTTP 403 cause is not established by
unit tests and still requires a controlled live request after deployment.

## 6. Bootstrap and test-only variables

These are not normal runtime settings for the deployed web process:

| Variable | Scope | Function |
|---|---|---|
| `TUNTAS_BOOTSTRAP_SUPER_ADMIN_EMAIL` | One-time management command | Email for explicit first SUPER_ADMIN provisioning. No default account or credential exists. |
| `TUNTAS_BOOTSTRAP_SUPER_ADMIN_PASSWORD` | One-time management command | Password for that explicit provisioning. Remove from the process environment immediately after use. |
| `TUNTAS_TEST_DATABASE_URL` | Isolated integration tests only | Test PostgreSQL target. Must identify the isolated test database; never use a deployment database. |

SUPER_ADMIN is never granted automatically. Bootstrap credentials must not be stored in source,
documentation, shell history, screenshots, or the website.

## 7. Backup workflow variables

These are not read by the running web process. They belong only to the prepared GitHub Actions
backup workflow in `.github/workflows/` and are documented further in
[`../../scripts/backup/README.md`](../../scripts/backup/README.md).

| Variable / secret | Purpose |
|---|---|
| `SUPABASE_BACKUP_DATABASE_URL` | Supabase session-pooler URL using the `postgresql://` scheme, `sslmode=verify-full`, and no `sslrootcert`; the CA is supplied separately. |
| `SUPABASE_CA_CERT` | Supabase CA certificate PEM content, mounted into the `pg_dump` container. |
| `AGE_PUBLIC_KEY` | Age recipient public key used to encrypt the dump before upload. |
| `AGE_IDENTITY` | Age private identity, used only by the protected, manual restore-test environment. |
| `BACKUP_RELEASE_TAG` | Workflow variable; defaults to `db-backups`. |
| `RETENTION_BACKUPS` | Workflow variable; defaults to 14 dated backups. |

The backup workflow is **prepared, not executed**. No real export, upload, checksum verification,
decryption, or isolated restore has been performed.

## 8. Optional web frontend CORS origin

| Variable | Required | Function and constraints |
|---|---|---|
| `FRONTEND_URL` | No | One or comma-separated HTTPS origins allowed for browser CORS. Native Android clients do not need CORS. Never use a wildcard or include credentials/secrets. |

When set, the backend applies FastAPI `CORSMiddleware` for the listed exact origins. Local development
may leave it unset. Deployment must use the owner-provided frontend HTTPS origin; there is no default
production domain.

## 9. Landing page variables

The landing page has **no environment variables**. It is static HTML, CSS, and vanilla JavaScript.
It must never receive:

- `DATABASE_URL`, database passwords, or CA paths
- `JWT_SECRET_KEY` or `OTP_VERIFIER_PEPPER`
- `RESEND_API_KEY`, `CLOUDFLARE_API_TOKEN`, or SMTP credentials
- Supabase service-role keys or project secrets
- Any backend, Render, or provider token

The public GitHub Pages repository must contain only `index.html` and `assets/`.

## 10. Secret-handling checklist

- [ ] Values exist only in the hosting provider's secret store.
- [ ] Repository files contain placeholders only.
- [ ] `.env`, `.env.test.local`, and local secret files remain untracked.
- [ ] No secret is printed in logs, test output, reports, screenshots, or chat.
- [ ] No secret is embedded in the Android APK or the static website.
- [ ] Leaked or suspect credentials are rotated by the owner; this task did not rotate anything.
