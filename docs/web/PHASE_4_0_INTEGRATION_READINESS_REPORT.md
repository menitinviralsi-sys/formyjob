# FormyJob Web — Phase 4.0 Integration Readiness Report

Date: 16 December 2026
Phase: 4.0 — Audit-only readiness assessment for connecting FormyJob Web with the existing FastAPI backend
Overall verdict: **NO-GO for integration activation** (audit complete; no integration, auth, routes, contracts, or infrastructure changed)

> **Tindak lanjut dokumentasi (Phase 4.1A/4.1B):** Laporan ini adalah snapshot audit Phase 4.0; status Gate 0 dan verdict NO-GO tidak berubah. Perbaikan metadata production (localhost `og:image`) diimplementasikan pada Phase 4.1A (`docs/web/PHASE_4_1A_HARDENING_REPORT.md`). Investigasi lanjutan sumber `Access-Control-Allow-Origin: *` (lihat §5.1, §6.2, §7 B-13, dan §9 Phase 4.1 butir 11) tercatat di `docs/web/PHASE_4_1B_ACAO_INVESTIGATION.md`: header tersebut berasal dari lapisan static/CDN Vercel, bukan source/config aplikasi; mekanisme persis di dalam Vercel dan perbaikan Dashboard-nya masih belum terverifikasi. Tidak ada status Gate 0 yang diubah menjadi PASS.

## 1. Executive summary

Phase 4.0 audited whether the existing FormyJob Web application (`web/`, Next.js on Vercel) is ready to connect to the existing FastAPI backend staging service (`https://formyjob-api-staging.onrender.com`, prefix `/api/v1`) through the BFF design approved in Phase 3. This phase was strictly audit-only: no Route Handlers, middleware, authentication, BFF routes, backend changes, database migrations, contract changes, Vercel/Render/Supabase configuration, DNS, email, Android, or existing PREVIEW behavior were changed.

What is verified and available:

- Public production web `https://formyjob.my.id` returns HTTP 200 for `/`, `/login`, `/register`, and `/workspaces` with verified TLS, HSTS (`max-age=63072000`), `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy`, `Permissions-Policy`, and no `X-Powered-By` header. Pages still explicitly show `PREVIEW` / `Belum aktif`; no production authentication is active.
- Existing staging FastAPI is reachable read-only: `GET /api/v1/health/live` 200 (~0.347 s), `GET /api/v1/health/ready` 200 (~0.472 s), protected `GET /api/v1/workspaces` without Bearer returns 401, and public `/openapi.json` returns 200 (~63,040 bytes) with 35 paths, 48 operations, 36 schemas, and an `HTTPBearer` security scheme. A prior cold start of ~24.798 s was observed. Staging availability is not proof of production readiness.
- Source includes a server-only typed API client, 45 of 48 typed endpoint wrappers, response schemas, error normalization/redaction, an unwired BFF session infrastructure (AES-256-GCM token encryption, opaque hashed session IDs, `__Host-fj_session` cookie rules, Origin and HMAC CSRF validation, PostgreSQL CAS/lease/fencing store, single-flight refresh with `UNCERTAIN` fail-closed behavior), SQL migration/provisioning artifacts, and an opt-in PostgreSQL integration harness.
- Audit-time verification reran `npm test` in `web/`: 10 test files, 80 tests passed. This is mock/unit evidence only and does not prove database, backend, auth, or production integration.

What blocks activation:

1. **Gate 0 remains open.** G0-01 through G0-05 and G0-08 are BLOCKED; G0-06 is OPEN; G0-07 is VERIFIED for source contract only with deployment timeout testing pending; G0-09 is RISK.
2. **No BFF routes are wired.** There is no `route.ts`, `middleware.ts`, or `proxy.ts` in `web/src`; pages still import the preview repository and `getFormyJobRepository()` returns `previewDataRepository`.
3. **Deployment topology changed from prior phase assumptions.** Phase 3.1–3.5 assumed Cloudflare → Render Web Service with Render environment variables. Actual production web is Vercel serverless behind Cloudflare DNS (`formyjob.my.id` A records `216.198.79.1`/`64.29.17.1`, NS Cloudflare; HTTP responses report `Server: Vercel` and do not show Cloudflare proxy headers as observed in Phase 3.5/4.0 checks). Vercel env availability, secret storage, secret rotation, region, function timeout, and serverless connection pooling have not been verified.
4. **Strict TLS on Vercel serverless is unproven.** The BFF config requires `sslmode=verify-full` and `sslrootcert` in production, but no CA certificate file exists in the repository. Whether a readable CA path can be supplied on the Vercel serverless filesystem is NOT VERIFIED.
5. **No dashboard/credential access.** Vercel, Render, and Supabase dashboards/APIs were not inspected. No Supabase connection, migration, role provisioning, or environment variable presence check was performed. Environment values must not be assumed.
6. **Contract and coverage gaps.** Three sync-conflict endpoints remain unwrapped; some web Zod response schemas require fields that OpenAPI marks optional; no authenticated or live response contract validation has occurred; several backend endpoints/fields required by the current UI do not exist.

**Conclusion:** Phase 4.0 is complete as an audit, but Phase 4.1+ work must not activate integration, authentication, BFF routes, or page data switching until the blockers and Gate 0 evidence listed in this report are resolved with real deployment evidence.

## 2. Scope, method, and evidence limits

In scope:

- Read-only source audit of `web/` BFF, API client/endpoints/schemas/errors/logging/url/mappers, repository seam, database migrations/provisioning, migration and integration-test scripts, `next.config.ts`, `.env.example`, `package.json`, and `render.yaml`.
- Review of prior phase evidence: `PHASE_3_GATE_0_DECISIONS.md`, `PHASE_3_1_SESSION_INFRASTRUCTURE.md`, `PHASE_3_4_API_INTEGRATION_PLAN.md`, `PHASE_3_4_INTEGRATION_REPORT.md`, `PHASE_3_5_DEPLOYMENT_REPORT.md`, relevant `PHASE_2_BFF_DESIGN.md` sections, and `docs/deployment/ENVIRONMENT_VARIABLES.md`.
- Public, unauthenticated, read-only HTTP checks against `https://formyjob.my.id` and `https://formyjob-api-staging.onrender.com`.
- Unit/mock test rerun (`npm test`) in `web/`.

Out of scope / not performed:

- No integration activation, no auth routes, no contracts changed, no writes to backend/database/Supabase/Render/Vercel/Cloudflare/DNS/email/Android, no deployment or migration.
- No credentials, tokens, passwords, DSNs, or secret values were requested, inspected, printed, or written. No environment variable values are invented.
- No Vercel/Render/Supabase dashboard, CLI, or API inspection was possible.
- No real authentication, OTP, workspace, business-data, or PostgreSQL integration calls were executed.
- Public read-only staging checks do not validate authenticated flows, response body conformance, production API availability, or database behavior.

Status vocabulary used in this report: `PASS`, `PARTIAL`, `BLOCKED`, `NOT VERIFIED`. Gate 0 items also retain their recorded status from `PHASE_3_GATE_0_DECISIONS.md` without upgrade.

## 3. Component status

