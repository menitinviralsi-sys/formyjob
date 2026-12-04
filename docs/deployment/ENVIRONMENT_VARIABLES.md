# TUNTAS Environment Variables

**Last updated:** 2026-12-04  
**Scope:** backend staging/production configuration and the separate public landing page.  
**Rule:** this document lists variable names and functions only. It never contains a real secret,
token, password, API key, connection string, or account identifier.

The backend reads configuration through `app.core.config.Settings` (Pydantic Settings). The
canonical placeholder templates are:

- `backend/.env.example` for local development
- `backend/.env.staging.example` for the proposed free-tier staging environment

Neither template is a substitute for the hosting provider's secret store. Do not commit a populated
`.env`, and do not paste real values into documentation, chat, screenshots, issues, or the website.

## 1. Application identity and runtime

| Variable | Required | Function and constraints |
|---|---|---|
| `APP_NAME` | No | FastAPI display name. Default: `TUNTAS API`. Must not be empty. |
| `APP_ENV` | No | One of `development`, `test`, `staging`, `production`. Default: `development`. `staging` and `production` enable fail-closed validation described below. |
| `APP_HOST` | No | Application-level host setting. Default: `127.0.0.1`. It is not the bind address used by the documented Render start command. |
| `APP_PORT` | No | Application-level port (1–65535). Default: `8000`. It is not the port used by the documented Render start command; Render supplies `$PORT`. |

The documented Render start command binds explicitly:

```text
python -m uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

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
| `TRUSTED_PROXY_IPS` | No | Comma-separated list of **immediate peer** IP addresses whose `X-Forwarded-For` header may be trusted. Default: empty. |

Behavior in `app.api.account_registration._trusted_source_ip`:

- If the immediate peer is not in `TRUSTED_PROXY_IPS`, the peer address is used and
  `X-Forwarded-For` is ignored.
- If the immediate peer is trusted and the header exists, the first comma-separated forwarded
  address is used for OTP resend/rate-limit decisions.
- An empty value trusts no proxy headers.
- Do not use a wildcard, trust-all setting, or guessed proxy address.

Render's actual proxy-to-client behavior and the correct peer addresses have **not** been verified
from this workspace. `TRUSTED_PROXY_IPS` is blank in the staging template. Do not expose OTP routes
to the public internet with guessed proxy configuration.

## 5. Email delivery

| Variable | Required | Function and constraints |
|---|---|---|
| `EMAIL_PROVIDER` | No | `smtp` or `resend`. Default: `smtp`. |
| `EMAIL_FROM_ADDRESS` | Required for Resend in staging/production | Sender identity used by Resend. Must use a domain verified in Resend. |
| `RESEND_API_KEY` | Required for Resend in staging/production | Resend API key. Used only by the backend; never in the website or Android app. |
| `SMTP_HOST` | Required for SMTP in staging/production | SMTP server hostname. |
| `SMTP_PORT` | No | SMTP port. Default: `587`; range 1–65535. |
| `SMTP_USERNAME` | Required for SMTP in staging/production | Authenticated SMTP username. |
| `SMTP_PASSWORD` | Required for SMTP in staging/production | Authenticated SMTP password. Secret. |
| `SMTP_FROM_EMAIL` | Required for SMTP in staging/production | Sender address for SMTP. |
| `SMTP_USE_TLS` | Required for SMTP in staging/production | Must be `true` in staging/production. Default: `true`. |

Staging/production fail-closed rules:

- With `EMAIL_PROVIDER=resend`, both `RESEND_API_KEY` and `EMAIL_FROM_ADDRESS` are required.
- With `EMAIL_PROVIDER=smtp`, `SMTP_HOST`, `SMTP_USERNAME`, `SMTP_PASSWORD`,
  `SMTP_FROM_EMAIL`, and `SMTP_USE_TLS=true` are required.

Resend transport facts from source:

- Fixed endpoint: `https://api.resend.com/emails`
- HTTPS only, 10-second timeout, redirects rejected
- Provider response bodies, API keys, and OTP values are not included in public errors
- Supports both `REGISTRATION` and `INVITATION_ACCEPTANCE` OTP purposes
- Free quota: owner-reported constraints are 100 messages/day and 3,000/month; quota exhaustion
  stops sending and is not automatically retried or upgraded

The Resend sending domain is owner-reported as **PENDING**. No live email, OTP, or invitation has
been sent from this workspace. Do not claim email delivery is ready until domain verification and a
controlled delivery test succeed.

Render Free blocks outbound SMTP on ports 25/465/587, so Resend over HTTPS is the compatible path
for the proposed free-tier staging setup. This does not make Resend delivery verified.

## 6. Bootstrap and test-only variables

These are not normal runtime settings for the deployed web process:

| Variable | Scope | Function |
|---|---|---|
| `TUNTAS_BOOTSTRAP_SUPER_ADMIN_EMAIL` | One-time management command | Email for explicit first SUPER_ADMIN provisioning. No default account or credential exists. |
| `TUNTAS_BOOTSTRAP_SUPER_ADMIN_PASSWORD` | One-time management command | Password for that explicit provisioning. Remove from the process environment immediately after use. |
| `TUNTAS_TEST_DATABASE_URL` | Isolated integration tests only | Test PostgreSQL target. Must identify the isolated test database; never use a deployment database. |

SUPER_ADMIN is never granted automatically. Bootstrap credentials must not be stored in source,
documentation, shell history, screenshots, or the website.

## 7. Landing page variables

The landing page has **no environment variables**. It is static HTML, CSS, and vanilla JavaScript.
It must never receive:

- `DATABASE_URL`, database passwords, or CA paths
- `JWT_SECRET_KEY` or `OTP_VERIFIER_PEPPER`
- `RESEND_API_KEY` or SMTP credentials
- Supabase service-role keys or project secrets
- Any backend, Render, or provider token

The public GitHub Pages repository must contain only `index.html` and `assets/`.

## 8. Secret-handling checklist

- [ ] Values exist only in the hosting provider's secret store.
- [ ] Repository files contain placeholders only.
- [ ] `.env`, `.env.test.local`, and local secret files remain untracked.
- [ ] No secret is printed in logs, test output, reports, screenshots, or chat.
- [ ] No secret is embedded in the Android APK or the static website.
- [ ] Leaked or suspect credentials are rotated by the owner; this task did not rotate anything.
