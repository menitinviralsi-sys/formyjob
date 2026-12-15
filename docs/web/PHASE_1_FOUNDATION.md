# FormyJob Web: Phase 1 Foundation

Tanggal: 15 Desember 2026

## Tujuan

Membangun fondasi aplikasi web FormyJob di direktori `web/` tanpa mengubah
backend FastAPI, database Supabase, Resend, DNS Cloudflare, atau layanan Render
yang sudah berjalan. Fase ini tidak mengimplementasikan autentikasi maupun fitur
produk.

## Ruang lingkup

Yang termasuk:

- Scaffold Next.js App Router dengan TypeScript strict dan ESLint.
- Material UI dengan theme terpusat dan identitas FormyJob.
- App shell responsif: sidebar desktop, drawer mobile, topbar, area konten.
- Route awal `/`, `/login`, `/register`, `/w/[workspaceId]/dashboard`.
- Komponen state loading, empty, dan error yang dapat digunakan ulang.
- Validasi environment variable dan pemisahan modul client/server.
- Header keamanan dasar pada `next.config.ts`.

Yang tidak termasuk:

- Autentikasi, sesi, refresh token, atau logout.
- Pemanggilan API dan data workspace.
- Data pekerjaan, tugas, tindak lanjut, atau metrik dashboard.
- Perubahan backend, database, Supabase, Resend, DNS, atau Render.
- AdMob atau integrasi mobile.

## Teknologi dan versi

| Komponen | Versi |
|---|---|
| Node.js (environment pengembangan) | 24.21.0 |
| npm | 11.19.0 |
| Next.js | 16.5.1 |
| React / React DOM | 19.3.1 |
| TypeScript | 5.9.3 |
| Material UI | 9.6.0 |
| `@mui/material-nextjs` | 9.6.0 |
| `@mui/icons-material` | 9.6.0 |
| Emotion | 11.14.x |
| `@fontsource-variable/inter` | 5.3.2 |
| Zod | 4.6.7 |
| ESLint | 9.39.5 |
| `eslint-config-next` | 16.5.1 |

Catatan versi: ESLint dipilih 9.39.5, bukan 10.x, karena rentang peer dependency
plugin di dalam `eslint-config-next` 16.5.1 masih berhenti di ESLint 9. Dengan
pilihan ini `npm install` selesai tanpa peer dependency invalid.

## Struktur

```text
web/
├─ .env.example
├─ next.config.ts
├─ package.json
├─ tsconfig.json
├─ public/brand/
│  ├─ apple-touch-icon.png
│  ├─ favicon.ico
│  ├─ formyjob-horizontal-dark.png
│  ├─ formyjob-horizontal-light.png
│  ├─ formyjob-symbol.png
│  ├─ formyjob-symbol.svg
│  ├─ icon-192.png
│  ├─ icon-512.png
│  └─ og-image.png
└─ src/
   ├─ app/
   │  ├─ (app)/w/[workspaceId]/layout.tsx
   │  ├─ (app)/w/[workspaceId]/dashboard/page.tsx
   │  ├─ (app)/w/[workspaceId]/dashboard/loading.tsx
   │  ├─ (auth)/layout.tsx
   │  ├─ (auth)/login/page.tsx
   │  ├─ (auth)/register/page.tsx
   │  ├─ error.tsx
   │  ├─ globals.css
   │  ├─ layout.tsx
   │  ├─ loading.tsx
   │  ├─ not-found.tsx
   │  └─ page.tsx
   ├─ components/
   │  ├─ app-shell/AppShell.tsx
   │  ├─ app-shell/Sidebar.tsx
   │  ├─ app-shell/TopBar.tsx
   │  ├─ auth/AuthShell.tsx
   │  ├─ brand/FormyJobLogo.tsx
   │  ├─ ui/AppLink.tsx
   │  ├─ ui/LinkButton.tsx
   │  ├─ ui/PageHeader.tsx
   │  ├─ ui/PlaceholderPanel.tsx
   │  └─ ui/StatePanel.tsx
   ├─ config/navigation.ts
   ├─ lib/api/client.ts
   ├─ lib/env/public.ts
   ├─ lib/env/server.ts
   ├─ theme/ThemeRegistry.tsx
   └─ theme/theme.ts
```

