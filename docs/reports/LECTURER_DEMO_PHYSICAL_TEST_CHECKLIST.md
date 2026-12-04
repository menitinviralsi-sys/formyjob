# Checklist Uji Fisik Demo TUNTAS

**Perangkat:** TECNO KM7, Android 15  
**APK:** normal `debug`, package `id.mfahmifauzy.tuntas`  
**Status keseluruhan:** physical testing pending. Tidak ada hasil HP yang diasumsikan PASS.

Status yang digunakan: **PASS**, **FAIL**, **BLOCKED**, **NOT TESTED**. Untuk setiap CRUD, gunakan
data demo yang pemiliknya berwenang dan periksa hasilnya di backend; jangan menghapus data nyata.

| ID | Fitur | Prasyarat | Langkah | Hasil yang diharapkan | Hasil aktual saat ini | Status | Bukti |
|---|---|---|---|---|---|---|---|
| P-01 | Launch aplikasi | APK terpasang | Buka TUNTAS dari launcher; tutup dan buka sekali | Login atau sesi lokal yang sah tampil tanpa crash | Belum diamati pada HP | NOT TESTED | Rekaman layar awal |
| P-02 | Validasi login | Aplikasi terbuka di Login | Kirim field kosong dan format invalid tanpa kredensial | Pesan validasi tampil; tidak masuk ke dashboard | Belum diamati pada HP | NOT TESTED | Screenshot pesan validasi |
| P-03 | Login/session | Backend `ready`; akun demo resmi aktif | Login; tutup/buka aplikasi; amati session | Login berhasil hanya dengan kredensial sah; session dipulihkan sesuai kebijakan | FastAPI belum berjalan; akun tidak diverifikasi | BLOCKED | Login dan dashboard; rahasiakan kredensial |
| P-04 | Dashboard | Session sah | Buka Dashboard dan periksa workspace, koneksi, outbox | Identitas/status nyata atau empty/error state jelas | Belum diamati pada HP | NOT TESTED | Screenshot Dashboard |
| P-05 | Navigasi menu | Aplikasi terbuka | Pilih Dashboard, Matter, Workspace, Profile | Tab terkait terbuka tanpa crash | Belum diamati pada HP | NOT TESTED | Rekaman navigasi |
| P-06 | Personal Workspace | Session atau cache yang valid | Buka Workspace dan pilih Personal | Workspace personal tampil atau empty/error state eksplisit | Belum diamati pada HP | NOT TESTED | Screenshot Workspace |
| P-07 | Team Workspace | Membership sah dan backend siap | Pilih Team Workspace yang memang dimiliki/dapat diakses | Hanya workspace berizin tampil dan pilihan aktif benar | Backend dan membership belum diverifikasi | BLOCKED | Workspace dan status aktif |
| P-08 | Matter create/read | Session/workspace sah; backend ready | Buat Matter demo, simpan, buka kembali; cek record di server | Record benar-benar tersimpan dan dapat dibaca kembali | Backend belum terkonfigurasi; belum dilakukan | BLOCKED | Form, detail, dan bukti server tanpa data sensitif |
| P-09 | Matter update/timeline | Matter demo tersimpan | Ubah field yang didukung; buka timeline; verifikasi perubahan di backend | Update tersimpan; timeline/error sesuai respons server | Belum dilakukan | BLOCKED | Detail, timeline, verifikasi backend |
| P-10 | Matter delete/restore | Record khusus demo dan izin pemilik | Hapus lalu restore hanya bila aman dan didukung | Status server mengikuti aksi; record nyata tidak disentuh | Belum dilakukan | BLOCKED | Konfirmasi aksi dan record server |
| P-11 | Task | Matter demo tersimpan; backend ready | Buat Task terkait; baca dan edit; verifikasi server | Relasi Matter dan perubahan tersimpan | Belum dilakukan | BLOCKED | Matter detail, Task, bukti server |
| P-12 | FollowUp | Matter demo tersimpan; backend ready | Buat FollowUp terkait; baca dan edit/reschedule | Relasi dan perubahan tersimpan di server | Belum dilakukan | BLOCKED | Matter detail, FollowUp, bukti server |
| P-13 | Personel | Akun memiliki posisi organisasi berwenang | Buka Personel; tinjau aksi yang tersedia; jangan undang orang tanpa izin | Aksi sesuai posisi dan validasi server | Backend/akun/role belum terverifikasi | BLOCKED | Halaman Personel; samarkan identitas |
| P-14 | Profil dan logout | Session sah | Buka Profile; logout; buka kembali aplikasi | Logout menghapus session dan kembali ke Login | Belum diamati pada HP | NOT TESTED | Profile dan layar Login |
| P-15 | Koneksi backend dari HP | Server LAN ready; HP/laptop pada Wi-Fi sama | Login atau refresh data dari aplikasi | Respons berasal dari server LAN; tidak bergantung ADB | Belum diuji dari HP; laptop belum memiliki server siap | NOT TESTED | Status aplikasi dan waktu uji |
| P-16 | Backend tidak tersedia | Gunakan test terkontrol tanpa mengubah data | Dengan izin pemilik, hentikan server dev; refresh layar; hidupkan kembali | Aplikasi menunjukkan error/offline, tidak menampilkan sukses palsu, data lokal tetap konsisten | Belum diuji pada HP | NOT TESTED | Error state dan pemulihan |
| P-17 | Offline/cache/sync | Data demo sudah tersimpan dan owner menyetujui | Putuskan Wi-Fi; baca cache; uji mutasi hanya jika approved; sambungkan lagi dan cek server | Cache/outbox dan ACK/error terlihat; server dikonfirmasi sebelum PASS | Belum diuji pada HP | NOT TESTED | Status offline/outbox dan bukti server |
| P-18 | Stabilitas/error | Aplikasi terpasang | Navigasi berulang, kembali dari background, uji input invalid | Tidak crash; error dapat dipulihkan dan input tidak menghasilkan sukses palsu | Belum diamati pada HP | NOT TESTED | Video dan pesan error |

## Keadaan prasyarat yang diverifikasi dari laptop

- PostgreSQL Windows service `postgresql-x64-19` berstatus Running dan port TCP 5432 memiliki
  listener.
- Koneksi read-only ke DB `tuntas` sebagai role `postgres` gagal karena password tidak diberikan.
- Tidak ada `backend\.env` dan `DATABASE_URL` tidak tersedia di process environment.
- Port TCP 8000 tidak memiliki listener; endpoint health FastAPI belum diuji berhasil.
- IPv4 Wi-Fi laptop yang ditemukan adalah `<private-ip>`; profil jaringan Windows saat pemeriksaan
  adalah `Public`. Profil Windows Defender Firewall dilaporkan `Disabled`.
- Hasil dari laptop tidak membuktikan koneksi backend dari HP.

## Bukti untuk mengubah status

Lampirkan hasil aktual dan waktu uji. Login memerlukan akun resmi. CRUD hanya PASS bila response
sukses dan record yang sama terbukti ada di backend. Koneksi LAN hanya PASS setelah aplikasi di HP
mengakses endpoint/data. WorkManager/offline synchronization tetap pending sampai siklus runtime
benar-benar diuji.
