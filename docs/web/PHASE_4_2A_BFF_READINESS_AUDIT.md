# FormyJob Web — Phase 4.2A BFF Readiness Audit

Tanggal: 16 Desember 2026
Repository: `C:\Project\FormyJob-Recovery`
Branch and audit baseline: `main` at `5e24d93587d40efb592d8a24b961323836c47815` (`docs(web): record ACAO production investigation`)
Mode: **READ-ONLY** — hanya laporan audit ini yang dibuat; tidak ada perubahan source, konfigurasi, dependency, database, DNS, Cloudflare, Vercel, Render, Supabase, environment, atau deployment.
Verdict: **NO-GO untuk aktivasi BFF/autentikasi** (Gate 0 tetap terbuka; Phase 4.2B belum boleh dimulai).

## 1. Executive summary

Phase 4.2A mengaudit kesiapan BFF authentication FormyJob Web terhadap desain BFF Next.js, infrastruktur session PostgreSQL/Supabase, topologi serverless Vercel, jalur client-IP/trusted proxy, dan kontrak FastAPI yang ada di baseline commit. Audit dilakukan tanpa mengaktifkan route, memanggil login/OTP/akun/mutasi, menjalankan migration, atau mengakses dashboard Vercel/Supabase/Render.

Temuan utama:

1. **Infrastruktur BFF sudah lengkap sebagai source/helper, tetapi belum ter-wire.** Seluruh modul `web/src/lib/bff/*` ada dan memakai `server-only`, tetapi tidak ada `route.ts`, `middleware.ts`, atau `proxy.ts` di `web/src`. Halaman web masih PREVIEW; belum ada login, refresh, logout, session bootstrap, atau cookie session yang aktif. (`Source verified`)
2. **Kontrol keamanan source BFF kuat.** Validasi environment ketat tanpa default rahasia, cookie `__Host-fj_session` dengan atribut `HttpOnly; Secure; SameSite=Lax; Path=/; no Domain`, AES-256-GCM dengan AAD/versi/key ID, CSRF HMAC-SHA256 terikat method/session/expiry, exact-Origin validation, refresh lease single-flight dengan fencing/CAS, serta status `UNCERTAIN` fail-closed tanpa retry tersedia di source. Namun semuanya belum diuji sebagai runtime route. (`Source verified`)
3. **Supabase/PostgreSQL belum tersedia sebagai bukti runtime.** SQL schema, provisioning role/schema/grant, migration runner dengan checksum/advisory lock, integration harness, dan integration test tersedia di source. Tidak ada provisioning, migration, atau integration test yang pernah dijalankan; tidak ada database disposable, DSN, atau akses Supabase. (`Source verified` untuk artefak; `BLOCKED` untuk eksekusi)
4. **Vercel deployment belum dapat direproduksi atau diverifikasi dari repo.** Tidak ada `vercel.json`, `web/package.json` tidak menetapkan `engines`/`packageManager`, dan root directory, build command, Node.js version, function region, max duration, concurrency, env scope, serta secret store dikelola di luar repo. Tidak ada route BFF yang menetapkan runtime Node.js/dynamic/no-store. Pool `pg` adalah singleton per instance serverless dan belum diukur terhadap batas koneksi Supabase. (`Source verified` untuk ketiadaan konfigurasi; `Manual verification required` untuk setting platform)
5. **Jalur client-IP/trusted proxy belum aman untuk OTP.** Helper `normalizeClientIp` di web hanya memvalidasi satu alamat dan tidak dipakai route mana pun. Backend committed memakai `CLIENT_IP_SOURCE=cloudflare`/`CF-Connecting-IP` dan `CLIENT_IP_REQUIRE_HEADER=true` di template staging dengan `TRUSTED_PROXY_IPS=""`. Topologi web Vercel berbeda dari asumsi Cloudflare→Render; perilaku header edge Vercel, asal request FastAPI, dan spoof resistance belum diuji. (`Source verified` untuk perilaku source; `BLOCKED` untuk jalur runtime)
6. **FastAPI publik terbukti hidup, tetapi kontrak terautentikasi belum tervalidasi live.** Read-only check Phase 4.2A membuktikan `GET /api/v1/health/live` 200 `{"status":"alive"}` (~24,776 detik, cold), `GET /api/v1/health/ready` 200 `{"status":"ready"}` (~0,868 detik), dan `GET /openapi.json` 200 63.040 byte berisi 35 path/48 operasi/36 schema. Tidak ada login/OTP/mutasi yang dipanggil. Mismatch schema OpenAPI vs Zod, tiga operasi sync-conflict yang belum dibungkus, error bisnis yang tidak terdokumentasi di OpenAPI, dan validasi request runtime yang belum lengkap tetap menjadi pekerjaan sebelum aktivasi. (`Live environment verified` terbatas pada health/OpenAPI; sisanya `Source verified`/`Documentation only`)
7. **Tidak ada satu pun item Gate 0 yang dapat dinaikkan menjadi `PASS` dalam audit ini.** G0-01 sampai G0-05 dan G0-08 berstatus `BLOCKED`; G0-06 dan G0-07 berstatus `NOT VERIFIED`; G0-09 berstatus `RISK`.

**Keputusan:** integrasi BFF/autentikasi tetap **NO-GO**. Investasi berikutnya adalah bukti runtime dan keputusan pemilik platform (Vercel, Supabase, edge/backend), bukan implementasi route Phase 4.2B.

## 2. Scope dan metode audit

### 2.1 Baseline dan worktree

- Audit menggunakan committed `HEAD` `5e24d93587d40efb592d8a24b961323836c47815` (`main`, `HEAD == origin/main` sebelum laporan ini dibuat).
- Perubahan pre-existing di worktree (`backend/README.md`, `backend/alembic/env.py`, `backend/app/core/config.py`, `backend/app/main.py`, `backend/pyproject.toml`, `backend/tests/unit/test_config.py`, `docs/deployment/ENVIRONMENT_VARIABLES.md`, serta file untracked `backend/tests/unit/test_alembic_configuration.py` dan `docs/reports/R05E_*`) tidak disentuh, tidak di-stage, dan tidak dipakai sebagai baseline backend. Analisis backend memakai source committed `HEAD`.
- `.env.local` tidak dibaca atau diperiksa; tidak ada secret, password, token, cookie, DSN, API key, atau nilai environment yang dicetak atau ditulis ke laporan.

### 2.2 Sumber yang diperiksa

- Web BFF: `web/src/lib/bff/config.ts`, `cookies.ts`, `crypto.ts`, `csrf.ts`, `origin.ts`, `postgres-pool.ts`, `postgres-session-store.ts`, `refresh-coordinator.ts`, `session-runtime.ts`, `session-service.ts`, `session-store.ts`, dan `session-infrastructure.test.ts`.
- Web pendukung: `web/src/lib/env/public.ts`, `server.ts`, tests, `web/src/lib/api/client-ip.ts`, `client.ts`, `next.config.ts`, `package.json`, `.env.example`, Vitest configs, dan dependency `web/node_modules/pg`/`pg-connection-string` untuk perilaku `sslmode`/`sslrootcert`. Inventaris wrapper endpoint (`endpoints.ts`) dirujuk dari audit Phase 4.1A (`Documentation only`).
- Database: `web/db/migrations/0001_create_sessions.sql`, `web/db/provisioning/0001_staging_roles_and_schema.sql`, `0002_staging_runtime_sessions_grants.sql`, `web/scripts/migrate-bff-sessions.mjs`, `web/scripts/run-bff-postgres-integration.mjs`, dan `web/tests/integration/postgres-session-store.integration.test.ts`.
- Backend committed: `backend/app/api/auth.py`, `account_registration.py`, `workspaces.py`, `sync_conflicts.py`, `dependencies/auth.py`, `backend/app/core/client_ip.py`, `config.py`, `tokens.py`, `backend/app/schemas/auth.py`, `account_registration.py`, `workspaces.py`, `backend/app/services/authentication.py`, `account_registration.py`, `backend/app/main.py`, `db/session.py`, serta template deployment `render.yaml`.
- Dokumentasi: `docs/web/PHASE_2_BFF_DESIGN.md`, `PHASE_3_GATE_0_DECISIONS.md`, `PHASE_3_1_SESSION_INFRASTRUCTURE.md`, `PHASE_4_0_INTEGRATION_READINESS_REPORT.md`, `PHASE_4_1A_GATE0_CHECKLIST.md`, `PHASE_4_1A_HARDENING_REPORT.md`, dan `PHASE_4_1B_ACAO_INVESTIGATION.md`.

### 2.3 Pengecekan live read-only Phase 4.2A

Hanya request HTTP publik tanpa cookie/auth yang dilakukan ke staging backend:

