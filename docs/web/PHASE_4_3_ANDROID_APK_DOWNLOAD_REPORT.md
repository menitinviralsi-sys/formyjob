# FormyJob Web — Phase 4.3: Public Android APK Download

Tanggal: 16 Desember 2026
Repository: `C:\Project\FormyJob-Recovery`
Branch/baseline: `main` pada `b574fa2bb9dd2e431e93e4218e07b4312d6259dd` (`docs(web): plan phase 4.2a P0 remediation`)
Status: **UI website selesai dan terverifikasi lokal; publikasi APK release dan GitHub Release menunggu release signing/first release.**

> Tidak ada database, Supabase, Render, Cloudflare, DNS, BFF, autentikasi, package ID,
> workflow Android, atau secret yang diubah/dibaca. Perubahan worktree pre-existing
> (`backend/*`, `docs/deployment/ENVIRONMENT_VARIABLES.md`, `docs/reports/R05E_*`)
> tidak disentuh dan tidak di-stage.

## 1. Ringkasan

- Phase A audit membuktikan dari source bahwa build type `release` Android belum memiliki
  `signingConfig`/`signingConfigs` dan tidak ada keystore di repository.
- Workflow yang ada (`.github/workflows/android-apk.yml`) hanya menjalankan unit test debug
  dan mengunggah artifact APK debug; workflow tersebut **tidak** menerbitkan GitHub Release.
- GitHub Releases repository saat audit kosong dan URL permanen
  `https://github.com/menitinviralsi-sys/formyjob/releases/latest/download/FormyJob.apk`
  mengembalikan `404`.
- Phase C (publikasi release otomatis) **tidak dijalankan** karena release signing belum
  tersedia. Tidak ada workflow rilis palsu, tidak ada signing key baru, dan APK debug tidak
  diterbitkan sebagai release.
- Phase B (UI website) selesai: tombol utama `Download APK Terbaru` di homepage dan halaman
  publik `/download`, keduanya berupa anchor nyata ke URL permanen GitHub Releases, dengan
  status publik ditandai **Menunggu release pertama**.
- Phase D verifikasi lokal lulus: lint, typecheck, 100 unit test, production build, dan
  Playwright E2E 32/32 (desktop + mobile).

## 2. Phase A — Android release readiness audit (source verified)

| Item | Temuan | Sumber |
|---|---|---|
| Package ID / namespace | `id.mfahmifauzy.formyjob` | `android/app/build.gradle.kts` |
| `versionCode` / `versionName` | `1` / `"1.0"` (nilai source; tidak ditampilkan di website) | `android/app/build.gradle.kts` |
| SDK | `compileSdk = 37`, `targetSdk = 37`, `minSdk = 24` (Android 7.0 / API level 24) | `android/app/build.gradle.kts` |
| Java / toolchain | Source/target Java 11; AGP `9.4.1`; Gradle wrapper `9.6.0`; CI memakai JDK 24 | `android/app/build.gradle.kts`, `android/build.gradle.kts`, `android/gradle/wrapper/gradle-wrapper.properties`, `.github/workflows/android-apk.yml` |
| Build types | `debug`, `release`, `syncRuntimeHarness` | `android/app/build.gradle.kts` |
| Release signing | **Tidak tersedia.** `release` tidak memiliki `signingConfig`/`signingConfigs`; tidak ditemukan file keystore/JKS/p12/pfx/key di repository. `syncRuntimeHarness` dan build debug memakai debug signing, bukan untuk release publik. | `android/app/build.gradle.kts`, `.gitignore` |
| Release API base URL | `preReleaseBuild` mewajibkan `TUNTAS_PRODUCTION_API_BASE_URL` tidak kosong dan build gagal jika tidak HTTPS. Nilai production belum diverifikasi. | `android/app/build.gradle.kts` |
| Workflow Android yang ada | `.github/workflows/android-apk.yml` menjalankan `testDebugUnitTest assembleDebug --no-daemon --console=plain -PtuntasStagingBuild=true` dan mengunggah artifact debug `android/app/build/outputs/apk/debug/app-debug.apk`. Tidak ada trigger tag, tidak ada GitHub Release, tidak ada signing release. Workflow dipertahankan tanpa perubahan. | `.github/workflows/android-apk.yml` |
| Workflow GitHub Release | Tidak ada workflow release/upload asset `FormyJob.apk`. | Pemeriksaan `.github/workflows/` dan `git grep` |
| GitHub Releases | API GitHub Releases mengembalikan tidak ada release; asset `FormyJob.apk` belum ada. URL permanent `latest/download/FormyJob.apk` mengembalikan `404` saat audit. | Pemeriksaan read-only GitHub API/HTTP |
| Secret/keystore | Tidak ada nilai secret, password, token, atau isi `.env.local` yang dibaca/dicetak. | Aturan keamanan fase |

