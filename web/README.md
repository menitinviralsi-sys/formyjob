# FormyJob Web

Fondasi aplikasi web FormyJob. Phase 3.2 menyediakan navigasi aplikasi dan halaman
preview yang dapat didemonstrasikan. Autentikasi BFF dan integrasi API produksi
belum diaktifkan karena Gate 0 masih memerlukan verifikasi infrastruktur.

## Stack

| Komponen | Versi |
|---|---|
| Next.js (App Router, Turbopack) | 16.5.1 |
| React / React DOM | 19.3.1 |
| TypeScript (strict) | 5.9.3 |
| Material UI | 9.6.0 |
| `@mui/material-nextjs` | 9.6.0 |
| `@mui/icons-material` | 9.6.0 |
| Emotion (`@emotion/react`, `styled`, `cache`) | 11.14.x |
| Plus Jakarta Sans Variable (`@fontsource-variable/plus-jakarta-sans`) | 5.3.1 |
| Zod | 4.6.7 |
| ESLint / `eslint-config-next` | 9.39.5 / 16.5.1 |

Tidak ada dependensi canary atau experimental.

## Menjalankan secara lokal

Prasyarat: Node.js 24+ dan npm 11+.

```powershell
cd web
npm install
copy .env.example .env.local
npm run dev
```

Buka `http://localhost:3000`.

Untuk build produksi:

```powershell
npm run build
npm start
```

## Environment

Salin `.env.example` menjadi `.env.local`. Semua nilai di bawah ini bukan rahasia.

| Variabel | Scope | Default | Keterangan |
|---|---|---|---|
| `NEXT_PUBLIC_APP_NAME` | Browser | `FormyJob` | Nama aplikasi. |
| `NEXT_PUBLIC_APP_URL` | Browser | `http://localhost:3000` | Basis URL untuk metadata. |
| `API_BASE_URL` | Server saja | `http://127.0.0.1:8000/api/v1` | Basis URL API yang sudah ada (termasuk prefix `/api/v1`). Divalidasi oleh `src/lib/env/server.ts` dan dipakai oleh fondasi API client server-only; halaman tetap memakai data preview. |
| `API_REQUEST_TIMEOUT_MS` | Server saja | `10000` | Timeout request API dalam milidetik (range `1000`–`120000`). |

Jangan menaruh secret, token, atau API key di variabel `NEXT_PUBLIC_*`. Token
sesi tidak boleh disimpan di `localStorage` atau `sessionStorage`.

## Perintah

```powershell
npm run dev        # development server
npm run lint       # ESLint
npm run typecheck  # tsc --noEmit
npm test           # unit tests
npm run build      # production build
npm run start      # menjalankan hasil build
npm run test:e2e   # Playwright terhadap production build
```

## Route

| Route | Status |
|---|---|
| `/` | Entry point publik. |
| `/login` | Placeholder autentikasi, belum aktif. |
| `/register` | Placeholder registrasi, belum aktif. |
| `/workspaces` | Daftar workspace preview dan pemilih workspace. |
| `/w/[workspaceId]/dashboard` | Dashboard preview workspace. |
| `/w/[workspaceId]/matters` | Daftar dan detail pekerjaan preview. |
| `/w/[workspaceId]/tasks` | Daftar dan detail tugas preview. |
| `/w/[workspaceId]/follow-ups` | Daftar dan detail tindak lanjut preview. |
| `/w/[workspaceId]/members` | Daftar anggota preview. |
| `/w/[workspaceId]/profile` | Form profil preview. |
| `/w/[workspaceId]/settings` | Form pengaturan preview. |

## Struktur

