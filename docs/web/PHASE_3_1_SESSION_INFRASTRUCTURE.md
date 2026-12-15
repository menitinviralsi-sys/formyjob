# FormyJob Web — Phase 3.1 BFF Session Infrastructure

## Status and boundary

This phase adds server-side session infrastructure only. It does not add login, registration,
OTP, logout routes, dashboard protection, backend calls, client-IP forwarding, or deployment
configuration. The migration is defined but was not run against Supabase or any other database.
No database credentials, encryption keys, CSRF secrets, roles, TTL values, or real origins are
provided by this repository.

Gate 0 remains open. Production use is blocked pending G0-01 through G0-06 and the operational
evidence in [PHASE_3_GATE_0_DECISIONS.md](./PHASE_3_GATE_0_DECISIONS.md). G0-08 connection capacity
and latency also require staging evidence. Current actual outcomes and responsible owners are in
that document. The code must not be described as production-ready until those gates and a
PostgreSQL integration test are complete.

## Staging-only policy decision

The following policy is explicitly for a verified staging deployment only; it is not a production
configuration or a set of application defaults:

| Policy | Staging decision |
|---|---|
| Idle session TTL | 7 days (`604800` seconds), to be configured only after staging approval. |
| Absolute session TTL | 30 days (`2592000` seconds) only if the actual backend refresh-token lifetime is verified to be at least 30 days. Otherwise staging absolute TTL must be lower and explicitly approved. |
| Ambiguous refresh result | Erase stored credentials, mark the session `UNCERTAIN`, and require sign-in again; never retry the old refresh token. |
| Database restore | Treat every BFF session as invalid before reopening traffic. The restore runbook must delete restored session rows or perform an approved equivalent invalidation. |
| Browser cookie | `HttpOnly`, `Secure`, `SameSite=Lax`; opaque session ID only. |
| Backend tokens | AES-256-GCM encrypted at rest; server-side only. |
| Secret defaults | None. Keys, database credentials, and origins are provisioned outside the repository. |

These settings are not added as runtime defaults and are not configured in production. The
backend's actual refresh-token lifetime has not been verified, so the 30-day staging absolute TTL
condition is currently **OPEN**.

## Components

- `web/db/migrations/0001_create_sessions.sql`: session table and indexes in `web_bff`.
- `web/db/provisioning/0001_staging_roles_and_schema.sql` and
  `0002_staging_runtime_sessions_grants.sql`: owner-run staging-only provisioning templates; not
  migrations and not executed.
- `web/scripts/migrate-bff-sessions.mjs`: separate web-owned migration runner; it is not run at
  app startup and never invokes Alembic.
- `web/scripts/run-bff-postgres-integration.mjs` and
  `web/tests/integration/postgres-session-store.integration.test.ts`: explicit opt-in integration
  harness requiring separate TLS-verified test DSNs and a disposable-database confirmation.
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
It refuses to reapply a changed migration checksum. It verifies that `web_bff` already exists and
does not create schemas or require database-level `CREATE` privileges.

The database owner must first review and, only after confirming the isolated staging project,
manually execute `web/db/provisioning/0001_staging_roles_and_schema.sql`. This creates the staging
roles and schema, grants migration `USAGE, CREATE` only on `web_bff`, and gives runtime only schema
`USAGE`. It does not set passwords. Set each login password separately through the approved
database secret-management procedure (for example, an interactive `psql \password` prompt); never
put it in SQL, command arguments, chat, logs, or source control. The migration role cannot create
databases or drop the schema.

After the web-owned migration succeeds, run
`web/db/provisioning/0002_staging_runtime_sessions_grants.sql` as the migration/table owner or
database owner. It grants runtime only `SELECT`, `INSERT`, `UPDATE`, and `DELETE` on
`web_bff.sessions`; it grants no access to `schema_migrations`, future tables, or business schemas.
Verify inherited/default privileges separately; these scripts do not revoke or alter backend
business grants. The two DSNs must use distinct identities, and the runtime DSN must not be the
backend `DATABASE_URL`.

### Staging database verification checklist

The database owner must complete and retain redacted evidence for each item:

- [ ] Confirm the project reference, region, and database are disposable staging/test-only.
- [ ] Confirm the database is not the production project and is not the backend's business database.
- [ ] Confirm the migration and runtime login roles are distinct and have separate passwords stored
  only in the approved secret store.
- [ ] Confirm direct/session pooler hostnames and the aggregate connection limit.
- [ ] Confirm `sslmode=verify-full`, the CA certificate file/secret, and successful TLS
  verification from the same environment that will run the migration/test.
- [ ] Confirm `web_bff` exists and is owned by the database owner or an approved schema owner.
- [ ] Confirm migration role can `USAGE, CREATE` only in `web_bff`; it cannot create databases,
  alter business schemas, or grant itself additional privileges.
- [ ] Confirm runtime role can connect and operate only `web_bff.sessions`; it cannot read
  `schema_migrations`, access business tables, or execute DDL.
- [ ] Confirm the migration runner records checksums and that a changed migration checksum is
  rejected.
- [ ] Confirm pool budget, p95 latency, timeout behavior, and readiness under a limited staging load.
- [ ] Delete or invalidate every test session after the integration run.

