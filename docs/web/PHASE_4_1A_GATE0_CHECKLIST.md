# FormyJob Web — Phase 4.1A Gate 0 Readiness Checklist

Tanggal: 16 Desember 2026
Branch/scope: `main`, web hardening + audit only; tidak ada aktivasi autentikasi, route BFF, perubahan backend, migrasi database, DNS, Render, email, atau Android.

## 1. Status verifikasi

Checklist ini hanya memakai lima status yang diminta:

| Status | Arti |
|---|---|
| `Source verified` | Terbukti dari source code/docs repository dan/atau unit/config test lokal di environment ini. Bukan bukti runtime Vercel/Supabase. |
| `Dashboard verified` | Teramati langsung di Vercel/Supabase/Render Dashboard atau API provider. **Belum ada item yang mencapai status ini pada fase ini** karena tidak ada akses dashboard/credential. |
| `Runtime verified` | Terbukti dari runtime terdeploy nyata (Vercel/Supabase/backend) dengan request/koneksi nyata. **Belum ada item deployment yang mencapai status ini pada fase ini.** Verifikasi runtime lokal `next start` dicatat sebagai bukti lokal, bukan status `Runtime verified` Vercel. |
| `Blocked` | Tidak dapat dilanjutkan karena akses/credential baru, database disposable, keputusan pemilik, atau approval Gate 0 belum tersedia. |
| `Not verified` | Belum ada bukti yang cukup untuk menyatakan terpenuhi; masih memerlukan verifikasi manual/runtime. |

Kesimpulan Gate 0: **BELUM CLOSED — integrasi autentikasi tetap NO-GO.** Phase 4.1A hanya menutup hardening metadata/header di source + verifikasi lokal; bukan penyelesaian Phase 4.

## 2. Task C — Vercel serverless readiness

| ID | Requirement | Bukti / catatan | Status |
|---|---|---|---|
| C-01 | Node.js runtime compatibility dengan Next.js 16.5.1, React 19.3.1, `pg` 8.23.1 | Local environment memakai Node `v24.21.0`, npm `11.19.0`; lint/typecheck/test/build lulus. `web/package.json` tidak memiliki field `engines`; versi Node Vercel tidak bisa diverifikasi dari repo. | `Not verified` |
| C-02 | Next.js serverless compatibility (App Router build) | `npm run build` lokal menghasilkan static/dynamic routes tanpa error; tidak ada `vercel.json`; setting framework/build/output Vercel dikelola dashboard dan belum diperiksa. | `Not verified` |
| C-03 | Route handler/middleware kompatibel dengan Node serverless | Belum ada `route.ts`, `middleware.ts`, atau `proxy.ts`. BFF source memakai `node:crypto`, `node:net`, `pg`, dan `server-only`; runtime BFF berikutnya harus Node.js runtime (bukan Edge). Deployment runtime belum diuji. | `Source verified` |
| C-04 | Environment variable requirements terdokumentasi dan tervalidasi di source | `src/lib/env/public.ts`, `src/lib/env/server.ts`, `src/lib/bff/config.ts`, `.env.example`, dan `README.md` mendefinisikan nama, scope, dan validasi. Daftar lengkap ada di `PHASE_4_1A_HARDENING_REPORT.md` §5. | `Source verified` |
| C-05 | Variabel environment benar-benar ada di Vercel per environment (Production/Preview/Development), tanpa mencetak nilai | Tidak ada akses Dashboard/API Vercel; keberadaan `API_BASE_URL`, variabel BFF, dan key/session secrets belum diperiksa. | `Blocked` |
| C-06 | Function region dan latency alignment (Vercel ↔ Supabase ↔ backend) | Region project/function tidak terlihat di repo dan belum diperiksa di dashboard. | `Not verified` |
| C-07 | Function max duration/timeout vs backend cold start dan refresh lease | Cold start staging ~24,8 detik pernah teramati; default `API_REQUEST_TIMEOUT_MS` 10.000 ms. Batas durasi function Vercel belum diverifikasi; validasi source mensyaratkan lock lease > refresh HTTP timeout. | `Not verified` |
| C-08 | Database connection pooling per serverless instance dan aggregate budget | Source (`src/lib/bff/postgres-pool.ts`) membuat lazy `pg.Pool` per instance dengan `max = BFF_SESSION_DB_POOL_MAX`; jumlah instance konkuren × pool + pool backend + migrasi belum diukur. Terkait G0-08. | `Blocked` |
| C-09 | Strict TLS certificate availability (`sslmode=verify-full` + `sslrootcert`) di runtime Vercel | Source (`src/lib/bff/config.ts`, `scripts/migrate-bff-sessions.mjs`) mewajibkan strict TLS di production; tidak ada file CA di repo. Cara menyediakan file CA yang dapat dibaca function Vercel belum dipilih/diuji. | `Blocked` |
| C-10 | Secure handling of Supabase session credentials | Source: DSN/key/CSRF hanya server-side (`server-only`), base64 32-byte key tervalidasi, key lama terpisah, CSRF secret != encryption keys, secret store/rotation bukan source. Secret Vercel dan prosedur rotasi belum diverifikasi. | `Source verified` |
| C-11 | Production build/runtime constraints: `NEXT_PUBLIC_APP_URL` inlined saat build dan metadata tidak boleh localhost | Resolver production di `src/lib/env/public.ts` menolak/mengganti nilai kosong, invalid, non-HTTPS, loopback/localhost ke `https://formyjob.my.id`; E2E lokal production build lulus (canonical, `og:image`, `twitter:image`, favicon, title/description tanpa localhost). Produksi `https://formyjob.my.id` masih menjalankan build lama sampai dideploy. | `Source verified` |
| C-12 | Security headers aplikasi dipertahankan | `next.config.ts`: `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: strict-origin-when-cross-origin`, `Permissions-Policy: camera=(), microphone=(), geolocation=()`, `poweredByHeader: false`. Unit test config dan E2E lokal lulus; production HSTS teramati sebelumnya di edge Vercel. | `Source verified` |
| C-13 | Investigasi `Access-Control-Allow-Origin: *` di production | Production Vercel mengembalikan ACAO `*` pada HTML, static assets, 404, dan OPTIONS. Source/config aplikasi tidak memiliki header CORS; local `next start` dengan header `Origin` tidak mengirim ACAO; Next.js production server tidak menyetelnya. Sumber pastinya ada di lapisan platform/edge Vercel (project/domain setting dashboard yang belum terlihat). Tidak ada kode aplikasi yang dihapus. | `Source verified` |
| C-14 | Reproducible deployment config | Tidak ada `vercel.json`; `.vercel` di-ignore. Build command, region, headers, dan env scope sepenuhnya dashboard-managed dan belum terdokumentasi dari dashboard. | `Not verified` |

