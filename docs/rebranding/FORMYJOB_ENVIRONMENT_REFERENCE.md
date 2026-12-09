# FormyJob Environment Reference

Environment variable names below are compatibility names. Values are not reproduced here.

For exact required/optional definitions and defaults, use
[`docs/deployment/ENVIRONMENT_VARIABLES.md`](../deployment/ENVIRONMENT_VARIABLES.md).

## Application Identity

- `APP_NAME` — default presentation name is `FormyJob API`.
- `APP_ENV`
- `APP_HOST`
- `APP_PORT`

## Database

- `DATABASE_URL`
- `DATABASE_ECHO`
- `DATABASE_POOL_SIZE`
- `DATABASE_MAX_OVERFLOW`
- `DATABASE_POOL_TIMEOUT`

## Authentication

Preserved compatibility values:

- `JWT_ISSUER=TUNTAS`
- `JWT_AUDIENCE=tuntas-api`

Other existing variables include:

- `JWT_SECRET_KEY`
- `ACCESS_TOKEN_TTL_MINUTES`
- `REFRESH_TOKEN_TTL_DAYS`
- `LOGIN_MAX_ATTEMPTS`
- `LOGIN_ATTEMPT_WINDOW_MINUTES`
- `LOGIN_LOCKOUT_MINUTES`
- `REGISTRATION_OTP_DIGITS`
- `REGISTRATION_OTP_EXPIRATION_SECONDS`
- `REGISTRATION_OTP_MAX_ATTEMPTS`
- `REGISTRATION_OTP_RESEND_COOLDOWN_SECONDS`
- `INVITATION_EXPIRATION_SECONDS`
- `OTP_VERIFIER_PEPPER`

## Client IP

- `CLIENT_IP_SOURCE`
- `CLIENT_IP_HEADER`
- `CLIENT_IP_REQUIRE_HEADER`
- `TRUSTED_PROXY_IPS`

## Email

- `EMAIL_PROVIDER`
- `EMAIL_FROM_ADDRESS`
- `RESEND_API_KEY`
- `SMTP_HOST`
- `SMTP_PORT`
- `SMTP_USERNAME`
- `SMTP_PASSWORD`
- `SMTP_FROM_EMAIL`
- `SMTP_USE_TLS`

Existing TUNTAS-prefixed test and bootstrap names remain compatibility identifiers:

- `TUNTAS_BOOTSTRAP_SUPER_ADMIN_EMAIL`
- `TUNTAS_BOOTSTRAP_SUPER_ADMIN_PASSWORD`
- `TUNTAS_TEST_DATABASE_URL`

## Domain Migration

The approved product domains are documentation targets:

- `formyjob.my.id`
- `app.formyjob.my.id`
- `api.formyjob.my.id`

Do not replace working URLs or providers until DNS, TLS and deployment are independently verified.