Do not mark any checklist item VERIFIED from SQL text alone. The evidence must come from a
controlled connection to the isolated staging database.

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

Integration-only values are separate from runtime configuration:

| Variable | Requirement |
|---|---|
| `BFF_SESSION_TEST_DB_ISOLATED` | Exact confirmation `CONFIRMED_DISPOSABLE_STAGING`; required before the harness can migrate or connect. |
| `BFF_SESSION_TEST_MIGRATION_DATABASE_URL` | TLS-verified DSN using the dedicated staging migrator. |
| `BFF_SESSION_TEST_RUNTIME_DATABASE_URL` | TLS-verified DSN using the distinct staging runtime role; same database as migration DSN. |
| `BFF_SESSION_TEST_CONNECT_TIMEOUT_MS` | Explicit positive connection timeout. |

The harness rejects missing confirmation, identical role names, mismatched host/database, or DSNs
without `sslmode=verify-full` and `sslrootcert`. It removes general `DATABASE_URL` and runtime
session DSNs from child processes. It runs only with
`npm run test:bff:integration`; ordinary `npm test` does not run or connect to a database.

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

### Cloudflare and Render verification runbook

No infrastructure change or live request was made for this task. The following evidence must be
collected by the respective owners in staging before the corresponding status can become VERIFIED:

1. **Cloudflare owner:** record the verified web hostname, proxied DNS status, TLS mode, and the
   approved origin-protection mechanism. Do not share tokens or account identifiers in this report.
2. **Render owner:** confirm the exact Web Service origin and whether direct `onrender.com` ingress
   can be restricted. From a controlled external client, test both the Cloudflare hostname and the
   direct Render hostname; capture redacted status/headers proving direct-origin bypass is blocked.
   A Cloudflare-proxied DNS record alone is not origin protection.
3. **Web/API owners:** from the actual staging BFF, make a controlled request to the configured
   FastAPI endpoint. Record the immediate socket peer and redacted forwarding-header chain. Attempt
   browser-supplied `CF-Connecting-IP` and `X-Forwarded-For` spoofing and verify they are discarded
   or overwritten at a trusted edge.
4. **Backend owner:** keep `TRUSTED_PROXY_IPS` empty until the immediate peer and trusted header
   chain are evidenced. Then seek separate approval before configuring any exact trusted ranges.
5. **All owners:** do not enable OTP/IP forwarding until both the BFF ingress and BFF→API route are
   verified. Never forward a client-provided `CF-Connecting-IP` header.

## Integration validation and current result

Unit tests use an in-process test double and PostgreSQL query mocks. They do not prove that the DDL,
pooler, TLS CA, database grants, locks, or migrations work against an actual PostgreSQL deployment.
The opt-in integration test covers migration/index discovery, runtime DDL denial and business-table
access, CRUD, ciphertext persistence, concurrent refresh, expired-lease uncertainty, and store
failure mapping. It is not part of `npm test`.

**Actual result for this preparation:** the process environment did not contain
`BFF_SESSION_TEST_MIGRATION_DATABASE_URL`, `BFF_SESSION_TEST_RUNTIME_DATABASE_URL`, or
`BFF_SESSION_TEST_DB_ISOLATED`. No connection, provisioning SQL, or migration was attempted. The
PostgreSQL integration test is therefore **BLOCKED**, not passed. Unit tests remain mock-based and
must not be reported as PostgreSQL integration evidence.

## Backend source contract verification

Source verification is complete for the application contract, but deployment evidence remains
blocked:

- `REFRESH_TOKEN_TTL_DAYS` has a source/default of 30 days, but actual staging/production
  configuration is not proven.
- Refresh uses opaque random tokens, SHA-256 lookup, rotation, `ROTATED` replay detection, and
  family-wide `REUSE` revocation. Logout revokes only the supplied refresh row for the authenticated
  user.
- Registration flow is request OTP -> optional explicit verify -> account. Account creation itself
  invokes verify, so a separate verify call is not required. Account consumes only a `VERIFIED`
  challenge.
- A new request invalidates the prior `PENDING` challenge after cooldown. Email failure maps to
  `503`, after the challenge has already been committed as `PENDING`.
- Auth/workspace endpoints are `/auth/login`, `/auth/refresh`, `/auth/logout`, `/auth/me`,
  `/workspaces`, and `/workspaces/{workspace_id}`. Read access uses personal ownership or active
  team membership; SUPER_ADMIN has special team visibility.

The relevant backend integration tests could not execute because
`TUNTAS_TEST_DATABASE_URL` was absent. The local test run reported 37 skips. A separate unit run
reported 48 passes for OTP API/verifier/client-IP/config behavior. These results do not prove a
PostgreSQL deployment or actual FastAPI staging behavior.

Before Phase 3.2 login:

1. Confirm the staging project and execute the two provisioning steps only by the database owner.
2. Verify TLS/CA, pooler, roles, grants, migration and integration tests against the isolated
   database.
3. Verify Render/Cloudflare origin protections; keep client-IP forwarding disabled until G0-03
   through G0-05 are closed.
4. Verify the backend refresh-token TTL before configuring the conditional 30-day staging absolute
   TTL.
5. Measure aggregate connections/latency and complete G0-08. Only then consider opening Phase 3.2.