## 3. Task D — Supabase session infrastructure

| ID | Requirement | Bukti / catatan | Status |
|---|---|---|---|
| D-01 | SQL migration tabel sesi tersedia | `web/db/migrations/0001_create_sessions.sql`: `web_bff.sessions` dengan PK `session_id_hash` (32 byte), ciphertext/nonce/key ID, TTL, refresh state, lease/fencing/version, revoke reason, check constraints, dan 3 index. Migration runner memakai advisory transaction lock + SHA-256 checksum. | `Source verified` |
| D-02 | SQL provisioning role dan schema tersedia | `web/db/provisioning/0001_staging_roles_and_schema.sql`: membuat role LOGIN `formyjob_bff_staging_migrator` dan `formyjob_bff_staging_runtime` (tanpa password di source), grant CONNECT, membuat schema `web_bff`, revoke PUBLIC, grant USAGE+CREATE ke migrator dan USAGE ke runtime. | `Source verified` |
| D-03 | Runtime least-privilege grants tersedia | `web/db/provisioning/0002_staging_runtime_sessions_grants.sql`: hanya SELECT/INSERT/UPDATE/DELETE pada `web_bff.sessions` untuk runtime; revoke semua privilege `web_bff.schema_migrations` dari runtime. | `Source verified` |
| D-04 | Role/schema/grant benar-benar ter-provision di Supabase | Tidak ada akses database/owner; SQL provisioning tidak dijalankan sesuai aturan fase. Nama role staging belum tentu menjadi nama production; password dikelola pemilik di luar source. | `Blocked` |
| D-05 | Migration dijalankan oleh role migrasi terpisah via tooling | `npm run db:migrate:bff` (`web/scripts/migrate-bff-sessions.mjs`) memeriksa schema `web_bff`, membuat `schema_migrations`, menerapkan file SQL dengan checksum. Tidak dijalankan pada Supabase production/staging. | `Blocked` |
| D-06 | Bukti runtime tidak bisa DDL, tidak bisa membaca `schema_migrations` atau tabel bisnis | Desain grant source ada; pembuktian role isolation memerlukan database disposable dan integration test nyata. | `Blocked` |
| D-07 | Connection pooling strategy aman untuk serverless | Source: lazy singleton `pg.Pool` per instance, `max`, `connectionTimeoutMillis`, `application_name`; mode/limit pooler Supabase, kompatibilitas transaksi/advisory lock, dan total koneksi belum diuji. | `Blocked` |
| D-08 | TLS verification strict di source | `config.ts` production mewajibkan `sslmode=verify-full` + `sslrootcert` pada `BFF_SESSION_DATABASE_URL`; runner migrasi dan integration harness juga mewajibkan strict TLS. | `Source verified` |
| D-09 | TLS verification terbukti dari Vercel/Supabase nyata | CA chain Supabase/pooler, ketersediaan file `sslrootcert` di function Vercel, dan validasi hostname belum diuji. | `Blocked` |
| D-10 | Integration test harness tersedia dan menolak konfigurasi tidak aman | `npm run test:bff:integration` mensyaratkan `BFF_SESSION_TEST_DB_ISOLATED=CONFIRMED_DISPOSABLE_STAGING`, DSN migrasi/runtime terpisah pada host/port/database sama, strict TLS, dan timeout. Preflight dijalankan tanpa env dan benar menolak dengan exit 78 (`BLOCKED`), tanpa koneksi database. | `Source verified` |
| D-11 | Integration test suite dijalankan terhadap PostgreSQL disposable | `tests/integration/postgres-session-store.integration.test.ts` mencakup schema/index, DDL denial, akses migration registry, siklus session/ciphertext, single-flight refresh lintas koneksi, lease expiry `UNCERTAIN`, dan pool closed fail-closed. Tidak dijalankan karena tidak ada DB disposable/DSN. | `Blocked` |
| D-12 | Backup/recovery dan session resurrection policy | Tidak ada kebijakan backup/restore untuk `web_bff` di repo. Harus diputuskan: exclude `web_bff` dari restore data bisnis atau hapus/invalidasi semua sesi setelah restore; dokumentasikan prosedur revoke pasca-restore. Terkait G0-09. | `Not verified` |
| D-13 | Enkripsi credential dan key management | Source: session ID opaque di-hash SHA-256, token backend dienkripsi AES-256-GCM dengan key ID/nonce/AAD; rotasi previous key didukung. Key generation/storage/rotation di secret store Vercel belum diverifikasi. | `Source verified` |

