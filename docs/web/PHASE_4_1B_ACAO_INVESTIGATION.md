# FormyJob Web — Phase 4.1B ACAO Origin Header Investigation

Tanggal: 16 Desember 2026
Repository: `C:\Project\FormyJob-Recovery`
Commit pemeriksaan: `e0f858f1f1202328223ef3eedd21ab3517a2153b`
Production: `https://formyjob.my.id`
Mode investigasi: **READ-ONLY** — tidak ada perubahan source code, konfigurasi, dependency, deployment, database, DNS, Cloudflare, Render, Supabase, atau Vercel; tidak ada secret, token, cookie, atau nilai environment sensitif yang dibaca/dicetak. Finalisasi dokumentasi hanya menyunting laporan ini dan menambahkan referensi silang di laporan Phase 4.0; tidak ada status Gate 0 yang diubah menjadi PASS.

## 1. Ringkasan eksekutif

**Status identifikasi:** Sumber header `Access-Control-Allow-Origin: *` berhasil diidentifikasi pada **lapisan serving static/pre-render Vercel (platform/edge Vercel)**. Header ini **bukan** berasal dari source code aplikasi Next.js, `next.config.ts`, `vercel.json`, middleware, proxy, atau rewrite aplikasi. Mekanisme persis di dalam Vercel — apakah perilaku default CDN/platform untuk respons static/prerender atau aturan project/team-level yang dikelola di luar repository — **belum dapat diverifikasi tanpa akses Vercel Dashboard/API/CLI atau konfirmasi Vercel Support**.

Bukti kunci:

1. **Tidak ada konfigurasi ACAO/CORS di repository.** Tidak ada `vercel.json`, tidak ada middleware/proxy, tidak ada route handler, dan `web/next.config.ts` hanya mendeklarasikan empat security header (bukan CORS).
2. **Production mengembalikan `Access-Control-Allow-Origin: *` hanya pada respons static/prerender dan aset statis**, termasuk HTML `/`, `/login`, `/register`, `/workspaces`, `/brand/favicon.svg`, halaman 404, dan `OPTIONS` untuk path static tersebut.
3. **Respons dynamic server-rendered** (`/w/demo/dashboard`, `/w/demo/matters`) **tidak** mengandung `Access-Control-Allow-Origin`, memiliki `Cache-Control: private, no-cache, no-store`, dan `X-Matched-Path` dinamis.
4. Semua respons production membawa penanda Vercel: `Server: Vercel`, `X-Vercel-Cache`, `X-Vercel-Id`, `X-Matched-Path`. Respons tidak membawa header proxy Cloudflare (`cf-ray`, `cf-cache-status`), meskipun nameserver DNS domain adalah Cloudflare.
5. Production saat ini sudah menampilkan metadata hasil Phase 4.1A (`canonical`/`og:image` = `https://formyjob.my.id`), tetapi ACAO `*` pada respons static tetap muncul. Ini menguatkan bahwa header tersebut independen dari source/config aplikasi.

**Kesimpulan kategori sumber:** kategori **(5) Vercel platform/edge layer** untuk static/prerender delivery. Kategori **(1) Next.js application code**, **(2) `next.config.*`/headers config**, **(3) `vercel.json`**, dan **(4) middleware/proxy** dapat disingkirkan dari repository. Kategori **(6) CDN/konfigurasi eksternal lain** tidak didukung bukti HTTP; Cloudflare hanya teramati sebagai DNS nameserver, bukan HTTP proxy. Verifikasi manual Dashboard Vercel/Cloudflare tetap diperlukan untuk kepastian konfigurasi di luar repo.

## 2. Metode dan batasan

Dilakukan:

- Pemeriksaan source dan konfigurasi `web/` pada commit `e0f858f`: `next.config.ts`, `package.json`, struktur `src/app`, `src/lib/bff`, `src/lib/api`, `public/`, scripts, serta konfigurasi deployment di root (`.gitignore`, `render.yaml`, `.github/workflows`, `scripts/`).
- Pencarian history Git untuk `Access-Control-Allow-Origin`, CORS, `vercel.json`, middleware, proxy, dan route handler pada path `web`.
- Pencarian ACAO pada runtime dependency Next.js yang terpasang (`web/node_modules/next/dist/server`).
- Probe HTTP read-only ke production `https://formyjob.my.id` (GET/OPTIONS tanpa cookie/auth) dan lookup DNS read-only.
- Perbandingan dengan bukti yang sudah tercatat di `docs/web/PHASE_4_1A_HARDENING_REPORT.md`, `docs/web/PHASE_4_1A_GATE0_CHECKLIST.md`, dan `docs/web/PHASE_4_0_INTEGRATION_READINESS_REPORT.md`.

