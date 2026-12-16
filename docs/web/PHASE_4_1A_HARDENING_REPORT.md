# FormyJob Web — Phase 4.1A Production Hardening Report

Tanggal: 16 Desember 2026
Branch: `main`
Production web: `https://formyjob.my.id` (Vercel project `formyjob-web`)
Backend staging acuan: `https://formyjob-api-staging.onrender.com`
Audit acuan: `docs/web/PHASE_4_0_INTEGRATION_READINESS_REPORT.md`

## 1. Ringkasan eksekutif

Phase 4.1A melaksanakan production hardening dan pengumpulan bukti Gate 0 **tanpa** mengaktifkan autentikasi, tanpa membuat route login/OTP BFF, tanpa menghapus PREVIEW repository, tanpa mengubah FastAPI/database/DNS/Render/email/Android, dan tanpa menjalankan migrasi atau deployment.

Hasil utama:

1. **Task A selesai di source + terverifikasi lokal.** `og:image`/`twitter:image` production tidak lagi dapat menunjuk `localhost`. Root cause adalah default `NEXT_PUBLIC_APP_URL=http://localhost:3000`; resolver production sekarang menolak/mengganti nilai kosong, invalid, non-HTTPS, dan loopback/localhost ke origin kanonik `https://formyjob.my.id`. Canonical URL ditambahkan untuk `/`, `/login`, `/register`, `/workspaces`. Unit test dan E2E production build lokal membuktikan metadata bebas localhost.
2. **Task B terdiagnosis dan diuji.** `Access-Control-Allow-Origin: *` di production berasal dari **lapisan platform/edge Vercel**, bukan dari konfigurasi aplikasi Next.js: source/config web tidak memiliki CORS/ACAO, unit test config memastikan tidak ada header `access-control-*`, dan `next start` lokal dengan header `Origin` tidak mengeluarkan ACAO. Karena bukan konfigurasi aplikasi, tidak ada kode aplikasi yang dihapus; penghapusan/pembatasan header harus dilakukan di Vercel Dashboard/domain config. Backend CORS tidak disentuh.
3. **Task C/D/E teraudit dan terdokumentasi di checklist Gate 0.** Checklist membedakan `Source verified`, `Dashboard verified`, `Runtime verified`, `Blocked`, dan `Not verified`. Tidak ada akses Vercel/Supabase/Render Dashboard, sehingga item dashboard/runtime tetap `Blocked`/`Not verified`.
4. **Task F selesai sebagai audit statis.** Seluruh 48 operasi OpenAPI staging dibandingkan dengan 45 wrapper typed client dan Zod schemas. Tiga operasi sync-conflict belum dibungkus; mismatch `token_type`, workspace DTO, progress matter, field opsional invitation/membership, respons inline tak bertipe, dan request validation gap tercatat lengkap dengan risiko dan rekomendasi. Tidak ada kontrak `/api/v1` atau backend yang diubah, dan tidak ada klaim live contract validation.
5. **Task G lulus secara lokal.** Unit test 12 file / 97 test lulus, lint lulus, typecheck lulus, production build lulus, E2E Playwright 26 test lulus, dan integration harness BFF menolak dengan benar (exit 78) karena database disposable/DSN tidak tersedia. `git diff --check` bersih.

**Verdict:** Phase 4.1A hardening source + verifikasi lokal selesai. **Gate 0 tetap BELUM CLOSED dan integrasi autentikasi tetap NO-GO.** Phase 4 **tidak** dinyatakan selesai. Metadata production di `https://formyjob.my.id` baru berubah setelah build commit ini dideploy dan diverifikasi ulang oleh pemilik deployment.

## 2. Ruang lingkup, batasan, dan metode

Dikerjakan:

- Investigasi read-only production web dan staging OpenAPI.
- Perubahan source web terbatas pada metadata resolver, canonical metadata halaman statis, dokumentasi deployment web, dan automated tests.
- Audit source `web/src/lib/bff`, `web/src/lib/api`, `web/db`, scripts migrasi/integration, `next.config.ts`, `package.json`, `.env.example`, README.
- Verifikasi lokal: unit test, lint, typecheck, production build, `next start` inspection, Playwright E2E.

Tidak dikerjakan:

- Tidak ada aktivasi auth/login/OTP BFF, route handler, middleware, atau perubahan repository PREVIEW.
- Tidak ada perubahan kontrak `/api/v1`, backend FastAPI, database Supabase, migrasi, role/grant provisioning, DNS/Cloudflare, service Render, email provider, Android, atau deployment otomatis.
- Tidak ada DSN, password, secret, token, atau nilai environment rahasia yang dicetak/ditulis.
- Tidak ada akses Vercel/Supabase/Render Dashboard/API.
- Tidak ada authenticated/live contract call; satu-satunya pengecekan live adalah GET health publik staging (sebelumnya `{"status":"alive"}` dan `{"status":"ready"}`) dan pembacaan `/openapi.json` publik.

Perubahan pre-existing di worktree (`backend/*`, `docs/deployment/ENVIRONMENT_VARIABLES.md`, `docs/reports/R05E_*`, dan `docs/web/PHASE_4_0_INTEGRATION_READINESS_REPORT.md`) tidak disentuh dan tidak di-stage.

## 3. Task A — Perbaikan production metadata

### 3.1 Investigasi

Production HTML `https://formyjob.my.id` sebelumnya memuat:

- `<meta property="og:image" content="http://localhost:3000/brand/og-image.png">`
- `<meta name="twitter:image" content="http://localhost:3000/brand/og-image.png">`
- Tidak ada `<link rel="canonical">`.

Root cause di source: `web/src/lib/env/public.ts` memakai default `NEXT_PUBLIC_APP_URL=http://localhost:3000`. `web/src/app/layout.tsx` memakai `metadataBase: new URL(publicEnv.NEXT_PUBLIC_APP_URL)`, sehingga Next.js meresolusi `og:image` relatif `/brand/og-image.png` terhadap origin localhost bila variabel build kosong/loopback. Nilai Vercel Dashboard belum diverifikasi; perbaikan ini membuat production aman even bila variabel kosong atau salah berisi localhost.

### 3.2 Perbaikan

- `web/src/lib/env/public.ts`:
  - Menambahkan `PRODUCTION_APP_URL = "https://formyjob.my.id"`.
  - Menambahkan pure function `resolvePublicAppUrl(rawAppUrl, nodeEnv)`.
  - Pada `NODE_ENV=production`: nilai kosong, invalid, ber-credential, non-HTTPS, atau hostname loopback (`localhost`, `*.localhost`, `127.0.0.0/8`, `::1`, `0.0.0.0`, `::`) jatuh ke `https://formyjob.my.id`; origin HTTPS non-loopback eksplisit tetap diterima (misalnya staging origin yang sah).
  - Pada non-production: default `http://localhost:3000` tetap tersedia untuk development; URL invalid eksplisit tetap ditolak dengan error jelas.
  - `NEXT_PUBLIC_APP_NAME` tetap tervalidasi Zod dan default `FormyJob`.