## 4. Task E — Trusted proxy dan client IP (future Next.js BFF)

| ID | Requirement | Bukti / catatan | Status |
|---|---|---|---|
| E-01 | Tidak mempercayai header IP dari browser | `web/src/lib/api/client-ip.ts` hanya menerima satu IPv4/IPv6 valid (menolak comma, whitespace/control char, nilai invalid) dan tidak membaca header request. `client.ts` hanya mengirim `CF-Connecting-IP` jika caller memberi `clientIp` tervalidasi. Unit test lulus. | `Source verified` |
| E-02 | BFF route belum ada sehingga belum ada ingestion header | Tidak ada `route.ts`/`middleware.ts`/`proxy.ts` di `web/src`; tidak ada kode yang mengambil `x-forwarded-for`, `x-real-ip`, atau `CF-Connecting-IP` dari request browser. | `Source verified` |
| E-03 | Header forwarding Vercel terverifikasi | Kandidat header yang wajib diuji perilakunya di runtime Vercel (belum diverifikasi): `x-forwarded-for`, `x-real-ip`, `x-vercel-forwarded-for` (jika ada), `forwarded`, `cf-connecting-ip`. Wajib uji spoof terkontrol untuk memastikan header mana yang ditimpa edge, bukan hanya ditambahkan. | `Not verified` |
| E-04 | Trusted proxy boundary dan rantai immediate peer ke FastAPI | Backend staging template: `CLIENT_IP_SOURCE=cloudflare`, `CLIENT_IP_HEADER=CF-Connecting-IP`, `CLIENT_IP_REQUIRE_HEADER=true`, `TRUSTED_PROXY_IPS=""`; nilai live Render belum diverifikasi. Vercel edge tidak otomatis menyediakan rantai Cloudflare/Render yang sama. Terkait G0-03/G0-04. | `Blocked` |
| E-05 | Jalur BFF → FastAPI mengirim IP yang benar | BFF harus hanya meneruskan IP hasil derivasi trusted edge (setelah divalidasi `normalizeClientIp`) dan tidak pernah meneruskan header IP kiriman browser. Jalur ini belum diimplementasikan/diuji. Terkait G0-05. | `Blocked` |
| E-06 | Uji spoofing IP dan rate-limit | Belum dijalankan; wajib menguji `CF-Connecting-IP`, `X-Forwarded-For`, `Forwarded`, multi-value/comma, dan IPv6 mapped terhadap rate limit OTP nyata setelah route BFF ada. | `Blocked` |
| E-07 | Implikasi rate limiting terdokumentasi | Backend OTP membatasi berdasarkan source IP + identifier (email/aksi); IP spoofable dapat mem-bypass limit OTP. Limit harus konsisten untuk registration/invitation OTP, ditambah pertimbangan limit per akun/email, dan tidak bergantung pada header yang bisa dikendalikan klien. | `Source verified` |
| E-08 | Origin validation dan CSRF untuk BFF | `origin.ts` mewajibkan exact `Origin` match untuk POST/PUT/PATCH/DELETE, menolak `Origin` kosong/`null`/beda, dan menolak `Sec-Fetch-Site` yang ada tetapi bukan `same-origin`; `BFF_APP_ORIGIN` production wajib origin `https://` exact; `csrf.ts` tersedia; belum di-wire ke route. Runtime belum diuji. | `Source verified` |

