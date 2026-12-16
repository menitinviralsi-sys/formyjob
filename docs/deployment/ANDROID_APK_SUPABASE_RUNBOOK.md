# FormyJob — Android APK Supabase Release Runbook

Tanggal: 16 Desember 2026
Status: **prosedur manual; migration, bucket, environment, upload APK, dan unduhan nyata belum diterapkan/diverifikasi di Supabase/Vercel produksi.**

Dokumen ini menjelaskan cara menerapkan skema distribusi APK Android FormyJob dan
mempublikasikan versi baru tanpa mengubah kode website. Jangan membaca, menyalin, atau
mencetak nilai secret/token dari `.env`, `.env.local`, dashboard, atau secret store ke
dalam repository, issue, log, atau chat.

## 1. Arsitektur dan file migration

| Komponen | Nilai |
|---|---|
| Supabase Storage bucket | `android-releases` (public read) |
| Pola path object | `releases/<version_name>/<nama-file>.apk`, misalnya `releases/1.0/FormyJob.apk` |
| Tabel metadata | `public.app_releases` |
| Migration metadata | `supabase/migrations/20261216000001_create_app_releases.sql` |
| Migration Storage | `supabase/migrations/20261216000002_create_android_releases_bucket.sql` |
| Pembaca website | Server-only `web/src/lib/download/android-release.ts` memakai `SUPABASE_URL` + `SUPABASE_ANON_KEY` (anon/publishable, bukan `service_role`) |
| Environment Vercel | `SUPABASE_URL`, `SUPABASE_ANON_KEY` — server-only, **tanpa** prefix `NEXT_PUBLIC_` |

Migration tidak menyentuh tabel aplikasi FormyJob (Alembic backend) atau schema sesi BFF
`web_bff`. Kedua file migration idempotent untuk dijalankan ulang setelah sukses dan harus
diterapkan berurutan dengan role owner/privileged (Supabase SQL Editor atau `psql`).

## 2. Kontrol keamanan yang diterapkan

### Database (`public.app_releases`)

- RLS aktif. Policy `SELECT` untuk `anon`/`authenticated` hanya mengembalikan baris dengan
  `is_active = true` dan `published_at <= now()`.
- `anon`/`authenticated` hanya diberi `SELECT`; semua privilege tulis dicabut. Hanya
  `service_role`/owner yang dapat INSERT/UPDATE/DELETE.
- Unique index mencegah duplikasi `(platform, version_code)`, `(platform, version_name)`,
  dan `(platform, file_path)`.
- Partial unique index `app_releases_one_active_platform_idx` memastikan paling banyak satu
  baris aktif per platform.
- Trigger `app_releases_deactivate_previous_active_trigger` menonaktifkan baris aktif
  sebelumnya secara atomik saat baris baru diaktifkan, sehingga perpindahan rilis aktif
  konsisten.
- Constraint memvalidasi platform `android`, `version_code > 0`, `version_name` 1–64 karakter,
  `file_path` sesuai pola `releases/.../*.apk` tanpa traversal, `file_size` 1 byte–1 GiB,
  `sha256` 64 karakter hex lowercase, `min_sdk` 1–100, dan panjang `release_notes`.

### Storage (`android-releases`)

- Bucket `android-releases` bersifat public untuk unduhan file APK.
- Policy `SELECT` scoped ke `bucket_id = 'android-releases'` untuk `anon`/`authenticated`.
- Policy `RESTRICTIVE` menolak INSERT/UPDATE/DELETE untuk `anon`/`authenticated`, termasuk
  bila project memiliki policy permissive lain yang luas.
- Upload/penghapusan hanya melalui Supabase Dashboard atau proses server/admin dengan
  `service_role`. Jangan pernah menaruh `service_role` di browser, source publik, variabel
  `NEXT_PUBLIC_*`, atau Git. Website tidak menyediakan endpoint upload publik.

## 3. Langkah A — terapkan migration Supabase

1. Pastikan project Supabase target adalah project FormyJob yang disetujui pemilik.
2. Jalankan `supabase/migrations/20261216000001_create_app_releases.sql`, lalu
   `supabase/migrations/20261216000002_create_android_releases_bucket.sql`, melalui Supabase
   SQL Editor (role owner/privileged) atau CLI/`psql` yang terautentikasi. Jangan
   menempelkan connection string atau password ke repository.
3. Verifikasi:

