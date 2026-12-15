# FormyJob Web — Phase 3.2 Accelerated Application Foundation

Tanggal: 15 Desember 2026

## Status

Phase 3.2 menyiapkan fondasi aplikasi web yang dapat dinavigasi tanpa mengaktifkan autentikasi
BFF atau menghubungkan data produksi. Seluruh data halaman adalah data demonstrasi yang dipisahkan
dari service API dan diberi label `PREVIEW`.

Gate 0 belum ditutup. Tidak ada login, registrasi, OTP, logout, session cookie, atau Route Handler
autentikasi yang ditambahkan pada fase ini.

## Halaman yang selesai

| Route | Status | Isi |
|---|---|---|
| `/workspaces` | Selesai preview | Daftar workspace demonstrasi dan pemilih workspace |
| `/w/[workspaceId]/dashboard` | Selesai preview | Ringkasan pekerjaan, tugas, tindak lanjut, anggota, dan aksi navigasi |
| `/w/[workspaceId]/matters` | Selesai preview | Daftar pekerjaan dengan pencarian dan detail link |
| `/w/[workspaceId]/matters/new` | Selesai preview | Form pembuatan pekerjaan; submit hanya menampilkan konfirmasi pratinjau |
| `/w/[workspaceId]/matters/[matterId]` | Selesai preview | Detail pekerjaan dan link ke tugas/tindak lanjut |
| `/w/[workspaceId]/tasks` | Selesai preview | Daftar tugas dengan pencarian |
| `/w/[workspaceId]/tasks/new` | Selesai preview | Form pembuatan tugas; submit hanya menampilkan konfirmasi pratinjau |
| `/w/[workspaceId]/tasks/[taskId]` | Selesai preview | Detail tugas dan link pekerjaan terkait |
| `/w/[workspaceId]/follow-ups` | Selesai preview | Daftar tindak lanjut dengan pencarian |
| `/w/[workspaceId]/follow-ups/[followUpId]` | Selesai preview | Detail tindak lanjut dan link pekerjaan terkait |
| `/w/[workspaceId]/members` | Selesai preview | Daftar anggota, peran, posisi, dan status |
| `/w/[workspaceId]/profile` | Selesai preview | Form profil dengan nilai awal demonstrasi |
| `/w/[workspaceId]/settings` | Selesai preview | Preferensi dasar demonstrasi |

Halaman publik `/`, `/login`, dan `/register` tetap tersedia. Halaman login/register tetap
placeholder dan tidak memproses autentikasi.

## Navigasi dan UX

- Sidebar desktop dan drawer mobile kini menghubungkan Dashboard, Pekerjaan, Tindak Lanjut,
  Tugas, Anggota, Workspace, Profil, dan Pengaturan.
- Workspace switcher tersedia melalui `/workspaces` dan tautan "Ganti workspace".
- Breadcrumb/topbar menunjukkan label halaman berdasarkan route.
- Sidebar dan topbar menandai mode preview agar tidak tampak sebagai sesi produksi.
- Loading state tersedia pada segment workspace dan route workspace list.
- Error state tersedia pada segment workspace.
- Not-found state tersedia untuk workspace/item preview yang tidak dikenal.
- Empty state tersedia pada tabel preview ketika pencarian tidak menghasilkan baris.
- Form pembuatan dan pengaturan tidak mengirim data atau menampilkan keberhasilan penyimpanan.

## Pemisahan data preview

Data demonstrasi dipisahkan dari repository:

- `web/src/lib/preview/types.ts`: tipe data preview.
- `web/src/lib/preview/data.ts`: data demonstrasi yang jelas bukan data produksi.
- `web/src/lib/preview/repository.ts`: repository in-memory untuk membaca data preview.
- `web/src/lib/preview/repository.test.ts`: test repository.

Service API existing `web/src/lib/api/client.ts` tidak diubah dan tidak dipanggil oleh halaman
preview. Tidak ada fallback memory untuk session store atau autentikasi.

## Integrasi API yang benar-benar berfungsi

Tidak ada integrasi API produk yang diaktifkan pada Phase 3.2.

Alasan:

- Gate 0 belum ditutup.
- Session infrastructure belum memiliki deployment/role/database verification.
- Autentikasi BFF belum boleh diaktifkan.
- Backend FastAPI contract telah diverifikasi dari source, tetapi deployment staging/production
  belum terbukti.

Halaman preview tidak mengklaim bahwa endpoint FastAPI telah dipanggil.

## Fitur belum selesai / backlog

- Integrasi API nyata untuk workspace, matter, task, follow-up, dan member.
- Penyimpanan pembuatan Matter/Task; saat ini hanya form preview.
- Filter lanjutan, pagination, sorting server, dan bulk action.
- Detail anggota workspace yang terpisah.
- Perubahan profil/pengaturan yang tersimpan.
- Dashboard agregat dari API backend.
- Authentication, session cookie, refresh, logout, dan route protection.
- E2E browser automation dan visual responsive verification.

## Verifikasi yang dijalankan

### Perintah yang berhasil

| Perintah | Hasil |
|---|---|
| `npm run lint` | Lulus |
| `npm run typecheck` | Lulus |
| `npm test` | 21 test lulus |
| `npm run build` | Lulus |
| `git diff --check` | Lulus |

Production build menghasilkan route:

- `/workspaces`
- `/w/[workspaceId]/dashboard`
- `/w/[workspaceId]/matters`
- `/w/[workspaceId]/matters/new`
- `/w/[workspaceId]/matters/[matterId]`
- `/w/[workspaceId]/tasks`
- `/w/[workspaceId]/tasks/new`
- `/w/[workspaceId]/tasks/[taskId]`
- `/w/[workspaceId]/follow-ups`
- `/w/[workspaceId]/follow-ups/[followUpId]`
- `/w/[workspaceId]/members`
- `/w/[workspaceId]/profile`
- `/w/[workspaceId]/settings`

### Smoke test lokal

Server development lokal pada port 3100 digunakan untuk memeriksa route. Semua route utama
dikembalikan dengan HTTP `200`. Route detail unknown menghasilkan state not-found. Browser
automation tidak tersedia di environment saat pemeriksaan, sehingga pemeriksaan desktop/mobile
visual dan console/failed network tidak dilakukan melalui browser.

## Blocker manual

- Gate 0 database, role, TLS/CA, pooler, dan migration staging belum diverifikasi.
- Cloudflare/Render origin protection dan direct-origin bypass belum dibuktikan.
- Trusted proxy/IP FastAPI belum diverifikasi.
- TTL refresh backend deployment aktual belum dibuktikan.
- Browser tooling untuk visual responsive/E2E belum tersedia pada environment ini.

## Menjalankan web lokal

```powershell
cd web
npm install
copy .env.example .env.local
npm run dev
```

Buka `http://localhost:3000`. Untuk preview port 3100:

```powershell
npm run dev -- --hostname 0.0.0.0 --port 3100
```

Untuk production build:

```powershell
npm run build
npm start
```