| Pengecekan | Hasil | Bukti |
|---|---|---|
| `GET https://formyjob-api-staging.onrender.com/api/v1/health/live` | `200` `{"status":"alive"}`, sekitar `24,776` detik | `Live environment verified` — read-only, cold-start latency teramati |
| `GET https://formyjob-api-staging.onrender.com/api/v1/health/ready` | `200` `{"status":"ready"}`, sekitar `0,868` detik | `Live environment verified` — read-only |
| `GET https://formyjob-api-staging.onrender.com/openapi.json` | `200`, 63.040 byte, OpenAPI `3.1.0`, `FormyJob API` `0.1.0`, 35 path, 48 operasi, 36 schema, `HTTPBearer` | `Live environment verified` — snapshot hanya berada di direktori temp, tidak di-commit |

Tidak ada request login, refresh, logout, OTP, pembuatan akun, undangan, workspace, matter, task, follow-up, sync-conflict, atau mutasi lain. Tidak ada request ke production web pada Phase 4.2A; bukti header production yang dirujuk berasal dari laporan Phase 4.1B yang sudah ter-commit (`Documentation only` untuk audit ini).

### 2.4 Label bukti dan batasan status

| Label | Arti dalam laporan ini |
|---|---|
| `Source verified` | Langsung dibaca dari source/config/SQL/script committed pada baseline audit; membuktikan isi kode/desain, bukan perilaku runtime atau deployment. |
| `Documentation only` | Berasal dari laporan/desain/dokumentasi sebelumnya; tidak diverifikasi ulang secara live pada Phase 4.2A. |
| `Live environment verified` | Respons HTTP publik read-only yang diamati langsung pada Phase 4.2A; hanya health/readiness/OpenAPI staging. |
| `Manual verification required` | Membutuhkan akses Vercel/Supabase/Render/Cloudflare Dashboard/API, database disposable, akun uji yang disetujui, atau deployment yang tidak tersedia dalam audit ini. |

Status Gate 0 dalam laporan ini dibatasi pada empat nilai: `PASS`, `BLOCKED`, `NOT VERIFIED`, dan `RISK`. Status historis Phase 3 `OPEN` direpresentasikan sebagai `NOT VERIFIED`; status historis `VERIFIED` untuk kontrak source saja tidak diperlakukan sebagai `PASS` penuh karena pengujian deployment belum ada. Tidak ada status Gate 0 yang diubah menjadi `PASS`.

### 2.5 Yang sengaja tidak dilakukan

- Tidak ada perubahan source, konfigurasi, dependency, database, migration, role/grant, DNS, Cloudflare, Vercel, Render, Supabase, email, Android, atau deployment.
- Tidak ada provisioning/migration/query database, tidak ada koneksi Supabase/Render Postgres, dan tidak ada test integration PostgreSQL yang dijalankan.
- Tidak ada `npm test`, lint, typecheck, build, E2E, atau dependency audit yang dijalankan ulang pada Phase 4.2A. Hasil test lokal Phase 4.1A yang dirujuk di laporan ini berstatus `Documentation only`; integration harness sebelumnya berhenti pada preflight `BLOCKED` (exit 78) dan suite integration tidak pernah dieksekusi.
- Tidak ada pembacaan `.env.local`, pencetakan nilai env/DSN, pembuatan akun, pengiriman OTP/email, atau pemanggilan endpoint terautentikasi.

## 3. BFF architecture findings

### 3.1 Status wiring

- `web/src/lib/bff/*` hanya berisi library server-side. Pencarian `route.ts`, `route.js`, `middleware.ts`, `middleware.js`, `proxy.ts`, dan `proxy.js` di `web/src` tidak menemukan file. (`Source verified`)
- Tidak ada route handler yang memanggil `getBffSessionService`, `createSessionCookie`, `createCsrfToken`, `assertSameOrigin`, `runSingleRefresh`, atau API client dengan `clientIp`. (`Source verified`)
- Halaman masih memakai repository PREVIEW; belum ada session/cookie auth yang aktif atau dashboard guard. (`Source verified`)
- `getBffConfig()` melakukan cache konfigurasi per instance dan melempar `BffConfigurationError` generik tanpa nilai env. `getBffSessionService()` membuat `SessionService` baru di atas pool singleton; belum ada integrasi route. (`Source verified`)

### 3.2 Komponen BFF

| Komponen | Temuan utama | Status bukti |
|---|---|---|
| `config.ts` | Zod mewajibkan origin exact (`BFF_APP_ORIGIN`), URL PostgreSQL dengan username/password, key ID pola aman, key current base64 kanonik 32 byte, pasangan previous ID+key 32 byte dan berbeda dari current, CSRF secret 32 byte berbeda dari semua encryption key, `idle <= absolute <= backendRefreshTokenTtl`, dan `leaseSeconds * 1000 > refreshHttpTimeoutMs`. Tidak ada default secret. Pada `NODE_ENV=production`, `BFF_APP_ORIGIN` harus `https://` exact origin dan `BFF_SESSION_DATABASE_URL` wajib `sslmode=verify-full` + `sslrootcert` non-kosong. | `Source verified` |
| `cookies.ts` | Production memakai nama `__Host-fj_session`; development memakai `fj_session`. Cookie hanya berisi session ID opaque, `HttpOnly`, `Secure` conditional production, `SameSite=Lax`, `Path=/`, tanpa `Domain`, `maxAge` dari absolute expiry; cleared cookie memakai `maxAge=0`. Validasi menolak ID/expiry invalid. | `Source verified`; route yang memanggil belum ada |
| `crypto.ts` | Session ID acak 32 byte base64url di-hash SHA-256. Token backend dienkripsi AES-256-GCM dengan nonce acak 12 byte, auth tag, AAD yang mengikat versi envelope, session hash, dan key ID; payload versi 1 berisi access+refresh token. Key lama dapat didekripsi melalui `decryptionKeys`; kegagalan dekripsi memicu revoke `DECRYPTION_FAILURE`. | `Source verified` |
| `csrf.ts` | HMAC-SHA256 canonical token `v1.issuedAt.nonce.signature`; terikat versi, issuedAt, nonce 16 byte, method mutasi (`POST/PUT/PATCH/DELETE`), dan session hash atau `anonymous`; TTL dicek; perbandingan constant-time. | `Source verified`; belum di-wire |
| `origin.ts` | `assertSameOrigin` mewajibkan `Origin` non-kosong, bukan `null`, dan exact sama dengan expected origin untuk method mutasi; `Sec-Fetch-Site` bila ada harus `same-origin`. | `Source verified`; belum di-wire |
| `session-store.ts` / `postgres-session-store.ts` | Interface store dan implementasi PostgreSQL schema-qualified `web_bff.sessions`. Create/read/inspect/touch/revoke/purge/rotate/lease/complete/release/uncertain tersedia dengan CAS/row version/fencing. Error query dipetakan ke `SessionStoreUnavailableError` (503). | `Source verified`; DB runtime `BLOCKED` |
| `refresh-coordinator.ts` | Single-flight lease polling; hanya pemilik dengan fencing version yang boleh complete/release; hasil yang sudah dirotasi oleh pemilik lain dapat dikembalikan; timeout HTTP atau hasil ambigu menandai `UNCERTAIN` dan melempar `RefreshOutcomeUncertainError` (401) tanpa retry token lama. Hanya `RefreshRequestNotDispatchedError` yang me-release lease; `RefreshLockTimeoutError` = 503; `RefreshSessionUnavailableError` = 401. | `Source verified`; unit test mock hanya tercatat di laporan sebelumnya (`Documentation only`) |
| `session-service.ts` | Create memvalidasi UUID user, token non-kosong, dan access expiry future; lookup menolak state non-`READY`, me-revoke sesi tidak terbaca, dan melakukan lazy re-encrypt jika `keyId` lama. Revoke lokal memakai `hashSessionId`. | `Source verified`; belum di-wire |

### 3.3 Nuansa implementasi yang perlu ditangani sebelum aktivasi

1. **Lazy key rotation tidak memeriksa hasil CAS.** `lookup()` memanggil `store.rotateCredentials(...)`, tetapi nilai boolean return diabaikan. Bila CAS gagal, credential tetap terenkripsi dengan key lama dan akan dicoba lagi pada lookup berikutnya; tidak ada sweeper yang membuktikan semua row berpindah ke key baru sebelum previous key dihapus. Prosedur rotasi wajib mempertahankan previous key sampai audit row `encryption_key_id` bersih. (`Source verified`)
2. **`read()` memiliki efek tulis.** Setiap lookup/inspect menjalankan dua `UPDATE` expiry (`expired session` dan `lost refresh lease`) sebelum `SELECT`; satu lookup dapat menjadi tiga query database. Ini menambah beban pool serverless dan harus diukur pada G0-08, meskipun bersifat fail-closed. (`Source verified`)
3. **Tidak ada auto-touch di service.** `lookup()` tidak memperpanjang idle expiry; route future harus memanggil `touch()` secara terkontrol setelah request valid, atau idle TTL tidak diperbarui sesuai desain. (`Source verified`)
4. **Logout dan revoke-all belum lengkap di layer layanan.** `SessionService.revoke()` hanya me-revoke satu session ID; tidak ada API/store untuk logout-all atau revoke seluruh sesi milik user, dan `purgeExpired()` belum terhubung ke scheduler/job. `user_id` tidak memiliki index khusus. (`Source verified`)
5. **Kontrak cookie/CSRF/Origin baru berupa helper.** Belum ada bukti bahwa route akan menolak request tanpa CSRF/Origin yang benar, tidak mengembalikan token ke browser, dan memakai cookie flags production. Hal ini harus menjadi negative test wajib setelah route dibuat. (`Source verified`; runtime `NOT VERIFIED`)