- `web/src/app/layout.tsx` tidak perlu diubah karena sudah memakai `publicEnv.NEXT_PUBLIC_APP_URL` sebagai `metadataBase`; hasil resolusi sekarang production-safe.
- Canonical URL ditambahkan via `alternates.canonical`:
  - `web/src/app/page.tsx` → `/`
  - `web/src/app/(auth)/login/page.tsx` → `/login`
  - `web/src/app/(auth)/register/page.tsx` → `/register`
  - `web/src/app/workspaces/page.tsx` → `/workspaces`
- Title, description, applicationName, icon/favicon, Open Graph image 1200×630 (`/brand/og-image.png`), dan Twitter image dipertahankan.

### 3.3 Hasil verifikasi

Production build lokal (`npm run build`, dengan `.env.local` berisi `NEXT_PUBLIC_APP_URL=http://localhost:3000`) lalu `next start`:

- `og:image` dan `twitter:image` = `https://formyjob.my.id/brand/og-image.png`.
- `<link rel="canonical">` = `https://formyjob.my.id` untuk `/`, `https://formyjob.my.id/register` untuk `/register`, `https://formyjob.my.id/workspaces` untuk `/workspaces`, dan `/login` untuk `/login` (diuji E2E).
- Favicon link relatif `/brand/favicon.svg` dan `/brand/favicon.ico` (tidak memuat localhost).
- Jumlah kemunculan `localhost`/`127.0.0.1` di HTML production lokal = 0.
- Title, description, application-name, OG title/description tetap terisi.

Tests ditambahkan:

- `web/src/lib/env/public.test.ts`: unit test resolver production/non-production, fallback localhost/loopback/non-HTTPS/invalid, explicit HTTPS origin, dan module-level `NODE_ENV=production` resolution.
- `web/e2e/phase41a-hardening.spec.ts`: E2E desktop+mobile untuk `/`, `/login`, `/register`, `/workspaces` memeriksa title, description, application-name, OG/Twitter, canonical, icons, dan ketiadaan `http://localhost`/`http://127.0.0.1` di HTML.

Post-deploy production verification belum dilakukan dan dicatat `Not verified`.

## 4. Task B — Audit HTTP security headers dan `Access-Control-Allow-Origin: *`

### 4.1 Bukti production (sebelum perubahan)

Pengamatan HTTPS read-only terhadap `https://formyjob.my.id`:

| Probe | Hasil |
|---|---|
| `GET /`, `/login` | `200`, `Server: Vercel`, `X-Vercel-Cache: HIT`, `X-Nextjs-Prerender: 1`, `Strict-Transport-Security: max-age=63072000`, `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: strict-origin-when-cross-origin`, `Permissions-Policy: camera=(), microphone=(), geolocation=()`, tanpa `X-Powered-By`; **ada `Access-Control-Allow-Origin: *`** |
| `GET /brand/favicon.svg`, `/brand/og-image.png` | `200`, `Server: Vercel`, `X-Vercel-Cache: MISS`, **ada `Access-Control-Allow-Origin: *`** |
| `GET /does-not-exist-xyz` | `404`, **ada `Access-Control-Allow-Origin: *`** |
| `OPTIONS /` | `204`, `Access-Control-Allow-Origin: *`, `Access-Control-Allow-Methods: OPTIONS, GET, HEAD` |
| `GET /` dengan header `Origin: https://example.com` | **ada `Access-Control-Allow-Origin: *`** |

### 4.2 Penentuan sumber

- Source web (`web/src/**`, `web/next.config.ts`) **tidak memiliki** konfigurasi `Access-Control-Allow-Origin`/`Access-Control-*`/CORS.
- `web/next.config.ts` hanya mendeklarasikan empat security headers dan `poweredByHeader: false`.
- Grep `web/node_modules/next/dist/server` menemukan ACAO hanya di `dev/hot-reloader-webpack.js` (mode development), bukan production server.
- `next start` lokal (production build) dengan `Origin: https://example.com` mengembalikan:
  - `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy`, `Permissions-Policy`, tanpa `X-Powered-By`;
  - **tidak ada** `Access-Control-Allow-Origin`.
- Respons production memuat `Server: Vercel`, `X-Vercel-Cache`, dan `X-Vercel-Id`, yang menunjukkan header berasal dari lapisan platform/edge Vercel (default atau setting project/domain/edge di Dashboard yang tidak terlihat dari repo).

### 4.3 Keputusan dan tests

- Karena sumbernya bukan konfigurasi aplikasi, tidak ada kode/konfigurasi CORS aplikasi yang dihapus. Tidak diperlukan perubahan CORS API backend; backend CORS (`FRONTEND_URL` allow-origin list) tetap utuh dan Android/klien lain tidak terpengaruh.
- Automated tests ditambahkan:
  - `web/src/lib/config/next-config.test.ts`: memastikan security headers dipertahankan dan tidak ada header `access-control-*` di konfigurasi Next.js.
  - `web/e2e/phase41a-hardening.spec.ts`: request lokal production dengan `Origin: https://example.com` memastikan security headers tetap ada dan `Access-Control-Allow-Origin` tidak dipancarkan app runtime.
- **Manual action:** verifikasi dan hapus/batasi `Access-Control-Allow-Origin: *` di Vercel Dashboard/domain/edge configuration (artifact platform, bukan repo), lalu cek ulang header production setelah deploy. Status item ini `Not verified`/`Blocked` untuk sisi Vercel sampai akses dashboard tersedia.

## 5. Task C — Audit Vercel serverless readiness (ringkasan)

Detail per item ada di `docs/web/PHASE_4_1A_GATE0_CHECKLIST.md` §2. Ringkasan:

