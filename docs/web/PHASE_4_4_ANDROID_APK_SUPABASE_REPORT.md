# FormyJob Web — Phase 4.4: Android APK Distribution through Supabase

Tanggal: 16 Desember 2026
Repository: `C:\Project\FormyJob-Recovery`
Branch/baseline: `main` pada `b996a50e97123c90845a74a5ddb47bac2bf796db` (`feat(web): add latest Android APK download`)
Status: **implementasi source dan verifikasi lokal selesai; migration, bucket, environment Vercel, upload APK release bertanda tangan, dan unduhan nyata di produksi belum diterapkan/diverifikasi.**

> Tidak ada nilai `.env`/`.env.local`/secret yang dibaca atau dicetak. Perubahan worktree
> pre-existing (`backend/*`, `docs/deployment/ENVIRONMENT_VARIABLES.md`, `docs/reports/R05E_*`)
> tidak disentuh dan tidak di-stage. Tidak ada perubahan kontrak `/api/v1`, autentikasi
> backend, BFF/session, database aplikasi FormyJob, DNS, Cloudflare, Resend, atau Render.

## 1. Audit kondisi awal

- Implementasi download Phase 4.3 terpusat di `web/src/lib/download/android-apk.ts` dan
  `web/src/components/download/DownloadApkButton.tsx`, memakai URL GitHub Releases
  `https://github.com/menitinviralsi-sys/formyjob/releases/latest/download/FormyJob.apk`
  dan status statis `Menunggu release pertama`.
- Tidak ada integrasi Supabase Storage/JS, bucket `android-releases`, atau tabel
  `app_releases` di source `web/`. Yang ada hanya skema sesi BFF (`web/db/*`) dan script
  backup/restore Supabase di `.github/workflows`/`scripts/backup` — tidak diubah.
- `web/package.json` belum memiliki `@supabase/supabase-js`; implementasi memakai `fetch`
  server-only + validasi `zod` yang sudah tersedia sehingga tidak menambah dependency.
- Database/Supabase project tidak dapat diverifikasi dari lingkungan ini karena tidak ada
  akses/credential; seluruh migration dan konfigurasi baru berstatus belum diterapkan.

## 2. File yang dibuat dan diubah

Dibuat:

- `supabase/migrations/20261216000001_create_app_releases.sql` — tabel
  `public.app_releases`, constraint/unique index, partial unique index satu rilis aktif,
  trigger perpindahan rilis aktif atomik, RLS + policy baca publik terbatas, dan grant
  least-privilege.
- `supabase/migrations/20261216000002_create_android_releases_bucket.sql` — bucket
  `android-releases` (public read), policy `SELECT` objek, dan policy `RESTRICTIVE`
  penolakan INSERT/UPDATE/DELETE untuk `anon`/`authenticated`.
- `web/src/lib/download/android-release.ts` — pembaca metadata Supabase server-only,
  parsing env `SUPABASE_URL`/`SUPABASE_ANON_KEY`, validasi zod (UUID, platform, versi,
  path/URL, ukuran, SHA-256, `min_sdk`, `is_active`, timestamp), query rilis aktif
  terpublikasi, timeout, dan state eksplisit `available`/`unavailable`/`error`.
- `web/src/lib/download/android-release.test.ts` — unit test rilis tersedia, belum
  tersedia, gagal fetch/HTTP/JSON/schema, konfigurasi tidak ada/invalid/service-role-like,
  path traversal, SHA-256/ukuran/status/tanggal tidak valid, dan validasi URL unduhan.
- `web/e2e/phase43-download.spec.ts` — diperbarui untuk state Supabase lokal tanpa rilis
  aktif (tombol nonaktif, status `Belum tersedia`, tidak ada tautan GitHub/palsu).
- `docs/deployment/ANDROID_APK_SUPABASE_RUNBOOK.md` — prosedur migration, konfigurasi
  environment, upload APK, publikasi metadata, verifikasi, rollback, dan uji keamanan.
- `docs/web/PHASE_4_4_ANDROID_APK_SUPABASE_REPORT.md` — laporan ini.

Diubah:

- `web/src/lib/download/android-apk.ts` — hapus URL GitHub Releases; tambah konstanta
  bucket/pola path/status dan helper format ukuran, tanggal WIB, serta label status.
- `web/src/lib/download/android-apk.test.ts` — test konstanta, pola path aman, format
  ukuran/tanggal, dan label status.
- `web/src/components/download/DownloadApkButton.tsx` — tombol tetap berlabel
  `Download APK Terbaru`; anchor nyata hanya bila URL rilis valid tersedia, selain itu
  tombol disabled (bukan placeholder/URL eksternal).
- `web/src/app/page.tsx` — homepage dinamis (`force-dynamic`) membaca metadata rilis
  Supabase; menampilkan status/versi/ukuran/tanggal bila tersedia; tombol `Informasi
  unduhan`, `Masuk`, `Daftar`, dan metadata tetap.
- `web/src/app/download/page.tsx` — halaman `/download` dinamis dengan tombol utama,
  chip status, kartu `Informasi rilis Android` (status, versi, ukuran, tanggal), kartu
  `Informasi aplikasi`, tautan unduhan resmi hanya saat rilis tersedia, langkah instalasi,
  peringatan izin, dan state `Belum tersedia` tanpa data palsu; metadata SEO/canonical tetap.
- `web/.env.example` — dokumentasi nama variabel server-only `SUPABASE_URL` dan
  `SUPABASE_ANON_KEY` (commented placeholder, tanpa nilai nyata).
- `web/README.md`, `android/README.md` — dokumentasi arsitektur dan tautan runbook/laporan.
- `.gitignore` — pengecualian agar `supabase/migrations/**/*.sql` dapat di-track tanpa
  melonggarkan ignore dump `*.sql` lainnya.

