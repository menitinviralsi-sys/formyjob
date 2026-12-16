# FormyJob Web - Phase 3.5 Laporan Kesiapan Deployment Publik

Tanggal: 16 Desember 2026

Status: **KONFIGURASI DAN VALIDASI LOKAL SELESAI; DEPLOYMENT PUBLIK BELUM DILAKUKAN - MENUNGGU AKSI MANUAL RENDER DASHBOARD**

## 1. Ringkasan status

Phase 3.5 menyiapkan kesiapan deployment Web Service publik terpisah dari API existing.
Konfigurasi build, environment variable, root directory, asset branding, batas PREVIEW, dan
smoke test produksi lokal sudah diverifikasi. Deployment publik **belum** dilakukan karena
tidak ada akses Render Dashboard/API, kredensial Render, atau Render CLI di environment ini.
Tidak ada URL publik web yang dapat diklaim atau diverifikasi pada fase ini.

| Item | Status | Bukti / catatan |
|---|---|---|
| Kesiapan konfigurasi Render Web Service | **SIAP UNTUK INPUT MANUAL** | Root directory `web`, build/start command, environment variable, dan health check di bawah |
| `render.yaml` | **TIDAK DIUBAH** | Service API `formyjob-api-staging` dipertahankan byte-for-byte; tidak ada Blueprint sync |
| Build produksi lokal | **LULUS** | `npm ci`, lint, typecheck, unit test, `npm run build`, production start, e2e |
| Deployment publik | **BELUM DILAKUKAN** | Tidak ada akses Render Dashboard/API/credential di environment ini |
| URL deployment publik | **BELUM TERSEDIA** | Akan diberikan Render setelah Web Service dibuat |
| Smoke test publik (HTTPS/TLS, mobile, console/network) | **BELUM DIJALANKAN** | Checklist tersedia di bagian 8; harus diisi setelah deployment manual |
| API existing `formyjob-api-staging` | **SEHAT (read-only)** | Health live/ready 200 via HTTPS, protected endpoint tanpa auth 401 |
| Autentikasi / BFF / OTP | **TETAP NONAKTIF** | Gate 0 masih terbuka; semua halaman berstatus PREVIEW |
| Perubahan backend/Supabase/migration/DNS/Cloudflare/Resend/Android | **TIDAK ADA** | Semua konfigurasi tersebut tidak disentuh |

Kesimpulan: repository siap untuk dibuatkan Web Service terpisah melalui Render Dashboard,
tetapi deployment dan verifikasi publik tetap merupakan langkah manual yang belum selesai.

## 2. Audit konfigurasi deployment

### 2.1 Next.js, package, dan script

| Pemeriksaan | Temuan |
|---|---|
| Next.js | `16.5.1` (App Router, build Turbopack, bukan canary/experimental) |
| React / React DOM | `19.3.1` |
| Node.js minimum Next.js | `>=20.9.0`; diuji lokal dengan Node `v24.21.0`, npm `11.19.0` |
| File package | `web/package.json` dan lockfile `web/package-lock.json` (lockfileVersion 3) |
| Root repository | Tidak ada `package.json` atau lockfile di root; project web mandiri di `web/` |
| Script build | `npm run build` -> `next build` |
| Script start | `npm start` -> `next start` |
| Script QA | `lint`, `typecheck`, `test` (Vitest), `test:e2e` (Playwright) |
| Output mode | Standard `next start` (bukan static export/standalone); `.next` harus dibuat oleh build command sebelum start |
| Root directory Render | Harus **`web`** karena repository root bukan project Node dan `render.yaml` API memakai `rootDir: backend` |

### 2.2 `next.config.ts`

- `distDir: process.env.NEXT_DIST_DIR ?? ".next"`.
- `reactStrictMode: true`, `poweredByHeader: false`.
- Header keamanan global: `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`,
  `Referrer-Policy: strict-origin-when-cross-origin`,
  `Permissions-Policy: camera=(), microphone=(), geolocation=()`.
- Tidak ada konfigurasi yang membutuhkan filesystem persisten atau layanan eksternal.
- Tidak ada perubahan pada `next.config.ts` pada Phase 3.5.