**Referensi silang dan konsistensi dengan Phase 4.0:** Phase 4.0 (`docs/web/PHASE_4_0_INTEGRATION_READINESS_REPORT.md`) mencatat pada §5.1, §6.2 butir 7, §7 B-13, dan §9 Phase 4.1 butir 11 bahwa `Access-Control-Allow-Origin: *` teramati pada `/` dan sumbernya belum diketahui (`NOT VERIFIED`), serta `og:image` masih menunjuk localhost. Laporan Phase 4.1B menindaklanjuti temuan tersebut: metadata production kini sudah production-safe (live check), sedangkan ACAO ditelusuri ke lapisan static/CDN Vercel. Mekanisme persis di Vercel tetap belum terverifikasi; B-13 tetap `NOT VERIFIED` dan seluruh status Gate 0 tetap seperti tercatat (tidak ada yang diubah menjadi PASS). Perbedaan kecil nilai A record antara Phase 4.0 (`216.198.79.1`/`64.29.17.1`) dan probe Phase 4.1B (`64.29.17.65`/`216.198.79.65`) dicatat sebagai variasi jawaban DNS/anycast; NS Cloudflare dan `Server: Vercel` konsisten di kedua pengamatan dan tidak ada perubahan DNS yang dilakukan.

Tidak dilakukan:

- Tidak membaca atau mencetak isi file `.env`/variabel environment.
- Tidak mengakses Vercel Dashboard/API/CLI, Cloudflare Dashboard, Supabase, atau Render.
- Tidak menjalankan build/test yang menulis artefak; bukti lokal `next start` dan E2E dirujuk dari laporan Phase 4.1A yang sudah ter-commit.
- Tidak mengubah source code, konfigurasi, dependency, database, atau deployment; finalisasi dokumentasi hanya menyunting laporan Phase 4.1B ini dan menambahkan referensi silang di laporan Phase 4.0.

## 3. Temuan source code dan konfigurasi

### 3.1 Next.js application code

- Struktur `web/src/app` hanya berisi halaman App Router, layout, `error.tsx`, `loading.tsx`, dan `not-found.tsx`. **Tidak ada** `route.ts`/`route.js` (Route Handler), `middleware.ts`/`middleware.js`, `proxy.ts`/`proxy.js`, atau custom server.
- Pencarian di seluruh `web/src` untuk `next/server`, `NextResponse`, `headers.set/append`, `OPTIONS`, `CORS`, `Access-Control`, `middleware`, dan `proxy` tidak menemukan kode aplikasi yang menambahkan header respons CORS/ACAO. Satu-satunya penggunaan `fetch` di source adalah `options.fetchImpl ?? ((input, init) => fetch(input, init))` di `web/src/lib/api/client.ts` (client API server-only yang hanya membaca respons backend; tidak dipanggil oleh halaman PREVIEW).
- `web/src/lib/bff/*` berisi utilitas sesi/origin/CSRF yang belum di-wire ke route handler mana pun. `web/src/lib/bff/cookies.ts` mendefinisikan opsi cookie `HttpOnly`, `Secure` (production), `SameSite=Lax`, `Path=/`, dan nama `__Host-fj_session`; file ini tidak menambahkan header ACAO.
- Tidak ada dependency CORS tambahan di `web/package.json`. Dependency runtime: Next.js `16.5.1`, React `19.3.1`, `pg` `8.23.1`, Zod `4.6.7`, `server-only` `0.0.1`, MUI/font packages.

### 3.2 `web/next.config.ts`

Isi konfigurasi pada commit yang diperiksa:

- `distDir: process.env.NEXT_DIST_DIR ?? ".next"`
- `reactStrictMode: true`
- `poweredByHeader: false`
- `headers()` untuk source `/(.*)` mengembalikan **hanya**:
  - `X-Content-Type-Options: nosniff`
  - `X-Frame-Options: DENY`
  - `Referrer-Policy: strict-origin-when-cross-origin`
  - `Permissions-Policy: camera=(), microphone=(), geolocation=()`