## 5. Task A/B — remediation verification checklist

| ID | Item | Bukti | Status |
|---|---|---|---|
| A-01 | `og:image`/`twitter:image`/canonical/favicon/title/description tidak memakai localhost di production | Root cause: default `NEXT_PUBLIC_APP_URL` localhost. Fix resolver production-safe + canonical per halaman statis di `/`, `/login`, `/register`, `/workspaces`. Unit test (`public.test.ts`) dan E2E production build lokal (`phase41a-hardening.spec.ts`) lulus; HTML lokal berisi `og:image`/`twitter:image` = `https://formyjob.my.id/brand/og-image.png`, canonical sesuai path, 0 kemunculan localhost. Produksi perlu redeploy + verifikasi ulang. | `Source verified` |
| A-02 | Automated regression test mencegah localhost pada metadata production | Unit test resolver production dan E2E desktop/mobile untuk 4 halaman memeriksa title, description, application-name, OG/Twitter title+description+image, canonical, icon href, dan ketiadaan `http://localhost`/`http://127.0.0.1` di HTML. | `Source verified` |
| B-01 | Header security dipertahankan dan wildcard CORS bukan dari konfigurasi aplikasi | `next-config.test.ts` memastikan security headers ada dan tidak ada header `access-control-*`; E2E lokal dengan header `Origin: https://example.com` tidak menerima `Access-Control-Allow-Origin`; local `next start` headers tidak memuat ACAO; grep source tidak menemukan CORS config di app. Backend CORS tidak disentuh. | `Source verified` |
| B-02 | Menghapus/membatasi `Access-Control-Allow-Origin: *` di production Vercel | Karena sumbernya lapisan platform/edge Vercel (bukan `next.config.ts`/source), perubahan harus dilakukan manual di Vercel Dashboard/domain config dan diverifikasi ulang pasca-deploy. Memerlukan akses Vercel. Tidak ada penyesuaian API CORS yang diperlukan dari sisi web. | `Blocked` |

## 6. Gate 0 status (tidak di-upgrade)

Status tercatat Gate 0 tetap mengacu `PHASE_3_GATE_0_DECISIONS.md`; kolom Phase 4.1A memakai vocabulary checklist ini. Tidak ada Gate 0 item yang ditutup oleh fase ini.