- **Node/Next compatibility:** lingkungan lokal Node `v24.21.0`/npm `11.19.0`; `web/package.json` tidak memiliki `engines`; Next.js 16.5.1 + React 19.3.1 + `pg` 8.23.1 build/test lulus lokal. Versi Node dan setting build/framework Vercel belum dashboard-verified. Tidak ada `vercel.json`.
- **Route runtime:** belum ada route BFF. Source BFF memakai `node:crypto`, `node:net`, `pg`, `server-only`; future BFF harus Node.js runtime (bukan Edge). Ini constraint source, belum diuji di Vercel.
- **Environment variables:** nama dan validasi ada di source (lihat `.env.example`, `README.md`, `src/lib/env/public.ts`, `src/lib/env/server.ts`, `src/lib/bff/config.ts`): public build-time `NEXT_PUBLIC_APP_NAME`, `NEXT_PUBLIC_APP_URL`; server-only API `API_BASE_URL`, `API_REQUEST_TIMEOUT_MS`; server-only BFF `BFF_APP_ORIGIN`, `BFF_SESSION_DATABASE_URL`, `BFF_SESSION_KEY_CURRENT_ID`, `BFF_SESSION_KEY_CURRENT_BASE64`, optional previous key pair, `BFF_CSRF_SECRET`, `BFF_SESSION_IDLE_TTL_SECONDS`, `BFF_SESSION_ABSOLUTE_TTL_SECONDS`, `BFF_BACKEND_REFRESH_TOKEN_TTL_SECONDS`, `BFF_CSRF_TOKEN_TTL_SECONDS`, `BFF_SESSION_DB_POOL_MAX`, `BFF_SESSION_DB_CONNECT_TIMEOUT_MS`, `BFF_REFRESH_HTTP_TIMEOUT_MS`, `BFF_REFRESH_LOCK_LEASE_SECONDS`, `BFF_REFRESH_WAIT_TIMEOUT_MS`; one-shot migration `BFF_SESSION_MIGRATION_DATABASE_URL`, `BFF_SESSION_MIGRATION_CONNECT_TIMEOUT_MS`; integration-only `BFF_SESSION_TEST_*`. Keberadaan/nilai di Vercel **tidak diverifikasi dan tidak diasumsikan**.
- **Function region/timeout:** region dan max duration dashboard-managed, belum diverifikasi. Cold start staging ~24,8 detik pernah teramati; default `API_REQUEST_TIMEOUT_MS` 10.000 ms; source validation mensyaratkan refresh lock lease > refresh HTTP timeout. Nilai final harus diturunkan dari pengukuran platform dan backend.
- **Pooling:** `getBffSessionPool()` membuat lazy singleton `pg.Pool` per serverless instance dengan `max = BFF_SESSION_DB_POOL_MAX`, `connectionTimeoutMillis = BFF_SESSION_DB_CONNECT_TIMEOUT_MS`, `application_name = formyjob-web-bff`. Budget agregat instance × pool + backend pool + migrasi belum diukur (G0-08).
- **Strict TLS:** `parseBffConfig` production mewajibkan `sslmode=verify-full` + non-empty `sslrootcert` pada `BFF_SESSION_DATABASE_URL` dan `https://` exact `BFF_APP_ORIGIN`. Tidak ada file CA di repo; cara menyediakan file CA yang dapat dibaca function Vercel belum dipilih/diuji.
- **Secure credentials:** hanya server-side (`server-only`), key base64 32 byte tervalidasi, previous key opsional berpasangan dan berbeda, CSRF secret 32 byte berbeda dari encryption keys, TTL ordering tervalidasi. Penyimpanan secret/rotasi di Vercel belum diverifikasi.
- **Build/runtime:** `NEXT_PUBLIC_APP_URL` di-inline saat build; resolver production-safe menutup metadata localhost. Project/domain Vercel dan konfigurasi header edge tetap perlu verifikasi dashboard.

## 6. Task D — Audit Supabase session infrastructure (ringkasan)

Detail ada di checklist §3.

- **Artifact SQL:**
  - `web/db/provisioning/0001_staging_roles_and_schema.sql`: membuat role LOGIN `formyjob_bff_staging_migrator` dan `formyjob_bff_staging_runtime` tanpa password di SQL; grant CONNECT; membuat schema `web_bff`; revoke PUBLIC; grant USAGE+CREATE ke migrator dan USAGE ke runtime.
  - `web/db/migrations/0001_create_sessions.sql`: tabel `web_bff.sessions` dengan PK hash 32 byte, ciphertext/nonce/key ID, TTL, refresh state (`READY`/`REFRESHING`/`UNCERTAIN`/`REVOKED`), lock/fence/version, revoke reason, check constraint konsistensi, dan 3 index.
  - `web/db/provisioning/0002_staging_runtime_sessions_grants.sql`: grant SELECT/INSERT/UPDATE/DELETE hanya pada `web_bff.sessions` ke runtime; revoke semua privilege `web_bff.schema_migrations` dari runtime.
- **Urutan provisioning yang diperlukan:** jalankan `0001` sebagai database owner (password role diatur terpisah di luar source) → jalankan migrasi `npm run db:migrate:bff` dengan `BFF_SESSION_MIGRATION_DATABASE_URL` + timeout memakai role migrator → jalankan `0002` sebagai table/database owner. Migration runner membuat `web_bff.schema_migrations`, memakai advisory transaction lock, menerapkan file berurutan, dan memverifikasi SHA-256 checksum file yang sudah diterapkan; tidak ada auto-migration saat startup.
- **Least privilege:** desain source memisahkan migrator (DDL di `web_bff`) dan runtime (DML hanya `sessions`; tanpa akses `schema_migrations`/tabel bisnis `public`). Pembuktian runtime role isolation belum dijalankan. Nama role `*_staging_*` spesifik staging; production naming/provisioning perlu approval terpisah.
- **Pooling:** lihat §5; perlu verifikasi mode pooler Supabase, kompatibilitas transaksi/advisory lock, dan total connection budget.
- **Backup/recovery:** tidak ada kebijakan di repo. Harus ditetapkan apakah `web_bff` dikecualikan dari restore data bisnis atau semua sesi dihapus/diinvalidasi setelah restore untuk mencegah session resurrection; prosedur revoke saat store outage (G0-09) belum terdokumentasi/terverifikasi.
- **TLS:** strict TLS tervalidasi di source tetapi belum diuji ke Supabase/pooler nyata dari Vercel; CA `sslrootcert` belum tersedia.
- **Integration tests:** `npm run test:bff:integration` (preflight) tersedia dan telah dijalankan tanpa env: hasilnya **exit 78 `BLOCKED`** karena membutuhkan `BFF_SESSION_TEST_DB_ISOLATED=CONFIRMED_DISPOSABLE_STAGING`, DSN migrasi/runtime TLS-verified terpisah, dan timeout; tidak ada koneksi DB yang dicoba. Suite `tests/integration/postgres-session-store.integration.test.ts` belum dijalankan (schema/index, DDL denial, migration registry denial, ciphertext session lifecycle, single-flight refresh lintas koneksi, lease expiry `UNCERTAIN`, closed pool fail-closed).
- **Migration/DB tidak diubah:** tidak ada SQL yang dieksekusi dan tidak ada koneksi database production/staging.

## 7. Task E — Trusted proxy dan client IP (ringkasan)

Detail ada di checklist §4.

- **Kondisi source:** `normalizeClientIp()` hanya menerima satu IPv4/IPv6 valid dan menolak comma/whitespace/control char; `client.ts` hanya mengirim `CF-Connecting-IP` ke backend jika caller memberikan `clientIp` yang sudah lolos validasi. Tidak ada kode yang membaca `x-forwarded-for`/`x-real-ip`/`CF-Connecting-IP` dari request browser. Belum ada route/middleware BFF.
- **Header Vercel:** perilaku header edge Vercel belum diverifikasi. Kandidat yang harus diuji spoof-nya: `x-forwarded-for`, `x-real-ip`, `x-vercel-forwarded-for` (jika ada), `forwarded`, `cf-connecting-ip`; harus dipastikan header mana yang ditimpa edge (bukan hanya ditambahkan) dan apakah multi-value dapat disisipkan klien.
- **Trusted proxy boundary:** boundary ingress adalah edge Vercel; BFF hanya boleh menerima IP dari mekanisme edge yang terbukti ditimpa/tervalidasi, lalu memvalidasinya sebagai satu IP. Header kiriman browser tidak boleh dipercaya. Backend staging template memakai `CLIENT_IP_SOURCE=cloudflare`, `CLIENT_IP_HEADER=CF-Connecting-IP`, `CLIENT_IP_REQUIRE_HEADER=true`, `TRUSTED_PROXY_IPS=""`; live Render values belum diverifikasi. Vercel tidak otomatis berada dalam rantai Cloudflare tersebut; forwarding BFF → FastAPI harus direkonsiliasi dan diuji (G0-03/G0-04/G0-05). `TRUSTED_PROXY_IPS` tidak diubah.
- **Risiko spoofing:** mempercayai `X-Forwarded-For` kiri/`CF-Connecting-IP` dari klien memungkinkan rotasi IP palsu untuk bypass rate limit OTP, injeksi beberapa nilai header, atau format IPv6 mapped yang tidak konsisten. BFF harus menolak nilai ambigu/invalid dan tidak mengambil IP mentah dari header klien.
- **Rate limiting:** backend membatasi OTP berdasarkan source IP + identifier; IP yang salah/spoofable merusak efektivitas limit atau menyebabkan lockout. Perlu konsistensi ekstraksi IP di registration/invitation OTP, limit tambahan per email/akun, dan uji spoof end-to-end sebelum aktivasi.
- **Origin validation:** `origin.ts` (`assertSameOrigin`) mewajibkan exact `Origin` match untuk method mutating, menolak `Origin` kosong/`null`/berbeda, dan menolak `Sec-Fetch-Site` yang ada tetapi bukan `same-origin`; `BFF_APP_ORIGIN` production wajib exact origin `https://`; `csrf.ts` menyediakan token HMAC. Semua belum di-wire ke route dan belum diuji runtime. Wildcard ACAO platform tidak boleh diandalkan untuk melindungi cookie/aksi auth.