Tidak ada `Access-Control-*`, `CORS`, `rewrites()`, `redirects()`, atau header `Access-Control-Allow-Origin`. Unit test `web/src/lib/config/next-config.test.ts` secara eksplisit memastikan tidak ada header `access-control-*` pada konfigurasi tersebut. E2E `web/e2e/phase41a-hardening.spec.ts` juga memastikan `next start` production lokal tidak mengeluarkan `Access-Control-Allow-Origin` saat request diberi `Origin: https://example.com`.

### 3.3 `vercel.json`

- Tidak ada `vercel.json` di root repository maupun di `web/`.
- `.gitignore` mengabaikan `.vercel` (metadata project lokal), bukan `vercel.json`; `web/.gitignore` juga mengabaikan `.vercel`. Absennya `vercel.json` bukan karena ter-ignore.
- History Git untuk path `web` tidak menunjukkan `vercel.json` yang pernah ter-track; `git log --all --name-only -- web` tidak memuat `vercel.json`, `middleware`, `proxy`, `route.*`, `_headers`, atau konfigurasi Netlify/Cloudflare.
- `render.yaml` di root hanya mendefinisikan service backend staging `formyjob-api-staging`; tidak ada konfigurasi web static/Next.js.
- `.github/workflows` hanya berisi workflow Android, database backup, dan database restore test; tidak ada workflow deployment Vercel.

### 3.4 Middleware, proxy, rewrites, route handler, dan static platform config

- Tidak ada file `middleware.*` atau `proxy.*` di `web/src` maupun di history Git path `web`.
- Tidak ada `route.ts/js`; tidak ada rewrites/redirects di `next.config.ts`; tidak ada `web/public/_headers` atau file konfigurasi platform static lain di `web/public` (hanya aset brand PNG/SVG/ICO).
- `web/next.config.ts` hanya menambahkan empat security header di atas; tidak ada konfigurasi CORS yang bisa menghasilkan `Access-Control-Allow-Origin: *`.

### 3.5 Runtime Next.js terpasang

- Pencarian `Access-Control-Allow-Origin`/`access-control-allow-origin` di `web/node_modules/next/dist/server` hanya menemukan:
  - `dev/hot-reloader-webpack.js:161` — `res.setHeader('Access-Control-Allow-Origin', req.headers.origin)` pada hot reloader **mode development**, dan nilainya origin request (bukan `*`).
  - File source map yang sesuai dengan file dev tersebut.
- Tidak ada kode production server Next.js yang menambahkan `Access-Control-Allow-Origin: *`.

### 3.6 History Git

- `git log --all -S "Access-Control-Allow-Origin" -- web` hanya mencocokkan commit `e0f858f` (penambahan test/dokumentasi Phase 4.1A yang memeriksa ketiadaan header, bukan kode yang mengeluarkan header).
- History `web/next.config.ts` hanya dua commit (`e473c31` dan `f25b164`); keduanya tidak pernah memuat header CORS/ACAO.
- Tidak pernah ada `vercel.json`/middleware/proxy yang ter-track di `web`.

## 4. Bukti HTTP production (live, read-only)

Probe dilakukan pada 16 Desember 2026 tanpa cookie/auth, hanya GET/OPTIONS dan header `Origin`/`Access-Control-Request-*` non-sensitif.