## 4. Supabase/PostgreSQL findings

### 4.1 Schema dan constraint

`web/db/migrations/0001_create_sessions.sql` mendefinisikan `web_bff.sessions` dengan:

- Primary key `session_id_hash BYTEA` dengan check `octet_length = 32`.
- `user_id UUID NOT NULL` tanpa foreign key ke schema bisnis — pemisahan schema yang disengaja, tetapi berarti tidak ada integritas referensial dan sesi orphan dapat tersisa bila user dihapus.
- `credentials_ciphertext BYTEA NOT NULL`, `credentials_nonce BYTEA`, `encryption_key_id TEXT`; check state memastikan `READY`/`REFRESHING` memiliki ciphertext >= 16 byte, nonce 12 byte, dan key ID, sedangkan `UNCERTAIN`/`REVOKED` memiliki ciphertext kosong (0 byte), nonce NULL, dan key ID NULL.
- `access_expires_at`, `created_at`, `last_seen_at`, `idle_expires_at`, `absolute_expires_at`, `updated_at` bertipe `TIMESTAMPTZ`; check `idle_expires_at <= absolute_expires_at` dan `created_at <= absolute_expires_at`. Tidak ada check bahwa `access_expires_at <= absolute_expires_at` atau `access_expires_at` harus berada di masa depan.
- `refresh_state IN ('READY','REFRESHING','UNCERTAIN','REVOKED')`; `revoke_reason` dibatasi `LOGOUT`, `EXPIRED`, `REFRESH_REUSE`, `UNCERTAIN`, `DECRYPTION_FAILURE`; check memastikan `REVOKED`/`UNCERTAIN` memiliki `revoked_at`/reason yang konsisten dan `REFRESHING` memiliki `lock_owner`/`lock_lease_until`, sementara state lain tidak.
- `fencing_version`, `row_version`, `credentials_version` masing-masing `BIGINT >= 0`; tiga index: `idle_expires_at`, `absolute_expires_at`, dan partial index `lock_lease_until WHERE refresh_state='REFRESHING'`. (`Source verified`)

### 4.2 Provisioning, role, migration, dan harness

| Artefak | Temuan | Status |
|---|---|---|
| `0001_staging_roles_and_schema.sql` | Membuat login role staging `formyjob_bff_staging_migrator` dan `formyjob_bff_staging_runtime` tanpa password di SQL; grant `CONNECT`; membuat schema `web_bff`; revoke `PUBLIC`; grant `USAGE, CREATE` ke migrator dan `USAGE` ke runtime. Nama role spesifik staging; nama production belum diputuskan. | `Source verified`; eksekusi `BLOCKED` |
| `0002_staging_runtime_sessions_grants.sql` | Grant `SELECT, INSERT, UPDATE, DELETE` hanya pada `web_bff.sessions` ke runtime dan revoke semua privilege `web_bff.schema_migrations` dari runtime. | `Source verified`; eksekusi `BLOCKED` |
| `migrate-bff-sessions.mjs` | Wajib `BFF_SESSION_MIGRATION_DATABASE_URL` + `BFF_SESSION_MIGRATION_CONNECT_TIMEOUT_MS`; pada `NODE_ENV=production` wajib strict TLS `sslmode=verify-full` + `sslrootcert`. Memakai advisory transaction lock, memastikan schema `web_bff` ada, membuat `web_bff.schema_migrations`, menerapkan file berurutan dengan checksum SHA-256, menolak checksum yang berubah. Tidak membuat schema; tidak berjalan saat startup. | `Source verified`; belum dijalankan |
| `run-bff-postgres-integration.mjs` | Preflight mewajibkan `BFF_SESSION_TEST_DB_ISOLATED=CONFIRMED_DISPOSABLE_STAGING`, timeout valid, DSN migration dan runtime terpisah dengan strict TLS (`verify-full` + `sslrootcert`), username berbeda, host/port/database sama. Membersihkan env secrets/`DATABASE_URL` sebelum spawn, menjalankan migration lalu Vitest integration config. | `Source verified`; hanya preflight yang tercatat `BLOCKED` (exit 78); suite tidak pernah berjalan |
| `postgres-session-store.integration.test.ts` | Enam test tersedia: schema/index, penolakan DDL + akses migration registry, CRUD/ciphertext, concurrent refresh single callback, lease expiry `UNCERTAIN`, closed pool fail-closed. | `Source verified`; runtime `BLOCKED` |

### 4.3 TLS, CA, pooling, dan operasional

- **Strict TLS belum dapat dibuktikan.** Config dan runner mewajibkan parameter `sslmode=verify-full` + `sslrootcert`, tetapi tidak ada file CA/certificate yang ter-track di repo. Pada `pg` 8.23.1 dengan `pg-connection-string` 2.14.1 yang diperiksa, `sslrootcert` memicu `fs.readFileSync()` sinkron saat parsing connection string; nilai `sslrootcert=system` akan mencoba membaca file bernama `system`, bukan memakai system trust store. Cara mendistribusikan CA yang dapat dibaca function Vercel belum diverifikasi. (`Source verified` untuk perilaku dependency; `Manual verification required` untuk Vercel/Supabase)
- **Mode pooler Supabase belum diketahui.** `getBffSessionPool()` membuat satu `pg.Pool` lazy per instance dengan `max=BFF_SESSION_DB_POOL_MAX`, `connectionTimeoutMillis`, `application_name=formyjob-web-bff`, tanpa override `idleTimeoutMillis`, `maxUses`, `statement_timeout`, atau query timeout. Kompatibilitas pooler Supabase (transaction/session), prepared statement, batas koneksi, dan total budget instance Vercel × pool + pool backend + migration belum diuji. (`Source verified` untuk source; `BLOCKED` untuk pengukuran)
- **Kebijakan backup/restore belum ada.** Repo tidak mendefinisikan apakah `web_bff` dikecualikan dari restore data bisnis atau bagaimana seluruh sesi diinvalidasi setelah restore. Restore database lama dapat menghidupkan kembali session/cookie yang sudah dicabut atau me-resurrect `refresh_state`/credential lama. Ini adalah risiko G0-09 yang harus diputuskan pemilik. (`Manual verification required`; status `RISK`)
- **Housekeeping belum dijadwalkan.** `purgeExpired(batchSize)` tersedia untuk menghapus row kedaluwarsa, tetapi tidak ada route/cron/job yang memanggilnya. Tanpa housekeeping, row dapat menumpuk; tanpa monitoring, kegagalan store juga tidak terlihat. (`Source verified` untuk ketiadaan pemanggil)

## 5. Vercel serverless findings

### 5.1 Source dan konfigurasi deployment

- Dependency runtime yang tercatat: Next.js `16.5.1`, React `19.3.1`, `pg` `8.23.1`, Zod `4.6.7`, `server-only` `0.0.1`. `web/package.json` tidak memiliki field `engines` maupun `packageManager`. (`Source verified`)
- Tidak ada `vercel.json` di root atau `web/`; `.vercel` di-ignore; tidak ada konfigurasi rewrite/headers platform yang dapat diaudit dari repo. `web/next.config.ts` hanya mendeklarasikan `distDir`, `reactStrictMode`, `poweredByHeader: false`, dan empat security header (`X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`, `Permissions-Policy`). (`Source verified`)
- Tidak ada route BFF sehingga tidak ada `export const runtime`, `dynamic`, `revalidate`, atau `maxDuration`. Source BFF memakai `node:crypto`, `node:net`, `pg`, dan `server-only`; route BFF future wajib memakai Node.js runtime, bukan Edge Runtime. (`Source verified`)
- Root directory, framework preset, install/build command, Node.js version Vercel, output directory, function region, memory, max duration, concurrency, dan environment variable per scope tidak dapat diverifikasi dari repo. (`Manual verification required`)
- Bukti dokumentasi sebelumnya menunjukkan production web melayani dari Vercel (`Server: Vercel`, `X-Vercel-Cache`, `X-Vercel-Id`), dan respons dynamic SSR memiliki `X-Vercel-Id: sin1::iad1::...`, mengindikasikan fungsi dynamic di region `iad1` sementara Render staging berada di region `singapore` untuk `formyjob-api-staging`. Ini adalah petunjuk latensi/cold-start yang harus diverifikasi ulang di Dashboard; bukan pengukuran Phase 4.2A. (`Documentation only`)

### 5.2 Environment variable names yang relevan

Nama variabel berikut hanya nama/scope; tidak ada nilai yang dibaca atau ditulis:

- Public build-time: `NEXT_PUBLIC_APP_NAME`, `NEXT_PUBLIC_APP_URL`. Resolver production `public.ts` menolak/mengganti nilai kosong, invalid, ber-credential, non-HTTPS, atau loopback ke `https://formyjob.my.id`; `NEXT_PUBLIC_APP_URL` tetap harus benar di Vercel dan tidak boleh berisi secret. (`Source verified`)
- API server-side: `API_BASE_URL` (wajib valid absolute http/https tanpa credentials/query/fragment bila dipakai) dan `API_REQUEST_TIMEOUT_MS` (default `10000`, range `1000..120000`). (`Source verified`)
- BFF server-only: `BFF_APP_ORIGIN`, `BFF_SESSION_DATABASE_URL`, `BFF_SESSION_KEY_CURRENT_ID`, `BFF_SESSION_KEY_CURRENT_BASE64`, opsional `BFF_SESSION_KEY_PREVIOUS_ID` + `BFF_SESSION_KEY_PREVIOUS_BASE64`, `BFF_CSRF_SECRET`, `BFF_SESSION_IDLE_TTL_SECONDS`, `BFF_SESSION_ABSOLUTE_TTL_SECONDS`, `BFF_BACKEND_REFRESH_TOKEN_TTL_SECONDS`, `BFF_CSRF_TOKEN_TTL_SECONDS`, `BFF_SESSION_DB_POOL_MAX`, `BFF_SESSION_DB_CONNECT_TIMEOUT_MS`, `BFF_REFRESH_HTTP_TIMEOUT_MS`, `BFF_REFRESH_LOCK_LEASE_SECONDS`, `BFF_REFRESH_WAIT_TIMEOUT_MS`. (`Source verified`)
- One-shot migration: `BFF_SESSION_MIGRATION_DATABASE_URL`, `BFF_SESSION_MIGRATION_CONNECT_TIMEOUT_MS`. Jangan diekspos sebagai runtime function bila tidak diperlukan. (`Source verified`)
- Integration-only: `BFF_SESSION_TEST_DB_ISOLATED`, `BFF_SESSION_TEST_MIGRATION_DATABASE_URL`, `BFF_SESSION_TEST_RUNTIME_DATABASE_URL`, `BFF_SESSION_TEST_CONNECT_TIMEOUT_MS`. Jangan diset di Vercel runtime. (`Source verified`)
- `web/.env.example` hanya memuat empat variabel web (`NEXT_PUBLIC_APP_NAME`, `NEXT_PUBLIC_APP_URL`, `API_BASE_URL`, `API_REQUEST_TIMEOUT_MS`); nama variabel BFF/migration/integration belum tercantum di `.env.example`. Ini gap dokumentasi, bukan bukti nilai tidak ada di Vercel. (`Source verified`)

### 5.3 Serverless latency, pool, dan timeout

- Read-only Phase 4.2A mengamati staging `health/live` sekitar `24,776` detik (cold) dan `health/ready` sekitar `0,868` detik. Satu sampel bukan benchmark; nilai ini menunjukkan cold start dapat melampaui default `API_REQUEST_TIMEOUT_MS=10000` dan harus diperhitungkan terhadap timeout function/refresh.
- Source validation mengikat `BFF_REFRESH_LOCK_LEASE_SECONDS * 1000 > BFF_REFRESH_HTTP_TIMEOUT_MS`, tetapi nilai final TTL, lease, wait timeout, pool, dan max duration belum ditetapkan dari bukti deployment. `getBffConfig()` meng-cache konfigurasi per instance.
- Pool singleton per instance berarti total koneksi dapat tumbuh sebanding jumlah instance hangat/bersamaan; tidak ada pengukuran p95, aggregate connection, atau pengujian readiness di bawah beban. (`Source verified` untuk desain; `BLOCKED` untuk G0-08)
- Static/prerender production responses sebelumnya teramati membawa `Access-Control-Allow-Origin: *`; investigasi Phase 4.1B menyimpulkan header itu berasal dari lapisan static/CDN platform Vercel, bukan source/`next.config.ts`/`vercel.json`/middleware, dengan mekanisme konfigurasi persis belum diverifikasi. Respons dynamic SSR tidak membawanya. Route BFF future harus dynamic Node function, `Cache-Control: private, no-store`, tanpa wildcard ACAO, dan wajib diuji ulang di Vercel setelah deploy. (`Documentation only` untuk investigasi production; `Manual verification required` untuk mekanisme platform)

## 6. Trusted proxy/client IP findings

### 6.1 Source web

- `web/src/lib/api/client-ip.ts` `normalizeClientIp` hanya menerima satu IPv4/IPv6 valid, menolak string kosong, koma, whitespace, control character, dan nilai `isIP()===0`; helper ini tidak membaca header request. Test unit helper tersedia di source. (`Source verified`)
- `client.ts` hanya menambahkan header `CF-Connecting-IP` bila caller secara eksplisit memberikan `clientIp` yang sudah lolos `normalizeClientIp`; `client.ts` tidak mengambil IP dari header request browser. `web/src/lib/api/client-ip.ts` belum dipanggil oleh route/middleware BFF mana pun karena route belum ada. (`Source verified`)
- Helper tidak menormalisasi IPv6-mapped (`::ffff:203.0.113.10`) menjadi IPv4; backend melakukan normalisasi tersebut. Pastikan identitas rate limit BFF/backend konsisten setelah jalur IP dipilih. (`Source verified`)

### 6.2 Source backend committed

- `backend/app/core/client_ip.py`:
  - `CLIENT_IP_SOURCE=direct` memakai socket peer (dinormalisasi).
  - `CLIENT_IP_SOURCE=cloudflare` hanya membaca header `CF-Connecting-IP`; nilai harus tepat satu header, satu alamat valid, tanpa comma/whitespace/control char, dan IPv4-mapped IPv6 dinormalisasi ke IPv4. `X-Forwarded-For` tidak pernah dibaca.
  - Bila `TRUSTED_PROXY_IPS` diisi, socket peer immediate harus berada di network yang diizinkan; bila kosong, tidak ada pemeriksaan peer. Bila `CLIENT_IP_REQUIRE_HEADER=true` dan header tidak ada, request gagal `ClientIPUnavailable`. (`Source verified`)
- Template `render.yaml` staging menetapkan `CLIENT_IP_SOURCE=cloudflare`, `CLIENT_IP_HEADER=CF-Connecting-IP`, `CLIENT_IP_REQUIRE_HEADER=true`, `TRUSTED_PROXY_IPS=""`, dan start command `uvicorn ... --no-proxy-headers`. Endpoint OTP menangkap `ClientIPError` dan mengembalikan `400`. Nilai environment Render aktual belum diverifikasi. (`Source verified` untuk template; `Manual verification required` untuk deployment)

### 6.3 Risiko topologi dan rantai kepercayaan

- Web sekarang dilayani Vercel; backend staging adalah Render Web Service dengan konfigurasi yang mengasumsikan header `CF-Connecting-IP` dari Cloudflare. Vercel edge tidak otomatis berada dalam rantai Cloudflare yang sama. Browser tidak boleh mengirim `CF-Connecting-IP` yang dipercaya; BFF harus memperoleh IP hanya dari mekanisme edge Vercel yang terbukti ditulis/ditimpa platform, lalu memvalidasinya sebelum diteruskan.
- Perilaku header Vercel untuk `x-forwarded-for`, `x-real-ip`, `x-vercel-forwarded-for` (bila ada), `forwarded`, dan `cf-connecting-ip`—terutama apakah nilai kiriman klien ditimpa atau hanya ditambahkan—belum diverifikasi. Ini wajib diuji dengan request spoof terkontrol dari luar setelah setting platform diketahui. (`Manual verification required`)
- `TRUSTED_PROXY_IPS` kosong pada template backend berarti tidak ada validasi peer immediate. Bila origin Render dapat diakses langsung tanpa proteksi, pemanggil dapat mencoba memalsukan `CF-Connecting-IP` untuk memengaruhi rate limit/cooldown OTP. Sebaliknya, bila BFF mengirim request ke FastAPI tanpa `CF-Connecting-IP`, endpoint OTP dengan `CLIENT_IP_REQUIRE_HEADER=true` akan menolak request. (`Source verified` untuk perilaku; `BLOCKED` untuk G0-03/04/05)
- Tidak ada BFF route atau jalur forwarding yang diimplementasikan/diuji; tidak ada bukti spoof resistance end-to-end. Gate G0-03, G0-04, dan G0-05 tetap `BLOCKED`.

## 7. FastAPI integration findings

### 7.1 Bukti live Phase 4.2A

| Endpoint publik | Hasil | Label |
|---|---|---|
| `GET /api/v1/health/live` | `200` `{"status":"alive"}`, ~24,776 detik | `Live environment verified` |
| `GET /api/v1/health/ready` | `200` `{"status":"ready"}`, ~0,868 detik | `Live environment verified` |
| `GET /openapi.json` | `200`, 63.040 byte; OpenAPI `3.1.0`, `FormyJob API` `0.1.0`; 35 path, 48 operasi, 36 schema; security scheme `HTTPBearer` | `Live environment verified`; snapshot tidak di-commit |