## Halaman dan komponen

### Route

| Route | Isi |
|---|---|
| `/` | Landing page dengan identitas FormyJob, ringkasan fitur, dan penanda bahwa autentikasi belum aktif. |
| `/login` | Placeholder autentikasi. Tidak ada form atau tombol login palsu. |
| `/register` | Placeholder registrasi dengan rencana OTP email. Tidak memproses data. |
| `/w/[workspaceId]/dashboard` | Placeholder dashboard. Hanya menampilkan `workspaceId` dari URL dan rencana isi dashboard. |
| 404 | Halaman tidak ditemukan dengan aksi kembali ke beranda. |

### App shell

- `AppShell` menyediakan skip link, sidebar permanen pada layar `md` ke atas,
  drawer sementara pada layar kecil, topbar sticky, dan area konten dengan lebar
  maksimum 1440 px.
- `Sidebar` menampilkan logo varian dark, konteks workspace, status "Belum
  terautentikasi", navigasi aktif untuk Dashboard, serta item nonaktif berlabel
  "Segera" untuk Pekerjaan, Tindak Lanjut, Tugas, Workspace, dan Pengaturan.
- `TopBar` menampilkan tombol menu pada mobile, breadcrumb, dan label "Fondasi
  web".
- `AuthShell` dipakai oleh halaman login dan register.

### State dan komponen UI

- `StatePanel` mendukung varian `loading`, `empty`, dan `error` dengan atribut
  aksesibilitas (`role`, `aria-live`, `aria-busy`).
- `PlaceholderPanel` menandai halaman yang belum aktif dan menampilkan catatan
  integrasi.
- `PageHeader` menyatukan eyebrow, judul, deskripsi, dan badge.
- `LinkButton` dan `AppLink` membungkus MUI Button/Link dengan `next/link`.
  Wrapper client diperlukan karena komponen MUI adalah Client Components,
  sehingga referensi `next/link` tidak dapat dikirim langsung dari Server
  Component.

### Theme

- Theme berada di `src/theme/theme.ts`, dipasang oleh `ThemeRegistry` memakai
  `AppRouterCacheProvider` dari `@mui/material-nextjs/v16-appRouter`.
- Font: Inter Variable (lokal melalui `@fontsource-variable/inter`), dengan
  fallback Segoe UI/Arial.
- Ikon: `@mui/icons-material`.

### Konfigurasi dan keamanan

- `src/lib/env/public.ts` memvalidasi variabel `NEXT_PUBLIC_*` dengan Zod.
- `src/lib/env/server.ts` memakai `server-only`, memvalidasi `API_BASE_URL`, dan
  menyediakan `getApiBaseUrl()`.
- `src/lib/api/client.ts` adalah skeleton server-only. Belum ada pemanggilan API
  pada Fase 1.
- `.env.example` hanya berisi nilai publik dan URL lokal; tidak ada secret.
- `next.config.ts` menambahkan `X-Content-Type-Options`, `X-Frame-Options`,
  `Referrer-Policy`, dan `Permissions-Policy`, serta mematikan `X-Powered-By`.
- Tidak ada token di `localStorage` atau `sessionStorage`.
- `reactStrictMode` aktif.

## Aset brand

Aset disalin dari paket brand yang sudah ada, tidak dibuat ulang:

| Aset web | Sumber |
|---|---|
| `public/brand/formyjob-horizontal-light.png` | `brand/formyjob/logo/png/formyjob-horizontal-light.png` |
| `public/brand/formyjob-horizontal-dark.png` | `brand/formyjob/logo/png/formyjob-horizontal-dark.png` |
| `public/brand/formyjob-symbol.png` | `brand/formyjob/logo/png/formyjob-symbol.png` |
| `public/brand/formyjob-symbol.svg` | `brand/formyjob/logo/svg/formyjob-symbol.svg` |
| `public/brand/favicon.ico` | `brand/formyjob/approval-candidates/R03C.2/favicon/favicon.ico` |
| `public/brand/apple-touch-icon.png` | `brand/formyjob/approval-candidates/R03C.2/favicon/apple-touch-icon-candidate.png` |
| `public/brand/icon-192.png` | `brand/formyjob/approval-candidates/R03C.2/icons/formyjob-192-candidate.png` |
| `public/brand/icon-512.png` | `brand/formyjob/approval-candidates/R03C.2/icons/formyjob-512-candidate.png` |
| `public/brand/og-image.png` | `brand/formyjob/approval-candidates/R03C.2/social/formyjob-og-candidate-1200x630.png` |