```text
web/
├─ public/brand/              Aset logo dan ikon resmi FormyJob
├─ src/
│  ├─ app/
│  │  ├─ (app)/w/[workspaceId]/   Layout workspace + dashboard
│  │  ├─ (auth)/                  Login dan register
│  │  ├─ error.tsx                Error boundary
│  │  ├─ loading.tsx              Loading state global
│  │  └─ not-found.tsx            404
│  ├─ components/
│  │  ├─ app-shell/           Sidebar, topbar, shell responsif
│  │  ├─ auth/                Kerangka halaman autentikasi
│  │  ├─ brand/               Komponen logo
│  │  └─ ui/                  State panel, placeholder, page header, link
│  ├─ config/navigation.ts    Konfigurasi navigasi
│  ├─ lib/api/                Client API server-only, schema, endpoint, logging aman
│  ├─ lib/data/               Interface repository, adapter preview, mapper DTO API
│  ├─ lib/env/                Validasi environment client/server
│  ├─ lib/preview/            Tipe, data, dan repository preview terpisah
│  └─ theme/                  Theme MUI terpusat dan registry
└─ next.config.ts             Header keamanan dasar
```

## Design system

Palet mengikuti audit FormyJob:

| Peran | HEX |
|---|---|
| Navy | `#082B65` |
| Blue | `#155EEF` |
| Orange accent | `#FF9500` |
| Background | `#F8FAFC` |
| Surface | `#FFFFFF` |
| Success | `#16A34A` |
| Warning | `#FF9500` |
| Error | `#DC2626` |
| Secondary text | `#64748B` |

Theme terpusat berada di `src/theme/theme.ts` dan dipasang melalui
`src/theme/ThemeRegistry.tsx`. Plus Jakarta Sans Variable dimuat lokal; logo
horizontal memakai simbol SVG dan teks HTML agar wordmark menggunakan font yang
sama.

## Batasan Phase 3.4

- Fondasi API client server-only tersedia di `src/lib/api/` dan diuji dengan unit test mock.
- Integrasi API produksi belum diaktifkan; halaman tetap memakai repository preview.
- Route handler autentikasi BFF dan pemanggilan backend dengan kredensial nyata belum dibuat
  sebelum Gate 0 selesai.
- Data pekerjaan, tugas, tindak lanjut, anggota, profil, dan pengaturan adalah preview.
- Form preview tidak mengirim atau menyimpan data.
- Tidak ada tombol yang berpura-pura menyimpan data produksi.
- Backend FastAPI, database Supabase, Resend, DNS, dan Render tidak diubah.

## Deployment publik (Render)

Phase 3.5 menyiapkan konfigurasi manual Web Service terpisah untuk `web/` tanpa mengubah
service API `formyjob-api-staging` atau root `render.yaml`. Repository root tidak memiliki
`package.json`; Render Web Service harus memakai **Root Directory** `web`.

| Setting | Nilai |
|---|---|
| Runtime | Node |
| Root Directory | `web` |
| Build Command | `npm ci && npm run build` |
| Start Command | `npm start -- -H 0.0.0.0 -p $PORT` |
| Health Check Path | `/` |
| `NODE_VERSION` | `24.21.0` |

Environment variable publik (`NEXT_PUBLIC_APP_NAME`, `NEXT_PUBLIC_APP_URL`) di-inline saat
build, jadi `NEXT_PUBLIC_APP_URL` harus diisi URL Web Service Render yang aktual sebelum
deploy. `API_BASE_URL` dan `API_REQUEST_TIMEOUT_MS` hanya server-side; halaman belum
memanggil API. Jangan menaruh secret API, database, JWT, Resend, atau BFF pada variabel
`NEXT_PUBLIC_*`.

Instruksi lengkap, checklist smoke test pasca-deploy, dan status verifikasi publik ada di
`../docs/web/PHASE_3_5_DEPLOYMENT_REPORT.md`.

## Dokumentasi

Lihat `../docs/web/PHASE_3_2_IMPLEMENTATION_REPORT.md` untuk hasil implementasi,
halaman preview, hasil pengujian, dan blocker.
Lihat `../docs/web/PHASE_3_4_API_INTEGRATION_PLAN.md` dan
`../docs/web/PHASE_3_4_INTEGRATION_REPORT.md` untuk audit kontrak API, hasil
konektivitas staging, fondasi API client, dan rencana aktivasi setelah Gate 0.
Lihat `../docs/web/PHASE_3_5_DEPLOYMENT_REPORT.md` untuk kesiapan deployment publik
Render Web Service dan langkah manual yang tersisa.