Tidak ada respons endpoint terproteksi yang divalidasi live. Semua kontrak endpoint lain di bawah ini berasal dari source committed dan/atau OpenAPI snapshot (`Source verified` + `Documentation only` untuk perbandingan wrapper Phase 4.1A).

### 7.2 Autentikasi dan session backend

| Endpoint | Kontrak source/OpenAPI | Temuan untuk BFF | Status |
|---|---|---|---|
| `POST /api/v1/auth/login` | Body `LoginRequest` `{email,password}` (`extra="forbid"`); sukses `TokenResponse` `{access_token,refresh_token,token_type="bearer",expires_in}`. Source memetakan `RuntimeError` ke `503` dan kredensial invalid ke `401`; OpenAPI hanya mencantumkan `200`/`422`. | Token harus disimpan server-side, tidak pernah dikirim ke browser. Zod web mensyaratkan `token_type` literal `"bearer"` sementara OpenAPI menandainya opsional/default; validasi live belum ada. | `Source verified`; live auth `NOT VERIFIED` |
| `POST /api/v1/auth/refresh` | Body `RefreshRequest` `{refresh_token}`; response `TokenResponse`. Service backend memakai refresh token opaque 48 byte URL-safe, hash SHA-256 disimpan, rotasi menandai token lama `ROTATED` dengan `replaced_by_session_id`; reuse token lama me-revoke family token aktif dengan alasan `REUSE`. | BFF harus memakai koordinator single-flight, tidak retry token lama setelah timeout/ambiguitas, dan memetakan timeout ke `UNCERTAIN`/401. Pengujian deployment timeout/ambiguity belum dilakukan (G0-07). | `Source verified`; runtime deployment `NOT VERIFIED` |
| `POST /api/v1/auth/logout` | Wajib Bearer access + body `{refresh_token}`; sukses `204`; source me-revoke refresh token aktif yang cocok secara idempoten. | Tidak ada revoke access JWT; access token backend tetap valid sampai expiry. BFF harus me-revoke session lokal, menghapus cookie, dan memanggil logout backend best-effort; bila store lokal down, fail-closed policy belum diimplementasikan/diuji (G0-09). | `Source verified`; route/policy `BLOCKED`/`RISK` |
| `GET /api/v1/auth/me` | Wajib Bearer; response `CurrentUserResponse` semua field required (`id`, `email`, `global_role`, `account_status`, `last_login_at`). | BFF session bootstrap harus memetakan user dan menolak sesi nonaktif; belum ada route. | `Source verified`; live `NOT VERIFIED` |

Default backend `refresh_token_ttl_days` adalah 30 hari (range 1–365) dan dapat diubah environment; nilai deployment aktual belum dibuktikan. BFF mewajibkan `BFF_SESSION_ABSOLUTE_TTL_SECONDS <= BFF_BACKEND_REFRESH_TOKEN_TTL_SECONDS`, sehingga nilai aktual dan approval TTL tetap diperlukan untuk G0-06. (`Source verified` untuk default/validasi; `Manual verification required` untuk nilai deployment)

### 7.3 Registrasi, OTP, invitation, dan client-IP

- `POST /api/v1/registration/otp/request` menerima `{email}`, memanggil `resolve_client_ip` (header `CF-Connecting-IP` bila source cloudflare), dan mengembalikan `202` status generik; kegagalan identitas client dikenal sebagai `400`, rate/cooldown `429`, email provider unavailable `503`. Endpoint publik tanpa Bearer. (`Source verified`)
- `POST /api/v1/registration/otp/verify` adalah verifikasi eksplisit opsional: challenge harus `PENDING`, sukses `200` `{"status":"VERIFIED"}`; error mencakup `410` expired, `429` attempt limit, `422` invalid. (`Source verified`)
- `POST /api/v1/registration/account` menerima `{email, otp, password, confirm_password}` dan menjadi jalur registrasi utama. Service `register_personal_account()` memverifikasi OTP sendiri (challenge `PENDING` → `VERIFIED` untuk akun → dikonsumsi) sebelum membuat user/personal workspace; endpoint mengembalikan `RegistrationResponse`, dengan error `409` duplicate, `422` validasi/OTP, `500` provisioning gagal. BFF tidak boleh menjadikan pemanggilan `/registration/otp/verify` sebagai prasyarat; alur yang disepakati adalah request OTP → `/registration/account`. (`Source verified`)
- Flow invitation memakai endpoint OTP request/verify dan `POST /api/v1/invitations?invitation_type=...`; `GET /api/v1/invitations/available` menerima query `email`/`grant_id` tanpa Bearer, sedangkan `POST /api/v1/invitations/{invitation_id}/accept` dapat membawa Bearer opsional dan body `InvitationAcceptRequest`. Response beberapa endpoint berupa object inline tanpa schema field yang kaya di OpenAPI. (`Source verified` + `Live environment verified` untuk OpenAPI)
- Validasi client-IP adalah prasyarat blokir untuk seluruh OTP: tanpa jalur Vercel→BFF→FastAPI yang terbukti, endpoint OTP dapat menolak request sah (`400` missing header) atau menerima IP spoofable. (`Source verified`; G0-03/G0-04/G0-05 `BLOCKED`)

### 7.4 Workspaces, otorisasi, dan kontrak response

- `GET/POST /workspaces`, detail workspace, member list/create/update/revoke memerlukan Bearer aktif; otorisasi backend membedakan personal owner/member/admin, team workspace membership/admin, dan SUPER_ADMIN untuk visibilitas workspace tim. `POST /workspaces` memvalidasi `owner_user_id` bila diberikan; `MembershipPatchRequest` mewajibkan `operation_id` dan aturan transisi role/status. (`Source verified`; live `NOT VERIFIED`)
- OpenAPI hanya mendokumentasikan sebagian error bisnis (`401/403/409/429/503`) pada banyak endpoint; format error FastAPI `{"detail": ...}` dan validasi request `422` belum dipetakan menjadi envelope error BFF yang aman. (`Source verified` untuk source/OpenAPI; route error mapping belum ada)
- Mismatch kontrak yang tercatat pada audit Phase 4.1A dan relevan untuk BFF (detail lengkap di `docs/web/PHASE_4_1A_HARDENING_REPORT.md` §8):
  - `TokenResponse.token_type` opsional/default di OpenAPI vs literal wajib di Zod (M-01).
  - `WorkspaceSummary`/`WorkspaceDetail` field `workspace_role`/`organization_position` opsional nullable di OpenAPI vs wajib nullable di Zod (M-02).
  - `MatterResponse` field progress (`total_tasks`, `completed_tasks`, `pending_tasks`, `calculated_progress_percentage`) opsional/default 0 di OpenAPI vs wajib/nonnegative/range di Zod (M-03).
  - `InvitationResponse` dan `MembershipResponse` field posisi/supervisor/reports opsional nullable di OpenAPI vs wajib nullable di Zod (M-04/M-05).
  - Request workspace/member/invitation/matter/follow-up hanya divalidasi tipe TypeScript compile-time; tidak ada runtime validation request di `ApiClient` (M-06/M-07/M-09/M-10/M-11/M-15), sementara `extra="forbid"` dan aturan transisi backend dapat menghasilkan `422`.
  - Sejumlah response inline tidak memiliki model OpenAPI eksplisit (`health`, OTP/verify, invitation resend/revoke/accept, organization-position); Zod lokal memakai literal/field tertentu (M-13).
  - Tiga operasi `GET /sync/conflicts`, `GET /sync/conflicts/{conflict_id}`, `POST /sync/conflicts/{conflict_id}/resolve` belum memiliki wrapper/typed schema di web (M-08/M-12); endpoint sync-conflict membutuhkan validasi kondisional aksi/operation/changes yang tidak terdokumentasi di OpenAPI.
- `endpoints.ts` memiliki wrapper untuk 45 dari 48 operasi OpenAPI; tiga operasi sync-conflict belum dibungkus. Status kontrak ini adalah `Source verified`/`Documentation only` (hasil audit Phase 4.1A), bukan bukti live contract validation.

## 8. Security findings