Logo dipasang melalui komponen `FormyJobLogo` dengan varian light dan dark sesuai
panduan brand. Paket brand menyebut aset masih berstatus kandidat hingga checklist
persetujuan owner selesai; status tersebut tidak diubah oleh fase ini.

## Bukti pemeriksaan

Dijalankan di `web/` pada 15 Desember 2026:

| Perintah | Hasil |
|---|---|
| `npm install` | Selesai, 407 paket diaudit, 0 vulnerability. Tidak ada peer dependency invalid; hanya optional dependency yang tidak terpasang. |
| `npm run lint` | Lulus tanpa error. |
| `npm run typecheck` | Lulus tanpa error. |
| `npm run build` | Lulus. Route yang dihasilkan: `/`, `/_not-found`, `/login`, `/register` (statis), `/w/[workspaceId]/dashboard` (dinamis). |
| `git diff --check` | Lulus tanpa whitespace error. |

Smoke test produksi dengan `next start` pada port 3100:

| Route | HTTP | Teks yang diverifikasi |
|---|---|---|
| `/` | 200 | "Atur pekerjaan. Jaga tindak lanjut." |
| `/login` | 200 | "Masuk ke FormyJob" |
| `/register` | 200 | "Buat akun FormyJob" |
| `/w/11111111-1111-1111-1111-111111111111/dashboard` | 200 | "Dashboard belum terhubung" |
| `/tidak-ada` | 404 | "Halaman tidak ditemukan" |

Pemeriksaan responsif dilakukan melalui struktur CSS theme: sidebar permanen
hanya tampil pada `md` ke atas, drawer mobile memakai breakpoint yang sama, dan
tombol menu hanya tampil di bawah `md`. Pengujian visual browser otomatis belum
dijalankan pada fase ini.

## Cara menjalankan

```powershell
cd web
npm install
copy .env.example .env.local
npm run dev
```

Buka `http://localhost:3000`.

Build produksi:

```powershell
npm run build
npm start
```

Deployment Render belum dilakukan pada fase ini. Konfigurasi Render harus
menetapkan root directory `web`, build command `npm install && npm run build`,
start command `npm start`, dan environment variable yang sesuai.

## Keputusan dan catatan

1. Fase 1 sengaja tidak menghubungkan API meskipun `API_BASE_URL` sudah
   divalidasi. Kontrak API dan desain sesi/BFF harus ditinjau lebih dahulu.
2. Placeholder tidak menampilkan angka, pekerjaan, atau aktivitas contoh.
3. Navigasi yang belum tersedia dinonaktifkan, bukan diarahkan ke halaman kosong
   yang berpura-pura berfungsi.
4. `LinkButton` dan `AppLink` ditambahkan sebagai boundary client yang eksplisit
   untuk `next/link` di dalam komponen MUI.
5. ESLint 9.39.5 dipilih agar konsisten dengan peer dependency
   `eslint-config-next` 16.5.1.
6. Tidak ada perubahan pada backend, database, Supabase, Resend, DNS, atau
   Render.

## Pekerjaan berikutnya

1. Tinjau kontrak API dan rancang sesi/BFF sebelum integrasi login.
2. Implementasikan autentikasi nyata, refresh sesi, logout, dan proteksi route.
3. Hubungkan dashboard ke data workspace setelah endpoint dan otorisasi
   disetujui.
4. Tambahkan pengujian otomatis (unit/component/E2E) dan audit aksesibilitas.
5. Selesaikan checklist persetujuan aset brand untuk produksi.
6. Siapkan konfigurasi deployment Render untuk `app.formyjob.my.id`.