| Target / request | Status | Bukti header utama | ACAO | Cache / catatan |
|---|---|---|---|---|
| `GET /` | `200` | `Server: Vercel`, `X-Vercel-Cache: HIT`, `X-Vercel-Id: sin1::...`, `X-Matched-Path: /`, `X-Nextjs-Prerender: 1`, HSTS `max-age=63072000`, 4 security header app, tanpa `X-Powered-By` | **Ada: `*`** | HTML prerender; metadata live kanonik `https://formyjob.my.id`, `og:image`/`twitter:image` sudah production-safe |
| `GET /` dengan `Origin: https://example.com` | `200` | Header sama dengan di atas | **Ada: `*`** (nilai literal `*`, bukan origin yang direfleksikan; tidak ada `Vary: Origin`) | Tidak ada `Access-Control-Allow-Credentials` |
| `OPTIONS /` + `Origin` + `Access-Control-Request-Method: POST` + `Access-Control-Request-Headers: content-type` | `204` | `Access-Control-Allow-Methods: OPTIONS, GET, HEAD`, `Server: Vercel`, `X-Vercel-Cache: PRERENDER`, `X-Matched-Path: /` | **Ada: `*`** | Tidak ada `Access-Control-Allow-Headers`; tidak ada `Access-Control-Allow-Credentials` |
| `GET /login`, `/register`, `/workspaces` | `200` | `Server: Vercel`, `X-Vercel-Cache: HIT`, `X-Nextjs-Prerender: 1`, security header app | **Ada: `*`** | Semua halaman prerender statis |
| `GET /brand/favicon.svg` | `200` | `Content-Type: image/svg+xml`, `Accept-Ranges: bytes`, `Content-Disposition: inline; filename="favicon.svg"`, `Server: Vercel`, `X-Vercel-Cache: MISS` | **Ada: `*`** | Aset statis; ada `Last-Modified`/`Etag` |
| `GET /does-not-exist-xyz` | `404` | `X-Matched-Path: /404`, `Content-Disposition: inline; filename="404"`, `Server: Vercel`, security header app | **Ada: `*`** | Halaman 404 statis/prerender |
| `OPTIONS /login` + `Origin` + `Access-Control-Request-Method: POST` | `204` | `Access-Control-Allow-Methods: OPTIONS, GET, HEAD`, `X-Matched-Path: /login`, `X-Vercel-Cache: PRERENDER` | **Ada: `*`** | Pola sama dengan `OPTIONS /` |
| `GET /w/demo/dashboard` dan `GET /w/demo/matters` | `200` | `Cache-Control: private, no-cache, no-store, max-age=0, must-revalidate`, `X-Matched-Path: /w/[workspaceId]/...`, `X-Vercel-Id: sin1::iad1::...`, security header app | **Tidak ada** | Dynamic server-rendered; tidak ada `Accept-Ranges`/`Content-Disposition`/`Age` |
| `OPTIONS /foo/bar` + `Origin` | `204` | `X-Matched-Path: /404`, `X-Vercel-Cache: BYPASS`, `Server: Vercel` | **Tidak ada** | Berbeda dari OPTIONS pada path static/prerender |

Pengamatan DNS (read-only):

- Nameserver `formyjob.my.id`: `keyla.ns.cloudflare.com`, `dylan.ns.cloudflare.com`.
- A record: `64.29.17.65`, `216.198.79.65`.
- Respons HTTP production tidak membawa `cf-ray` atau `cf-cache-status`; respons menunjukkan `Server: Vercel`, `X-Vercel-Cache`, `X-Vercel-Id`, `X-Matched-Path`. Ini konsisten dengan Cloudflare hanya sebagai DNS authoritative (DNS-only), bukan reverse proxy/edge HTTP yang sedang menyuntikkan header.

Catatan perbandingan Phase 4.1A: laporan sebelumnya mencatat `localhost` pada `og:image`; probe saat investigasi ini menunjukkan production sudah menyajikan `canonical` dan `og:image`/`twitter:image` yang benar (`https://formyjob.my.id`), sehingga build production yang berjalan tampaknya sudah memuat perbaikan metadata commit `e0f858f`. Meskipun demikian, ACAO `*` tetap ada pada respons static/prerender.

## 5. Analisis lapisan penyumber header

| Kandidat sumber | Verdict | Dasar |
|---|---|---|
| 1. Next.js application code | **Tidak** | Tidak ada route handler/middleware/proxy/kode CORS di `web/src`; `next/server`/`NextResponse` tidak dipakai; hanya empat security header di config. Respons dynamic production juga tidak membawa ACAO. |
| 2. `next.config.*` / konfigurasi headers | **Tidak** | `web/next.config.ts` hanya empat header keamanan; unit test memastikan tidak ada header `access-control-*`; tidak ada rewrites/redirects. Header empat tersebut juga hadir di respons dynamic tanpa ACAO. |
| 3. `vercel.json` | **Tidak (di repository)** | File tidak ada di current tree maupun history; `.gitignore` tidak mengabaikannya. Konfigurasi setara di Vercel Dashboard di luar repo tetap mungkin dan perlu dicek manual. |
| 4. Middleware / proxy / route handler | **Tidak** | Tidak ada `middleware.ts/js`, `proxy.ts/js`, atau `route.ts` di source maupun history; tidak ada custom server. |
| 5. Vercel platform / edge layer | **Paling konsisten — sumber lapisan** | Header hanya muncul pada respons static/prerender/aset statis/404/OPTIONS static; absen pada dynamic SSR; semua respons membawa penanda Vercel (`Server: Vercel`, `X-Vercel-Cache`, `X-Vercel-Id`, `X-Matched-Path`). Vercel juga menambahkan header platform lain (HSTS, `Accept-Ranges`, `Content-Disposition`) di luar empat header app. |
| 6. CDN / konfigurasi eksternal lain | **Tidak ada bukti** | Tidak ada header proxy Cloudflare (`cf-ray`, `cf-cache-status`); HTTP edge yang melayani adalah Vercel. Cloudflare hanya teramati di NS DNS. Konfigurasi eksternal di luar HTTP/DNS tidak terlihat dari repo. |