| Area | Kontrol yang sudah ada (`Source verified` kecuali disebut lain) | Gap/risiko utama | Bukti/status |
|---|---|---|---|
| Cookie session | Nama production `__Host-fj_session`; opaque session ID; `HttpOnly`, `Secure`, `SameSite=Lax`, `Path=/`, tanpa `Domain`; cleared cookie `maxAge=0`. | Belum ada route yang mengeluarkan/membaca cookie; belum ada uji browser production bahwa flags benar-benar terkirim; cookie yang dicuri tetap dapat dipakai sampai sesi dicabut. | `Source verified`; runtime `NOT VERIFIED` |
| Enkripsi token server-side | AES-256-GCM, nonce acak 12 byte, AAD mengikat versi/session hash/key ID, ciphertext+tag, keyring current+previous, key ID tervalidasi. | Penyimpanan/rotasi key di Vercel belum diverifikasi; lazy rotate mengabaikan hasil CAS; previous key harus dipertahankan sampai semua row ter-re-enkripsi; tidak ada audit row key ID. | `Source verified`; operasi `Manual verification required` |
| CSRF dan Origin | HMAC-SHA256 terikat method/session/TTL, constant-time compare; `assertSameOrigin` menolak Origin kosong/`null`/beda dan Sec-Fetch-Site tidak same-origin untuk mutasi. | Belum di-wire ke route; preflight/OPTIONS dan error responses belum diuji; wildcard ACAO platform tidak boleh dianggap proteksi CSRF. | `Source verified`; route `NOT VERIFIED` |
| Session store & fail-closed | Query error → `SessionStoreUnavailableError` (503); revoked/uncertain membersihkan ciphertext/nonce/key ID; `REFRESHING` lease memakai owner+fencing+CAS; timeout refresh → `UNCERTAIN` tanpa retry. | Belum diuji terhadap PostgreSQL nyata; `read()` menulis expiry sebelum SELECT; tidak ada query/statement timeout; pool health/monitoring belum ada. | `Source verified`; integration `BLOCKED` |
| Logout/revocation | Revoke lokal per session + best-effort backend logout tersedia sebagai building block; alasan revoke dibatasi. | Backend logout hanya me-revoke refresh token yang cocok; access token tetap berlaku sampai expiry; tidak ada logout-all/revoke per user; store down saat logout tidak menjamin row tercabut; prosedur insiden belum ada. | `Source verified`; G0-09 `RISK` |
| Client IP/OTP | Backend menolak multi-value/comma/whitespace, tidak memakai XFF; web helper memvalidasi satu IP; endpoint OTP memetakan error IP ke 400. | Tidak ada trusted edge chain yang terbukti; `TRUSTED_PROXY_IPS=""`; Vercel header overwrite belum diuji; origin Render bypass belum diuji; potensi spoof IP untuk rate limit OTP. | `Source verified`; G0-03/04/05 `BLOCKED` |
| CORS/header platform | Empat security header aplikasi + HSTS production tercatat sebelumnya; dynamic SSR tidak membawa wildcard ACAO. | Respons static/prerender production sebelumnya membawa `Access-Control-Allow-Origin: *` dari lapisan Vercel yang belum terkonfirmasi mekanismenya; route BFF future wajib dynamic `private, no-store` tanpa wildcard dan diverifikasi ulang. | `Documentation only`; `Manual verification required` |
| Secrets & logging | Tidak ada secret di source; config memakai `server-only`, pesan error generik, pool hanya mencatat kode error. `.env.local` tidak diperiksa. | Keberadaan/scope secret Vercel, rotasi, dan secret store belum diverifikasi; route future belum ada untuk diuji kebocoran log/response; `.env.example` belum memuat nama variabel BFF. | `Source verified`; Vercel `Manual verification required` |
| Database least privilege & TLS | Provisioning memisahkan role migrator/runtime, grant runtime hanya DML `sessions`, revoke `schema_migrations`; strict TLS diwajibkan source. | Provisioning/migration belum dijalankan; runtime tidak bisa DDL/baca tabel bisnis belum dibuktikan; CA `sslrootcert` belum tersedia di runtime Vercel; pooler Supabase belum diverifikasi. | `Source verified`; G0-01/02 `BLOCKED` |
| Backup/restore & data retention | State/ciphertext constraint dan purge method tersedia. | Tidak ada kebijakan backup/restore untuk mencegah session resurrection; `purgeExpired` belum dijadwalkan; tidak ada index/`user_id` lookup untuk revoke-all; access expiry tidak dikunci <= absolute expiry di DB. | `Manual verification required`; G0-09 `RISK` |

## 9. Gate 0 matrix (G0-01..G0-09)

Semua status Gate pada matriks ini hanya memakai `PASS`, `BLOCKED`, `NOT VERIFIED`, atau `RISK`. Catatan pemetaan: laporan Phase 3 mencatat G0-06 dengan label lama yang berarti belum terverifikasi, dan G0-07 terverifikasi untuk kontrak source saja; keduanya dipetakan ke `NOT VERIFIED` di sini karena verifikasi deployment belum ada. Tidak ada status yang dinaikkan menjadi `PASS`.

| Gate | Fokus requirement | Status Phase 4.2A | Bukti aktual dan gap |
|---|---|---|---|
| G0-01 | Supabase project/target, TLS strict, pooler, batas koneksi terverifikasi | `BLOCKED` | Tidak ada akses/DSN/database disposable. Source config/runner mewajibkan `verify-full` + `sslrootcert`, tetapi CA belum tersedia/diuji di Vercel; project/region/pooler/limits belum diverifikasi. (`Source verified` untuk validasi; `Manual verification required`) |
| G0-02 | Role/schema/grant least-privilege ter-provision dan terisolasi | `BLOCKED` | SQL provisioning, migration runner, dan integration test tersedia di source, tetapi belum pernah dieksekusi; runtime DDL denial, registry denial, dan non-access tabel bisnis belum terbukti. (`Source verified` untuk artefak; eksekusi `BLOCKED`) |
| G0-03 | Origin protection dan topologi edge→backend jelas | `BLOCKED` | Topologi web Vercel dan backend Render/Cloudflare belum direkonsiliasi; origin Render bypass/direct access dan header edge belum diuji. ACAO static wildcard production dari Phase 4.1B juga belum terkonfirmasi mekanismenya. (`Documentation only`/`Manual verification required`) |
| G0-04 | Immediate peer/trusted header chain terverifikasi | `BLOCKED` | Perilaku header Vercel dan peer FastAPI belum diuji; `TRUSTED_PROXY_IPS=""` pada template staging; spoof test `CF-Connecting-IP`/XFF belum ada. (`Source verified` untuk semantik backend; `Manual verification required`) |
| G0-05 | Jalur client-IP BFF→FastAPI terbukti | `BLOCKED` | Tidak ada route BFF, tidak ada forwarding IP, tidak ada E2E OTP/rate-limit. (`Source verified` untuk helper; jalur `BLOCKED`) |
| G0-06 | Refresh token TTL deployment terbukti dan TTL disetujui | `NOT VERIFIED` | Source default 30 hari dan constraint TTL BFF tervalidasi, tetapi nilai `REFRESH_TOKEN_TTL_DAYS` deployment dan lifetime response refresh belum dibuktikan; belum ada approval TTL. (`Source verified` untuk default; deployment `Manual verification required`) |
| G0-07 | Rotasi/reuse/timeout ambiguity refresh terbukti | `NOT VERIFIED` | Source backend dan unit test (evidence laporan sebelumnya, `Documentation only`) menunjukkan rotasi, penolakan reuse, dan desain BFF `UNCERTAIN` no-retry; pengujian timeout/ambiguitas FastAPI deployment belum dilakukan. Tidak ada `PASS` karena verifikasi deployment belum lengkap. (`Source verified` untuk kontrak) |
| G0-08 | Pool/connection budget serverless terukur dan integration harness lulus | `BLOCKED` | Integration harness belum pernah berjalan terhadap PostgreSQL disposable; tidak ada pengukuran aggregate koneksi, load, p95, cold start vs timeout, atau tuning pool. (`Source verified` untuk desain; `BLOCKED` untuk bukti) |
| G0-09 | Logout store-down, backup/restore, dan recovery revocation policy terdokumentasi | `RISK` | Source fail-closed dan reason revoke ada, tetapi prosedur operasional logout saat store down, revoke pasca-restore, kebijakan backup `web_bff`, key rotation/sweep, dan pemantauan belum diputuskan/diuji. (`Source verified` parsial; `Manual verification required`; risiko residual) |

**Ringkasan Gate 0:** `PASS` = 0; `BLOCKED` = 6 (G0-01, G0-02, G0-03, G0-04, G0-05, G0-08); `NOT VERIFIED` = 2 (G0-06, G0-07); `RISK` = 1 (G0-09). Gate 0 tetap terbuka dan verdict Phase 4.0 **NO-GO** tetap berlaku.

## 10. Prioritized blocker list