| Component | Status | Evidence and gap |
|---|---|---|
| FastAPI staging read-only availability | **PARTIAL** | Health live/ready 200, `/openapi.json` 200, unauthenticated protected endpoint 401; auth/OTP/business flows not exercised; cold start ~24.8 s; staging only. |
| API contract inventory and typed wrapper coverage | **PARTIAL** | OpenAPI staging: 35 paths, 48 operations; `web/src/lib/api/endpoints.ts` wraps 45. Unwrapped: `GET /sync/conflicts`, `GET /sync/conflicts/{conflict_id}`, `POST /sync/conflicts/{conflict_id}/resolve`. |
| Live API response schema conformance | **NOT VERIFIED** | Zod schemas require some fields OpenAPI marks optional (e.g., `TokenResponse.token_type`, matter summary and some invitation fields); no authenticated/live response validation performed. |
| Typed API client source and security controls | **PARTIAL** | Server-only client, header allowlist, timeout with abort, no auto-retry/auto-refresh, error normalization, 409 conflict parsing, log redaction; mock unit tests only. No route currently supplies client IP. |
| BFF session infrastructure source | **PARTIAL** | Implemented: config validation, AES-256-GCM credential encryption with AAD and key IDs, SHA-256 hashed opaque session IDs, cookie/Origin/CSRF helpers, PostgreSQL CAS/lease/fencing store, single-flight refresh with `UNCERTAIN` fail-closed. Unit-tested with mocks; PostgreSQL integration not executed; not wired to any route. |
| BFF configuration validation source | **PASS** | Strict Zod validation in `web/src/lib/bff/config.ts`: exact HTTPS origin and strict TLS URL in production, canonical base64 32-byte keys/separation rules, TTL ordering, lock lease > refresh timeout. Actual deployment env values are covered separately below. |
| BFF Route Handlers (login/register/logout/refresh) | **BLOCKED** | No `route.ts`, `middleware.ts`, or `proxy.ts` exists in `web/src`; authentication/session code is not wired; Gate 0 unresolved. |
| Web UI data integration | **BLOCKED** | Pages still use `previewRepository`; `getFormyJobRepository()` returns `previewDataRepository`; `/login` and `/register` remain PREVIEW placeholders. |
| Sync conflict wrapping and resolution UX | **BLOCKED** | 3 sync-conflict operations unwrapped; no approved conflict-resolution flow or UI; only 409 payload mapping exists. |
| Session schema, migration runner, provisioning SQL | **PARTIAL** | `web_bff.sessions` constraints/checks/indexes, `web_bff.schema_migrations`, staging role/schema provisioning and runtime grants (limited to `web_bff.sessions`), advisory-lock/checksum migration runner reviewed. Never executed; Supabase roles/schema/grants not verified. |
| PostgreSQL integration test harness | **NOT VERIFIED** | Opt-in harness requires `BFF_SESSION_TEST_DB_ISOLATED=CONFIRMED_DISPOSABLE_STAGING`, separate TLS-verified migration/runtime DSNs; no disposable database or DSNs available; not run. |
| Production web availability and security headers | **PARTIAL** | `https://formyjob.my.id` routes 200 with verified TLS and expected security headers; content still PREVIEW; `og:image` is `http://localhost:3000/brand/og-image.png`; `Access-Control-Allow-Origin: *` observed on `/`; no repo Vercel config. |
| Production web deployment configuration auditability | **NOT VERIFIED** | No `vercel.json` or visible `.vercel` project config in repository (`.vercel` ignored); project/env/region/build settings could not be inspected. |
| Vercel runtime environment variables and secrets | **NOT VERIFIED** | No dashboard/API access; no evidence that required server-only variables exist in Vercel Production/Preview environments; values must not be assumed. |
| Vercel serverless ↔ Supabase TLS and pooling | **NOT VERIFIED** | `sslrootcert` filesystem availability on Vercel, `pg` pool lifecycle per serverless instance, Supabase pooler mode/limits, and aggregate connection budget unverified; no CA file in repository. |
| Client IP path for OTP (edge → BFF → FastAPI) | **BLOCKED** | G0-03/G0-04/G0-05 unresolved; staging backend config uses `CLIENT_IP_SOURCE=cloudflare`, `CLIENT_IP_HEADER=CF-Connecting-IP`, `CLIENT_IP_REQUIRE_HEADER=true`, `TRUSTED_PROXY_IPS=""`; no BFF route forwards validated client IP. |
| Backend production API readiness | **NOT VERIFIED** | Only staging API evidence exists; no production API hostname/health verified; staging health does not establish production readiness. |
| Repository secrets hygiene (audited surfaces) | **PASS** | No secrets found in audited web source/docs/templates; `.env.example` contains placeholders only; `.env.local` is ignored and only non-secret localhost/public key names were observed; no credentials created. |
| Gate 0 closure | **BLOCKED** | G0-01–G0-05 and G0-08 BLOCKED; G0-06 OPEN; G0-07 source-verified only; G0-09 RISK. See Section 8. |

## 4. API and OpenAPI contract assessment

### 4.1 Staging OpenAPI snapshot (read-only)

| Property | Observed value |
|---|---|
| Source | `https://formyjob-api-staging.onrender.com/openapi.json` (HTTP 200, ~63,040 bytes) |
| Title / version | `FormyJob API` / `0.1.0` |
| Paths / operations / schemas | 35 paths / 48 operations / 36 schemas |
| Security scheme | `HTTPBearer` |
| Public/inherited security | Health live/ready, `POST /auth/login`, `POST /auth/refresh`, and registration OTP endpoints (`POST /registration/otp/request`, `POST /registration/otp/verify`, `POST /registration/account`) have no `HTTPBearer` override in OpenAPI; all other operations declare `HTTPBearer` |
| Staging health recheck | `GET /api/v1/health/live` 200 (~0.347 s), `GET /api/v1/health/ready` 200 (~0.472 s), TLS verify 0 |
| Protected endpoint smoke | `GET /api/v1/workspaces` without Bearer returns 401 |
| Cold start history | ~24.798 s observed in an earlier Phase 3.x check; current warm checks are sub-second |

Staging connectivity does not prove production API availability, production data safety, or authenticated flow correctness. No login, refresh, OTP, workspace, or mutation request was sent.

### 4.2 Wrapper coverage (45 of 48 operations)

`web/src/lib/api/endpoints.ts` exposes typed wrappers for 45 operations across the following domains. Prefix `/api/v1` is normalized by `web/src/lib/api/url.ts`.

| Domain | Wrapped operations |
|---|---|
| Health (2) | `GET /health/live`, `GET /health/ready` |
| Auth (4) | `POST /auth/login`, `POST /auth/refresh`, `POST /auth/logout`, `GET /auth/me` |
| Registration (3) | `POST /registration/otp/request`, `POST /registration/otp/verify`, `POST /registration/account` |
| Workspace and member (8) | `GET /workspaces`, `POST /workspaces`, `GET /workspaces/{workspace_id}`, `GET /workspaces/{workspace_id}/organization-position`, `GET /workspaces/{workspace_id}/members`, `POST /workspaces/{workspace_id}/members`, `PATCH /workspaces/{workspace_id}/members/{user_id}`, `DELETE /workspaces/{workspace_id}/members/{user_id}` |
| Matter (7) | `GET /workspaces/{workspace_id}/matters`, `POST /workspaces/{workspace_id}/matters`, `GET /matters/{matter_id}`, `PATCH /matters/{matter_id}`, `DELETE /matters/{matter_id}`, `POST /matters/{matter_id}/restore`, `GET /matters/{matter_id}/timeline` |
| Task (6) | `GET /matters/{matter_id}/tasks`, `POST /matters/{matter_id}/tasks`, `GET /tasks/{task_id}`, `PATCH /tasks/{task_id}`, `DELETE /tasks/{task_id}`, `POST /tasks/{task_id}/restore` |
| Follow-up (6) | `GET /matters/{matter_id}/follow-ups`, `POST /matters/{matter_id}/follow-ups`, `GET /follow-ups/{follow_up_id}`, `PATCH /follow-ups/{follow_up_id}`, `DELETE /follow-ups/{follow_up_id}`, `POST /follow-ups/{follow_up_id}/restore` |
| Invitation (9) | `POST /invitations/otp/request`, `POST /invitations/otp/verify`, `POST /invitations`, `GET /invitations`, `GET /invitations/available`, `GET /invitations/mine`, `POST /invitations/{invitation_id}/resend`, `POST /invitations/{invitation_id}/revoke`, `POST /invitations/{invitation_id}/accept` |

### 4.3 Unwrapped operations (3 of 48)

The following sync-conflict operations exist in backend source and OpenAPI staging but have no typed wrapper in `web/src/lib/api/endpoints.ts`:

- `GET /sync/conflicts`
- `GET /sync/conflicts/{conflict_id}`
- `POST /sync/conflicts/{conflict_id}/resolve`

The API client can parse and surface a `409 SyncRevisionConflict` payload, but there is no wrapper, repository method, route, or UI for listing, inspecting, or resolving conflicts. This is a coverage gap, not a contract change request.

### 4.4 Live response schema conformance (strictness risk)

Web Zod response schemas are stricter than the published OpenAPI component schemas for several fields. OpenAPI marks these fields optional, while the web schema requires the key to be present (and in some cases non-null or a literal). The backend source is expected to emit them, but this has not been validated against live responses.