### 2.3 Build, start, port, host, dan asset

| Pemeriksaan | Hasil |
|---|---|
| Build command dipilih | `npm ci && npm run build` |
| Start command dipilih | `npm start -- -H 0.0.0.0 -p $PORT` |
| Port binding | `PORT` disediakan Render (default `10000`); start command mengikat eksplisit ke `0.0.0.0:$PORT` |
| Uji binding lokal | `npm start -- -H 0.0.0.0 -p 4100` listening di `0.0.0.0:4100`; HTTP 200 pada `/` |
| `npm start` dengan `PORT` | Juga menghormati `PORT` tanpa flag tambahan; flag eksplisit dipakai agar binding `0.0.0.0` jelas |
| Health check path | `/` (halaman statis yang mengembalikan HTTP 200, tidak memerlukan autentikasi) |
| Asset statis | `web/public/brand/` berisi 13 file logo/ikon/OG yang dilayani di `/brand/*` |
| Verifikasi asset lokal | Seluruh 13 asset mengembalikan HTTP 200 dengan `Content-Type: image/*` |
| Font | Plus Jakarta Sans dibundel lokal lewat `@fontsource-variable/plus-jakarta-sans`; tidak bergantung CDN |
| Route | `/` dan `/workspaces` statis; `/login`, `/register` statis; route workspace dinamis di-render server |

### 2.4 Playwright dan production install

- `@playwright/test` `1.66.0` berada di `devDependencies`, bukan `dependencies`.
- Package `@playwright/test`, `playwright`, dan `playwright-core` tidak memiliki lifecycle
  install script yang mengunduh browser; `npm ci` tidak mengunduh browser Playwright.
- Kode aplikasi di `web/src/` tidak mengimpor Playwright. Playwright hanya dipakai konfigurasi
  dan test di `web/playwright.config.ts` serta `web/e2e/`.
- `npm ci` penuh di build diperlukan karena build TypeScript membutuhkan devDependencies
  (`typescript`, tipe React/Node, dan tooling Next.js). Render hanya menetapkan
  `NODE_ENV=production` pada runtime, bukan saat build command.
- Runtime `npm start` hanya memakai dependency produksi; Playwright tidak dijalankan atau
  diimpor oleh server produksi. Tidak ada perubahan dependency pada Phase 3.5.
- `eslint.config.mjs` ditambah ignore untuk `playwright-report/**` dan `test-results/**` agar
  artefak e2e lokal tidak membuat `npm run lint` gagal setelah test dijalankan.

### 2.5 Environment variable

| Variabel | Scope | Nilai untuk Render Web Service | Catatan |
|---|---|---|---|
| `NODE_VERSION` | Render service environment | `24.21.0` | Sama dengan versi Node yang diuji lokal; Render mendukung pinning lewat `NODE_VERSION` |
| `NEXT_PUBLIC_APP_NAME` | Browser (public) | `FormyJob` | Di-inline saat build; bukan rahasia |
| `NEXT_PUBLIC_APP_URL` | Browser (public) | `https://<nama-web-service-anda>.onrender.com` | Harus URL aktual yang diberikan Render; di-inline saat build sehingga harus diisi sebelum build/deploy |
| `API_BASE_URL` | Server-only | `https://formyjob-api-staging.onrender.com/api/v1` | Base URL API existing termasuk prefix `/api/v1`; halaman belum memanggil API |
| `API_REQUEST_TIMEOUT_MS` | Server-only, opsional | `10000` | Default 10000; valid range 1000-120000. Cold start staging pernah 24,798 detik; hanya naikkan saat aktivasi API disetujui |

Tidak ada environment variable BFF/session/database/JWT/OTP/Resend yang diperlukan atau boleh
disalin ke Web Service ini. Tidak ada secret yang disimpan di `NEXT_PUBLIC_*` atau source code.
`.env.local` lokal tidak di-commit dan tidak ada di repository Render; hanya berisi nilai lokal
non-rahasia (nama aplikasi, URL localhost, dan API lokal). Pada Render, variabel di atas diisi
di Dashboard (atau environment group yang disetujui) sebelum build pertama.