```sql
select table_name, row_security
from information_schema.tables
where table_schema = 'public' and table_name = 'app_releases';

select id, public, file_size_limit, allowed_mime_types
from storage.buckets
where id = 'android-releases';

select policyname, cmd, roles, permissive
from pg_policies
where (schemaname = 'public' and tablename = 'app_releases')
   or (schemaname = 'storage' and tablename = 'objects' and policyname ilike '%Android release%');
```

Hasil yang diharapkan: tabel `app_releases` ada dengan RLS aktif (`row_security = YES`),
bucket `android-releases` ada dengan `public = true`, dan policy baca publik + policy
restrictive penolakan tulis untuk bucket tersebut ada.

## 4. Langkah B — konfigurasi environment server-only

Di Vercel project `formyjob-web` (Production/Preview sesuai kebutuhan), set:

| Nama | Scope | Nilai |
|---|---|---|
| `SUPABASE_URL` | Server-only | `https://<project-ref>.supabase.co` (HTTPS, tanpa path/query/fragment) |
| `SUPABASE_ANON_KEY` | Server-only | Kunci anon/publishable dari secret store pemilik |

Aturan:

- Jangan memakai prefix `NEXT_PUBLIC_`.
- Jangan memakai `service_role` key. Kode menolak key berawalan `sb_secret_` atau JWT dengan
  claim `role: "service_role"`.
- Redeploy website setelah environment diisi. Tanpa kedua variabel (atau bila tidak valid),
  website menampilkan status `Belum tersedia` dan tombol download nonaktif — tidak error
  dan tidak menampilkan data palsu.
- Halaman `/` dan `/download` dirender dinamis (`force-dynamic`) serta membaca metadata
  dengan `cache: "no-store"` sehingga rilis aktif terbaru terbaca tanpa rebuild.

## 5. Langkah C — siapkan APK release bertanda tangan

Jangan mempublikasikan APK debug. Release signing Android masih belum tersedia di
repository ini; selesaikan dulu keystore/`signingConfig` release sesuai persetujuan pemilik
(lihat `docs/web/PHASE_4_3_ANDROID_APK_DOWNLOAD_REPORT.md`).

Setelah APK release bertanda tangan tersedia dan diverifikasi di perangkat/build lokal:

1. Catat `versionCode`, `versionName`, `minSdk`, dan `applicationId` dari APK/build.
2. Hitung ukuran byte dan SHA-256 lowercase:

```powershell
$apk = "FormyJob.apk"
(Get-Item $apk).Length
(Get-FileHash $apk -Algorithm SHA256).Hash.ToLowerInvariant()
```

3. Verifikasi signature dan metadata APK dengan alat Android yang sesuai (`apksigner verify`,
   `aapt dump badging`, atau `apkanalyzer`) sebelum upload.
4. Tentukan path object mengikuti pola `releases/<version_name>/FormyJob.apk`, misalnya
   `releases/1.0/FormyJob.apk`. Versi baru wajib memakai path dan `version_code`/
   `version_name` baru.

## 6. Langkah D — upload APK ke Supabase Storage

Upload melalui Supabase Dashboard (Storage → bucket `android-releases`) atau proses
server/admin yang aman dengan service role di secret store:

- Buat folder `releases/<version_name>/`.
- Upload `FormyJob.apk` ke path tersebut dengan content-type
  `application/vnd.android.package-archive` atau `application/octet-stream`.
- Jangan memberi akses upload ke pengunjung anonim atau memakai endpoint publik tanpa
  autentikasi administrator.
- Jangan menghapus rilis lama secara otomatis.

## 7. Langkah E — verifikasi file yang terunggah

Sebelum memasukkan metadata, unduh file dari URL publik:

```text
<SUPABASE_URL>/storage/v1/object/public/android-releases/releases/<version_name>/FormyJob.apk
```

Verifikasi HTTP 200, ukuran byte sama dengan file lokal, SHA-256 sama, signature/package ID
valid, dan APK dapat diinstal di perangkat Android yang didukung (`minSdk`). Jika salah satu
gagal, jangan publikasikan metadata; hapus/perbaiki object melalui proses admin.

## 8. Langkah F — publikasikan metadata rilis aktif

Jalankan SQL berikut melalui role admin/owner atau `service_role` (bukan dari browser)
setelah upload dan verifikasi Langkah E selesai:

```sql
insert into public.app_releases (
  platform,
  version_code,
  version_name,
  file_path,
  file_size,
  sha256,
  min_sdk,
  release_notes,
  is_active,
  published_at
) values (
  'android',
  1,
  '1.0',
  'releases/1.0/FormyJob.apk',
  <UKURAN_BYTE>,
  '<SHA256_LOWERCASE_64_HEX>',
  24,
  'Rilis pertama FormyJob untuk Android.',
  true,
  now()
);
```

Catatan:

- Ganti placeholder dengan nilai hasil verifikasi; jangan mengarang versi/ukuran/hash.
- Trigger menonaktifkan baris aktif lama secara atomik. Rilis lama tetap tersimpan di tabel
  dan bucket, tidak dihapus otomatis.
- `published_at` tidak boleh di masa depan bila ingin langsung tampil (`published_at <= now()`).
- Duplikasi `version_code`, `version_name`, atau `file_path` ditolak unique index.
- Jika ingin menyiapkan metadata nonaktif dulu: masukkan dengan `is_active = false`, lalu
  aktifkan pada transaksi terpisah setelah siap dengan
  `update public.app_releases set is_active = true where platform = 'android' and version_name = '<versi>';`

### Rollback / menonaktifkan rilis

```sql
-- Aktifkan kembali rilis lama (trigger menonaktifkan rilis yang sedang aktif):
update public.app_releases
set is_active = true
where platform = 'android' and version_name = '<versi-lama>';

-- Atau nonaktifkan semua rilis aktif sehingga website menampilkan Belum tersedia:
update public.app_releases
set is_active = false
where platform = 'android' and is_active = true;
```

File rilis lama tetap berada di Storage dan metadata lama tidak perlu dihapus. Jika suatu
saat perlu menghapus file lama, lakukan keputusan retensi terpisah oleh pemilik setelah
memastikan tidak ada metadata yang masih menunjuk ke file tersebut.

## 9. Langkah G — verifikasi end-to-end

1. **Akses anon metadata (hanya rilis aktif):**

```powershell
$headers = @{
  apikey = $env:SUPABASE_ANON_KEY
  Authorization = "Bearer $env:SUPABASE_ANON_KEY"
}
Invoke-RestMethod -Headers $headers `
  "$($env:SUPABASE_URL)/rest/v1/app_releases?select=version_code,version_name,file_path,file_size,sha256,min_sdk,is_active,published_at&limit=5"
```

Hasil harus hanya memuat satu baris aktif yang sudah terpublikasi; baris nonaktif tidak
boleh terlihat oleh anon key.

2. **Website:** buka `https://formyjob.my.id/download` dan homepage; pastikan status
   `Tersedia`, versi, ukuran file, tanggal rilis, tautan unduhan publik Supabase Storage
   yang benar, tombol `Download APK Terbaru` berupa anchor aktif, tanpa `localhost`.
3. **Unduhan nyata:** klik tombol, verifikasi HTTP 200, ukuran, SHA-256, signature, package
   ID `id.mfahmifauzy.formyjob`, dan instalasi di perangkat Android.
4. **Uji negatif keamanan:** dengan anon key, coba INSERT/UPDATE/DELETE ke
   `public.app_releases` dan upload/hapus object di bucket `android-releases`; semuanya harus
   ditolak. Pastikan tidak ada `SUPABASE_SERVICE_ROLE_KEY`/service role di environment
   website atau bundle browser.
5. **Versi baru:** ulangi Langkah C–F dengan path/versi baru, lalu verifikasi website
   otomatis menampilkan versi baru tanpa perubahan kode atau rebuild jika memakai dynamic
   rendering server dan env sudah terpasang.

## 10. Status yang masih memerlukan tindakan manual pemilik

- Menerapkan kedua migration di Supabase project FormyJob.
- Menyediakan `SUPABASE_URL` dan `SUPABASE_ANON_KEY` (anon/publishable, bukan service_role)
  di Vercel server-only lalu redeploy.
- Menyediakan release signing Android, membangun APK release bertanda tangan, dan
  memverifikasi signature/package/versi.
- Mengunggah APK ke bucket `android-releases`, memverifikasi SHA-256/ukuran/unduhan, lalu
  memasukkan metadata rilis aktif ke `public.app_releases`.
- Memverifikasi unduhan dan instalasi nyata di perangkat Android serta audit policy
  Storage/RLS pada project nyata.

Sampai seluruh langkah tersebut selesai dan diverifikasi, website dengan benar menampilkan
status `Belum tersedia` dan tidak mengklaim APK sudah dapat diunduh.