**Kesimpulan:** Header `Access-Control-Allow-Origin: *` pada production `formyjob.my.id` disuntikkan oleh **lapisan static/CDN Vercel**, bukan oleh aplikasi Next.js. Perilaku ini paling sesuai dengan respons static/prerender yang dilayani edge Vercel. Karena repository tidak memiliki konfigurasi Vercel apa pun, tidak dapat dipastikan dari repo apakah ini perilaku default platform Vercel untuk respons static atau aturan project/team-level di Vercel Dashboard/Edge/Firewall. Diperlukan verifikasi manual Dashboard/API/Support Vercel untuk memastikan mekanisme dan opsi penonaktifannya.

## 6. Risiko

### 6.1 Halaman publik (kondisi saat ini: PREVIEW, tanpa auth)

- **Confidentiality: rendah.** `Access-Control-Allow-Origin: *` memungkinkan origin web mana pun membaca respons HTML/aset publik tersebut melalui JavaScript lintas-origin. Namun konten tersebut memang publik (landing, login/register/workspaces PREVIEW, aset brand), tidak memuat data pengguna, cookie, atau secret. Tidak ada `Set-Cookie` pada respons yang diamati.
- Tidak ada `Access-Control-Allow-Credentials: true`. Dengan demikian browser tidak akan mengekspos respons credentialed lintas-origin hanya karena `*`; wildcard `*` tidak dapat dipakai bersama kredensial. Respons juga tidak memuat `Access-Control-Allow-Headers`; preflight static hanya mengizinkan `OPTIONS, GET, HEAD`.
- **Integrity: tidak ada dampak langsung.** `GET`/`HEAD` adalah metode read-only; static preflight tidak mengizinkan `POST`/`PUT`/`PATCH`/`DELETE`. Header keamanan aplikasi (`nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy`, `Permissions-Policy`) dan HSTS tetap ada.
- **Risiko operasional:** wildcard mempermudah scraping lintas-origin atas HTML publik (termasuk build/route metadata yang dirender di HTML/RSC) dan memperluas permukaan kebijakan CORS tanpa kebutuhan. Jika konten sensitif, data per-user, atau data autentikasi pernah dirender ke halaman static/prerender/ISR yang sama, risiko berubah menjadi tinggi karena dapat dibaca lintas-origin dan tersimpan di cache CDN bersama. Saat ini belum ada data tersebut di halaman static.

### 6.2 Authenticated BFF dan credentialed requests (future state)