### 2.6 Keputusan terhadap `render.yaml`

`render.yaml` saat ini hanya mendefinisikan service `formyjob-api-staging` (runtime Python,
`rootDir: backend`, build `pip install .`, start uvicorn, health check
`/api/v1/health/ready`, serta secret `sync: false` untuk database/JWT/OTP/email).

Root `render.yaml` **tidak diubah**. Menambahkan service kedua ke Blueprint berisiko memicu
Blueprint sync terhadap service API existing yang sedang live, sementara akses Render untuk
memastikan status link Blueprint dan pengelolaan secret tidak tersedia. Phase 3.5 tidak
membuat secret palsu, tidak mengganti nama/menghapus/membuat ulang service API, dan tidak
melakukan Blueprint sync. Konfigurasi web disiapkan sebagai instruksi manual Render Dashboard
yang presisi di bagian 3 dan 8.

## 3. Konfigurasi Web Service Render (manual)

Buat **Web Service baru** secara manual; jangan memakai Blueprint sync dan jangan mengubah
service `formyjob-api-staging`.

| Field Render Dashboard | Nilai |
|---|---|
| Source | Repository `menitinviralsi-sys/formyjob`, branch `main` |
| Name | `formyjob-web-staging` (atau nama unik lain; URL publik mengikuti nama ini) |
| Region | `Singapore` (opsional; disarankan sama dengan API) |
| Language / Runtime | `Node` |
| Root Directory | `web` |
| Build Command | `npm ci && npm run build` |
| Start Command | `npm start -- -H 0.0.0.0 -p $PORT` |
| Health Check Path | `/` |
| Compute plan | `Free` boleh untuk staging/preview (batas 512 MB RAM, spin-down setelah 15 menit idle, cold start sekitar 1 menit) atau plan lain sesuai kebutuhan |
| Auto Deploy | Ya untuk branch `main` jika diinginkan |
| Persistent disk | Tidak diperlukan (dan tidak tersedia pada Free) |
| Custom domain/DNS/Cloudflare | Tidak diubah pada Phase 3.5 |

Environment variables yang diisi di Dashboard:

```text
NODE_VERSION=24.21.0
NEXT_PUBLIC_APP_NAME=FormyJob
NEXT_PUBLIC_APP_URL=https://<nama-web-service-anda>.onrender.com
API_BASE_URL=https://formyjob-api-staging.onrender.com/api/v1
API_REQUEST_TIMEOUT_MS=10000
```

Catatan penting:

- Ganti `<nama-web-service-anda>` dengan host `onrender.com` aktual yang ditetapkan Render.
  Jika nama service berubah atau URL berbeda, perbarui `NEXT_PUBLIC_APP_URL` lalu pilih
  **Save, rebuild, and deploy** karena nilai `NEXT_PUBLIC_*` dibekukan saat build.
- Jangan menaruh `DATABASE_URL`, `JWT_SECRET_KEY`, `OTP_VERIFIER_PEPPER`, `RESEND_API_KEY`,
  `BFF_*`, atau secret lain di Web Service ini maupun di variabel `NEXT_PUBLIC_*`.
- Jangan menyalin konfigurasi API atau secret dari service `formyjob-api-staging`.
- Jangan menambahkan `render.yaml` baru di root atau mengubah `render.yaml` yang ada pada fase
  ini; pembuatan service dilakukan lewat menu **New > Web Service**.

## 4. Hasil build dan pengujian lokal

Semua perintah dijalankan dari `web/` pada 16 Desember 2026, kecuali pemeriksaan git dari root.