| OpenAPI schema | Field(s) optional in OpenAPI | Web schema requirement (`web/src/lib/api/schemas.ts`) | Risk if backend omits or returns null |
|---|---|---|---|
| `TokenResponse` | `token_type` | Required literal `"bearer"` | Login/refresh response parsing fails |
| `WorkspaceSummary` / `WorkspaceDetail` | `workspace_role`, `organization_position` | Required keys, nullable string | Workspace list/detail parsing fails if keys absent |
| `MatterResponse` | `total_tasks`, `completed_tasks`, `pending_tasks`, `calculated_progress_percentage` | All four required numbers | Matter parsing fails if keys absent |
| `InvitationResponse` | `inviter_organization_position`, `target_organization_position`, `supervisor_user_id` | Required keys, nullable | Invitation list/detail parsing fails if keys absent |

Decision needed before activation: either verify live staging responses always include these keys with the expected types, or relax the web schemas to match the published contract (with explicit unavailable/unknown handling). No contract was changed in Phase 4.0.

### 4.5 Behavioral and shape cautions from the contract audit

- **Registration OTP order:** request OTP, then submit the OTP directly to `POST /registration/account`. The account endpoint verifies the challenge itself. Calling `POST /registration/otp/verify` first transitions the challenge to `VERIFIED`, after which `POST /registration/account` with the same OTP fails `422`. Any web flow must not treat `/registration/otp/verify` as a mandatory pre-step.
- **Delete semantics:** `DELETE /matters/{id}`, `DELETE /tasks/{id}`, and `DELETE /follow-ups/{id}` return `200 SyncMutationAcknowledgement` (not `204`). Web expects `deleted_at` and `deleted_by` in that payload.
- **Restore argument location:** matter restore sends `operation_id` in the JSON body (`MatterRestoreRequest`); task and follow-up restore use the `operation_id` query parameter. Wrappers already reflect this, but route handlers must preserve it.
- **Refresh rotation:** refresh tokens are non-idempotent and rotated; reuse is detected by backend. The BFF must not automatically retry an ambiguous refresh request. The Phase 3.1 refresh coordinator implements single-flight leasing and fails closed to `UNCERTAIN` on ambiguity; this is source/unit verified but deployment timeout behavior is untested.
- **Logout:** `POST /auth/logout` returns `204` with no JSON and requires a Bearer access token plus the refresh token in the body. Logout is idempotent if the refresh token is not found.
- **OTP client IP:** backend staging config uses `CLIENT_IP_SOURCE=cloudflare`, `CLIENT_IP_HEADER=CF-Connecting-IP`, `CLIENT_IP_REQUIRE_HEADER=true`, and `TRUSTED_PROXY_IPS=""`; the OTP request path depends on a trusted client-IP chain (G0-03/G0-04/G0-05). Browser-supplied `CF-Connecting-IP` must not be forwarded by the BFF.
- **Errors:** FastAPI validation errors return `422` with structured `detail`; domain errors may be string or structured detail. The client normalizes these and redacts secrets before logging.
- **Operation IDs:** `operation_id` applies to mutating workspace/matter/task/follow-up/sync endpoints as documented in `PHASE_2_BFF_DESIGN.md`; it does not apply to auth, registration, or workspace GET endpoints.

### 4.6 Endpoints and fields not available in the existing backend

No backend endpoint was found for logout-all, session/device listing, access-token revocation, profile/password update, settings/preferences (language, timezone, notification/reminder preferences), workspace update/delete/description, a global user directory/profile display name, task priority, follow-up channel, or forgot/reset password.

Fields not provided or only partially provided by the current contract include: workspace list `updated_at` (detail only), matter `client`/owner display name, task priority/assignee display name, follow-up `title`/`channel`/owner display name, member name/email (IDs only), and profile display name/timezone. `web/src/lib/data/api-mappers.ts` marks such values explicitly as `TIDAK_TERSEDIA` rather than inventing data. These gaps require product decisions and must not be filled with mock substitutes when integration activates.

### 4.7 API client and endpoint foundation assessment

- `web/src/lib/api/client.ts` is server-only (`server-only` import), builds URLs from a normalized base, enforces a header allowlist, supports optional Bearer and optional validated client IP, uses an `AbortController` timeout/race, performs no automatic retry or automatic refresh, and parses JSON/empty/`204` responses against a Zod schema.
- `web/src/lib/api/errors.ts` normalizes configuration, timeout, abort, network, HTTP, invalid-response, and `409 REVISION_CONFLICT` cases; `web/src/lib/api/logging.ts` redacts Bearer tokens/JWTs/URL credentials/secret fields and truncates/sanitizes log values.
- `web/src/lib/api/client-ip.ts` validates a single IPv4/IPv6 address; no route currently supplies it. Supplies must only come from a verified trusted edge chain.
- `web/src/lib/env/server.ts` validates `API_BASE_URL` (absolute http(s), no credentials/query/fragment) and `API_REQUEST_TIMEOUT_MS` (default 10,000 ms, range 1,000–120,000 ms).
- Unit tests mock `fetch`; they verify request construction, headers, error paths, and redaction but are not evidence of live API conformance.

## 5. Deployment topology and platform configuration

### 5.1 Actual topology versus Phase 3.1–3.5 assumptions

Phase 3.1–3.5 documented a Cloudflare → Render Web Service topology for the web app. Phase 3.5 could not deploy publicly from this environment and left `render.yaml` untouched. Production web is now observed as a Vercel deployment:

| Observation | Result |
|---|---|
| Production URL | `https://formyjob.my.id` |
| Server header | `Server: Vercel` on `/` and route responses |
| DNS A records | `216.198.79.1`, `64.29.17.1` |
| DNS NS | Cloudflare nameservers |
| Cloudflare proxy headers | Not observed on responses during the check; exact DNS-only vs proxied status and origin-protection mechanism are NOT VERIFIED |
| Page status | `/`, `/login`, `/register`, `/workspaces` return 200 with verified TLS |
| Preview state | `/login` and `/register` contain `PREVIEW` and `Belum aktif`; no functional auth forms are active |
| Security headers | `Strict-Transport-Security: max-age=63072000`, `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: strict-origin-when-cross-origin`, `Permissions-Policy: camera=(), microphone=(), geolocation=()`, no `X-Powered-By` |
| Unexpected observations | `Access-Control-Allow-Origin: *` on `/`; `og:image` is `http://localhost:3000/brand/og-image.png` |
| Repository Vercel config | No `vercel.json` and no visible `.vercel` project directory; `.vercel` is ignored |

**Follow-up reference:** Phase 4.1A hardened production metadata (`docs/web/PHASE_4_1A_HARDENING_REPORT.md`). Phase 4.1B (`docs/web/PHASE_4_1B_ACAO_INVESTIGATION.md`) investigated the observed `Access-Control-Allow-Origin: *` and identified the Vercel static/CDN layer for static/prerendered responses; the exact Vercel mechanism still requires dashboard/support verification. Neither follow-up changes Gate 0 status.

Consequences that must be resolved before integration activation:

