# FormyJob Web — Phase 3.1 BFF Session Infrastructure

## Status and boundary

This phase adds server-side session infrastructure only. It does not add login, registration,
OTP, logout routes, dashboard protection, backend calls, client-IP forwarding, or deployment
configuration. The migration is defined but was not run against Supabase or any other database.
No database credentials, encryption keys, CSRF secrets, roles, TTL values, or real origins are
provided by this repository.

Gate 0 remains open. Production use is blocked pending G0-01 through G0-06 and the operational
evidence in [PHASE_3_GATE_0_DECISIONS.md](./PHASE_3_GATE_0_DECISIONS.md). G0-08 connection capacity
and latency also require staging evidence. The code must not be described as production-ready
until those gates and a PostgreSQL integration test are complete.

## Components

- `web/db/migrations/0001_create_sessions.sql`: session table and indexes in `web_bff`.
- `web/scripts/migrate-bff-sessions.mjs`: separate web-owned migration runner; it is not run at
  app startup and never invokes Alembic.
- `web/src/lib/bff/config.ts`: server-only validation of required values; TTLs and timeouts have
  no defaults.
- `crypto.ts`, `session-store.ts`, `postgres-session-store.ts`, `postgres-pool.ts`,
  `session-service.ts`, `session-runtime.ts`: opaque IDs, encrypted token storage, PostgreSQL
  persistence, expiry, revocation, key rotation, and runtime construction.
- `refresh-coordinator.ts`: lease/fencing, bounded waiting, one refresh callback invocation, and
  fail-closed handling for uncertain outcomes.
- `cookies.ts`, `origin.ts`, `csrf.ts`: cookie attributes, exact-origin validation, and HMAC
  synchronizer-token primitives. These helpers are not yet wired to route handlers.

## Storage and migration lifecycle

All session queries are schema-qualified to `web_bff`; the runtime never uses the backend
`DATABASE_URL`. The runner reads only `web/db/migrations/*.sql`, takes a PostgreSQL advisory lock,
records SHA-256 checksums in `web_bff.schema_migrations`, and applies each migration transactionally.
It refuses to reapply a changed migration checksum.

The runner bootstraps the `web_bff` schema and its migration registry. The exact database
administrator/migration role and grants required to create that schema are unverified. Do not run
the runner until the owner provisions and verifies the dedicated migration identity and confirms
the target database is a disposable/staging project. Runtime and migration DSNs must be separate;
runtime access must not include schema creation or DDL rights.

The migration adds:

- A 32-byte SHA-256 session-ID hash primary key; the raw opaque cookie value is never persisted.
- `user_id` as backend identity metadata only, without a foreign key or local authorization role.
- AES-GCM ciphertext, 12-byte nonce, key ID, access expiry, idle/absolute expiry, state, lock owner,
  lease expiry, fencing version, row version, credential version, and revocation metadata.
- Expiry indexes and a partial refresh-lease index.

One schema refinement from the Gate 0 table is intentional:

1. `credentials_version` increments only when a new backend token pair has been durably saved. It
   distinguishes a completed rotation from a lease released before the backend request was sent.

The ciphertext column remains `BYTEA NOT NULL` as proposed in Gate 0. On `UNCERTAIN` and `REVOKED`
rows, the encrypted bytes are replaced with a zero-length sentinel, and nonce/key ID are cleared.
Checks require a non-empty ciphertext for `READY`/`REFRESHING` and exactly zero bytes for terminal
states, so no old token ciphertext remains available for retry.

## Required environment configuration

Runtime configuration is lazy and fail-closed: BFF session services cannot be constructed if a
required value is absent or invalid. Configure secrets only in the web service's server-side secret
store; never use `NEXT_PUBLIC_*`.

| Variable | Requirement |
|---|---|
| `BFF_APP_ORIGIN` | Exact public origin, no path/wildcard. HTTPS in production. |
| `BFF_SESSION_DATABASE_URL` | Runtime PostgreSQL DSN with a dedicated least-privilege role. Production requires `sslmode=verify-full` and `sslrootcert`. |
| `BFF_SESSION_KEY_CURRENT_ID` | Current encryption-key version identifier. |
| `BFF_SESSION_KEY_CURRENT_BASE64` | Canonical base64 of exactly 32 random bytes. |
| `BFF_SESSION_KEY_PREVIOUS_ID`, `BFF_SESSION_KEY_PREVIOUS_BASE64` | Optional pair for decrypt-only key rotation; both or neither. |
| `BFF_CSRF_SECRET` | Canonical base64 of exactly 32 random bytes; distinct from every encryption key. |
| `BFF_SESSION_IDLE_TTL_SECONDS` | Required positive integer; no default. |
| `BFF_SESSION_ABSOLUTE_TTL_SECONDS` | Required positive integer; no default and must not exceed the configured backend refresh-token lifetime. |
| `BFF_BACKEND_REFRESH_TOKEN_TTL_SECONDS` | Required actual backend refresh-token lifetime; must be verified before deployment. |
| `BFF_CSRF_TOKEN_TTL_SECONDS` | Required positive integer; no default. |
| `BFF_SESSION_DB_POOL_MAX` | Required positive integer; aggregate capacity must be measured across instances. |
| `BFF_SESSION_DB_CONNECT_TIMEOUT_MS` | Required positive integer. |
| `BFF_REFRESH_HTTP_TIMEOUT_MS` | Required positive integer for the future backend refresh call. |
| `BFF_REFRESH_LOCK_LEASE_SECONDS` | Required positive integer; must exceed the configured refresh HTTP timeout. |
| `BFF_REFRESH_WAIT_TIMEOUT_MS` | Required positive integer for bounded concurrent-request waiting. |
| `BFF_SESSION_MIGRATION_DATABASE_URL` | One-shot migration DSN, separate from runtime; migration runner only. |
| `BFF_SESSION_MIGRATION_CONNECT_TIMEOUT_MS` | Required positive integer for the migration runner. |