| Pemeriksaan | Hasil |
|---|---|
| `npm ci` | **Lulus**; 451 package terpasang, 452 package diaudit, 0 vulnerability; lockfile didukung |
| `npm run lint` | **Lulus** tanpa error (termasuk setelah artefak Playwright ada) |
| `npm run typecheck` | **Lulus** (`tsc --noEmit`) |
| `npm test` | **Lulus**: 10 file test, 80 test |
| `npm run build` | **Lulus**: Next.js 16.5.1 Turbopack; seluruh route berhasil dibangun |
| `npm start` / production smoke lokal | **Lulus**: start command eksplisit bind `0.0.0.0:4100`; 16 route utama HTTP 200 dan memuat teks `PREVIEW`; 13 asset branding HTTP 200 `image/*`; route tidak dikenal 404 |
| Security header lokal | **Lulus**: header `next.config.ts` hadir, `X-Powered-By` tidak ada |
| `npm run test:e2e` | **Lulus**: 16 test Playwright (desktop 1440x900 dan mobile 390x844, termasuk landing/auth/preview, branding asset, security header, console error, dan failed request) |
| `git diff --check` | **Lulus** |

Build lokal mencatat `Environments: .env.local` karena file lokal yang di-ignore tersedia.
Build Render tidak akan memakai file tersebut; environment Dashboard harus diisi sebelum build.
Unit test API client tetap memakai mock dan bukan bukti integrasi produksi atau autentikasi.
Smoke test di atas adalah bukti lokal terhadap production build, bukan bukti deployment publik.

Perubahan UI kecil pada Phase 3.5 memastikan seluruh halaman utama menampilkan penanda
`PREVIEW`: halaman landing `/`, halaman auth `/login` dan `/register` (juga menampilkan
`Belum aktif`), serta halaman workspace yang sudah memakai frame PREVIEW. Form dan tombol tetap
placeholder preview; tidak ada penyimpanan data.

## 5. Verifikasi deployment publik

Status: **BELUM DIJALANKAN - TIDAK ADA AKSES RENDER**.

- URL deployment publik: belum tersedia.
- Pemeriksaan TLS dan redirect HTTPS publik: belum dilakukan.
- Pemeriksaan route publik, asset branding publik, mobile viewport publik, console/network
  publik, dan health check service Render: belum dilakukan.
- Tidak ada klaim bahwa web sudah ter-deploy atau bahwa data tersimpan di server.

Setelah Web Service dibuat manual (bagian 8), isi hasil aktualnya di sini atau di laporan
tindak lanjut: URL final, commit/revision deploy, waktu deploy, status health check Render,
hasil TLS, hasil seluruh route dan asset, hasil viewport mobile, serta ada/tidak console error
dan failed network request.

## 6. Status API existing

Pemeriksaan read-only terhadap `https://formyjob-api-staging.onrender.com` pada 16 Desember
2026 (TLS verify berhasil, `ssl_verify_result=0`):

| Endpoint | HTTP | Body | Waktu | Catatan |
|---|---:|---|---:|---|
| `GET /api/v1/health/live` | 200 | `{"status":"alive"}` | 0,862 s | Service hidup |
| `GET /api/v1/health/ready` | 200 | `{"status":"ready"}` | 1,157 s | Readiness sehat |
| `GET /api/v1/workspaces` | 401 | `{"detail":"Authentication required"}` | 0,667 s | Protected endpoint menolak tanpa Bearer; `WWW-Authenticate: Bearer` |

Respons melewati Cloudflare (`Server: cloudflare`) dan origin Render uvicorn
(`x-render-origin-server: uvicorn`). Phase 3.4 pernah mencatat cold start 24,798 detik pada
request pertama; request pemeriksaan ini sudah hangat. Tidak ada perubahan pada API, service
Render API, database Supabase, migration, DNS, Cloudflare, Resend, atau Android. Health check
API existing tetap `/api/v1/health/ready`.

## 7. Batasan PREVIEW dan autentikasi

- Semua halaman publik tetap **PREVIEW**; login, register, OTP, refresh, logout, dan BFF
  authentication tidak diaktifkan.
- Tidak ada Route Handler (`route.ts`) atau middleware autentikasi di `web/src/app/`.
- Halaman `/login` dan `/register` hanya placeholder `Belum aktif` dan `PREVIEW`; tidak ada
  form login yang benar-benar mengirim kredensial.
- Form preview pada halaman matter/task tidak mengirim atau menyimpan data ke server, browser
  storage, maupun database.