## 3. Status release signing dan publikasi

Status: **BELUM SIAP PUBLIKASI — menunggu release signing dan release pertama.**

Tindakan yang sengaja **tidak** dilakukan:

- Tidak membuat release signing key atau keystore.
- Tidak memakai debug signing untuk release publik.
- Tidak mencetak atau menyalin secret/credential.
- Tidak membuat workflow yang berpura-pura menghasilkan/mengunggah APK production.
- Tidak menerbitkan APK debug sebagai GitHub Release.
- Tidak mengubah package ID, fitur Android, atau workflow Android yang sudah ada.

### Nama secret yang dibutuhkan (hanya nama; belum di-provision, tanpa nilai)

Usulan nama secret untuk GitHub Actions/repository secret store setelah approval Phase C:

| Nama | Jenis | Keterangan |
|---|---|---|
| `ANDROID_KEYSTORE_BASE64` | Secret | Keystore release yang di-encode base64; nilai hanya di secret store, bukan di repository. |
| `ANDROID_KEYSTORE_PASSWORD` | Secret | Password keystore release. |
| `ANDROID_KEY_ALIAS` | Secret/config | Alias key release. |
| `ANDROID_KEY_PASSWORD` | Secret | Password key release. |
| `TUNTAS_PRODUCTION_API_BASE_URL` | Environment/secret | Base URL API production HTTPS untuk build `release`; sudah diwajibkan oleh task `preReleaseBuild`. |

Catatan: konfigurasi Gradle saat ini belum membaca secret signing tersebut karena
`signingConfigs`/`signingConfig` release belum ditambahkan. Nama di atas adalah kebutuhan
yang harus di-provision pemilik dan di-wire pada implementasi Phase C yang disetujui
terpisah.

### Nama asset dan URL tetap

- Asset name yang wajib dipakai saat release diterbitkan: `FormyJob.apk`
- URL permanen website:
  `https://github.com/menitinviralsi-sys/formyjob/releases/latest/download/FormyJob.apk`

## 4. Phase B — Website download UI

Implementasi tidak bergantung pada BFF, login, database, atau backend API. Route `/download`
adalah halaman statis Next.js.

### Homepage (`/`)

- Tombol utama `Download APK Terbaru` berupa anchor nyata (`<a>`) menuju URL permanen
  GitHub Releases, bukan tombol dekoratif.
- Tombol/link `Informasi unduhan` menuju `/download`.
- Status rilis Android ditandai `menunggu release pertama`; tombol `Masuk`/`Daftar` preview
  tetap tersedia dan tidak mengubah perilaku autentikasi.
- Metadata homepage tetap canonical `/` dan tidak memuat localhost/loopback.

### Halaman `/download`

Konten yang ditampilkan:

- Nama aplikasi: `FormyJob`; platform: `Android`; format: `APK`.
- Persyaratan minimum: `Android 7.0 (API level 24)` berdasarkan `minSdk = 24`, dengan
  catatan tidak menjamin kompatibilitas perangkat tertentu.
- Status publik: alert `Publikasi APK release menunggu release pertama`, chip
  `Menunggu release pertama`, dan penjelasan bahwa release signing belum tersedia.
- Tidak menampilkan nomor versi, ukuran APK, tanggal rilis, atau klaim kompatibilitas
  perangkat karena belum ada release terverifikasi.
- Cara instalasi (langkah unduh, izin sumber, buka `FormyJob.apk`, pilih Instal).
- Peringatan bahwa Android mungkin meminta izin instalasi aplikasi dari sumber ini
  (browser/pengelola file), dengan arahan keamanan.
- Tautan unduhan permanen ditampilkan dan dua tombol `Download APK Terbaru` berupa anchor
  nyata dengan `href` URL permanen.
- Metadata SEO: title, description, canonical `https://formyjob.my.id/download`,
  Open Graph/Twitter title/description/image, favicon dari root layout.
- Tidak memerlukan akun/login FormyJob; responsif desktop dan mobile mengikuti tema MUI
  FormyJob.

## 5. File yang dibuat/diubah

Dibuat:

- `web/src/lib/download/android-apk.ts` — konstanta URL permanen, asset name, minSdk/
  persyaratan minimum, status rilis pending.
- `web/src/components/download/DownloadApkButton.tsx` — tombol anchor real ke URL permanen.
- `web/src/app/download/page.tsx` — halaman `/download` beserta metadata SEO.
- `web/src/lib/download/android-apk.test.ts` — unit test konstanta download.
- `web/e2e/phase43-download.spec.ts` — E2E homepage, `/download`, tautan, status, konten
  wajib, dan overflow desktop/mobile.