- Saat ini belum ada route BFF/autentikasi di `web/src`; halaman PREVIEW non-autentikasi. Respons dynamic SSR yang diuji (`/w/...`) **tidak** membawa ACAO `*` dan memakai `Cache-Control: private, no-cache, no-store`, yang merupakan baseline yang benar.
- Jika route handler `/api/...` BFF dibuat nanti, perilaku header pada function/route handler Vercel **belum dapat dibuktikan dari repo atau dari route yang ada saat ini**. Wajib diverifikasi setelah route handler dibuat; jangan mengasumsikan wildcard tidak akan muncul pada route tersebut.
- **Jika ACAO `*` sampai muncul pada respons terautentikasi/user-specific:**
  - Origin mana pun dapat membaca respons melalui JS. Untuk autentikasi berbasis cookie dengan `credentials: include`, wildcard `*` tanpa `Access-Control-Allow-Credentials` akan memblokir eksposur di browser; namun jika ada token/bearer atau data sensitif yang dikembalikan tanpa credential mode, atau kombinasi header CORS salah diubah nanti (mis. menambah `Access-Control-Allow-Credentials: true` bersama `*`, yang tidak valid), risiko kebocoran data meningkat.
  - Respons user-specific tidak boleh berada di jalur static/prerender/ISR/CDN cache bersama; harus dynamic Route Handler/SSR dengan `Cache-Control: private, no-store` dan tanpa wildcard ACAO.
  - Wildcard ACAO bukan proteksi CSRF dan tidak menggantikan validasi Origin/CSRF. Mutasi BFF tetap wajib memakai `assertSameOrigin` (exact `Origin`, penolakan `Origin: null`/kosong/beda, cek `Sec-Fetch-Site`), token CSRF HMAC, dan cookie `HttpOnly`, `Secure` di production, `SameSite=Lax`, nama `__Host-fj_session` sesuai `web/src/lib/bff/cookies.ts`, `origin.ts`, dan `csrf.ts`.
  - Jika suatu saat aplikasi membutuhkan CORS lintas-origin yang disetujui untuk BFF dengan cookie, `Access-Control-Allow-Origin: *` tidak akan memenuhi syarat; harus origin allowlist eksplisit (exact origin), bukan wildcard, dan tidak boleh digabung dengan `*`.
- **Preflight:** `OPTIONS` pada path static saat ini dijawab `204` oleh lapisan static Vercel dengan `Access-Control-Allow-Methods: OPTIONS, GET, HEAD` dan ACAO `*`. Route handler BFF nantinya harus menangani preflight sendiri, menolak origin yang tidak diizinkan tanpa header CORS, dan tidak mewarisi perilaku static ini.

## 7. Rekomendasi perbaikan paling minimal

1. **Jangan menambah atau menghapus CORS di source aplikasi.** Source/config web bukan sumber header ini; tidak perlu menambah middleware CORS, `Access-Control-*` di `next.config.ts`, atau `vercel.json` baru tanpa mengetahui aturan Vercel yang sebenarnya. Pertahankan empat security header aplikasi yang sudah ada.
2. **Langkah minimal pertama (nol perubahan repo): verifikasi manual Vercel Dashboard.** Periksa project `formyjob-web` (Settings → Headers/Routing/Edge/Firewall/custom rules) dan aturan level team/account untuk mendeteksi apakah ada rule yang menambahkan `Access-Control-Allow-Origin: *`. Jika ditemukan, hapus atau persempit rule tersebut untuk domain production; tidak perlu mengubah backend CORS atau source web.
3. **Jika Dashboard Vercel tidak menunjukkan rule apa pun dan Vercel mengonfirmasi ini perilaku default static/CDN:** pilih salah satu:
   - **Opsi A (paling minimal untuk fase PREVIEW publik):** dokumentasikan sebagai risiko rendah yang diterima untuk respons static publik saja, dengan guardrail wajib: tidak ada data auth/user-specific di halaman static/prerender/ISR, semua BFF/auth nantinya dynamic dengan `private, no-store`, tanpa ACAO, dan diverifikasi ulang di production.
   - **Opsi B (jika kebijakan mengharuskan wildcard dihapus):** minta Vercel Support/konfigurasi platform menonaktifkan atau override header untuk static responses; bila override header tersedia, gunakan origin eksplisit `https://formyjob.my.id` (atau tanpa header CORS sama sekali untuk app same-origin) dan pastikan hanya ada satu nilai `Access-Control-Allow-Origin` pada respons. Jangan menambahkan `Access-Control-Allow-Credentials: true`. Jangan commit override tersebut sebelum mekanisme platform terkonfirmasi dan disetujui.
4. **Guardrail untuk BFF/auth pada fase berikutnya:** buat route handler BFF sebagai Node.js dynamic function, `Cache-Control: private, no-store`, tidak pernah mengeluarkan `Access-Control-Allow-Origin: *`; gunakan exact-origin allowlist hanya jika CORS lintas-origin disetujui; pertahankan `assertSameOrigin`, CSRF token, dan cookie flags yang sudah dirancang. Tambahkan regression test header pada route BFF dan uji production sebelum aktivasi autentikasi.

## 8. Langkah verifikasi setelah perbaikan

