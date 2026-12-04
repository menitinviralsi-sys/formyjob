# Panduan Instalasi Demo Fisik TUNTAS

Panduan ini untuk APK normal Java/XML `id.mfahmifauzy.tuntas` pada TECNO KM7 Android 15.
Jangan gunakan APK `syncRuntimeHarness`, ADB install, emulator, atau instrumentation.

## Status saat panduan diperbarui

- APK debug berhasil dibangun dengan konfigurasi API LAN laptop yang terdeteksi.
- PostgreSQL Windows service hidup dan listen di port 5432, tetapi autentikasi ke database
  `tuntas` gagal karena tidak ada password runtime yang dikonfigurasi.
- `backend\.env` dan process `DATABASE_URL` tidak tersedia; FastAPI belum berjalan di port 8000.
- Wi-Fi laptop terdeteksi sebagai `Public`; Windows Defender Firewall profiles melaporkan
  `Disabled`. Jangan membuka backend ke jaringan sampai layanan, jaringan tepercaya, dan aturan
  firewall yang terbatas sudah disiapkan.
- Instalasi dan koneksi dari HP fisik belum diuji.

## 1. Salin dan pasang APK melalui USB MTP

1. Sambungkan TECNO KM7 ke laptop dengan kabel USB data.
2. Buka notifikasi USB di HP dan pilih **File Transfer / Android Auto (MTP)**.
3. Di Windows File Explorer, buka perangkat TECNO KM7, lalu `Internal storage\Download`.
4. Salin `C:\Project\TUNTAS\dist\lecturer-demo\TUNTAS-debug.apk` ke folder tersebut.
5. Di HP, buka File Manager > Downloads dan ketuk `TUNTAS-debug.apk`.
6. Jika diminta, izinkan instalasi aplikasi untuk File Manager yang sedang digunakan, lalu
   kembali ke installer dan pilih **Install** atau **Update**.
7. Jangan uninstall aplikasi lama dan jangan hapus data. Jika Android menyatakan tanda tangan
   tidak cocok, berhenti dan catat pesan tersebut.
8. Setelah instalasi, buka TUNTAS dari launcher. Jangan menjalankan instalasi melalui ADB.

MTP hanya memindahkan berkas. Agar aplikasi menghubungi backend, HP dan laptop harus berada pada
jaringan lokal yang sama dan dapat saling menjangkau.

## 2. Konfigurasi backend sebelum uji online

Backend saat ini belum dapat start dengan konfigurasi yang tersedia. Minta pemilik lingkungan
menyediakan kredensial database TUNTAS yang berwenang dan secret runtime melalui mekanisme lokal
yang aman. Jangan menaruh nilai rahasia di repository atau laporan.

Siapkan `backend\.env` lokal (file ini tidak boleh dikomit) dengan setidaknya:

```text
APP_ENV=development
APP_HOST=0.0.0.0
APP_PORT=8000
DATABASE_URL=postgresql+psycopg://<USER>:<PASSWORD>@127.0.0.1:5432/<DATABASE>
JWT_SECRET_KEY=<random-secret-minimum-32-characters>
```

Jangan gunakan `.env.test.local` sebagai konfigurasi aplikasi: berkas tersebut khusus untuk
PostgreSQL test terisolasi. Jangan menebak password atau memilih database lain. Setelah URL
otoritatif tersedia, cek `alembic current` dan `alembic heads`; jalankan `alembic upgrade head`
hanya bila target database telah dipastikan dan revision yang tertinggal memang belum diterapkan.
Upgrade tidak boleh mengganti database atau menghapus data.

Di PowerShell:

```powershell
Set-Location C:\Project\TUNTAS\backend
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Di jendela PowerShell lain, uji liveness/readiness dari laptop:

```powershell
Invoke-RestMethod http://127.0.0.1:8000/api/v1/health/live
Invoke-RestMethod http://127.0.0.1:8000/api/v1/health/ready
```

Gunakan IPv4 Wi-Fi aktif laptop (saat diperiksa: `<private-ip>`) untuk memeriksa endpoint LAN:

```powershell
Invoke-RestMethod http://<private-ip>:8000/api/v1/health/live
Invoke-RestMethod http://<private-ip>:8000/api/v1/health/ready
```

Respons yang diharapkan adalah `{"status":"alive"}` dan `{"status":"ready"}`. Respons laptop
melalui alamat LAN hanya membuktikan jalur dari laptop; itu tidak membuktikan koneksi dari HP.

### Firewall dan jaringan lokal

Wi-Fi saat ini ditandai `Public`, sementara profil Windows Defender Firewall yang diperiksa
melaporkan `Disabled`. Tidak ada aturan firewall yang diubah. Jangan gunakan jaringan publik
untuk mengekspos backend. Pada jaringan yang benar-benar tepercaya, tandai jaringan Wi-Fi sebagai
Private lewat Windows Settings. Setelah itu, administrator dapat membuat aturan minimal berikut
(aktifkan profil Private, lalu izinkan port TCP 8000 dari LocalSubnet saja pada profil Private):

```powershell
Set-NetFirewallProfile -Profile Private -Enabled True
New-NetFirewallRule -DisplayName "TUNTAS FastAPI 8000 (Private LAN)" -Direction Inbound -Action Allow -Protocol TCP -LocalPort 8000 -RemoteAddress LocalSubnet -Profile Private
```

Jalankan hanya pada jaringan yang dipercaya dan gunakan PowerShell Administrator. Aturan tersebut
tidak berlaku pada profil Public. Jangan menonaktifkan firewall atau membuka port untuk `Any`/semua
alamat.

## 3. Bangun APK untuk perubahan jaringan berikutnya

API URL debug dapat diganti tanpa menyunting source atau mengubah URL production:

```powershell
Set-Location C:\Project\TUNTAS\android
$env:TUNTAS_API_BASE_URL = "http://<IPV4-LAN-LAPTOP>:8000/api/v1/"
.\gradlew.bat "-PTUNTAS_API_BASE_URL=$env:TUNTAS_API_BASE_URL" :app:testDebugUnitTest :app:assembleDebug --rerun-tasks --no-configuration-cache --console=plain
Remove-Item Env:TUNTAS_API_BASE_URL
```

Build debug menerima HTTP untuk development. Build release tetap menolak cleartext dan wajib
mendapatkan `TUNTAS_PRODUCTION_API_BASE_URL` berawalan `https://`.

## 4. Uji dari HP

1. Pastikan health `live` dan `ready` berhasil dari laptop.
2. Sambungkan HP ke Wi-Fi yang sama dengan laptop; jangan memakai `localhost`, `127.0.0.1`,
   atau `10.0.2.2` pada konfigurasi APK.
3. Login menggunakan akun demo yang dibuat/provisioning secara resmi. Jangan gunakan kredensial
   palsu. Bila akun belum tersedia, hentikan uji autentikasi dan minta pemilik menyediakan akun.
4. Jalankan checklist
   [`LECTURER_DEMO_PHYSICAL_TEST_CHECKLIST.md`](./LECTURER_DEMO_PHYSICAL_TEST_CHECKLIST.md).
5. Catat PASS hanya setelah memeriksa hasil UI dan, untuk CRUD, hasil server tersimpan. Jangan
   mengklaim koneksi HP berdasarkan tes localhost/LAN dari laptop.