## 8. Task F — Audit kontrak API (48 operasi OpenAPI)

### 8.1 Metode dan cakupan

- Sumber OpenAPI: `GET https://formyjob-api-staging.onrender.com/openapi.json` (HTTP 200, 63.040 byte): `openapi 3.1.0`, title `FormyJob API`, version `0.1.0`, **35 paths, 48 operasi, 36 component schema**, security scheme `HTTPBearer`. Top-level `security` tidak diset; endpoint publik/registration tidak override security, endpoint lain mendeklarasikan `[{"HTTPBearer":[]}]`.
- Perbandingan statis dilakukan terhadap `web/src/lib/api/endpoints.ts` (45 wrapper) dan `web/src/lib/api/schemas.ts` (Zod response schema + TypeScript request/query interface).
- **Coverage:** 45 dari 48 operasi memiliki wrapper; 0 wrapper ekstra; **3 operasi belum dibungkus**.
- **Batasan bukti:** ini perbandingan OpenAPI + source + mock unit tests. Tidak ada authenticated live request atau validasi respons live. Health publik staging (`/health/live` → `{"status":"alive"}`, `/health/ready` → `{"status":"ready"}`) cocok dengan Zod, tetapi itu bukan bukti kontrak endpoint terproteksi.

### 8.2 Mismatch terprioritaskan (detail)