`API_BASE_URL` remains the existing server-only API configuration. This phase neither changes nor
uses it. The sample environment file lists names only; it contains no functional placeholder
credentials or guessed TTL values.

## Encryption and key rotation

Token pairs are serialized as a versioned payload and encrypted with AES-256-GCM, a fresh 96-bit
nonce, and an authentication tag. Additional authenticated data binds the format version,
session-ID hash, and key ID. The browser only receives the opaque session ID.

Rotation procedure:

1. Provision a new, independently generated 32-byte key outside source control.
2. Deploy all instances with the new key as current and the former key as previous/decrypt-only.
3. New and lazily re-encrypted session rows use the current key. Keep the previous key available
   while any row references it.
4. Verify the count of rows using the previous key is zero, or deliberately revoke those sessions.
5. Remove the previous key from the secret store and restart all instances.

Unknown key IDs, malformed key lengths, nonce/tag mismatch, corrupted ciphertext, or invalid
payloads fail closed. A decryption failure revokes the local session and clears ciphertext; it is
never retried as plaintext and no replacement key is generated. A database outage while revoking
also fails closed with the store's `503` error.

## Session lifecycle and refresh coordination

PostgreSQL time controls expiry. Creation sets `idle_expires_at` to the earlier of the idle and
absolute deadlines. `touch()` slides only the idle deadline and never moves the absolute deadline;
future route handlers must call it only after successful authentication/authorization. Expired
sessions are unusable even if a browser still holds the cookie. `purgeExpired(batchSize)` is
housekeeping only and is not an authorization check.

Refresh acquisition is an atomic conditional PostgreSQL update from `READY` to `REFRESHING`.
It assigns a UUID owner, bounded lease, and increasing fencing version. No database transaction is
held during the callback/backend request. Other callers wait up to the configured bound and can use
new credentials only after a higher `credentials_version` has been committed.

- The future callback must make exactly one backend HTTP request, use the supplied abort signal,
  and must not retry internally.
- A callback error after invocation is treated as ambiguous: the row becomes `UNCERTAIN`, stored
  ciphertext is erased, and the old refresh token cannot be retried.
- `RefreshRequestNotDispatchedError` may be thrown only when the caller can prove no request bytes
  were sent. Only this explicit case releases the lease while retaining credentials.
- A lease that expires while `REFRESHING` becomes `UNCERTAIN`; expiry never grants another worker
  permission to reuse the old refresh token.
- New credentials are returned to a caller only after the fenced compare-and-swap is persisted.
  Database commit ambiguity fails closed; if the commit succeeded, a later read can use the new
  credential version, otherwise lease recovery makes the row uncertain.

## Cookie, CSRF, and Origin

The cookie helper produces only an opaque session cookie with `HttpOnly`, `SameSite=Lax`, `Path=/`,
no `Domain`, and `Max-Age` bounded by the absolute expiry. HTTPS deployments use
`__Host-fj_session` with `Secure`; local HTTP development uses `fj_session` without `Secure`.
Route handlers must use Next.js async `cookies()` only from server-side request handlers/actions.
No access/refresh token is placed in a cookie, response body, browser storage, or client props.

Mutations must call `assertSameOrigin()` with the configured exact origin and validate
`X-CSRF-Token` using `assertValidCsrfToken()`. Tokens are HMAC-SHA-256 bound to method, session hash
when authenticated, and the configured issue-time TTL. A CSRF check is not authentication or
authorization. No mutation routes or CSRF token-issuance route are added in this phase.

## IP and infrastructure blockers

No client-IP forwarding code is added. OTP is not implemented, `CF-Connecting-IP` is not read from
the browser, and no trusted-proxy claim is made. Cloudflare → Render Web → FastAPI direct-origin
protection and backend peer trust remain blocked under G0-03 through G0-05. Do not pass client
headers through a future BFF until that path is evidenced and backend trust is configured.

## Validation and remaining work

Unit tests use an in-process test double and PostgreSQL query mocks. They do not prove that the DDL,
pooler, TLS CA, database grants, locks, or migrations work against the actual Supabase deployment.
No migration has been run and no production credentials are available.

Before Phase 3.2 login:

1. Obtain approval for the schema, TTLs, restore policy, and ambiguous-refresh re-login behavior.
2. Verify G0-01/G0-02 with a test-only Supabase project and isolated runtime/migration roles.
3. Prove Render/Cloudflare origin protections and leave client-IP forwarding disabled until G0-03
   through G0-05 are closed.
4. Run the web-owned migration against the disposable database, then test locking with at least two
   independent app processes and verify pool/latency budgets (G0-08).
5. Configure secrets in the deployment secret store, verify TLS and fail-closed behavior, and wire
   route handlers only in their approved phases.
