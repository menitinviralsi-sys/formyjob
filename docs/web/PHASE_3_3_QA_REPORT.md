# FormyJob Web — Phase 3.3 Visual Polish & Quality Assurance

Tanggal: 15 Desember 2026

## Status

Phase 3.3 menyempurnakan fondasi Phase 3.2 tanpa mengubah backend, kontrak API, BFF auth,
session, database, atau deployment. Semua halaman tetap menggunakan data preview yang dipisahkan
dari API client.

## Perbaikan visual yang dilakukan

- Mengurangi lebar minimum kolom judul tabel pada mobile dari 220 px menjadi 160 px.
- Membungkus teks status panjang dengan `overflow-wrap` dan `word-break`, sehingga
  `DALAM_PROGRESS` tidak terpotong.
- Menyembunyikan kolom Saluran pada tabel Follow-up mobile; judul dan status tetap terlihat.
- Mempertahankan sidebar desktop, drawer mobile, breadcrumb, page title, badge PREVIEW,
  action button, card, form, dan status warna sesuai identitas FormyJob.
- Memastikan label PREVIEW dan penjelasan bahwa data tidak disimpan tetap terlihat pada halaman.
- Menambah test internal untuk memastikan container tabel tidak memiliki overflow horizontal
  pada mobile.

## Browser tooling

Playwright belum tersedia pada baseline. Penambahan dev dependency aman dilakukan:

- `@playwright/test` `1.66.0`
- Chromium dan headless shell Playwright berhasil diunduh.
- Tidak ada dependency produksi yang ditambahkan.
- Browser test dijalankan terhadap production build melalui `npm start`.

## Hasil pemeriksaan route

Semua route berikut diperiksa pada desktop `1440x900` dan mobile `390x844`:

| Route | Desktop | Mobile |
|---|---|---|
| `/workspaces` | Lulus | Lulus |
| `/w/[workspaceId]/dashboard` | Lulus | Lulus |
| `/w/[workspaceId]/matters` | Lulus | Lulus |
| `/w/[workspaceId]/matters/new` | Lulus | Lulus |
| `/w/[workspaceId]/matters/[matterId]` | Lulus | Lulus |
| `/w/[workspaceId]/tasks` | Lulus | Lulus |
| `/w/[workspaceId]/tasks/new` | Lulus | Lulus |
| `/w/[workspaceId]/tasks/[taskId]` | Lulus | Lulus |
| `/w/[workspaceId]/follow-ups` | Lulus | Lulus |
| `/w/[workspaceId]/follow-ups/[followUpId]` | Lulus | Lulus |
| `/w/[workspaceId]/members` | Lulus | Lulus |
| `/w/[workspaceId]/profile` | Lulus | Lulus |
| `/w/[workspaceId]/settings` | Lulus | Lulus |

Pemeriksaan memvalidasi:

- Heading route dan label PREVIEW.
- Tidak ada horizontal overflow pada document.
- Tidak ada horizontal overflow pada container tabel mobile.
- Tidak ada console error.
- Tidak ada failed request non-aborted.
- Unknown workspace dan unknown item menampilkan not-found preview.

## Interaksi yang diuji

- Pemilihan workspace melalui `/workspaces`.
- Navigasi desktop sidebar.
- Navigasi mobile drawer.
- Pencarian Matter, Task, dan Follow-up.
- Empty state pencarian.
- Submit form Matter preview.
- Submit form Task preview.
- Konfirmasi bahwa submit tidak mengirim atau menyimpan data.
- Link detail Matter, Task, dan Follow-up.
- Breadcrumb.
- Unknown workspace dan unknown item.
- Halaman login/register tetap menjelaskan autentikasi/registrasi belum aktif.

## Console dan network

Browser test menangkap console error, request failure, dan response HTTP `>=400`.

- Console error: tidak ditemukan.
- Failed network non-aborted: tidak ditemukan.
- Request `net::ERR_ABORTED` yang berasal dari prefetch/navigation yang dibatalkan tidak
  dihitung sebagai kegagalan jaringan; test memfilter hanya error tersebut.

## Screenshot

Playwright menghasilkan screenshot full-page untuk semua route pada desktop/mobile, plus screenshot
drawer mobile. Artifacts lokal berada di:

- `web/test-results/phase33-Phase-3-3-browser--3b1b8--overflow-or-runtime-errors-desktop/`
- `web/test-results/phase33-Phase-3-3-browser--3b1b8--overflow-or-runtime-errors-mobile/`
- `web/test-results/phase33-Phase-3-3-browser--7f726-switcher-and-sidebar-drawer-mobile/`

Folder tersebut diabaikan oleh Git dan tidak menjadi bagian commit. Screenshot tidak digunakan
sebagai bukti bahwa aplikasi production siap; mereka hanya membuktikan render preview pada browser
lokal yang dijalankan.

## Bug yang diperbaiki

1. Tabel Matter/Task/Follow-up memiliki internal horizontal overflow pada mobile.
2. Status panjang dapat terpotong pada tabel mobile.
3. Follow-up mobile menampilkan saluran yang tidak diperlukan dan mempersempit area status.

## Pengujian akhir

| Perintah | Hasil |
|---|---|
| `npm run lint` | Lulus |
| `npm run typecheck` | Lulus |
| `npm test` | 21 test lulus |
| `npm run build` | Lulus |
| `npm run test:e2e` | 12 test lulus |
| `git diff --check` | Lulus |

Playwright test dijalankan pada:

- Desktop: `1440x900`
- Mobile: `390x844`

## Blocker yang tersisa

- Gate 0 BFF/database/deployment masih terbuka.
- Integrasi API produksi belum diaktifkan.
- Login/registrasi/OTP/logout tidak diaktifkan.
- Browser test tidak menguji backend staging atau real credentials.
- Screenshot lokal tidak dipush karena merupakan artifact test yang diabaikan.

## Fitur tetap PREVIEW

Workspace, Matter, Task, Follow-up, anggota, profil, dan pengaturan tetap merupakan data preview.
Form preview tidak mengirim atau menyimpan data. Login/register tetap placeholder dan tidak
mengaku melakukan autentikasi.