| ID | Endpoint | Request schema | Response schema | OpenAPI definition | Zod / TS definition | Risiko runtime | Rekomendasi |
|---|---|---|---|---|---|---|---|
| M-01 | `POST /auth/login`, `POST /auth/refresh` | `LoginRequest`, `RefreshRequest` | `TokenResponse` | `token_type?: string` dengan `default="bearer"` (opsional, string generik) | Zod `tokenResponseSchema`: `token_type: z.literal("bearer")` **wajib** | Jika backend menghilangkan/mengubah `token_type` (mis. case/scheme lain), parsing response login/refresh gagal setelah kredensial valid dikirim | Validasi live login/refresh dengan akun uji sebelum aktivasi; putuskan update model OpenAPI/backend menjadi literal eksplisit (butuh approval backend terpisah) atau longgarkan Zod dengan penanganan eksplisit. Jangan ubah backend di fase ini. |
| M-02 | `GET /workspaces`, `GET /workspaces/{workspace_id}` | tanpa body/query (path UUID) | `WorkspaceSummary` / `WorkspaceDetail` | `workspace_role?: string\|null`, `organization_position?: string\|null` **opsional** | Zod `workspaceSummarySchema`: kedua field **wajib** (`z.string().nullable()`) | Jika key dihilangkan oleh backend/versi berbeda, parsing daftar/detail workspace gagal | Validasi respons live staging; samakan kontrak (backend/OpenAPI eksplisit atau sesuaikan Zod) sebelum aktivasi. |
| M-03 | `POST /workspaces/{workspace_id}/matters`, `GET /workspaces/{workspace_id}/matters`, `GET /matters/{matter_id}`, `PATCH /matters/{matter_id}`, `POST /matters/{matter_id}/restore` | `MatterCreateRequest` / `MatterUpdateRequest` / `MatterRestoreRequest` / query list / path UUID | `MatterResponse` | `total_tasks?`, `completed_tasks?`, `pending_tasks?`, `calculated_progress_percentage?` **opsional default 0**; `revision*: integer` tanpa min; progress tanpa min/max | Zod `matterResponseSchema`: keempat progress **wajib**, nonnegative int; progress `int().min(0).max(100)`; `revision` positive | Key progress yang hilang atau nilai di luar rentang menyebabkan parse failure pada list/detail/create/update/restore matter. Backend source menghitung progress, tetapi respons live belum divalidasi | Validasi live; jadikan field progress/revision eksplisit di kontrak backend (approval terpisah) atau sepakati perilaku default/unknown pada Zod sebelum aktivasi. |
| M-04 | `POST /invitations?invitation_type=...`, `GET /invitations`, `GET /invitations/available`, `GET /invitations/mine` | `InvitationCreateRequest` / query params / path | `InvitationResponse` | `inviter_organization_position?`, `target_organization_position?`, `supervisor_user_id?` **opsional** nullable | Zod `invitationResponseSchema`: ketiga field **wajib** nullable | Key opsional yang dihilangkan menyebabkan parsing invitation gagal | Validasi live; samakan kontrak/Zod sebelum aktivasi. |
| M-05 | `GET /workspaces/{workspace_id}/members`, `POST /workspaces/{workspace_id}/members`, `PATCH /workspaces/{workspace_id}/members/{user_id}` | — / `MembershipCreateRequest` / `MembershipPatchRequest` | `MembershipResponse` | `revoked_at?`, `organization_position?`, `reports_to_user_id?` **opsional** nullable | Zod `membershipResponseSchema`: ketiga field **wajib** nullable | Key opsional yang dihilangkan menyebabkan parsing member gagal | Validasi live; samakan kontrak/Zod sebelum aktivasi. |
| M-06 | `POST /workspaces/{workspace_id}/members` | `MembershipCreateRequest` | `MembershipResponse` | `workspace_role?: string default "MEMBER"`, `user_id?`, `email?`; tanpa enum role dan tanpa constraint exactly-one | TS `MembershipCreateRequest`: `workspace_role?: "ADMIN" \| "MEMBER"`, `user_id?`, `email?`; **tidak ada runtime validation**; tidak memaksa exactly-one | Client dapat mengirim keduanya/kosong atau nilai role salah; backend menolak `422`, muncul sebagai HTTP error generik | Tambahkan validasi request runtime (Zod/use-case) sebelum memanggil API; dokumentasikan/Selaraskan model backend-OpenAPI terpisah. |
| M-07 | `PATCH /workspaces/{workspace_id}/members/{user_id}` | `MembershipPatchRequest` | `MembershipResponse` | `workspace_role?: string\|null`, `status?: string\|null`; tanpa enum dan tanpa aturan transisi | TS union `workspace_role?: "ADMIN"\|"MEMBER"\|"OWNER"`, `status?: "ACTIVE"\|"SUSPENDED"\|"REVOKED"`; tidak ada runtime validation; aturan (minimal satu field, role/status saling eksklusif, OWNER tidak boleh dengan status) tidak dipaksa client | Request kombinasi terlarang dikirim ke backend → `422`; UI hanya menerima error generik | Validasi request runtime + aturan transisi eksplisit di client/use-case; uji kontrak live. |
| M-08 | `POST /sync/conflicts/{conflict_id}/resolve` | `SyncConflictResolutionRequest` | `SyncConflictSummary` | `action*: enum[ACCEPT_SERVER,REAPPLY_LOCAL,MANUAL]`, `expected_server_revision*: integer(min=1)`, `resolution_operation_id?`, `changes?`; aturan kondisional tidak ada di OpenAPI | **Tidak ada wrapper, Zod schema, atau TS request interface** | Tidak ada jalur client; implementasi naif berisiko melanggar validator backend (`ACCEPT_SERVER` tanpa perubahan/operation; action mutasi wajib operation; `MANUAL` wajib changes non-kosong; `REAPPLY_LOCAL` tanpa changes) → `422` | Bungkus dan validasi dengan schema eksplisit pada fase conflict UX yang disetujui; jangan ubah kontrak backend. |
| M-09 | `POST /registration/account`, `POST /invitations/{invitation_id}/accept` | `RegistrationRequest`, `InvitationAcceptRequest` | `RegistrationResponse`, inline `object<string, string>` | `RegistrationRequest`: password/confirm masing-masing `minLength=12,maxLength=1024`, tetapi validator kesamaan password tidak terdokumentasi; `InvitationAcceptRequest`: password/confirm nullable `minLength=12,maxLength=1024`, aturan `password` wajib sama dengan `confirm_password` tidak terdokumentasi | TS interface hanya tipe string/optional; tidak ada runtime validation kesamaan password | Client dapat mengirim password tidak cocok → `422`; tidak ada umpan balik client yang jelas | Tambahkan validasi request runtime (kesamaan password, format email, panjang) sebelum aktivasi; dokumentasikan kontrak sebenarnya. |
| M-10 | `PATCH /matters/{matter_id}`, `PATCH /follow-ups/{follow_up_id}` | `MatterUpdateRequest`, `FollowUpUpdateRequest` | `MatterResponse` (+409 conflict), `FollowUpResponse` (+409 conflict) | Constraint field ada (UUID/date-time/enum/panjang), tetapi validator "at least one change" tidak ada di OpenAPI | TS interface compile-time saja; tidak ada runtime validation | Body tanpa perubahan/format salah dikirim ke backend → `422` | Validasi request runtime; dokumentasikan constraint backend terpisah. |
| M-11 | `POST /invitations?invitation_type=...` | query `invitation_type` + `InvitationCreateRequest` | `InvitationResponse` | Query `invitation_type*: string` tanpa enum; `team_workspace_ids*: array<string:uuid>` dengan `minItems=1`; `email*: string:email` | TS `InvitationType = "MANAGER"\|"SPV"\|"STAFF"`; `InvitationCreateRequest.team_workspace_ids: string[]` (tidak memaksa non-empty/UUID runtime); query runtime tidak divalidasi | Query/array invalid → `422`; tipe `InvitationType` tidak tercermin di OpenAPI | Tambahkan runtime validation/guard dan selaraskan dokumentasi query/array; uji live. |
| M-12 | `GET /sync/conflicts`, `GET /sync/conflicts/{conflict_id}`, `POST /sync/conflicts/{conflict_id}/resolve` | — / path UUID / `SyncConflictResolutionRequest` | `SyncConflictSummary` / `array<SyncConflictSummary>` | Schema `SyncConflictSummary` lengkap (termasuk `resolution_action`, `resolution_operation_id`, `resolved_revision`, `current_server_snapshot?`, `available_actions`, dll.) | **Tidak ada Zod schema, TS type, maupun wrapper endpoint** | Tidak ada typed client untuk list/detail/resolve; aplikasi belum bisa menampilkan/menyelesaikan konflik | Implementasikan 3 wrapper + `syncConflictSummarySchema` + request type/validation pada fase yang disetujui, lalu uji live. |
| M-13 | 10 operasi respons inline: `GET /health/live`, `GET /health/ready`, `POST /registration/otp/request`, `POST /registration/otp/verify`, `POST /invitations/otp/request`, `POST /invitations/otp/verify`, `POST /invitations/{invitation_id}/resend`, `POST /invitations/{invitation_id}/revoke`, `POST /invitations/{invitation_id}/accept`, `GET /workspaces/{workspace_id}/organization-position` | Sesuai operasi | Respons 200/202 inline | OpenAPI mendefinisikan `object<string,string>` (OTP/health) atau `object` dengan `additionalProperties: true` tanpa field (organization-position); `accept` tidak mendokumentasikan `user_id` | Zod memakai literal/required typed fields: health `{"status":"alive"/"ready"}`; OTP verify `{"status":"VERIFIED"}` (registration) vs `{"status":"VERIFIED","grant_id":uuid}` (invitation); resend/revoke/accept literal status + `user_id` accept; organization-position 7 field termasuk 4 boolean permission | Kontrak OpenAPI tidak bisa dipakai untuk codegen/validasi; bila backend mengubah bentuk respons, Zod gagal parse. Health live sudah diverifikasi publik; endpoint lain hanya source-verified | Tambahkan model respons eksplisit pada backend/OpenAPI (butuh approval backend terpisah) dan/atau pertahankan Zod ketat dengan validasi live sebelum aktivasi. Jangan mengklaim live validation. |
| M-14 | `DELETE /matters/{id}`, `DELETE /tasks/{id}`, `DELETE /follow-ups/{id}`; `PATCH`/`DELETE` conflict; `PATCH /matters|tasks|follow-ups` 409 | Query/body | `SyncMutationAcknowledgement`; error `SyncRevisionConflict` | `SyncMutationAcknowledgement.status*: string` (bukan literal); `SyncRevisionConflict.error_code*: string` (bukan literal); `result_revision*: integer` tanpa min | Zod: `status: z.literal("ACKNOWLEDGED")`; `error_code: z.literal("REVISION_CONFLICT")`; `result_revision` positive | Jika backend mengirim status/error_code casing/format berbeda, schema parse/409 conflict detection gagal (client hanya mendeteksi `error_code === "REVISION_CONFLICT"`) | Selaraskan OpenAPI/backend dengan literal (approval terpisah) atau longgarkan dengan penanganan eksplisit; uji live 409/delete flow. |
| M-15 | Semua operasi ber-body JSON (login, refresh, logout, registration, invitation, workspace/member/matter/task/follow-up create/update/restore, sync resolve) | TS interfaces | — | OpenAPI memuat constraint email/UUID/date-time/minLength/maxLength/minimum/enum | TS interface hanya compile-time; `ApiClient.request` menerima `body: unknown` dan tidak melakukan Zod parse request; tidak ada runtime validation/penolakan sebelum fetch | Input invalid menghasilkan `422` dari backend, bukan validasi client; error normalization ada tetapi pengalaman error dan keamanan input bergantung backend; mengirim extra field ditolak backend (`extra="forbid"`) | Tambahkan validasi request runtime terpusat (Zod schema per request) pada fase berikutnya sebelum UI auth diaktifkan; jangan ubah kontrak `/api/v1`. |