- Fondasi typed API client server-only dari Phase 3.4 tetap ada, tetapi halaman memakai
  repository preview; tidak ada pemanggilan API dari halaman publik.
- Hanya `NEXT_PUBLIC_APP_NAME` dan `NEXT_PUBLIC_APP_URL` yang tersedia di browser. `API_BASE_URL`
  dan `API_REQUEST_TIMEOUT_MS` server-only dan tidak boleh berisi secret.
- Item Gate 0 (`G0-01` sampai `G0-09`, termasuk verifikasi deployment G0-07) tetap menjadi
  blocker; Phase 3.5 tidak menutup Gate 0 dan tidak mengubah keputusan arsitektur.
- Tidak ada klaim bahwa API integration, session, atau persistence sudah aktif.

## 8. Langkah manual yang masih harus dilakukan

1. Buka Render Dashboard dengan akun pemilik. Jangan mengubah service
   `formyjob-api-staging` dan jangan menjalankan Blueprint sync untuk `render.yaml`.
2. Pilih **New > Web Service**, hubungkan repository `menitinviralsi-sys/formyjob`, branch
   `main`, lalu isi Name, Region, Runtime `Node`, Root Directory `web`, Build Command
   `npm ci && npm run build`, Start Command `npm start -- -H 0.0.0.0 -p $PORT`, Health Check
   Path `/`, dan plan yang disetujui.
3. Sebelum deploy pertama, tambahkan environment variables di bagian 3. Pastikan
   `NEXT_PUBLIC_APP_URL` memakai URL `https://<nama-service>.onrender.com` aktual yang
   ditetapkan Render; jangan mengisi secret apa pun. Jika URL baru diketahui setelah service
   dibuat, perbarui variabel lalu pilih **Save, rebuild, and deploy** sebelum verifikasi publik.
4. Klik **Deploy Web Service**. Periksa log build: `npm ci` dan `next build` selesai, lalu
   `next start` mendengarkan `0.0.0.0:$PORT`; health check `/` berstatus sehat. Catat URL
   publik, deploy ID/commit, dan waktu deploy.
5. Jalankan checklist verifikasi publik berikut dari mesin operator dan simpan bukti HTTP/log.
   Perhatikan bahwa Free service dapat spin-down setelah idle dan request pertama bisa lambat.
6. Jika semua checklist lulus, perbarui dokumentasi dengan URL dan bukti publik aktual. Jangan
   menandai deployment LIVE atau mengaktifkan autentikasi sebelum verifikasi selesai dan Gate 0
   ditutup melalui persetujuan terpisah.

### Checklist verifikasi publik setelah deployment

Gunakan `$web = "https://<nama-web-service-anda>.onrender.com"` dan
`$api = "https://formyjob-api-staging.onrender.com"` pada PowerShell/curl.