| Prioritas | ID | Blocker | Bukti | Kriteria penutupan |
|---|---|---|---|---|
| P0 | BLK-01 | **Route BFF belum ada dan belum di-wire.** Tidak ada `route.ts`/middleware/proxy; login, session bootstrap, refresh, logout, cookie, CSRF, dan error envelope belum aktif/diuji. | `Source verified`: halaman PREVIEW, library BFF unwired. | Route staging-only dibuat dengan Node runtime dynamic, seluruh kontrol dipakai, unit/integration/E2E + negative tests lulus, production auth tetap off. |
| P0 | BLK-02 | **Gate database belum terbukti.** Provisioning, migration, grant runtime, role isolation, integration harness, dan TLS strict dari Vercel belum dieksekusi. | G0-01/G0-02/G0-08 `BLOCKED`; SQL/harness `Source verified`, belum pernah run. | Provisioning dan migration staging berhasil dengan role terpisah; CA tersedia di runtime; harness integration lulus pada database disposable; TLS/role isolation terbukti. |
| P0 | BLK-03 | **Rantai client-IP/trusted proxy untuk OTP belum aman/terbukti.** Vercel edge bukan Cloudflare/Render chain; `TRUSTED_PROXY_IPS` kosong; header overwrite dan origin bypass belum diuji. | G0-03/G0-04/G0-05 `BLOCKED`; source backend/web `Source verified`; perilaku Vercel `Manual verification required`. | Edge→BFF→FastAPI path terdokumentasi; header terverifikasi ditimpa/diderivasi edge; spoof tests gagal; origin bypass ditutup; client-IP E2E lulus. |
| P0 | BLK-04 | **Setting Vercel dan operasi serverless belum diverifikasi.** Root/Node/build/region/max duration/concurrency/env scope/secret store tidak diketahui; tidak ada `vercel.json`; cold start staging ~24,8 detik vs timeout default 10 detik. | `Source verified` untuk package/config; `Manual verification required` untuk Dashboard; prior region evidence `Documentation only`. | Setting Vercel terdokumentasi per environment (nama/scope saja); region/timeout/pool dipilih dari pengukuran; cold start/readiness/p95 terukur; argumen deployment reproducible. |
| P0 | BLK-05 | **Kebijakan logout/outage/backup-restore belum disetujui.** Store down saat logout, revoke pasca-restore, session resurrection, revoke-all, dan key rotation sweep belum ditangani end-to-end. | G0-09 `RISK`; `Source verified` parsial untuk fail-closed/revoke; prosedur belum ada. | Runbook disetujui: fail-closed logout, prosedur revoke setelah DB pulih, backup/restore tidak menghidupkan sesi, key rotation/rollback dan monitoring terbukti. |
| P1 | BLK-06 | **TTL refresh aktual dan uji timeout/ambiguitas belum terbukti.** Nilai `REFRESH_TOKEN_TTL_DAYS` deployment belum diketahui; uji deployment rotasi/reuse/ambiguity belum ada. | G0-06 `NOT VERIFIED`; G0-07 `NOT VERIFIED`; source `Source verified`; default 30 hari `Documentation only`. | Owner backend memberikan bukti redacted nilai TTL dan response lifetime; TTL staging disetujui; uji deployment timeout/ambiguity/no-retry lulus. |
| P1 | BLK-07 | **Kontrak FastAPI belum tervalidasi live dan belum selaras dengan Zod/client.** Mismatch optional/required, inline schema, error bisnis tidak terdokumentasi, validasi request runtime belum ada, tiga operasi sync-conflict belum dibungkus. | OpenAPI `Live environment verified`; match/mismatch `Source verified` + `Documentation only` Phase 4.1A. | Kontrak diputuskan (backend approval terpisah atau penyesuaian web); wrapper/schema/validasi request lengkap atau defer eksplisit dengan UX unavailable; live staging validation dengan akun uji disetujui lulus. |
| P1 | BLK-08 | **Wildcard ACAO static platform belum terkonfirmasi/perbaikan belum diterapkan.** Respons static/prerender production sebelumnya membawa `Access-Control-Allow-Origin: *`; mekanisme Vercel belum diverifikasi. | Phase 4.1B `Documentation only`; `Manual verification required`. | Sumber rule platform ditemukan; wildcard dihapus/dibatasi atau risk-accepted dengan guardrail; route BFF dynamic `private, no-store` tanpa wildcard diverifikasi pasca-deploy. |
| P1 | BLK-09 | **Housekeeping/monitoring DML pool belum lengkap.** `purgeExpired` belum dijadwalkan; tidak ada query/statement timeout, metrics, alerting, atau rencana rotasi/pemantauan key. | `Source verified`: method ada, tidak ada pemanggil; pool config minimal. | Job purge/retensi, monitoring error/latency/connection, timeout policy, dan audit rotasi key ditetapkan serta diuji di staging. |

## 11. Manual verification checklist Vercel/Supabase

Checklist ini harus dijalankan oleh pemilik/operator platform sebelum keputusan implementasi Phase 4.2B. Catat **nama dan scope saja**; jangan pernah menyalin nilai secret, DSN, key, token, password, atau isi `.env` ke laporan/commit.

### 11.1 Vercel (project `formyjob-web` / domain production)

- [ ] Verifikasi identitas project, repository/branch, root directory `web`, framework Next.js, install command, build command, output directory, dan Node.js version yang dipakai. Catat setting aktual; `package.json` tidak mengunci `engines`/`packageManager`. (`Manual verification required`)
- [ ] Verifikasi function runtime untuk route BFF adalah Node.js (bukan Edge), region function, max duration, memory, concurrency, dan apakah perlu `vercel.json` atau cukup dashboard; bandingkan region dengan Supabase dan backend Render staging. (`Manual verification required`)
- [ ] Verifikasi keberadaan dan scope (Production/Preview/Development) variabel nama berikut tanpa membaca nilainya: `NEXT_PUBLIC_APP_NAME`, `NEXT_PUBLIC_APP_URL`, `API_BASE_URL`, `API_REQUEST_TIMEOUT_MS`; seluruh variabel `BFF_*` server-only; pastikan migration/integration-only tidak tersedia sebagai runtime env. (`Manual verification required`)
- [ ] Pastikan tidak ada secret di variabel `NEXT_PUBLIC_*`, source, log build, atau bundle; verifikasi mekanisme secret store dan siapa yang dapat melihat/mengubah nilai. (`Manual verification required`)
- [ ] Pilih dan verifikasi mekanisme penyediaan file CA agar `sslrootcert` pada `BFF_SESSION_DATABASE_URL` dapat dibaca function Vercel (path/cwd/packaging); lakukan tes koneksi `sslmode=verify-full` nyata dari runtime deployment dengan role runtime least-privilege. Uji juga kegagalan CA/hostname untuk memastikan verifikasi benar. (`Manual verification required`)
- [ ] Verifikasi mode/pooler dan batas koneksi Supabase terhadap `pg.Pool` singleton per instance; ukur aggregate connections untuk skenario instance bersamaan, jalankan bounded load test termasuk cold start/readiness, dan tetapkan `BFF_SESSION_DB_POOL_MAX`, timeout koneksi, timeout HTTP/refresh, lease, wait timeout, serta max duration berdasarkan bukti (G0-08). (`Manual verification required`)
- [ ] Periksa penyebab `Access-Control-Allow-Origin: *` pada respons static/prerender (project/domain/edge/header rules); putuskan penghapusan/pembatasan yang disetujui. Jangan mengandalkan wildcard dan jangan menambah CORS app tanpa keputusan. (`Manual verification required`)
- [ ] Setelah ada route BFF yang disetujui dan dideploy ke staging, verifikasi `Cache-Control: private, no-store`, tidak ada wildcard ACAO pada respons auth/user-specific, cookie flags `__Host-fj_session`/`HttpOnly`/`Secure`/`SameSite=Lax`/`Path=/` tanpa Domain, security headers/HSTS tetap ada, dan `OPTIONS`/preflight asing ditangani aman. (`Manual verification required` setelah implementasi)
- [ ] Catat bukti redacted health/readiness staging, versi Node, region, timeout, dan hasil pengukuran; jangan mencatat DSN/secret. (`Manual verification required`)

### 11.2 Supabase/PostgreSQL dan migration