| Area | Gap | Status |
|---|---|---|
| Environment variable availability | Server-only BFF/API variables must be configured in the Vercel project for the target environment; they are not inherited from Render and are not in the repository. Presence/value is unknown. | **NOT VERIFIED** |
| Secret management and rotation | Secret store behavior, access control, rotation procedure, and redeploy requirements on Vercel are not documented/verified. | **NOT VERIFIED** |
| `sslrootcert` CA path | Production config requires `sslmode=verify-full` and `sslrootcert`, but no CA file exists in the repo. Whether a readable CA path can be delivered to and read by a Vercel serverless function at runtime is unproven. | **NOT VERIFIED** |
| Serverless connection pooling | `getBffSessionPool()` creates a lazy `pg.Pool` per serverless instance with per-instance `max`. Vercel may create many concurrent instances; aggregate Supabase connections and pooler behavior are unmeasured. | **BLOCKED (G0-08)** |
| Cold start and function duration | Staging API cold start was ~24.8 s; default `API_REQUEST_TIMEOUT_MS` is 10,000 ms. Vercel function max duration for the project plan/configuration is unknown; refresh lease/wait must fit both backend and platform limits. | **NOT VERIFIED** |
| Client IP chain for OTP | Vercel/edge request headers differ from the Cloudflare `CF-Connecting-IP` chain expected by staging backend config; no BFF route supplies a validated client IP and browser-supplied headers must not be trusted. | **BLOCKED (G0-03/G0-04/G0-05)** |
| Region and latency | Vercel function region, Supabase region, and Render backend region alignment are not verified. | **NOT VERIFIED** |
| Build-time public env hygiene | `og:image` pointing to `http://localhost:3000/...` suggests `NEXT_PUBLIC_APP_URL` was unset/local at build; exact cause is NOT VERIFIED. `NEXT_PUBLIC_*` values are inlined at build time. | **PARTIAL** |
| Reproducible deployment config | Without `vercel.json`, build settings, headers, function regions, and environment scope are dashboard-managed and not auditable from the repository. | **NOT VERIFIED** |
| CORS header | `Access-Control-Allow-Origin: *` on `/` is not declared in `next.config.ts`; origin of this header was unknown at Phase 4.0 audit time. Follow-up Phase 4.1B (`docs/web/PHASE_4_1B_ACAO_INVESTIGATION.md`) traced it to the Vercel static/CDN layer for static/prerendered responses; exact Vercel mechanism and any dashboard remediation remain unverified. Same-origin BFF cookies are not affected by wildcard CORS alone, but this must be understood and hardened before auth routes exist. | **NOT VERIFIED** |

### 5.2 Environment variable names and requirements (no secret values)

The table below lists variable names and requirements only. No value, DSN, key, secret, or origin is invented or reproduced. Actual presence in Vercel/Render/Supabase is **NOT VERIFIED** unless stated.

#### Web build/runtime variables

| Variable | Exposure | Requirement | Current evidence |
|---|---|---|---|
| `NEXT_PUBLIC_APP_NAME` | Public, build-time | Public application name; never a secret. | Template placeholder only; Vercel value NOT VERIFIED |
| `NEXT_PUBLIC_APP_URL` | Public, build-time | Exact public canonical origin once approved; must be set before build because Next.js inlines it. | Vercel value NOT VERIFIED; production HTML shows localhost `og:image` |
| `API_BASE_URL` | Server-only runtime | Absolute http(s) base URL of the selected backend, ending in `/api/v1`; production should use HTTPS and a verified API host. | Vercel value NOT VERIFIED; `.env.example` shows local/staging examples only |
| `API_REQUEST_TIMEOUT_MS` | Server-only runtime, optional | Integer 1,000–120,000 ms; default 10,000. Must be set considering observed staging cold start (~24.8 s) before activation. | Vercel value NOT VERIFIED |
| `BFF_APP_ORIGIN` | Server-only runtime, required on BFF activation | Exact origin only (no path/trailing slash/credentials); production validation requires `https://` and exact equality with `Origin`. | NOT VERIFIED |
| `BFF_SESSION_DATABASE_URL` | Server-only secret, required on BFF activation | Runtime least-privilege DB role; production validation requires `sslmode=verify-full` plus non-empty `sslrootcert`; must not be backend owner/`DATABASE_URL` credentials. | NOT VERIFIED |
| `BFF_SESSION_KEY_CURRENT_ID` | Server-only, required on BFF activation | Key identifier matching `^[A-Za-z0-9._-]{1,64}$`. | NOT VERIFIED |
| `BFF_SESSION_KEY_CURRENT_BASE64` | Server-only secret, required on BFF activation | Canonical base64 encoding of exactly 32 random bytes for AES-256-GCM. | NOT VERIFIED |
| `BFF_SESSION_KEY_PREVIOUS_ID` | Server-only, optional rotation | Must be configured together with previous value and differ from current ID; decrypt-only. | Not observed |
| `BFF_SESSION_KEY_PREVIOUS_BASE64` | Server-only secret, optional rotation | Canonical base64 of exactly 32 bytes; must differ from current key and CSRF secret. | Not observed |
| `BFF_CSRF_SECRET` | Server-only secret, required on BFF activation | Canonical base64 of exactly 32 bytes; must differ from all encryption keys. | NOT VERIFIED |
| `BFF_SESSION_IDLE_TTL_SECONDS` | Server-only, required on BFF activation | Positive integer; must be <= absolute TTL. Staging proposal only; no default in code. | NOT VERIFIED |
| `BFF_SESSION_ABSOLUTE_TTL_SECONDS` | Server-only, required on BFF activation | Positive integer; must be <= verified backend refresh-token TTL. Staging proposal requires G0-06 evidence before use. | NOT VERIFIED |
| `BFF_BACKEND_REFRESH_TOKEN_TTL_SECONDS` | Server-only, required on BFF activation | Actual verified backend refresh-token lifetime; ties to G0-06. | NOT VERIFIED |
| `BFF_CSRF_TOKEN_TTL_SECONDS` | Server-only, required on BFF activation | Positive integer; operational value must be approved. | NOT VERIFIED |
| `BFF_SESSION_DB_POOL_MAX` | Server-only, required on BFF activation | Positive integer per serverless instance; must be set after aggregate Supabase connection budget measurement (G0-08). | NOT VERIFIED |
| `BFF_SESSION_DB_CONNECT_TIMEOUT_MS` | Server-only, required on BFF activation | Positive integer connection timeout. | NOT VERIFIED |
| `BFF_REFRESH_HTTP_TIMEOUT_MS` | Server-only, required on BFF activation | Positive integer; must be less than `BFF_REFRESH_LOCK_LEASE_SECONDS * 1000`. | NOT VERIFIED |
| `BFF_REFRESH_LOCK_LEASE_SECONDS` | Server-only, required on BFF activation | Positive integer; lease must exceed refresh HTTP timeout and be compatible with platform request limits. | NOT VERIFIED |
| `BFF_REFRESH_WAIT_TIMEOUT_MS` | Server-only, required on BFF activation | Positive integer wait bound for concurrent refresh requests. | NOT VERIFIED |
| `BFF_INGRESS_SECRET` | Optional design-only | Only if an edge strips client-supplied headers and injects a secret and origin cannot be network-restricted; design choice not made. | Not selected |
| `API_OTP_BASE_URL` | Optional/blocked | Only if a separate direct/private route to FastAPI for OTP exists; no hostname verified. | Not configured |
| `BFF_SESSION_MIGRATION_DATABASE_URL` | One-shot operator secret, not Vercel runtime | Separate migration role DSN with DDL rights limited to `web_bff`; strict TLS in production. Never set in the web runtime environment. | NOT VERIFIED |
| `BFF_SESSION_MIGRATION_CONNECT_TIMEOUT_MS` | One-shot operator env | Positive integer timeout. | NOT VERIFIED |
| `BFF_SESSION_TEST_DB_ISOLATED` | Integration test only | Must be literal `CONFIRMED_DISPOSABLE_STAGING`; harness refuses otherwise. | Not run |
| `BFF_SESSION_TEST_MIGRATION_DATABASE_URL` | Integration test only, secret | Migration-role TLS-verified DSN on disposable staging/test database. | Not run |
| `BFF_SESSION_TEST_RUNTIME_DATABASE_URL` | Integration test only, secret | Distinct runtime-role TLS-verified DSN on same disposable database. | Not run |
| `BFF_SESSION_TEST_CONNECT_TIMEOUT_MS` | Integration test only | Positive integer timeout. | Not run |

Never place any BFF session database URL, encryption key, CSRF secret, backend token, session ID, or OTP value in `NEXT_PUBLIC_*`.

#### Existing backend (Render) variables relevant to integration

From the reviewed `render.yaml` and backend documentation, without reproducing secret values:

| Variable | Relevance |
|---|---|
| `CLIENT_IP_SOURCE`, `CLIENT_IP_HEADER`, `CLIENT_IP_REQUIRE_HEADER` | Staging template configures Cloudflare as source with `CF-Connecting-IP` required; live Render values NOT VERIFIED beyond repository template |
| `TRUSTED_PROXY_IPS` | Must remain empty until immediate peer chain is verified; `render.yaml` has an empty value; live Render value NOT VERIFIED |
| `DATABASE_URL`, `DATABASE_POOL_SIZE`, `DATABASE_MAX_OVERFLOW`, `DATABASE_POOL_TIMEOUT` | Backend database connection budget; `render.yaml` values contribute to aggregate connection accounting (G0-08) |
| `JWT_SECRET_KEY`, `OTP_VERIFIER_PEPPER`, `RESEND_API_KEY` | Backend secrets; never copied to web; presence/rotation only in Render secret store (NOT VERIFIED) |
| `REFRESH_TOKEN_TTL_DAYS` | Backend setting that controls refresh-token lifetime; default/source and staging template indicate 30 days but actual deployment value is NOT VERIFIED (G0-06) |
| `FRONTEND_URL` | Backend origin-related setting; live value NOT VERIFIED |
| `APP_ENV`, `APP_NAME`, `APP_HOST`, `PYTHON_VERSION`, `JWT_ISSUER`, `JWT_AUDIENCE`, `EMAIL_PROVIDER`, `EMAIL_FROM_ADDRESS` | Existing backend service configuration names; see `docs/deployment/ENVIRONMENT_VARIABLES.md` for descriptions |

`render.yaml` must not be edited to add a web service or change the live API service without explicit approval; Phase 3.5 deliberately left it unchanged to avoid Blueprint sync risk.

### 5.3 Vercel configuration requirements

Before any BFF route is enabled, verify and record (without secret values):

1. Project linkage: confirm the Vercel project serving `formyjob.my.id` and its repository root directory (`web/`), framework preset (Next.js), Node.js version (pin explicitly; compatibility with Next 16.5.1 and `pg` 8.23.1 must be tested), build command, and output.
2. Environment variable scope: configure required variables separately for Production (and Preview if preview auth is ever tested). Server-only variables must not use the `NEXT_PUBLIC_` prefix. Verify presence by name only; do not paste values.
3. Build-time variables: set `NEXT_PUBLIC_APP_URL` to the canonical HTTPS origin before building and confirm `og:image` metadata no longer points to localhost.
4. Domain/edge: document whether Cloudflare is DNS-only or proxying, where TLS terminates, and how origin bypass is prevented (G0-03).
5. Function runtime: confirm max duration, memory, region, concurrency/scale limits against `BFF_REFRESH_HTTP_TIMEOUT_MS`, `BFF_REFRESH_LOCK_LEASE_SECONDS`, `BFF_REFRESH_WAIT_TIMEOUT_MS`, and cold-start tolerance.
6. TLS CA distribution: decide and verify how the Supabase CA certificate is made available to serverless functions for `sslrootcert` without storing secrets in the repo; test a real TLS connection from the deployed function.
7. Connection budget: estimate worst-case concurrent serverless instances × `BFF_SESSION_DB_POOL_MAX` plus backend API pool and migration runner, and confirm it fits Supabase connection/pooler limits.
8. Reproducibility/security: decide whether to commit `vercel.json` for headers/regions or document dashboard settings; investigate the observed `Access-Control-Allow-Origin: *` header and confirm it is intentional or remove it before auth routes exist.
9. Do not deploy integration/BFF routes during Phase 4.0; any deployment change requires explicit approval.

### 5.4 Supabase configuration requirements

1. Identify the staging and (if applicable) production Supabase project references; do not assume one shared project or that backend `DATABASE_URL` credentials are usable by web.
2. Provision in order with the database owner:
   - Run `web/db/provisioning/0001_staging_roles_and_schema.sql` (roles, `web_bff` schema, ownership rules).
   - Run `npm run db:migrate:bff` from `web/` using `BFF_SESSION_MIGRATION_DATABASE_URL` and `BFF_SESSION_MIGRATION_CONNECT_TIMEOUT_MS` (migration-owned table `web_bff.schema_migrations` and `web/db/migrations/0001_create_sessions.sql`).
   - Run `web/db/provisioning/0002_staging_runtime_sessions_grants.sql` (runtime least-privilege grants limited to `web_bff.sessions`).
3. Prove role isolation (G0-02): distinct migration and runtime identities; runtime DDL is rejected; runtime cannot read `web_bff.schema_migrations` or backend business tables in `public`; migration ownership remains separate.
4. Verify TLS: `sslmode=verify-full` with a CA certificate that validates the actual Supabase/pooler hostname; confirm the chain from both Vercel and the migration operator environment.
5. Verify pooler/connection behavior: Supabase pooler host/port/mode, prepared statements, transaction semantics for advisory locks/leases/CAS, and total allowed connections for the project plan. Note the migration runner uses one connection with advisory locks; runtime uses a `pg.Pool`.
6. Run the disposable-database integration test (`npm run test:bff:integration`) with distinct TLS-verified migration/runtime DSNs and `BFF_SESSION_TEST_DB_ISOLATED=CONFIRMED_DISPOSABLE_STAGING`; record results (G0-01/G0-02/G0-08).
7. Backup/restore policy: existing backup documentation/workflow targets `public`; BFF sessions in `web_bff` are disposable authentication state. Ensure restore does not revive old sessions (exclude `web_bff` or invalidate/delete session rows after restore) and document the logout/revocation procedure when the session store is unavailable (G0-09).
8. Never modify schema manually; all future database changes require migrations owned by `web/` (not Alembic).

### 5.5 Render configuration requirements (existing backend)

1. Do not change the live `formyjob-api-staging` service or `render.yaml` without explicit approval; Blueprint sync could overwrite dashboard configuration.
2. Verify live configuration by name/evidence only: `APP_ENV`, `CLIENT_IP_SOURCE`, `CLIENT_IP_HEADER`, `CLIENT_IP_REQUIRE_HEADER`, `TRUSTED_PROXY_IPS`, `FRONTEND_URL`, `REFRESH_TOKEN_TTL_DAYS`, database pool settings, and health-check path.
3. Establish whether any production backend API exists and is approved for web use. Only staging evidence exists today; Phase 4.0 did not verify a production API or authorize pointing production web at staging.
4. Keep `TRUSTED_PROXY_IPS` empty unless immediate peer ranges are proven through a separate approved backend change; do not enable proxy header trust based on guesses.
5. Verify origin protection for the backend (who can reach the Render hostname directly, and how client IP headers are validated).

## 6. Security readiness

### 6.1 Controls verified in source

| Control | Source evidence | Assessment |
|---|---|---|
| Server-only boundary | `server-only` imports in `web/src/lib/bff/*`, `web/src/lib/api/client.ts`, `web/src/lib/env/server.ts` | **PASS** (source) |
| Runtime configuration validation | Strict Zod schema in `web/src/lib/bff/config.ts`; production requires `https://` exact `BFF_APP_ORIGIN` and strict TLS URL (`sslmode=verify-full` + non-empty `sslrootcert`); canonical base64 32-byte keys; key/CSRF separation; previous-key pair rules; idle <= absolute <= backend refresh TTL; refresh lease > HTTP timeout | **PASS** (source) |
| Session ID handling | 32 random bytes opaque ID; only SHA-256 hash stored (`web/src/lib/bff/crypto.ts`); hash length enforced by DB checks | **PASS** (source) |
| Cookie hardening | Production cookie name `__Host-fj_session`; `HttpOnly`, `Secure`, `SameSite=Lax`, `Path=/`; `Max-Age` bounded by absolute expiry (`web/src/lib/bff/cookies.ts`) | **PASS** (source) |
| Backend token storage | Tokens only server-side; AES-256-GCM with 12-byte nonce, 16-byte auth tag, envelope version, key ID, AAD binding; versioned keyring supports decrypt-only previous key | **PASS** (source) |
| Origin validation | Mutating methods require non-null exact `Origin` match and, when present, `Sec-Fetch-Site: same-origin` (`web/src/lib/bff/origin.ts`) | **PASS** (source) |
| CSRF protection | HMAC-SHA256 token bound to version, issue time, nonce, HTTP method, and session hash; TTL check; constant-time compare; applied to POST/PUT/PATCH/DELETE (`web/src/lib/bff/csrf.ts`) | **PASS** (source) |
| Refresh safety | DB lease/CAS/fencing in `postgres-session-store.ts`; single-flight `refresh-coordinator.ts`; ambiguous timeout marks `UNCERTAIN`, deletes ciphertext, no retry; decryption failure revokes with `DECRYPTION_FAILURE` | **PASS** (source); deployment timeout behavior **NOT VERIFIED** |
| Session store failure behavior | `SessionStoreUnavailableError` and fail-closed transitions; parameterized SQL queries; revoke reasons enumerated and checked in DB | **PASS** (source); behavior under real outage **NOT VERIFIED** |
| Database isolation | Separate staging provisioning/migration/runtime roles; runtime grants limited to `web_bff.sessions`; `web_bff.schema_migrations` separate; migration runner records SHA-256 checksums and uses advisory transaction lock; no startup auto-migration | **PARTIAL** (source only; not executed) |
| Secret hygiene | No secrets in audited repo paths; `.env.example` placeholders only; `.env.local` ignored; no credentials created; logs redact tokens/secrets/JWT/Bearer/URL credentials | **PASS** (audited surfaces) |
| Client IP handling | `client-ip.ts` validates a single IP; browser-supplied `CF-Connecting-IP` must not be forwarded; no route currently supplies it | **BLOCKED** pending Gate 0 proof |
| Security headers on production pages | HSTS, nosniff, DENY frame, referrer policy, permissions policy, no `X-Powered-By`; `poweredByHeader: false` in `next.config.ts` | **PASS** (public check); CSP not audited |