Setelah rule Vercel diubah/override diterapkan (dan setelah deployment bila ada perubahan yang disetujui), verifikasi read-only berikut:

1. `GET /`, `/login`, `/register`, `/workspaces`, `/brand/favicon.svg`, dan path 404 dengan dan tanpa `Origin: https://example.com`: harus **tidak ada** `Access-Control-Allow-Origin: *`; jika kebijakan memakai explicit origin, pastikan hanya satu nilai `Access-Control-Allow-Origin: https://formyjob.my.id` (bukan duplikat/gabungan dengan `*`), dan tidak ada `Access-Control-Allow-Credentials` yang tidak disengaja.
2. `OPTIONS /` dan `OPTIONS /login` dengan preflight header: pastikan tidak ada wildcard ACAO; wildcard pada preflight static harus hilang atau dibatasi sesuai keputusan platform.
3. `GET /w/demo/dashboard`: pastikan baseline tetap tanpa ACAO dan `Cache-Control: private, no-store` tidak berubah.
4. Untuk route BFF future: uji tanpa auth, dengan sesi test yang disetujui, dan preflight dari origin asing; pastikan tidak ada wildcard ACAO, cookie memakai flag benar, respons user-specific `private, no-store`, mutasi tanpa Origin/CSRF valid ditolak, dan tidak ada cache CDN bersama.
5. Pastikan security header aplikasi (`X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: strict-origin-when-cross-origin`, `Permissions-Policy: camera=(), microphone=(), geolocation=()`), HSTS, dan ketiadaan `X-Powered-By` tetap utuh; metadata canonical/OG image tetap production-safe.
6. Setelah perubahan source yang disetujui (jika ada), jalankan ulang `npm test`, `npm run lint`, `npm run typecheck`, `npm run build`, dan `npm run test:e2e`; dokumentasikan hasil header production di laporan fase berikutnya.

## 9. Keterbatasan dan verifikasi manual yang diperlukan

- **Tidak ada akses Vercel Dashboard/API/CLI**, sehingga tidak dapat dibedakan secara definitif apakah ACAO `*` merupakan default platform static/CDN atau aturan project/team-level (header rule, edge/firewall rule, atau konfigurasi domain) di luar repository. Ini adalah keterbatasan utama status identifikasi.
- **Tidak ada akses Cloudflare Dashboard.** NS Cloudflare teramati dan respons HTTP tidak menunjukkan proxy Cloudflare; namun status proxy per-record sebaiknya dicek manual dari dashboard sebelum ada perubahan DNS (fase ini tidak mengubah DNS/Cloudflare).
- **Tidak ada route BFF/auth** untuk diuji; risiko authenticated BFF di atas adalah analisis source/arsitektur, bukan hasil runtime.
- **Production tidak menyediakan git SHA**; identifikasi commit `e0f858f` didukung oleh metadata live yang cocok dengan fallback production Phase 4.1A, tetapi bukan verifikasi artifact deployment langsung.
- **Dependency lokal** (`web/node_modules`) tidak identik dengan artifact build Vercel secara langsung, meskipun `package-lock.json` mengunci versi Next.js; tidak ada ACAO pada source Next.js production server yang diperiksa.

## 10. Kesimpulan status

- **Sumber ACAO berhasil diidentifikasi pada tingkat lapisan:** header berasal dari **Vercel platform/edge static delivery** (kategori 5), bukan source aplikasi Next.js, `next.config.ts`, `vercel.json`, middleware/proxy, atau Cloudflare proxy.
- **Mekanisme konfigurasi persis di dalam Vercel belum terverifikasi** dari repository dan tetap memerlukan pemeriksaan manual Vercel Dashboard/API/Support.
- **Status Gate 0 tidak berubah:** tidak ada item Gate 0 yang diubah menjadi PASS; verdict Phase 4.0 tetap NO-GO untuk aktivasi. B-13 tetap `NOT VERIFIED` sampai mekanisme Vercel terverifikasi dan perbaikan yang disetujui diterapkan.
- **Tidak ada perubahan file source code/konfigurasi/dependency/database/DNS/deployment** yang dilakukan pada Phase 4.1B; finalisasi dokumentasi hanya menyunting laporan ini dan menambahkan referensi silang di `docs/web/PHASE_4_0_INTEGRATION_READINESS_REPORT.md`.
