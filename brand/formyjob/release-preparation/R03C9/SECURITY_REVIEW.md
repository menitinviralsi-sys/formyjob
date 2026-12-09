# Security Review

R03C9 made no credential or provider change. Secret values remain outside tracked files.
`backend/.env.example` and `backend/.env.staging.example` contain placeholders only.

The backend preserves PostgreSQL `sslmode=verify-full`; staging startup rejects a missing CA file.
The Render start command disables Uvicorn proxy-header rewriting and uses Cloudflare
`CF-Connecting-IP` resolution without trusting caller-controlled forwarding chains.

Health endpoints are non-sensitive and readiness reports only database availability. The CORS origin
is optional and is read from `FRONTEND_URL`. Wildcard origins are not configured.

The repository `.gitignore` continues to exclude `.env`, private keys, certificates, dumps, backups,
and backup identities. No credentials were printed or copied into reports.