### 6.2 Security gaps and cautions

1. **Controls are unwired.** None of the BFF controls have been exercised through a real Next.js route in production; they are source and mock-unit verified only.
2. **No PostgreSQL integration evidence.** Row-level constraints, CAS/lease/fencing contention, revocation transitions, and outage fail-closed behavior have not been run against PostgreSQL (G0-01/G0-02/G0-08).
3. **Key management operations unverified.** Generation ceremony, storage in Vercel secret environment, rotation procedure with previous key, redeploy timing, and emergency revocation are not documented/verified. No keys exist in the repository.
4. **Client IP trust chain unresolved.** Staging backend requires `CF-Connecting-IP` with Cloudflare as source and empty `TRUSTED_PROXY_IPS`; with Vercel serving the web app and Cloudflare DNS in front, the immediate peer/header chain to FastAPI must be proven (G0-03/G0-04/G0-05). Forwarding browser headers would enable OTP rate-limit bypass/spoofing.
5. **Logout/session-store outage residual risk (G0-09).** If the session store is unavailable during logout, local revocation cannot be guaranteed and cookie clearing does not invalidate a stolen cookie copy. A fail-closed response and an operational recovery/revocation policy are required.
6. **Backup/restore session resurrection.** Restoring business data must not restore old active sessions; `web_bff` must be excluded or invalidated after restore. Policy is not yet verified.
7. **Public anomalies on production web.** `Access-Control-Allow-Origin: *` was observed on `/`, and the HTML `og:image` points to `http://localhost:3000/...`. The latter suggests build-time public environment misconfiguration. Neither is a secret leak, but both should be explained and fixed before auth routes are exposed.
8. **No production API trust decision.** Pointing production web at the staging backend is not approved; production API existence/hostname, CORS, and data isolation are unverified.
9. **Schema strictness can cause fail-closed parsing errors.** Live validation is required so activation does not break on optional-vs-required mismatches (Section 4.4) or silently mask data.
10. **Dependency security evidence is historical.** Phase 3.5 reported `npm ci` 451 packages and 0 vulnerabilities; that install audit was not rerun in Phase 4.0.

## 7. Blockers and risks

| ID | Blocker / risk | Impact | Status | Required resolution |
|---|---|---|---|---|
| B-01 | Gate 0 items G0-01–G0-05, G0-08 unresolved; G0-06 OPEN; G0-07 deployment timeout test pending; G0-09 residual risk | Activation cannot be approved | **BLOCKED** | Provide redacted evidence per Gate 0 table and obtain explicit closure/risk acceptance |
| B-02 | BFF routes not implemented/wired; no `route.ts`/`middleware.ts`/`proxy.ts`; pages use preview repository | No auth, session, or API functionality | **BLOCKED** | Implement in approved later phases only after Gate 0 |
| B-03 | Vercel environment variables, secret storage, and rotation unverified; no `vercel.json` | Deployment behavior non-reproducible; runtime may fail configuration validation | **NOT VERIFIED** | Inspect Vercel project settings (names/scope only), document and pin settings |
| B-04 | `sslrootcert` CA path availability on Vercel serverless unverified; no CA file in repo | Runtime DB connection cannot be proven; production config requires strict TLS | **NOT VERIFIED** | Choose approved CA delivery mechanism and test TLS from deployed function |
| B-05 | Serverless instance pooling vs Supabase connection limits/region latency unmeasured | Exhaustion/timeouts under concurrency; G0-08 | **BLOCKED** | Measure aggregate connections and latency with bounded load test; set pool budget |
| B-06 | Client IP chain for OTP unresolved across edge/Vercel/Render/FastAPI | OTP rate limiting and spoof resistance unproven; G0-03–G0-05 | **BLOCKED** | Prove network path and header chain; never trust browser-supplied IP headers |
| B-07 | Cold start ~24.8 s vs default API timeout 10 s and Vercel function limits | Login/registration timeouts or refresh lease/wait misconfiguration | **NOT VERIFIED** | Verify platform limits; set approved timeout/lease/wait values traceable to measurements |
| B-08 | Zod schemas stricter than OpenAPI for several fields; no live response validation | Runtime parse failures on auth/workspace/matter/invitation responses | **NOT VERIFIED** | Validate live staging responses (approved test account) or adjust web schemas explicitly |
| B-09 | 3 sync-conflict endpoints unwrapped; no conflict UX/flow | Offline/conflict workflows incomplete | **BLOCKED** | Wrap endpoints and design approved resolution flow in a later phase |
| B-10 | Backend lacks several endpoints/fields used in preview UI | Cannot achieve UI parity without product decisions; risk of mock substitution | **BLOCKED** | Product decisions and explicit `TIDAK_TERSEDIA`/unavailable UX; no fake data |
| B-11 | No production backend API verified; only staging | Staging cannot be assumed production-safe | **NOT VERIFIED** | Provide production API/decision or explicitly scope to staging with approval |
| B-12 | Session migration/provisioning and PostgreSQL integration harness never executed | DB constraints, CAS/lease, grants, outage behavior unproven | **BLOCKED** | Run provisioning/migration and disposable-DB integration tests; record evidence |
| B-13 | Production anomalies: `Access-Control-Allow-Origin: *`, localhost `og:image` | Config hygiene/security review gap; build-time env likely wrong | **NOT VERIFIED** | Metadata `og:image` fixed in Phase 4.1A (`docs/web/PHASE_4_1A_HARDENING_REPORT.md`). ACAO source investigated in Phase 4.1B (`docs/web/PHASE_4_1B_ACAO_INVESTIGATION.md`): traced to the Vercel static/CDN layer for static/prerendered responses; exact Vercel mechanism and dashboard remediation still require manual verification. Do not mark resolved/PASS until then. |
| B-14 | Logout store-down residual risk; backup/restore session resurrection not addressed | Stolen cookie/token may remain usable | **BLOCKED (G0-09)** | Document fail-closed behavior, recovery/revocation policy, backup exclusion/invalidation |
| B-15 | Repository Vercel config absent; deployment assumptions from Phase 3.5 (Render web) obsolete | Operational documentation and runbooks mismatch reality | **PARTIAL** | Update approved deployment documentation/configuration after topology decision |

## 8. Gate 0 status (unchanged)

Recorded statuses are preserved from `docs/web/PHASE_3_GATE_0_DECISIONS.md`; no item is upgraded. The audit-vocabulary column maps to this report's status set for consistency only.

