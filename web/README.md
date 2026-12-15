# FormyJob Web

Fondasi aplikasi web FormyJob. Fase 1 hanya menyiapkan kerangka antarmuka, design
system, dan konfigurasi awal. Autentikasi dan integrasi API belum diaktifkan.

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
| `API_BASE_URL` | Server saja | `http://127.0.0.1:8000/api/v1` | Divalidasi oleh `src/lib/env/server.ts`, belum dipakai pada Fase 1. |

Jangan menaruh secret, token, atau API key di variabel `NEXT_PUBLIC_*`. Token
sesi tidak boleh disimpan di `localStorage` atau `sessionStorage`.

## Perintah

```powershell
npm run dev        # development server
npm run lint       # ESLint
npm run typecheck  # tsc --noEmit
npm run build      # production build
npm run start      # menjalankan hasil build
```

## Route

| Route | Status |
|---|---|
| `/` | Entry point publik. |
| `/login` | Placeholder autentikasi, belum aktif. |
| `/register` | Placeholder registrasi, belum aktif. |
| `/w/[workspaceId]/dashboard` | Placeholder dashboard workspace. |

Navigasi lain di sidebar sengaja dinonaktifkan dan diberi label "Segera".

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
│  ├─ lib/api/client.ts       Skeleton API server-only (belum dipakai)
│  ├─ lib/env/                Validasi environment client/server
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

## Batasan Fase 1

- Belum ada autentikasi, sesi, atau pemanggilan API.
- Belum ada data pekerjaan, tugas, atau metrik dashboard.
- Tidak ada tombol yang berpura-pura berfungsi.
- Backend FastAPI, database Supabase, Resend, DNS, dan Render tidak diubah.

## Dokumentasi

Lihat `../docs/web/PHASE_1_FOUNDATION.md` untuk catatan implementasi, keputusan,
dan bukti pemeriksaan.