| Gate | Requirement kunci | Status tercatat | Status Phase 4.1A | Gap / bukti yang masih kurang |
|---|---|---|---|---|
| G0-01 | Supabase project, TLS, pooler, batas koneksi terverifikasi | BLOCKED | `Blocked` | Tidak ada akses/DSN disposable; TLS dan pooler belum diuji dari runtime nyata. |
| G0-02 | Role/schema/grants least-privilege ter-provision dan terisolasi | BLOCKED | `Blocked` | SQL provisioning source verified, tetapi belum dieksekusi; isolasi runtime belum dibuktikan. |
| G0-03 | Origin protection Cloudflare/Render/Vercel jelas | BLOCKED | `Blocked` | Mekanisme proteksi origin/edge production Vercel belum diverifikasi. |
| G0-04 | Immediate peer dan trusted proxy header chain terverifikasi | BLOCKED | `Blocked` | Perilaku header Vercel/Render dan `TRUSTED_PROXY_IPS` belum diuji dengan spoof test. |
| G0-05 | Client-IP path BFF → FastAPI terbukti | BLOCKED | `Blocked` | Belum ada route BFF; jalur forwarding IP tervalidasi belum dibuat/diuji. |
| G0-06 | Refresh token TTL deployment terbukti dan disetujui | OPEN | `Not verified` | Nilai `REFRESH_TOKEN_TTL_DAYS` aktual dan lifetime refresh response belum terbukti; belum ada approval TTL. |
| G0-07 | Refresh rotation/reuse/timeout ambiguity terbukti | VERIFIED (source only) | `Not verified` | Source dan unit test membuktikan desain `UNCERTAIN` no-retry; uji timeout/ambiguity deployment FastAPI masih kurang. |
| G0-08 | Pool/connection budget serverless terukur | BLOCKED | `Blocked` | Belum ada pengukuran koneksi/pool dan load test terhadap Supabase + backend. |
| G0-09 | Logout store-down dan backup/recovery policy terdokumentasi | RISK | `Blocked` | Kebijakan fail-closed, revoke pasca-restore, dan backup exclusion `web_bff` belum diputuskan/diverifikasi. |

## 7. Pekerjaan manual yang masih membutuhkan akses Vercel/Supabase

1. **Vercel Dashboard** (`formyjob-web`): verifikasi root directory `web`, framework Next.js, Node.js version, build command, function region, max duration, environment variable per scope (nama saja, jangan tempel nilai), dan secret store/rotasi.
2. **Vercel environment**: pastikan `NEXT_PUBLIC_APP_URL` diisi `https://formyjob.my.id` (meskipun fallback production sudah aman), dan variabel server-only BFF/API/database hanya ada di server scope. Jangan menaruh secret di `NEXT_PUBLIC_*`.
3. **Vercel edge/domain**: cari sumber `Access-Control-Allow-Origin: *` di project/domain/edge config, hapus atau batasi jika tidak diperlukan (terutama sebelum route auth), lalu verifikasi ulang header production. Verifikasi juga HSTS/security headers pasca-deploy.
4. **Deploy/redeploy** build web dari commit ini (tidak dilakukan otomatis oleh fase ini), lalu verifikasi production `https://formyjob.my.id` bahwa metadata tidak lagi memuat localhost dan canonical/OG image benar.
5. **Vercel ↔ Supabase TLS**: pilih dan uji mekanisme penyediaan CA `sslrootcert` yang dapat dibaca function serverless; lakukan koneksi `sslmode=verify-full` nyata.
6. **Supabase owner**: provisioning `0001`, jalankan migrasi dengan role migrator terpisah, provisioning `0002`, buktikan runtime tidak bisa DDL/membaca `schema_migrations`/tabel bisnis; catat nama project/region/pooler tanpa secret.
7. **Supabase pooling/load**: ukur batas koneksi/pooler, tentukan `BFF_SESSION_DB_POOL_MAX` dan timeout berdasarkan pengukuran, jalankan integration test pada database disposable dengan DSN TLS terpisah.
8. **Backup/recovery**: tetapkan kebijakan backup/restore yang mencegah session resurrection (`web_bff` exclusion atau invalidasi pasca-restore) dan prosedur revoke saat session store outage.
9. **Client-IP chain**: lakukan uji spoof terkontrol terhadap runtime Vercel dan FastAPI, tentukan header edge yang benar-benar ditimpa platform, sepakati mekanisme BFF → FastAPI untuk OTP, dan jangan mengubah `TRUSTED_PROXY_IPS` tanpa approval backend terpisah.
10. **Kontrak live**: dengan akun uji yang disetujui, validasi respons live staging untuk mismatch Task F (terutama `token_type`, workspace DTO, progress matter, field opsional invitation/membership) sebelum aktivasi auth.