## 3. Migration dan konfigurasi Supabase yang dibutuhkan

Urutan penerapan manual oleh pemilik di Supabase project FormyJob:

1. `20261216000001_create_app_releases.sql` — membuat `public.app_releases` dengan kolom
   `id`, `platform`, `version_code`, `version_name`, `file_path`, `file_size`, `sha256`,
   `min_sdk`, `release_notes`, `is_active`, `published_at`, `created_at`.
2. `20261216000002_create_android_releases_bucket.sql` — membuat bucket `android-releases`
   dan policy Storage.

Kontrol integritas/keamanan:

- Unique index `(platform, version_code)`, `(platform, version_name)`,
  `(platform, file_path)` mencegah duplikasi versi/file.
- Partial unique index `(platform) WHERE is_active = true` memastikan satu rilis aktif
  per platform Android.
- Trigger `BEFORE INSERT OR UPDATE` menonaktifkan rilis aktif lama secara atomik ketika
  rilis baru diaktifkan; rilis lama tetap tersimpan (tidak dihapus otomatis).
- Check constraint memvalidasi platform `android`, versi, path `releases/<versi>/*.apk`
  tanpa traversal, ukuran 1 byte–1 GiB, SHA-256 hex lowercase 64 karakter, `min_sdk`,
  dan `release_notes`.
- RLS `public.app_releases`: `anon`/`authenticated` hanya `SELECT` baris aktif dengan
  `published_at <= now()`; privilege tulis dicabut; `service_role`/owner mengelola data.
- Storage: public read bucket untuk unduhan; `anon`/`authenticated` tidak dapat
  upload/update/delete karena restrictive deny policies; tidak ada endpoint upload publik
  dan tidak ada `service_role` di website/browser/`NEXT_PUBLIC_*`.

Environment Vercel server-only yang dibutuhkan (nilai diisi pemilik dari secret store):

- `SUPABASE_URL` — `https://<project-ref>.supabase.co`
- `SUPABASE_ANON_KEY` — anon/publishable key yang dibatasi RLS (kode menolak key
  `sb_secret_` atau JWT `role: "service_role"`)

## 4. Perilaku website

- Sumber tautan download hanya metadata `public.app_releases` aktif terpublikasi dari
  Supabase; URL file dihasilkan dari `SUPABASE_URL` + bucket `android-releases` +
  `file_path` yang sudah divalidasi pola aman (bukan URL dari input bebas).
- Metadata yang ditampilkan hanya jika tervalidasi: versi (`version_name`/`version_code`),
  ukuran file terformat, tanggal rilis (WIB), status `Tersedia`; catatan rilis jika ada.
- Bila tidak ada rilis aktif, konfigurasi belum tersedia, atau fetch metadata gagal:
  status `Belum tersedia`, tombol `Download APK Terbaru` disabled, tidak ada tautan
  unduhan/GitHub, dan tidak ada versi/ukuran/tanggal palsu. Error fetch tidak membocorkan
  key/URL ke halaman atau log.
- `/` dan `/download` memakai `export const dynamic = "force-dynamic"` dan fetch
  `cache: "no-store"` sehingga publikasi versi baru di Supabase terbaca tanpa mengubah
  kode/rebuild, selama environment server sudah terpasang.
- Metadata SEO production-safe, canonical, security headers, dan desain FormyJob tetap;
  `/download` dan homepage tetap tidak memerlukan login/BFF/backend API.

## 5. Hasil pengujian lokal

Dijalankan dari `web/` pada production build lokal:

| Pemeriksaan | Perintah | Hasil |
|---|---|---|
| ESLint | `npm run lint` | Lulus, tanpa error. |
| TypeScript | `npm run typecheck` | Lulus, tanpa error. |
| Unit test | `npm test` | **14 file, 142 test lulus** (termasuk `android-release.test.ts` dan `android-apk.test.ts`). |
| Production build | `npm run build` | Lulus; `/` dan `/download` terdaftar dinamis (`ƒ`), route lain tidak berubah. |
| E2E | `npm run test:e2e` | **32/32 lulus** desktop + mobile, termasuk metadata production-safe `/download` dan state `Belum tersedia` tanpa tautan GitHub. |

Bukti unit test mencakup tiga kondisi wajib: rilis tersedia (metadata valid + URL
Supabase Storage terbentuk), belum tersedia (array kosong/env belum diset), dan gagal
mengambil metadata (network error, HTTP non-200, JSON/schema invalid, metadata/status/
SHA-256/ukuran/path tidak valid, kunci service-role-like ditolak).

## 6. Yang belum terverifikasi / memerlukan tindakan manual pemilik

Belum dapat dijalankan/diverifikasi dari repository ini:

- Penerapan kedua migration ke Supabase project nyata (tabel, bucket, policy, trigger,
  RLS) dan audit policy aktual project.
- Pengisian `SUPABASE_URL`/`SUPABASE_ANON_KEY` di Vercel server-only dan redeploy.
- Release signing Android, build APK release bertanda tangan, verifikasi signature/package/
  versi, upload ke bucket, verifikasi SHA-256/ukuran, publikasi metadata aktif, uji unduh
  HTTP 200, dan instalasi nyata di perangkat Android.
- Verifikasi runtime production `https://formyjob.my.id/` dan `/download` setelah deploy.
- Uji negatif anon INSERT/UPDATE/DELETE pada database dan Storage di project nyata.

Sampai langkah-langkah di `docs/deployment/ANDROID_APK_SUPABASE_RUNBOOK.md` dijalankan
dan diverifikasi, integrasi produksi tidak diklaim berhasil dan website dengan benar
menampilkan `Belum tersedia`.