| Area | Pemeriksaan | Kriteria lulus |
|---|---|---|
| TLS | `curl.exe -sS -o NUL -w "%{http_code} tls=%{ssl_verify_result}\n" "$web/"`; cek sertifikat di browser | HTTP 200, TLS verify `0`, tidak ada peringatan sertifikat; HTTP diarahkan Render ke HTTPS |
| Landing `/` | Buka `$web/`, cek heading dan badge `PREVIEW`, metadata title/OG/icon | 200, konten FormyJob tampil, badge `PREVIEW` terlihat, tidak ada klaim data tersimpan |
| Auth preview | `$web/login`, `$web/register` | 200, menampilkan `PREVIEW` dan `Belum aktif`; tidak ada login/registrasi/OTP aktif |
| Route utama | `/workspaces`, `/w/11111111-1111-1111-1111-111111111111/dashboard`, `/matters`, `/matters/new`, `/matters/matter-creative-launch`, `/tasks`, `/tasks/new`, `/tasks/task-final-artwork`, `/follow-ups`, `/follow-ups/followup-client-feedback`, `/members`, `/profile`, `/settings` | Semua 200 (langsung/direct load juga), heading tampil, badge `PREVIEW` terlihat |
| Route tidak dikenal | `$web/does-not-exist` dan detail preview unknown | 404 atau halaman not-found preview yang sesuai, bukan error server |
| Asset branding | 13 file `/brand/*`: `apple-touch-icon.png`, `favicon.ico`, `favicon.svg`, dua varian `formyjob-horizontal-*.png/.svg`, tiga `formyjob-symbol-*.svg/.png`, `icon-192.png`, `icon-512.png`, `og-image.png` | Semua 200 dengan `Content-Type: image/*` dan ukuran > 0 |
| Mobile viewport | Uji lebar 390x844 (Pixel 7) dan desktop 1440x900 pada seluruh route utama | Tidak ada horizontal overflow; navigasi/drawer berfungsi; badge `PREVIEW` terlihat |
| Console/network | DevTools atau Playwright/curl pada route utama | Tidak ada console error, response 4xx/5xx tak terduga, atau failed network request |
| Keamanan/secret | Cek header respons `/`, halaman source, dan bundle browser | `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: strict-origin-when-cross-origin`, `Permissions-Policy: camera=(), microphone=(), geolocation=()`; tidak ada `X-Powered-By`; tidak ada API secret/credential/BFF/DB/JWT/Resend di browser; browser tidak memanggil API backend saat halaman preview dimuat |
| API existing | `curl.exe -sS -o NUL -w "%{http_code}\n" "$api/api/v1/health/live"`; sama untuk `/api/v1/health/ready`; cek `/api/v1/workspaces` tanpa auth | Live 200 `{"status":"alive"}`, ready 200 `{"status":"ready"}`, workspaces 401; service API tidak berubah |
| Render service | Log deploy/start dan health check Dashboard | Build sukses, start di `0.0.0.0:$PORT`, health check `/` hijau, tidak ada secret di log |

Contoh cepat setelah deploy:

```powershell
$web = "https://<nama-web-service-anda>.onrender.com"
$api = "https://formyjob-api-staging.onrender.com"

curl.exe -sS -o NUL -w "home http=%{http_code} tls=%{ssl_verify_result} time=%{time_total}\n" "$web/"
curl.exe -sS -o NUL -w "login http=%{http_code}\n" "$web/login"
curl.exe -sS -o NUL -w "register http=%{http_code}\n" "$web/register"
curl.exe -sS -o NUL -w "workspaces http=%{http_code}\n" "$web/workspaces"
curl.exe -sS -o NUL -w "brand http=%{http_code} type=%{content_type}\n" "$web/brand/favicon.svg"
curl.exe -sS -D - -o NUL "$web/" | Select-String -Pattern "HTTP/|x-content-type-options|x-frame-options|referrer-policy|permissions-policy|x-powered-by"

curl.exe -sS -o NUL -w "api live http=%{http_code} tls=%{ssl_verify_result}\n" "$api/api/v1/health/live"
curl.exe -sS -o NUL -w "api ready http=%{http_code} tls=%{ssl_verify_result}\n" "$api/api/v1/health/ready"
curl.exe -sS -o NUL -w "api protected http=%{http_code}\n" "$api/api/v1/workspaces"
```

## 9. Perubahan Phase 3.5 dan batas lingkup

- `web/src/app/page.tsx`, `web/src/components/auth/AuthShell.tsx`,
  `web/src/components/ui/PlaceholderPanel.tsx`: penanda `PREVIEW` eksplisit pada landing dan
  halaman auth, teks batas preview yang akurat; tidak ada aktivasi fungsi.
- `web/e2e/phase35-deployment.spec.ts`: test kesiapan deployment (landing/auth PREVIEW tanpa
  error, asset branding, security header).
- `web/eslint.config.mjs`: ignore artefak generated Playwright.
- `web/.env.example`, `web/README.md`: dokumentasi konfigurasi Render dan environment variable.
- `docs/web/PHASE_3_5_DEPLOYMENT_REPORT.md`: laporan ini.
- `render.yaml` tidak berubah; backend, migration, Supabase, DNS, Cloudflare, Resend, dan
  Android tidak disentuh. Perubahan lokal backend/R05E yang sudah ada sebelumnya tidak
  di-stage dan tidak diubah oleh Phase 3.5.