Catatan minor tambahan yang tercatat di audit tetapi tidak berdampak besar saat ini:

- `TaskResponse.sequence_number`: OpenAPI nullable integer tanpa minimum; Zod nullable nonnegative integer.
- `MatterTimelineEntry.previous_state`/`resulting_state`: OpenAPI generic `object|null`; Zod `record<string, unknown>|null` (array/object edge dapat berbeda).
- Query list `status`/`priority` matter dan `status` follow-up di OpenAPI hanya `string|null`, sedangkan TS memakai union enum; validasi enum dilakukan backend dan dapat menghasilkan `422`.
- `GET /invitations/available`: `email` query OpenAPI hanya `string` (tanpa format email), `grant_id` UUID; TS hanya string.
- `POST /invitations` mengembalikan `200` (bukan `201`) di OpenAPI; wrapper memakai schema yang sama, tidak ada mismatch status.

### 8.3 Operasi yang belum dibungkus (3 dari 48)

| Operasi | Wrapper / Zod | OpenAPI | Risiko | Rekomendasi |
|---|---|---|---|---|
| `GET /sync/conflicts` | Tidak ada; tidak ada `syncConflictSummarySchema` | Query `resolution_status?` enum `PENDING\|PROCESSING\|RESOLVED\|REJECTED`; `200 array<SyncConflictSummary>`; Bearer | Tidak ada typed client untuk listing konflik | Tambahkan wrapper dan schema pada fase conflict UX/resolution yang disetujui; uji dengan respons live. |
| `GET /sync/conflicts/{conflict_id}` | Tidak ada | Path UUID; `200 SyncConflictSummary`; Bearer | Tidak ada typed client untuk detail konflik | Sama seperti di atas. |
| `POST /sync/conflicts/{conflict_id}/resolve` | Tidak ada | Body `SyncConflictResolutionRequest`; `200 SyncConflictSummary`; Bearer; aturan kondisional backend tidak terdokumentasi di OpenAPI | Tidak ada jalur resolve; rawan melanggar validator backend | Tambahkan typed request/response + validasi kondisional + UI/flow pada fase berikutnya; jangan ubah kontrak di fase ini. |

### 8.4 Matriks audit lengkap 48 operasi

Keterangan: `WRAP` = wrapper typed tersedia; `UNWRAPPED` = belum ada wrapper/schema; `OK` = bentuk/tipe selaras (masih tanpa live validation); `M-xx` merujuk tabel mismatch di §8.2. Semua endpoint di bawah prefix `/api/v1`.