- `docs/web/PHASE_4_3_ANDROID_APK_DOWNLOAD_REPORT.md` — laporan ini.

Diubah:

- `web/src/app/page.tsx` — tombol utama `Download APK Terbaru`, link `Informasi unduhan`,
  status menunggu release pertama; tombol Masuk/Daftar tetap ada.
- `web/e2e/phase41a-hardening.spec.ts` — menambahkan `/download` ke cakupan metadata
  production-safe/canonical dan security headers.
- `web/README.md` — route dan dokumentasi fitur download.
- `android/README.md` — catatan release signing readiness dan tautan ke laporan fase ini.

Tidak diubah: database, Supabase, Render, Cloudflare, DNS, BFF, route autentikasi,
package ID, fitur Android, `.github/workflows/android-apk.yml`, perubahan backend/R05E.

## 6. Phase D — Verification

Semua perintah dijalankan dari `web/` pada production build lokal:

| Pemeriksaan | Perintah | Hasil |
|---|---|---|
| Unit tests | `npm test` | **13 file, 100 test lulus** (termasuk `android-apk.test.ts`). |
| ESLint | `npm run lint` | **Lulus**, tanpa error. |
| TypeScript typecheck | `npm run typecheck` | **Lulus**, tanpa error. |
| Production build | `npm run build` | **Lulus**; `/` dan `/download` ter-prerender statis. |
| Playwright E2E | `npm run test:e2e` | **32/32 lulus**: desktop dan mobile, termasuk `phase43-download.spec.ts` dan metadata `/download` di `phase41a-hardening.spec.ts`. |
| Metadata production-safe | E2E `phase41a-hardening.spec.ts` | Title, description, canonical `/download`, OG/Twitter image, favicon bebas `localhost`/`127.0.0.1`; security headers tetap. |
| Target unduhan | Unit test + E2E | Semua tombol unduh memiliki `href` tepat `https://github.com/menitinviralsi-sys/formyjob/releases/latest/download/FormyJob.apk`. |
| Responsif | E2E desktop/mobile | Tidak ada horizontal overflow; tombol dan URL panjang terbaca. |

Verifikasi yang **belum dapat dijalankan** (karena belum ada APK release):

- Verifikasi signature APK release, package ID APK, versionName/versionCode APK,
  keberadaan asset `FormyJob.apk`, uji unduh, dan instalasi di perangkat Android.

Status link eksternal saat audit: **404** karena GitHub Releases masih kosong. Website
menyatakan status ini secara eksplisit dan tidak mengklaim APK sudah dapat diunduh.

## 7. Manual actions yang masih dibutuhkan

1. **Owner approval**: setujui implementasi release signing dan workflow publikasi Phase C
   pada fase terpisah. Jangan gunakan debug signing untuk release publik.
2. **Keystore release**: pemilik membuat/menyediakan keystore release di luar repository
   (tidak commit; `*.jks`, `*.keystore`, dan sejenisnya sudah di-ignore), lalu menyimpan
   nilainya sebagai secret terenkripsi dengan nama yang disetujui (`ANDROID_KEYSTORE_BASE64`,
   `ANDROID_KEYSTORE_PASSWORD`, `ANDROID_KEY_ALIAS`, `ANDROID_KEY_PASSWORD`).
3. **Konfigurasi release**: sediakan `TUNTAS_PRODUCTION_API_BASE_URL` HTTPS production,
   tambahkan `signingConfigs`/`signingConfig` release dan workflow tag-driven yang
   menghasilkan APK release, menjalankan unit test/verifikasi build, memverifikasi
   signature, package ID, version, dan mengunggah asset dengan nama tepat `FormyJob.apk`
   tanpa mengganti release lama secara otomatis.
4. **Release pertama**: buat GitHub Release dari tag yang disetujui dan unggah
   `FormyJob.apk`; jangan menerbitkan APK debug.
5. **Verifikasi pasca-release**: pastikan URL permanen mengembalikan `200`, unduh APK, lalu
   verifikasi signature, package ID `id.mfahmifauzy.formyjob`, version, dan instalasi di
   perangkat Android.
6. **Update website setelah release terverifikasi**: ubah status `Menunggu release pertama`
   pada konstanta/halaman terkait, redeploy website, lalu verifikasi production
   `https://formyjob.my.id/` dan `https://formyjob.my.id/download` (tanpa localhost,
   canonical benar, tombol mengunduh APK).
7. **Deploy production**: perubahan website fase ini baru diverifikasi lokal; deploy build
   dari commit Phase 4.3 ke Vercel dan lakukan verifikasi runtime production.