- [ ] Konfirmasi project Supabase staging/test yang disetujui, identitas project, region, PostgreSQL version, dan bahwa database disposable terpisah dari production. Jangan menjalankan provisioning/migration pada production tanpa approval terpisah. (`Manual verification required`)
- [ ] Terapkan `web/db/provisioning/0001_staging_roles_and_schema.sql` sebagai database owner; atur password role di secret store di luar source; verifikasi role login tanpa password di repo, grant `CONNECT`, schema `web_bff`, `PUBLIC` revoked, dan grant migrator/runtime sesuai desain. (`Manual verification required`; `Source verified` untuk SQL)
- [ ] Jalankan `npm run db:migrate:bff` dengan `BFF_SESSION_MIGRATION_DATABASE_URL` role migrator yang strict TLS dan timeout; verifikasi `web_bff.sessions`, tiga index, constraint, `web_bff.schema_migrations`, checksum tercatat, dan tidak ada schema/tabel bisnis yang berubah. (`Manual verification required`; `Source verified` untuk runner)
- [ ] Terapkan `web/db/provisioning/0002_staging_runtime_sessions_grants.sql` sebagai table/database owner; verifikasi runtime hanya dapat `SELECT/INSERT/UPDATE/DELETE` pada `web_bff.sessions`, tidak dapat DDL, tidak dapat membaca `web_bff.schema_migrations`, dan tidak dapat `SELECT` tabel bisnis. (`Manual verification required`; `Source verified` untuk SQL)
- [ ] Jalankan `npm run test:bff:integration` pada database disposable dengan `BFF_SESSION_TEST_DB_ISOLATED=CONFIRMED_DISPOSABLE_STAGING`, dua DSN TLS-verified berbeda username pada host/port/database sama, dan timeout; simpan hasil lulus/gagal untuk keenam test (schema/index, DDL denial, registry denial, ciphertext CRUD, concurrent single-flight refresh, lease expiry `UNCERTAIN`, closed-pool fail-closed). (`Manual verification required`; saat ini `BLOCKED`)
- [ ] Verifikasi mode pooler Supabase (transaction/session), batas koneksi, kompatibilitas prepared statement/advisory transaction lock, dan pengukuran total koneksi Vercel + backend + migration. Tetapkan masalah statement timeout/query timeout/pool idle policy bila diperlukan. (`Manual verification required`)
- [ ] Putuskan dan dokumentasikan kebijakan backup/restore: apakah `web_bff` dikecualikan atau semua sesi diinvalidasi/di-revoke dan key dirotasi setelah restore, sehingga restore tidak menghidupkan session/cookie lama. Tentukan owner, bukti restore test, dan prosedur revoke pasca-outage; tetapkan jadwal `purgeExpired` serta monitoring. (`Manual verification required`; G0-09 `RISK`)
- [ ] Verifikasi prosedur rotasi key: isi current+previous key yang berbeda dan terpisah dari CSRF secret; audit semua row berkey lama berpindah ke current (termasuk retry CAS); pastikan previous key tidak dihapus sebelum row lama habis; dokumentasikan rollback dan secret rotation di Vercel. (`Manual verification required`; `Source verified` untuk dukungan source)

### 11.3 Dependensi edge/backend dan kontrak yang harus diselesaikan bersamaan

- [ ] Verifikasi environment Render staging aktual: `CLIENT_IP_SOURCE`, `CLIENT_IP_HEADER`, `CLIENT_IP_REQUIRE_HEADER`, `TRUSTED_PROXY_IPS`, `REFRESH_TOKEN_TTL_DAYS`, `DATABASE_URL` mengarah ke CA/TLS valid, dan `FRONTEND_URL`/CORS backend sesuai origin. Catat nama/scope saja; jangan mengubah `TRUSTED_PROXY_IPS` tanpa approval backend terpisah. (`Manual verification required`)
- [ ] Verifikasi origin protection: akses langsung ke hostname Render/bypass dari luar harus ditolak atau dibatasi sesuai keputusan; uji spoof `CF-Connecting-IP`, `X-Forwarded-For`, `Forwarded`, multi-value/comma, IPv4-mapped IPv6 melalui edge dan direct path; buktikan header mana yang ditimpa edge Vercel dan bagaimana BFF meneruskan satu IP tervalidasi ke FastAPI. (`Manual verification required`; G0-03/G0-04/G0-05)
- [ ] Dengan akun uji yang disetujui (dibuat lewat mekanisme provisioning di luar source, bukan akun production), validasi live kontrak staging: login → cookie → `/auth/me` → refresh rotation → reuse detection → logout; respons workspace/matter/invitation/member optional fields; error `401/403/409/422/429/503`; timeout/ambiguity refresh; tiga operasi sync-conflict atau keputusan defer eksplisit. (`Manual verification required`; saat ini hanya health/OpenAPI yang live verified)
- [ ] Uji alur OTP/invitation staging tanpa email/akun production setelah jalur IP dan origin terbukti; pastikan request OTP → `/registration/account` tidak memanggil `/registration/otp/verify` sebagai prasyarat, rate/cooldown/attempt error benar, dan tidak ada kebocoran OTP/email/token di log/response. (`Manual verification required`)
- [ ] Konfirmasi apakah backend production API yang disetujui sudah ada; jangan mengarahkan production web ke backend staging secara default. (`Manual verification required`; `Documentation only` untuk keputusan produk)

## 12. Recommended implementation order

Tidak ada pekerjaan implementasi yang boleh dimulai dari laporan ini sebelum owner menyetujui penutupan blocker. Urutan yang direkomendasikan:

1. **Bekukan aktivasi dan selesaikan bukti Gate 0 (P0).** Jalankan checklist §11 untuk Vercel, Supabase, dan edge/backend; pilih database staging/disposable, provisioning/migration role terpisah, CA `sslrootcert` yang dapat dibaca function, dan backup/restore policy. Keluaran: laporan bukti redacted, status Gate 0 diperbarui hanya bila bukti aktual ada.
2. **Perbaiki dan buktikan fondasi platform (P0).** Tetapkan setting Vercel yang reproducible (root/Node/build/region/max duration/env scope), selesaikan desain trusted edge/client-IP dan origin protection, jalankan integration harness PostgreSQL sampai lulus, ukur pool/p95/cold start dan tetapkan TTL/timeout/lease/pool dari hasil pengukuran. Jangan membuat route auth sebelum TLS, role isolation, dan client-IP path terbukti.
3. **Siapkan operasi keamanan (P0/P1).** Dokumentasikan dan uji: fail-closed logout/store-down, revoke-all/insiden, backup/restore anti-session-resurrection, key rotation/sweep, housekeeping `purgeExpired`, monitoring/alerting, dan larangan secret/OTP/token di log. Sinkronkan `.env.example`/dokumentasi deployment (nama variabel saja, tanpa nilai) pada perubahan yang disetujui.
4. **Implementasikan Route Handlers BFF staging-only (Phase 4.2B setelah entry criteria).** Bangun login, session bootstrap/`me`, refresh-if-needed, dan logout dengan library yang ada: Node.js runtime, dynamic, `Cache-Control: private, no-store`, cookie `__Host-fj_session` flags, exact Origin + CSRF pada mutasi, server-only token, no automatic login retry, `UNCERTAIN` fail-closed, safe error envelope. Tambahkan unit, integration PostgreSQL disposable, staging E2E, dan negative tests (CSRF/Origin/cookie/session fixation/replay/outage/timeout). Pertahankan production PREVIEW/no auth.
5. **Aktifkan registrasi OTP/invitation hanya setelah G0-03/04/05 terbukti (Phase 4.3).** Gunakan request OTP → `/registration/account` langsung, forward hanya IP hasil derivasi edge tervalidasi, uji spoof/rate-limit/cooldown/attempt limit, tanpa email/akun production. Selesaikan runtime request validation dan error handling sebelum UI mengaktifkan form.
6. **Selaraskan kontrak FastAPI dan lengkapi wrapper (sebelum page data activation).** Selesaikan M-01..M-15 melalui keputusan backend terpisah atau penyesuaian web; bungkus tiga operasi sync-conflict atau defer dengan UX unavailable eksplisit; lakukan live contract validation dengan akun uji staging yang disetujui; jangan fallback ke preview/mock saat API gagal.
7. **Hardening dan go/no-go bertahap (Phase 4.4).** Jalankan regression lengkap (lint, typecheck, unit, integration PostgreSQL, staging backend E2E, build, E2E, dependency audit, `git diff --check`), ukur headers/cookie/log di staging HTTPS, review runbook/rollback, lalu incremental page activation dengan loading/empty/success/error/offline states. Production release hanya setelah sign-off eksplisit dan backend/DB production decision tercatat.

## 13. Final GO/NO-GO verdict

**Verdict: NO-GO untuk aktivasi BFF/autentikasi.**

Alasan ringkas:

- Infrastruktur BFF source sudah baik dan konsisten dengan desain, tetapi **belum ada route/handler yang aktif** dan belum ada bukti runtime untuk login/session/refresh/logout/cookie/CSRF/Origin.
- **Gate 0 belum tertutup:** tidak ada item `PASS`; provisioning/migration/role isolation/integration harness PostgreSQL belum pernah dijalankan; TLS `verify-full`/CA, pooler, pool budget, dan pengukuran serverless belum terbukti.
- **Jalur client-IP/trusted proxy OTP belum aman dan belum teruji** pada topologi Vercel→FastAPI; origin bypass dan spoof resistance belum ditutup (`G0-03/G0-04/G0-05 BLOCKED`).
- **Setting Vercel, TTL deployment, timeout/ambiguity, serta kebijakan backup/restore/logout** belum diverifikasi/disetujui (`G0-06/G0-07 NOT VERIFIED`, `G0-08 BLOCKED`, `G0-09 RISK`).
- **Kontrak FastAPI** hanya live-verified pada health/readiness/OpenAPI publik; response terautentikasi belum tervalidasi, mismatch schema dan tiga operasi sync-conflict masih terbuka.

Tidak ada perubahan source, konfigurasi, dependency, database, DNS, Cloudflare, Vercel, Render, Supabase, atau deployment yang dilakukan pada Phase 4.2A selain pembuatan laporan ini. Phase 4.2B **belum boleh dimulai**; langkah berikutnya adalah menjalankan checklist manual §11, menutup blocker P0, dan mendapatkan approval pemilik sebelum implementasi route auth staging.