| # | Method & path | Wrapper | Request schema | Response 2xx (OpenAPI → web Zod/void) | Status / risiko |
|---|---|---|---|---|---|
| 1 | `GET /health/live` | `health.live` | — | inline `object<string>` → `{status:"alive"}` | M-13; body live staging cocok |
| 2 | `GET /health/ready` | `health.ready` | — | inline `object<string>` → `{status:"ready"}` | M-13; body live staging cocok |
| 3 | `POST /auth/login` | `auth.login` | `LoginRequest` (email, password 1..1024) | `TokenResponse` → `tokenResponseSchema` | M-01, M-15 |
| 4 | `POST /auth/refresh` | `auth.refresh` | `RefreshRequest` (token 32..512) | `TokenResponse` → `tokenResponseSchema` | M-01, M-15 |
| 5 | `POST /auth/logout` | `auth.logout` | `LogoutRequest` (token 32..512) | `204` tanpa JSON → `requestVoid` | OK status; M-15 |
| 6 | `GET /auth/me` | `auth.me` | — | `CurrentUserResponse` → `currentUserResponseSchema` | OK; live belum tervalidasi |
| 7 | `GET /workspaces` | `workspaces.list` | — | `array<WorkspaceSummary>` → `workspaceSummarySchema.array()` | M-02 |
| 8 | `POST /workspaces` | `workspaces.create` | `WorkspaceCreateRequest` (name 1..200, owner_user_id?, operation_id) | `WorkspaceCreateResponse` → `workspaceCreateResponseSchema` | OK tipe; M-15 |
| 9 | `GET /workspaces/{workspace_id}` | `workspaces.get` | path UUID | `WorkspaceDetail` → `workspaceDetailSchema` | M-02 |
| 10 | `GET /workspaces/{workspace_id}/organization-position` | `workspaces.getOrganizationPosition` | path UUID | inline `object` (additionalProperties) → `organizationPositionResponseSchema` (7 field) | M-13 untyped OpenAPI |
| 11 | `GET /workspaces/{workspace_id}/members` | `workspaces.listMembers` | query limit/offset | `array<MembershipResponse>` → `membershipResponseSchema.array()` | M-05 |
| 12 | `POST /workspaces/{workspace_id}/members` | `workspaces.provisionMember` | `MembershipCreateRequest` | `MembershipResponse` → `membershipResponseSchema` | M-05, M-06 |
| 13 | `PATCH /workspaces/{workspace_id}/members/{user_id}` | `workspaces.updateMember` | `MembershipPatchRequest` | `MembershipResponse` → `membershipResponseSchema` | M-05, M-07, M-15 |
| 14 | `DELETE /workspaces/{workspace_id}/members/{user_id}` | `workspaces.revokeMember` | query `operation_id` UUID | `204` tanpa JSON → `requestVoid` | OK status; M-15 |
| 15 | `POST /workspaces/{workspace_id}/matters` | `matters.create` | `MatterCreateRequest` | `MatterResponse` → `matterResponseSchema` | M-03, M-15 |
| 16 | `GET /workspaces/{workspace_id}/matters` | `matters.list` | query `MatterListQuery` | `array<MatterResponse>` → `matterResponseSchema.array()` | M-03; query enum OpenAPI under-typed |
| 17 | `GET /matters/{matter_id}` | `matters.get` | path UUID | `MatterResponse` → `matterResponseSchema` | M-03 |
| 18 | `PATCH /matters/{matter_id}` | `matters.update` | `MatterUpdateRequest` | `MatterResponse` → `matterResponseSchema`; 409 conflict → `syncRevisionConflictSchema` | M-03, M-10, M-14, M-15 |
| 19 | `DELETE /matters/{matter_id}` | `matters.delete` | query `operation_id`, `base_revision` | `SyncMutationAcknowledgement` → `syncMutationAcknowledgementSchema`; 409 conflict | M-14, M-15 |
| 20 | `POST /matters/{matter_id}/restore` | `matters.restore` | `MatterRestoreRequest` (`operation_id`) | `MatterResponse` → `matterResponseSchema` | M-03, M-15 |
| 21 | `GET /matters/{matter_id}/timeline` | `matters.timeline` | query limit/offset | `array<MatterTimelineEntry>` → `matterTimelineEntrySchema.array()` | minor state record/object drift |
| 22 | `POST /matters/{matter_id}/tasks` | `tasks.create` | `TaskCreateRequest` | `TaskResponse` → `taskResponseSchema` | OK; M-15 |
| 23 | `GET /matters/{matter_id}/tasks` | `tasks.list` | query `TaskListQuery` | `array<TaskResponse>` → `taskResponseSchema.array()` | minor sequence_number min drift |
| 24 | `GET /tasks/{task_id}` | `tasks.get` | path UUID | `TaskResponse` → `taskResponseSchema` | OK; minor sequence_number min drift |
| 25 | `PATCH /tasks/{task_id}` | `tasks.update` | `TaskUpdateRequest` | `TaskResponse` → `taskResponseSchema`; 409 conflict | M-14, M-15 |
| 26 | `DELETE /tasks/{task_id}` | `tasks.delete` | query `operation_id`, `base_revision` | `SyncMutationAcknowledgement`; 409 conflict | M-14, M-15 |
| 27 | `POST /tasks/{task_id}/restore` | `tasks.restore` | query `operation_id` | `TaskResponse` → `taskResponseSchema` | OK; M-15 query |
| 28 | `POST /matters/{matter_id}/follow-ups` | `followUps.create` | `FollowUpCreateRequest` | `FollowUpResponse` → `followUpResponseSchema` | OK; M-15 |
| 29 | `GET /matters/{matter_id}/follow-ups` | `followUps.list` | query `FollowUpListQuery` | `array<FollowUpResponse>` → `followUpResponseSchema.array()` | OK; OpenAPI status query string vs TS enum |
| 30 | `GET /follow-ups/{follow_up_id}` | `followUps.get` | path UUID | `FollowUpResponse` → `followUpResponseSchema` | OK |
| 31 | `PATCH /follow-ups/{follow_up_id}` | `followUps.update` | `FollowUpUpdateRequest` | `FollowUpResponse`; 409 conflict | M-10, M-14, M-15 |
| 32 | `DELETE /follow-ups/{follow_up_id}` | `followUps.delete` | query `operation_id`, `base_revision` | `SyncMutationAcknowledgement`; 409 conflict | M-14, M-15 |
| 33 | `POST /follow-ups/{follow_up_id}/restore` | `followUps.restore` | query `operation_id` | `FollowUpResponse` → `followUpResponseSchema` | OK; M-15 query |
| 34 | `GET /sync/conflicts` | **UNWRAPPED** | query `resolution_status?` | `array<SyncConflictSummary>` → **tidak ada** | M-12 |
| 35 | `GET /sync/conflicts/{conflict_id}` | **UNWRAPPED** | path `conflict_id` UUID | `SyncConflictSummary` → **tidak ada** | M-12 |
| 36 | `POST /sync/conflicts/{conflict_id}/resolve` | **UNWRAPPED** | `SyncConflictResolutionRequest` | `SyncConflictSummary` → **tidak ada** | M-08, M-12 |
| 37 | `POST /registration/otp/request` | `registration.requestOtp` | `RegistrationOtpRequest` (email; clientIp context) | `202` inline `object<string>` → `{status: string}` | M-13, M-15 |
| 38 | `POST /registration/otp/verify` | `registration.verifyOtp` | `RegistrationOtpVerifyRequest` (email, otp 6..10) | `200` inline `object<string>` → `{status:"VERIFIED"}` | M-13, M-15; jangan perlakukan verify sebagai langkah wajib sebelum `/registration/account` |
| 39 | `POST /registration/account` | `registration.registerAccount` | `RegistrationRequest` | `RegistrationResponse` → `registrationResponseSchema` | M-09, M-15 |
| 40 | `POST /invitations/otp/request` | `invitations.requestOtp` | `RegistrationOtpRequest` (alias) | `202` inline `object<string>` → `{status: string}` | M-13, M-15 |
| 41 | `POST /invitations/otp/verify` | `invitations.verifyOtp` | `RegistrationOtpVerifyRequest` (alias) | `200` inline `object<string>` → `{status:"VERIFIED", grant_id:uuid}` | M-13, M-15 |
| 42 | `POST /invitations?invitation_type=...` | `invitations.create` | query `invitation_type` + `InvitationCreateRequest` | `InvitationResponse` → `invitationResponseSchema` | M-04, M-11, M-15 |
| 43 | `GET /invitations` | `invitations.list` | query `invitation_type?` | `array<InvitationResponse>` → `invitationResponseSchema.array()` | M-04 |
| 44 | `GET /invitations/available` | `invitations.listAvailable` | query `email`, `grant_id` | `array<InvitationResponse>` → `invitationResponseSchema.array()` | M-04; email query tanpa format di OpenAPI |
| 45 | `GET /invitations/mine` | `invitations.listMine` | — | `array<InvitationResponse>` → `invitationResponseSchema.array()` | M-04 |
| 46 | `POST /invitations/{invitation_id}/resend` | `invitations.resend` | path UUID | `200` inline `object<string>` → `{status:"PENDING"}` | M-13, M-15 |
| 47 | `POST /invitations/{invitation_id}/revoke` | `invitations.revoke` | path UUID | `200` inline `object<string>` → `{status:"REVOKED"}` | M-13, M-15 |
| 48 | `POST /invitations/{invitation_id}/accept` | `invitations.accept` | optional Bearer header + body `InvitationAcceptRequest` | `200` inline `object<string>` → `{status:"ACCEPTED", user_id:uuid}` | M-09, M-13, M-15 |

### 8.5 Kesimpulan Task F

- Tidak ada perubahan kontrak `/api/v1`, backend, atau wrapper pada fase ini.
- Tiga operasi sync-conflict tetap belum dibungkus dan tidak ada typed schema untuk `SyncConflictSummary`; ini gap yang harus ditutup pada fase yang disetujui sebelum fitur konflik diaktifkan.
- Sebelum aktivasi autentikasi, prioritas validasi live adalah M-01 (`token_type`), M-02 (workspace DTO), M-03 (progress matter), M-04/M-05 (field opsional invitation/membership), dan respons inline M-13. Rekomendasi perubahan kontrak backend harus melalui approval terpisah.
- Tidak ada klaim live contract validation; semua temuan Task F adalah audit statis OpenAPI + source/Zod + mock tests, kecuali health publik yang disebut eksplisit.

## 9. Task G — Hasil verifikasi otomatis

Dijalankan di `C:\Project\FormyJob-Recovery\web` pada Node `v24.21.0`, npm `11.19.0`:

