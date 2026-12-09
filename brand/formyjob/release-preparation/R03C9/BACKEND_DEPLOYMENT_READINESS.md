# Backend Deployment Readiness

The FastAPI application entry point and health routes already exist. The start command binds
`0.0.0.0` to Render's dynamic port and disables Uvicorn proxy-header rewriting.

Staging startup remains fail closed unless the database URL uses `verify-full`, the CA file exists,
JWT and OTP secrets meet length requirements, Cloudflare client-IP settings are enabled, and the
selected email provider is configured.

No CORS middleware existed previously. R03C9 adds optional `FRONTEND_URL` configuration and applies
it only when an origin is provided. Native Android clients do not depend on CORS. The live frontend
origin remains owner-provided.

No migration runs automatically. Health readiness executes `SELECT 1` and does not return credentials
or database configuration.