| Gate item | Recorded Gate 0 status | Audit status | Evidence / what is missing |
|---|---|---|---|
| G0-01 | **BLOCKED** | **BLOCKED** | Local runtime/test DSN variables absent; no Supabase connection or read-only project/region/pooler/TLS/connection-limit check performed. |
| G0-02 | **BLOCKED** | **BLOCKED** | Two provisioning SQL templates exist but were not run; role/schema/grant existence and runtime isolation not proven. |
| G0-03 | **BLOCKED** | **BLOCKED** | No Render/Cloudflare origin restriction or direct-origin test; production web observed on Vercel with Cloudflare NS and no observed Cloudflare proxy headers; mechanism unproven. |
| G0-04 | **BLOCKED** | **BLOCKED** | Immediate FastAPI peer socket and trusted header chain not observed; `TRUSTED_PROXY_IPS` must remain empty. |
| G0-05 | **BLOCKED** | **BLOCKED** | BFF → FastAPI client-IP path not tested; code does not forward browser IP headers. |
| G0-06 | **OPEN** | **BLOCKED** | Source/default and staging example indicate 30-day refresh TTL, but actual deployment `REFRESH_TOKEN_TTL_DAYS` and refresh response lifetime are not proven; TTL approval pending. |
| G0-07 | **VERIFIED** (source only) | **PARTIAL** | Source proves refresh rotation/reuse and logout revocation; BFF source/unit tests prove `UNCERTAIN` no-retry. FastAPI deployment timeout/ambiguity test still required. |
| G0-08 | **BLOCKED** | **BLOCKED** | No isolated staging database/DSN test, no p95 or pool measurement; Vercel serverless scaling makes aggregate connection measurement mandatory. |
| G0-09 | **RISK** | **BLOCKED** | Store-down logout cannot guarantee row deletion; fail-closed 503, `REFRESHING`/expired recovery, backup/restore session exclusion or invalidation, and post-recovery revocation policy are not documented/verified. |

Gate 0 closure requires real evidence and explicit approval; this report does not close or downgrade any Gate 0 item.

## 9. Ordered Phase 4.1–4.4 recommendations

No phase below is approved by this report; each requires explicit go-ahead after its entry criteria are met. The order is deliberate: infrastructure/Gate 0 evidence first, session/auth routes second, registration and user flows third, page data activation last.

### Phase 4.1 — Gate 0 closure, Vercel/Supabase platform evidence, and live contract verification

Objective: convert every `NOT VERIFIED`/`BLOCKED` infrastructure item into recorded evidence without activating user-facing auth.

Tasks:

1. Update deployment documentation for the actual Vercel serverless topology (replace obsolete Cloudflare → Render Web Service assumptions for web; keep backend Render details accurate). Decide whether to commit `vercel.json` or document dashboard settings.
2. Inspect Vercel project settings by name/scope only: root directory, Node.js version, build command, function region, max duration, environment variables present per environment, and whether values are production/staging appropriate. Never paste values into docs; record presence/scope only.
3. Select and verify the `sslrootcert` CA delivery mechanism for Vercel serverless functions; perform a real `sslmode=verify-full` TLS connection test from the deployed runtime with least-privilege runtime role.
4. With the Supabase owner: verify project identity, region, pooler mode/limits; run provisioning (`0001`), run `npm run db:migrate:bff` with migration-only credentials, run runtime grants (`0002`), and prove role isolation/DDL denial/non-access to business tables.
5. Run the opt-in PostgreSQL integration harness (`npm run test:bff:integration`) against a disposable staging/test database with distinct TLS-verified migration/runtime DSNs; capture pass/fail evidence for CAS/lease/fencing, crash recovery, two-instance single-flight refresh, and store outage fail-closed behavior.
6. Conduct bounded load/latency measurement accounting for Vercel serverless concurrency and backend pool, including cold start and p95; set `BFF_SESSION_DB_POOL_MAX`, timeouts, refresh lease, and wait values from evidence (G0-08).
7. Resolve the client-IP ingress chain for OTP: document exact edge → Vercel/BFF → FastAPI path, verify peer/header behavior with spoof attempts, keep `TRUSTED_PROXY_IPS` empty unless approved by separate backend change, and do not forward browser `CF-Connecting-IP` (G0-03/G0-04/G0-05).
8. Obtain redacted evidence of actual `REFRESH_TOKEN_TTL_DAYS` and refresh response lifetime; approve staging/production TTL values; run FastAPI deployment timeout/ambiguity test (G0-06/G0-07).
9. Document logout store-down fail-closed behavior, post-recovery revocation procedure, and backup/restore policy for `web_bff` sessions (G0-08/G0-09).
10. Verify live staging response contracts (with an approved test account if needed) for the optional-vs-required mismatches in Section 4.4; decide to tighten backend docs/behavior (separate approval) or adjust web schemas.
11. Investigate and plan fixes for production `og:image` localhost and `Access-Control-Allow-Origin: *`; fix only through approved configuration change. (Follow-up: `og:image` hardened in Phase 4.1A; ACAO source investigated in Phase 4.1B `docs/web/PHASE_4_1B_ACAO_INVESTIGATION.md`, identifying the Vercel static/CDN layer without changing Gate 0 status.)
12. Identify whether an approved production backend API exists; do not point production web at staging by default.

Entry criteria: access to Vercel/Render/Supabase settings or owner-provided redacted evidence; approval to run provisioning/migration on a confirmed disposable/staging database; explicit owner confirmation of target project.
Exit criteria: Gate 0 items closed with evidence or explicitly risk-accepted; platform configuration documented; live contract validation complete; no auth routes deployed yet.

### Phase 4.2 — Staging BFF session/auth routes (login, session, refresh, logout)

Objective: wire the existing session infrastructure to Next.js Route Handlers in a staging-only deployment, without switching page data yet.

Tasks:

1. Implement Route Handlers for login, session/me bootstrap, refresh-if-needed, and logout using existing API client/endpoints and session service, following `PHASE_2_BFF_DESIGN.md` and Gate 0 constraints.
2. Enforce exact Origin + CSRF on mutating routes, `__Host-fj_session` cookie attributes, server-only token storage, no automatic login retry, ambiguous refresh fail-closed, and safe error envelopes.
3. Ensure logout invalidates local session row, clears cookie, and best-effort calls backend logout; fail-closed 503 if store unavailable per approved policy.
4. Add integration/E2E tests against approved staging backend and PostgreSQL: login → cookie → `/auth/me` → refresh rotation → reuse detection → logout; concurrent refresh single-flight; store outage; timeout ambiguity.
5. Verify logs contain no tokens/secrets/OTP/passwords and responses never expose backend tokens or session IDs beyond the HttpOnly cookie.
6. Keep all business pages on preview data and keep `/login` functional only in staging with explicit environment gating; do not expose production auth yet.

Entry criteria: Phase 4.1 exit criteria met; Gate 0 auth-relevant items closed; Supabase integration and Vercel env verified; approval to deploy staging BFF routes.
Exit criteria: staging auth flow E2E passes; negative security tests pass; cookie/CSRF/origin behavior evidenced; production remains PREVIEW.

### Phase 4.3 — Registration OTP, invitation acceptance, and API-backed repository adapters

Objective: activate registration/invitation flows only through the verified client-IP path and implement repository adapters behind the existing `FormyJobRepository` seam with real state handling.

Tasks:

1. Implement registration OTP request → OTP direct to `/registration/account` (do not call `/registration/otp/verify` as a prerequisite); implement invitation OTP/accept flows with rate-limit and lockout error states.
2. Ensure all OTP requests use only the verified trusted client-IP mechanism; test spoof rejection and missing-header behavior.
3. Implement API repository methods using typed wrappers/mappers; choose schema fixes from Phase 4.1; keep explicit `TIDAK_TERSEDIA`/unavailable handling for missing backend fields and product decisions; never fall back to preview data on API failure.
4. Wrap the three sync-conflict operations and implement an approved conflict-resolution flow/UX or explicitly defer with user-facing unavailable state.
5. Add loading, empty, success, error, timeout, 401/session-expired, and offline/failure states for all newly wired screens; add safe client-IP/auth error handling.
6. Add integration tests for registration/OTP/invitations against approved staging backend and disposable test data; no production emails or real accounts.

Entry criteria: Phase 4.2 exit; G0-03/G0-04/G0-05 proven; email provider staging verified; product decisions recorded for gaps in Section 4.6.
Exit criteria: OTP/invitation E2E on staging passes with rate-limit/spoof tests; repository adapter tests pass; no mock/preview fallback; staging verification report approves moving to Phase 4.4.

### Phase 4.4 — Incremental page data activation, production readiness, and go/no-go

Objective: switch workspace/auth/business pages from PREVIEW data to API data incrementally, with production go/no-go evidence.

Tasks:

1. Define a page-by-page activation order (e.g., workspaces → matters → tasks → follow-ups → members/invitations → profile/settings as available), each behind an approved switch and with complete loading/empty/success/error/offline states.
2. Run full regression: lint, typecheck, unit, integration (PostgreSQL + staging backend), build, E2E desktop/mobile, accessibility as applicable, and dependency audit (`npm ci`/audit); record actual command output summary.
3. Verify production deployment configuration and security headers, no debug/console secret leakage, cookie flags on real HTTPS, CORS/minimal headers, and error pages.
4. Prepare operational runbook: rollout/rollback, session-store outage handling, backup/restore session invalidation, key rotation, incident revocation, monitoring/alerting (redacted logs), and on-call escalation.
5. Obtain explicit production approval; deploy to staging URL first, run smoke/E2E, then controlled production release only after sign-off. Never treat staging health as production readiness.

Entry criteria: Phases 4.1–4.3 exit criteria met; production backend/DB decision approved; staging full E2E green; risk register accepted.
Exit criteria: authorized production release with measured evidence, monitoring, and rollback verified; documented go/no-go decision.

## 10. Acceptance criteria

### 10.1 Phase 4.0 audit acceptance (met)

- [x] Audit performed without activating integration/auth/BFF routes, modifying backend/database/Supabase/Render/Vercel/Cloudflare/DNS/email/Android, running migrations/deployments, or changing `/api/v1` contracts.
- [x] No secrets, tokens, passwords, or DSNs written or printed; no env values invented or assumed.
- [x] Statuses use `PASS`, `PARTIAL`, `BLOCKED`, or `NOT VERIFIED`; Gate 0 recorded statuses preserved.
- [x] Report written at `docs/web/PHASE_4_0_INTEGRATION_READINESS_REPORT.md` covering executive summary, component statuses, API/OpenAPI contract assessment, blockers/risks, env variable names/requirements, Vercel/Render/Supabase configuration requirements, security readiness, Gate 0 status, ordered Phase 4.1–4.4 recommendations, and acceptance criteria.
- [x] Verification evidence recorded; no unrelated worktree changes staged or committed.

### 10.2 Activation acceptance criteria (future phases; not met today)

Gate 0:

- [ ] G0-01/G0-02: Supabase target identified, provisioning/migration executed on owner-approved environment, runtime role isolation proven (DDL denied, `schema_migrations` and business tables unreadable), TLS `verify-full` connection evidenced.
- [ ] G0-03/G0-04/G0-05: edge → backend origin protection and immediate peer chain documented; `TRUSTED_PROXY_IPS` state justified; spoof tests fail; BFF client-IP path proven end-to-end.
- [ ] G0-06: actual deployment `REFRESH_TOKEN_TTL_DAYS` evidenced and TTL values approved; BFF absolute TTL ≤ backend refresh TTL.
- [ ] G0-07: FastAPI deployment timeout/ambiguity behavior tested; BFF `UNCERTAIN` no-retry behavior verified in deployed environment.
- [ ] G0-08: PostgreSQL integration harness passes; aggregate pool/connection budget measured and approved; p95/readiness measured under bounded load including cold start.
- [ ] G0-09: fail-closed logout/store-outage behavior and operational revocation/recovery policy documented and approved; backup/restore cannot revive sessions.

Platform:

- [ ] Vercel project settings verified by name/scope (root, Node, build, region, limits, env vars per environment); no required variable missing; no secret in `NEXT_PUBLIC_*` or bundle.
- [ ] `sslrootcert` CA delivery verified from deployed serverless runtime with real strict-TLS connection.
- [ ] `NEXT_PUBLIC_APP_URL` correct at build; production metadata no longer points to localhost; `Access-Control-Allow-Origin: *` explained/resolved.
- [ ] No production deployment to staging data; production API decision recorded.

Contract and application:

- [ ] 48/48 operations wrapped (including sync conflicts) or explicitly deferred with unavailable UX; live response validation passes for all wrapped operations in scope; schema mismatches resolved.
- [ ] Registration OTP flow uses request OTP → `/registration/account` directly and never calls `/registration/otp/verify` first.
- [ ] BFF routes enforce exact Origin, HMAC CSRF, `__Host-fj_session` attributes, server-only tokens, no automatic retry, fail-closed errors; verified by integration/E2E and negative tests.
- [ ] Every activated page has real loading, empty, success, error, and offline/timeout states; no preview/mock fallback on API failure; missing backend fields shown as unavailable, not fabricated.
- [ ] Logs/responses contain no tokens, passwords, OTPs, cookies, DSNs, or secrets.
- [ ] Lint, typecheck, unit, integration, build, E2E, dependency audit, and `git diff --check` pass with recorded evidence; deployment health check alone is not accepted as production readiness.

## 11. Verification evidence

### 11.1 Checks executed during Phase 4.0

| Check | Result | Notes |
|---|---|---|
| Source/config audit | Complete | Audited `web/` BFF, API client/endpoints/schemas/errors/logging/url/mappers, repository seam, migrations/provisioning, migration and integration scripts, `next.config.ts`, `.env.example`, `package.json`, `render.yaml`, and prior Phase 3 documentation |
| `npm test` (from `web/`) | Passed: 10 files, 80 tests | Mock/unit evidence only; not database/backend/production integration proof |
| Public production web checks (read-only) | `/`, `/login`, `/register`, `/workspaces`: 200; TLS verify 0 | Server: Vercel; HSTS, nosniff, DENY, referrer, permissions present; no `X-Powered-By`; `/login` and `/register` show `PREVIEW` / `Belum aktif`; `/` shows `Access-Control-Allow-Origin: *` and `og:image` localhost |
| Staging API public checks (read-only) | `health/live` 200 (~0.347 s), `health/ready` 200 (~0.472 s), TLS verify 0; unauthenticated `/api/v1/workspaces` 401; `/openapi.json` 200 (~63,040 bytes) | No credentials, accounts, OTP, business data, or mutations sent; prior cold start ~24.798 s |
| OpenAPI inventory | 35 paths, 48 operations, 36 schemas, `HTTPBearer` | Compared against `web/src/lib/api/endpoints.ts`: 45 wrapped, 3 sync-conflict operations unwrapped |
| Repository status | `HEAD == origin/main == 5c5b719164764b8c8353f1cce9a078725ff75cab` before audit report creation | Pre-existing unrelated worktree changes in `backend/` and `docs/reports/R05E_*` were left unstaged and untouched; only this report was added |
| `git diff --check` | Run after report creation (see final verification output) | Should report no whitespace errors |

### 11.2 Explicitly not performed

- No Route Handler, middleware, proxy, UI page behavior, or PREVIEW state changes.
- No backend, database, Supabase, Render, Vercel, Cloudflare, DNS, email, Android, or legacy root `app/` changes.
- No migrations, provisioning SQL, integration harness, deployments, or commits.
- No authenticated API calls, OTP requests, workspace/task/matter mutations, or Supabase connections.
- No inspection of `.env.local` values (only key names/non-secret local context observed previously); no secrets printed or stored.
- No dependency install/audit rerun in Phase 4.0 (prior Phase 3.5 evidence: `npm ci` 451 packages, 0 vulnerabilities).

## 12. Conclusion and recommendation

Phase 4.0 audit is complete and the answer to "is FormyJob Web ready to connect to the existing FastAPI backend?" is **NO-GO for activation today**. The contract foundation is in good shape: 45 typed wrappers, strict server-only config, substantial BFF security infrastructure in source, and passing mock unit tests. However, the production web deployment is a Vercel serverless app still serving PREVIEW pages with no BFF routes, while the integration plan and prior evidence were built around a Cloudflare → Render Web Service topology. Gate 0 remains open/blocked, no Supabase provisioning/migration/integration test has been executed, and critical Vercel/Supabase details (environment variables, secrets, `sslrootcert` CA availability, serverless pooling, function limits, client-IP chain) are unverified.

Recommended next step: **Phase 4.1** — close Gate 0 and platform evidence (Vercel/Supabase TLS, pooling, provisioning, migration, contract conformance, client-IP path, TTL timeout tests) without deploying user-facing auth. Proceed to Phase 4.2–4.4 only after each phase's entry criteria and acceptance criteria are met with recorded evidence.

Report path: `docs/web/PHASE_4_0_INTEGRATION_READINESS_REPORT.md`

Status: **AUDIT COMPLETE — INTEGRATION ACTIVATION BLOCKED (NO-GO)**