| Perintah | Hasil | Catatan |
|---|---|---|
| `npm ci` | Tidak dijalankan | Dependency tidak berubah (`package.json` dan `package-lock.json` tidak dimodifikasi); `node_modules` sudah tersedia. Jika ingin reproduksi bersih, jalankan manual sebelum deploy. |
| `npm run lint` | **PASS** | `eslint .` selesai tanpa error/output. |
| `npm run typecheck` | **PASS** | `tsc --noEmit` selesai tanpa error. |
| `npm test` | **PASS** | 12 test file, **97 test lulus** (sebelumnya 10 file/80 test; tambahan `public.test.ts` dan `next-config.test.ts`). |
| `npm run build` | **PASS** | Next.js 16.5.1 production build sukses; route static/dynamic terbentuk. Build memakai `.env.local` lokal berisi `NEXT_PUBLIC_APP_URL=http://localhost:3000`, membuktikan fallback production bekerja. |
| `npm run test:e2e` | **PASS** | **26 test lulus** (desktop + mobile: Phase 3.3 12, Phase 3.5 4, Phase 4.1A 10). Mencakup metadata production-safe dan header security/absence ACAO lokal. |
| `npm run test:bff:integration` | **BLOCKED (exit 78)** | Preflight benar menolak karena tidak ada `BFF_SESSION_TEST_DB_ISOLATED=CONFIRMED_DISPOSABLE_STAGING`/DSN disposable/TLS; tidak ada koneksi DB. Merupakan bukti blocker, bukan kegagalan test. |
| Local `next start` header probe | **PASS (bukti lokal)** | `GET /` dengan `Origin: https://example.com`: security headers ada, `X-Powered-By` tidak ada, `Access-Control-Allow-Origin` tidak ada; metadata HTML tanpa localhost, canonical `https://formyjob.my.id`, `og:image`/`twitter:image` production. |
| `git diff --check` | **PASS** | Dijalankan pada akhir fase sebelum staging/commit; tidak ada whitespace error. |

Keterbatasan bukti: semua hasil di atas adalah verifikasi lokal/mock/kontrak statis. Tidak ada runtime Vercel, Supabase, PostgreSQL integration, FastAPI authenticated test, atau deployment production yang dijalankan.

## 10. File yang berubah / ditambahkan

Modified:

- `web/src/lib/env/public.ts` — resolver public app URL production-safe.
- `web/src/app/page.tsx` — canonical `/`.
- `web/src/app/(auth)/login/page.tsx` — canonical `/login`.
- `web/src/app/(auth)/register/page.tsx` — canonical `/register`.
- `web/src/app/workspaces/page.tsx` — canonical `/workspaces`.
- `web/.env.example` — dokumentasi fallback production dan setting Vercel (tanpa secret/nilai karangan).
- `web/README.md` — dokumentasi topology Vercel, metadata, headers, dan batasan verifikasi.

Added:

- `web/src/lib/env/public.test.ts` — unit tests resolver metadata production.
- `web/src/lib/config/next-config.test.ts` — unit test security headers + tidak ada CORS config.
- `web/e2e/phase41a-hardening.spec.ts` — E2E regression metadata/header production build lokal.
- `docs/web/PHASE_4_1A_HARDENING_REPORT.md` — laporan ini.
- `docs/web/PHASE_4_1A_GATE0_CHECKLIST.md` — checklist Gate 0 dengan lima status.

Tidak diubah/di-stage: `backend/*`, `docs/deployment/ENVIRONMENT_VARIABLES.md`, `docs/reports/R05E_*`, dan `docs/web/PHASE_4_0_INTEGRATION_READINESS_REPORT.md` (pre-existing untracked).

## 11. Pekerjaan manual dan risiko yang masih tersisa

Pekerjaan manual (butuh akses Vercel/Supabase/Render):

1. Verifikasi Vercel Dashboard: project `formyjob-web`, root `web`, Node version yang dipin, build command, output, region, max duration, env variable per environment (nama/scope saja), secret store/rotasi.
2. Set `NEXT_PUBLIC_APP_URL=https://formyjob.my.id` di Vercel Production sebelum build (fallback sudah aman, tetapi eksplisit lebih baik), deploy build commit ini, lalu verifikasi ulang metadata dan header di `https://formyjob.my.id`. Fase ini tidak melakukan deployment otomatis.
3. Cari dan hapus/batasi `Access-Control-Allow-Origin: *` di konfigurasi platform/edge Vercel; verifikasi ulang header production. Pastikan API CORS backend tetap sesuai kebutuhan klien/Android.
4. Sediakan CA `sslrootcert` yang dapat dibaca function Vercel dan buktikan koneksi `sslmode=verify-full` ke Supabase/pooler.
5. Supabase owner: provisioning role/schema `0001`, migrasi `db:migrate:bff` dengan role migrator terpisah, grant runtime `0002`, bukti role isolation; ukur pooler/connection budget dan set `BFF_SESSION_DB_POOL_MAX`/timeout berdasarkan bukti.
6. Jalankan integration harness pada database disposable dengan dua DSN TLS-verified terpisah; dokumentasikan backup/recovery policy yang mencegah session resurrection dan prosedur logout/revoke saat session store outage.
7. Uji spoof header dan rantai client IP Vercel → FastAPI untuk OTP; jangan mengubah `TRUSTED_PROXY_IPS` tanpa approval backend terpisah.
8. Validasi live kontrak dengan akun uji yang disetujui untuk mismatch Task F; putuskan perubahan backend/OpenAPI (approval terpisah) atau penyesuaian Zod.

Risiko tersisa:

- Production live belum diredeploy sehingga `https://formyjob.my.id` mungkin masih menampilkan `og:image` localhost dan `Access-Control-Allow-Origin: *` sampai langkah manual 2–3 selesai.
- Gate 0 belum tertutup; aktivasi auth tetap NO-GO. Risiko utama: Supabase TLS/CA, role isolation belum terbukti, connection pooling serverless belum terukur, client IP chain belum terbukti, TTL refresh belum disetujui, backup/restore session belum diputuskan.
- Tiga endpoint sync-conflict belum dibungkus; belum ada conflict UI/flow.
- Respons backend strict/optional mismatch dapat menyebabkan parse failure saat aktivasi bila tidak divalidasi live terlebih dahulu.
- `vercel.json` tidak ada; setting platform non-reproducible dari repo.
- Pre-existing changes di worktree tetap ada dan tidak menjadi bagian commit ini.

## 12. Gate 0 dan status penyelesaian

Ringkasan status Gate 0 (detail di checklist §6):

| Gate | Status Phase 4.1A |
|---|---|
| G0-01 | `Blocked` |
| G0-02 | `Blocked` |
| G0-03 | `Blocked` |
| G0-04 | `Blocked` |
| G0-05 | `Blocked` |
| G0-06 | `Not verified` (status tercatat OPEN) |
| G0-07 | `Not verified` (source-only verified; runtime timeout test belum ada) |
| G0-08 | `Blocked` |
| G0-09 | `Blocked` (status tercatat RISK) |

**Pernyataan penyelesaian:** Phase 4.1A menghasilkan perbaikan hardening dan bukti lokal yang tercatat. **Phase 4 belum selesai**; Gate 0 belum closed dan tidak boleh dianggap siap untuk aktivasi autentikasi/integrasi sampai langkah manual dan verifikasi deployment/runtime di atas selesai.

## 13. Commit dan push

Commit message yang digunakan: `fix(web): harden production deployment readiness`. Hanya file web/docs fase ini yang di-stage (tanpa `git add .`). Hash commit final dan verifikasi `HEAD == origin/main` dilaporkan pada laporan akhir sesi setelah commit/push; file laporan ini tidak memuat hash commit-nya sendiri.
