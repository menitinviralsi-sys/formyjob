# FormyJob Web — Phase 3 Gate 0: Architecture Decision

Tanggal: 15 Desember 2026

Status: **KONTRAK SOURCE BACKEND TERVERIFIKASI; INFRASTRUKTUR DAN JALUR IP OTP BLOCKED**

## 1. Keputusan ringkas

Rekomendasi Gate 0 adalah memakai PostgreSQL Supabase yang sama untuk state session BFF, tetapi
memisahkannya secara logis dan operasional:

1. Session BFF berada di schema PostgreSQL khusus `web_bff`, bukan di schema/tabel bisnis backend.
2. Skema dan riwayat migration dimiliki aplikasi `web/`, bukan Alembic. Migration BFF hanya boleh
   membuat/mengubah objek di `web_bff`.
3. Runtime BFF dan runner migration memakai kredensial database berbeda. Runtime BFF tidak boleh
   memakai kredensial owner backend atau dapat membaca/menulis tabel bisnis.
4. Browser hanya menerima session ID acak opaque di cookie `HttpOnly; Secure; SameSite=Lax`.
   Access token dan refresh token backend hanya berada di server dan disimpan sebagai ciphertext
   AES-256-GCM.
5. Session menggunakan idle expiry 7 hari dan absolute expiry 30 hari sebagai **nilai usulan**.
   Absolute expiry harus sama dengan atau lebih pendek dari TTL refresh backend yang benar-benar
   dikonfigurasi.
6. Distributed refresh coordination memakai lease dan fencing version pada row session PostgreSQL.
   Jangan menahan transaksi/row lock saat memanggil FastAPI dan jangan memakai process-local lock.
7. Refresh token tidak pernah diulang setelah timeout, koneksi terputus, 5xx, respons tak valid,
   atau kegagalan menyimpan hasil. Sesi menjadi `UNCERTAIN` dan perlu login ulang.
8. Kegagalan database/session store tidak boleh fallback ke memory, cookie token, cache lama, atau
   hasil sukses semu. Protected request gagal `503`.
9. **Jalur Cloudflare → Render Web → FastAPI belum dapat disetujui untuk OTP.** Render origin,
   peer address BFF, dan trusted proxy range belum diverifikasi. `TRUSTED_PROXY_IPS` pada blueprint
   backend saat ini kosong; backend karena itu belum membuktikan bahwa `CF-Connecting-IP` berasal
   dari peer tepercaya.

Keputusan 1–8 adalah desain yang direkomendasikan, bukan bukti bahwa database, role, layanan Render,
DNS, atau secret telah disiapkan. Pemakaian database Supabase aktual dan aktivasi OTP web tetap
**BLOCKED** sampai bukti pada bagian 10 tersedia.

## 2. Bukti lokal dan batas verifikasi

Dokumentasi yang diperiksa:

- `web/AGENTS.md`, `web/README.md`, `docs/web/PHASE_1_FOUNDATION.md`, dan
  `docs/web/PHASE_2_BFF_DESIGN.md`.
- Dokumentasi Next.js 16.5.1 lokal untuk BFF, Route Handler, Proxy, cookies, dan authentication
  di `web/node_modules/next/dist/docs/`.
- `render.yaml`, `backend/.env.staging.example`,
  `docs/deployment/ENVIRONMENT_VARIABLES.md`,
  `docs/deployment/DEPLOYMENT_READINESS.md`, dan laporan R05E.
- `backend/app/core/client_ip.py`, `backend/app/core/config.py`, serta keputusan D-034/D-035 di
  `docs/DECISION_LOG.md`.

Fakta yang dapat diverifikasi dari repo:

- `web/` memakai Next.js 16.5.1, TypeScript strict, dan Zod. `API_BASE_URL` sudah tersedia sebagai
  environment server-only. Belum ada driver PostgreSQL atau BFF session store di dependency web.
- `render.yaml` hanya mendeskripsikan service API, bukan service web. Blueprint API memakai
  `--no-proxy-headers`, Supabase session-pooler URL sebagai placeholder, dan
  `TRUSTED_PROXY_IPS=""`.
- Laporan R05E menyatakan tidak ada `DATABASE_URL`, CA certificate, Render service URL/API
  credential, koneksi Supabase, atau deployment yang diberikan/diuji. Identitas project, schema
  baseline, dan kapasitas connection aktual belum diverifikasi.
- D-034 menyebut evaluasi Supabase/Resend sebagai non-binding dan tidak memilih provider. R05E
  menjadikan Supabase target evaluasi, tetapi juga mencatat target dan baseline database belum
  diverifikasi.
- Resolver backend menolak nilai IP malformed/duplikat dan tidak memakai `X-Forwarded-For`.
  Resolver hanya memeriksa peer jika `TRUSTED_PROXY_IPS` berisi jaringan. Nilai kosong berarti
  header `CF-Connecting-IP` yang valid dapat diterima tanpa pembuktian peer.
- Dokumentasi Next.js 16 menyatakan `proxy.ts` adalah konvensi terkini; `middleware.ts` deprecated.
  `cookies()` bersifat async dan menulis/menghapus cookie harus dilakukan di Route Handler atau
  Server Function. Proxy berjalan terpisah dan tidak boleh menjadi otoritas authorization atau
  bergantung pada state global.

Audit ini read-only. Tidak ada koneksi ke Supabase/Render/Cloudflare, secret dibuat, dependency
dipasang, database diubah, atau migration dijalankan.

## 3. Kesesuaian PostgreSQL sebagai session store

| Pertimbangan | Evaluasi |
|---|---|
| Durability | Cocok: session dan status refresh tersimpan persisten, bukan hilang saat restart instance. |
| Multi-instance | Cocok: transaksi dan conditional update menyediakan koordinasi antar-instance. |
| Locking | Cocok dengan row lock/lease transaksional; jangan bergantung pada lock in-memory atau lock sesi koneksi. |
| Latency | Harus diukur dari Render Web ke Supabase. Belum ada pengukuran koneksi atau p95. |
| Connection limit | Risiko: BFF menambah pool di atas pool backend. Batas Supabase, jumlah instance, dan pooler aktual belum diketahui. Pool BFF harus kecil dan eksplisit. |
| Availability | Shared dependency: gangguan database menghentikan login, refresh, dan semua protected requests. Fail-closed menjaga authorization, bukan availability. |
| Privilege separation | Wajib: schema saja bukan isolasi jika BFF memakai role yang juga dapat membaca tabel bisnis. Dedicated runtime role belum dibuktikan. |
| Provider cost | Tidak menambahkan provider berbayar; penggunaan Supabase existing tetap harus dikonfirmasi terhadap limit/plan dan persetujuan pemilik. |

**Keputusan:** PostgreSQL adalah pilihan yang sesuai untuk desain ini, dengan syarat BFF mendapat
role least-privilege dan connection budget yang terverifikasi. Jangan gunakan Redis/KV sebagai
alternatif tanpa keputusan baru; tidak diperlukan untuk rancangan ini.

## 4. Topologi dan diagram request

### Request web biasa

```mermaid
sequenceDiagram
    participant B as Browser
    participant C as Cloudflare edge
    participant W as Next.js Web service (Render)
    participant D as Supabase PostgreSQL / web_bff
    participant A as FastAPI (Render)

    B->>C: HTTPS request + __Host-fj_session
    C->>W: Request; edge menulis CF-Connecting-IP
    W->>D: Hash cookie ID, load session, cek TTL/state
    D-->>W: Session aktif + token ciphertext
    W->>W: Decrypt token hanya di memory server
    W->>A: Request API + Authorization: Bearer access token
    A-->>W: Data terotorisasi
    W-->>B: HTML/JSON aman; tidak ada token backend
```

### Login dan session creation

```mermaid
sequenceDiagram
    participant B as Browser
    participant C as Cloudflare
    participant W as Next.js BFF
    participant A as FastAPI
    participant D as Supabase / web_bff

    B->>C: POST login + Origin + CSRF
    C->>W: Request melalui origin yang harus diverifikasi
    W->>W: Validasi origin, CSRF, schema, rate limit
    W->>A: POST /api/v1/auth/login
    A-->>W: access + refresh token
    W->>A: GET /api/v1/auth/me (Bearer access)
    A-->>W: Profil terverifikasi
    W->>W: Buat random session ID; hash ID; encrypt token pair
    W->>D: INSERT session dalam transaksi
    D-->>W: Commit sukses
    W-->>B: Cookie opaque HttpOnly/Secure/SameSite + profil aman
```

Jangan set cookie sebelum row session ter-commit. Jika penyimpanan gagal setelah backend login,
jangan berikan cookie; coba revoke backend session sekali menggunakan token yang masih berada di
memory server, lalu kembalikan `503`. Kegagalan revoke harus dicatat tanpa token.

### Refresh

Satu request memperoleh lease dan hanya satu kali memanggil refresh backend. Request lain menunggu
secara bounded lalu membaca ulang row. Jika hasil tidak pasti, sesi dibuang; refresh token lama
tidak pernah dicoba ulang.

## 5. Schema session yang diusulkan

Semua objek berada dalam schema khusus `web_bff`; nama ini usulan, bukan schema yang sudah ada.
`user_id` tidak memiliki foreign key ke `public.users`, agar migration BFF tidak bergantung pada
lifecycle schema bisnis. Identitas/authorization selalu diperiksa melalui API backend.

### `web_bff.sessions`

| Kolom | Tipe/constraint yang disarankan | Fungsi |
|---|---|---|
| `session_id_hash` | `BYTEA PRIMARY KEY`, tepat 32 byte | SHA-256 cookie session ID; cookie mentah tidak disimpan. |
| `user_id` | `UUID NOT NULL` | ID dari `/auth/me`, bukan sumber otorisasi lokal. |
| `credentials_ciphertext` | `BYTEA NOT NULL` | Satu envelope terenkripsi berisi access dan refresh token agar rotasi atomik. |
| `credentials_nonce` | `BYTEA NOT NULL`, 12 byte | Nonce unik AES-GCM. Tag autentikasi disimpan bersama ciphertext. |
| `encryption_key_id` | `TEXT NOT NULL` | Memilih key aktif/retired saat decrypt. |
| `access_expires_at` | `TIMESTAMPTZ NOT NULL` | Expiry access dari `expires_in` yang diterima; dihitung konservatif. |
| `created_at` | `TIMESTAMPTZ NOT NULL` | Waktu pembuatan session. |
| `last_seen_at` | `TIMESTAMPTZ NOT NULL` | Dasar idle TTL. |
| `idle_expires_at` | `TIMESTAMPTZ NOT NULL` | Sliding expiry, tidak melewati absolute expiry. |
| `absolute_expires_at` | `TIMESTAMPTZ NOT NULL` | Batas tetap sesi BFF. |
| `refresh_state` | `TEXT NOT NULL CHECK` (`READY`, `REFRESHING`, `UNCERTAIN`, `REVOKED`) | State koordinasi dan invalidasi. |
| `lock_owner` | `UUID NULL` | ID request/worker yang memperoleh refresh lease. |
| `lock_lease_until` | `TIMESTAMPTZ NULL` | Batas lease; expiry tidak memberi izin retry token lama. |
| `fencing_version` | `BIGINT NOT NULL DEFAULT 0` | Mencegah worker lama menulis hasil sesudah lease/state berubah. |
| `row_version` | `BIGINT NOT NULL DEFAULT 0` | Compare-and-swap untuk update concurrency-safe. |
| `revoked_at` | `TIMESTAMPTZ NULL` | Waktu invalidasi. |
| `revoke_reason` | `TEXT NULL` | Reason aman seperti `LOGOUT`, `EXPIRED`, `REFRESH_REUSE`, `UNCERTAIN`. |
| `updated_at` | `TIMESTAMPTZ NOT NULL` | Operasional/debugging tanpa menyimpan token. |

Index yang disarankan: `idle_expires_at`, `absolute_expires_at`, dan index parsial untuk row
aktif yang sedang refresh. Tambahkan check constraint untuk urutan expiry, panjang hash/nonce,
serta konsistensi `refresh_state` dengan field lock. Jangan simpan password, OTP, refresh token
plaintext, access token plaintext, atau profil yang tidak diperlukan.

### `web_bff.schema_migrations`

Riwayat version migration BFF berada di schema yang sama, tetapi hanya migration runner yang boleh
mengubahnya. Ini bukan tabel Alembic dan tidak mengganti tabel bisnis/backend.

## 6. Transaksi dan distributed refresh lock

Gunakan transaksi PostgreSQL singkat (`READ COMMITTED` cukup untuk conditional update/row locking)
dan waktu database (`NOW()`) untuk expiry. Jangan menahan koneksi atau `SELECT ... FOR UPDATE`
sepanjang HTTP call ke backend.

1. Worker membaca row session dan memvalidasi idle/absolute expiry.
2. Jika token masih cukup valid, worker melanjutkan API request.
3. Jika refresh diperlukan, dalam transaksi singkat worker melakukan conditional update dari
   `READY` ke `REFRESHING`, mengisi `lock_owner`/`lock_lease_until`, dan menaikkan
   `fencing_version`/`row_version`. Commit lease sebelum network call.
4. Worker yang menang melakukan **satu** `POST /api/v1/auth/refresh`.
5. Request lain yang menemukan `REFRESHING` menunggu dengan batas waktu dan membaca ulang record;
   mereka tidak memakai refresh token saat itu.
6. Pada response `200` yang valid, worker mengenkripsi pasangan token baru dan menjalankan CAS
   update dengan syarat `lock_owner`, fencing version, dan state masih cocok. Commit token baru
   sebelum meneruskan request pengguna.
7. Worker lama yang terlambat, lease yang kedaluwarsa, atau CAS gagal tidak boleh mengirim token
   hasil ke pemanggil. Sesi ditandai `UNCERTAIN` bila memungkinkan.
8. Jika lease habis sebelum hasil tersimpan, worker pemulih mengubah row menjadi `UNCERTAIN` dan
   menghapus ciphertext. Lease kedaluwarsa **tidak** boleh membuat worker baru menggunakan token
   lama.

`pg_advisory_xact_lock` boleh dipakai hanya untuk serialisasi migration dalam transaksi. Jangan
menggunakan session-level advisory lock atau process mutex untuk refresh. Semua instance harus
mengandalkan state row/lease yang sama di PostgreSQL.

## 7. Timeout ambigu dan fail-closed

Backend merotasi dan commit refresh token sebelum mengembalikan token baru. Tidak ada idempotency key
atau endpoint status untuk mendapatkan kembali hasil rotasi. Maka kondisi berikut memperlakukan sesi
sebagai `UNCERTAIN`:

- timeout, reset koneksi, 5xx, atau response yang tidak dapat divalidasi;
- proses mati setelah backend melakukan rotasi;
- hasil refresh diterima tetapi transaksi update BFF gagal;
- lease habis ketika hasil backend belum tersimpan.

Pada kondisi itu:

- jangan retry refresh, termasuk dari tab/instance lain;
- jangan gunakan token lama atau coba menebak token baru;
- invalidasi session BFF dan minta pengguna login kembali;
- jika store sedang down, protected request tetap `503`; setelah store pulih, row `REFRESHING`
  dengan lease lewat harus dipulihkan ke `UNCERTAIN`, bukan di-refresh ulang.

Jika row session hilang/tidak valid, kembalikan `401` dan hapus cookie. Jika DB/store tidak dapat
diakses, kembalikan `503`, tanpa cache, in-memory fallback, atau menganggap user anonymous secara
diam-diam. Saat logout, `204` hanya setelah penghapusan/invalidation lokal terkonfirmasi. Jika
database tidak tersedia, kirim clear-cookie dan respons `503`; cookie salinan yang dicuri tetap
tidak dapat dipastikan tercabut sampai database pulih, sehingga kondisi ini menjadi residual risk.

## 8. Enkripsi dan rotasi key

- AES-256-GCM menggunakan key 32-byte acak dari secret store Render; tidak pernah di source,
  database, image, browser, atau log.
- Nonce 96-bit baru untuk setiap encryption. Ciphertext mencakup tag GCM.
- Encrypt satu payload berformat versioned yang berisi access token, refresh token, dan metadata
  expiry yang diperlukan. AAD mengikat ciphertext ke `session_id_hash`, `encryption_key_id`, dan
  format version.
- Session ID cookie juga acak 32-byte dan disimpan hanya sebagai hash SHA-256.
- Key encryption berbeda dari `BFF_CSRF_SECRET`, JWT secret backend, database password, serta
  OTP pepper.

Rotasi tanpa memutus semua session:

1. Deploy semua instance dengan keyring berisi key aktif baru dan key lama berstatus decrypt-only.
2. Ubah key ID aktif; semua penulisan baru memakai key baru.
3. Re-encrypt row lama secara bertahap dalam transaksi CAS, atau saat row berhasil dibaca/refresh.
4. Pantau jumlah row yang masih memakai key lama. Jangan menghapus key lama sebelum jumlahnya nol
   atau semua sesi tersebut sengaja diinvalidasi.
5. Hapus key lama dari environment setelah deployment konsisten.

Environment kehilangan key/nonce/tag mismatch harus fail-closed dan invalidasi session terkait.
Key yang hilang tidak boleh dihasilkan otomatis atau diganti nilai default. Pemulihan database
tidak boleh menghidupkan kembali session lama: backup business saat ini hanya ditujukan untuk
schema `public`; jika cakupan backup kelak diperluas, session BFF harus dikecualikan atau
diinvalidasi/dirotasi setelah restore.

## 9. Cookie, TTL, CSRF, dan invalidasi

### Cookie

| Atribut | Rekomendasi |
|---|---|
| Nama | `__Host-fj_session` |
| Nilai | Opaque base64url dari 32 byte acak; bukan JWT dan bukan backend token |
| `HttpOnly` | `true` |
| `Secure` | `true`, termasuk deployment staging/production |
| `SameSite` | `Lax` |
| `Path` | `/` |
| `Domain` | Tidak diset |
| `Max-Age` | Sisa absolute TTL |

Cookie dibuat/dihapus hanya dari Next.js Route Handler atau Server Function. Pada Next.js yang
digunakan proyek, akses `cookies()` harus `await`. Jangan mengirim access/refresh token pada body,
RSC props, HTML, URL, browser storage, atau header browser.

### TTL

- Idle TTL **usulan**: 7 hari, diperpanjang pada authenticated activity menggunakan waktu database.
- Absolute TTL **usulan**: 30 hari sejak login; tidak diperpanjang pada refresh.
- Nilai absolute tidak boleh melebihi refresh-token TTL backend aktual. Konfigurasi backend
  default-nya 30 hari, tetapi setting deployment aktual belum terverifikasi.
- Cek expiry di setiap load session, bukan hanya lewat cookie expiry. Cleanup row expired adalah
  housekeeping dan tidak menentukan authorization.
- TTL 7/30 hari memerlukan persetujuan pemilik sebelum implementasi.

### CSRF dan invalidasi

- Exact `Origin` allowlist untuk semua mutasi, tanpa CORS permisif.
- Synchronizer token HMAC-SHA-256 terikat ke session hash untuk authenticated mutation; browser
  menyimpan token CSRF hanya di memory/form dan mengirim lewat `X-CSRF-Token`.
- Tolak `Origin` hilang/null/tidak cocok, token CSRF salah/kedaluwarsa, serta request body yang
  tidak sesuai tipe/ukuran.
- Logout: tandai/revoke row lokal dan clear ciphertext setelah transaksi commit; lalu panggil
  `/auth/logout` dengan token yang sudah didecrypt di memory. Endpoint backend mensyaratkan access
  token yang masih valid; jika access token expired, lakukan refresh lewat lock yang sama sekali
  saja, lalu logout dengan pasangan token baru. Jika refresh ambiguous, jangan retry dan tetap
  invalidasi lokal. Backend revoke adalah best effort; logout lokal tidak menunggu backend untuk
  menghapus cookie/session.
- Backend refresh `401`, `/auth/me` `403`, idle/absolute expiry, key/decrypt failure, serta logout
  menginvalidasi session lokal dan menghapus cookie.
- Backend tidak menyediakan logout-all atau access-token revocation. Access JWT yang telah
  diterbitkan dapat berlaku sampai expiry backend (default 15 menit); web tidak boleh membuat UI
  pengelolaan sesi/perangkat yang tidak tersedia.

`proxy.ts` hanya boleh melakukan redirect optimistis dari ada/tidaknya cookie. Session lookup,
authorization, dan workspace check wajib di Server Component/Route Handler melalui store dan
FastAPI; cookie yang ada bukan bukti sesi masih valid.

## 10. Cloudflare → Render Web → FastAPI: status BLOCKED

```text
Browser
  │ HTTPS
  ▼
Cloudflare edge untuk host web
  │ edge mengisi CF-Connecting-IP; harus menolak/mengganti nilai pengunjung
  ▼
Render Web / Next.js BFF
  │ verifikasi request benar lewat Cloudflare; ambil satu IP valid
  │ kirim header IP ke API lewat jalur direct/private, tidak melewati Cloudflare
  ▼
FastAPI / Render
  │ harus memverifikasi socket peer sebagai BFF/proxy yang dipercaya
  ▼
Supabase PostgreSQL
```

**Bukti saat ini tidak cukup untuk menyatakan rantai ini aman:**

1. Repo tidak memiliki Render Web service atau service URL; `render.yaml` hanya berisi API.
   Akses langsung ke hostname `onrender.com` dan kemampuan membatasi origin belum diuji.
2. Browser → Cloudflare hanya dapat dipercaya jika permintaan ke origin langsung ditolak.
   Pilihan seperti private ingress, Cloudflare Tunnel, atau header secret yang hanya ditambahkan
   edge memerlukan verifikasi kemampuan/plan dan konfigurasi aktual. Tidak ada pilihan yang
   diasumsikan telah tersedia.
3. BFF harus menolak header IP hilang, duplikat, comma-separated, whitespace/malformed, dan
   menormalisasi IPv4-mapped IPv6. Jangan memakai `X-Forwarded-For` dari browser.
4. Jika BFF mengirim `CF-Connecting-IP` ke API yang masih di-proxy Cloudflare, Cloudflare akan
   menulis ulang nilainya menjadi IP egress BFF; IP pengguna hilang.
5. Jika BFF mengirim langsung ke FastAPI, backend hanya memverifikasi socket peer terhadap
   `TRUSTED_PROXY_IPS` bila nilainya tidak kosong. `render.yaml` saat ini mengatur string kosong.
   `CLIENT_IP_REQUIRE_HEADER=true` hanya mensyaratkan header hadir; itu tidak membuktikan
   keaslian header.
6. Peer address BFF→API, CIDR proxy yang benar, private/direct URL, ingress API, dan rute Android
   belum diverifikasi. Jangan mengarang IP/CIDR atau menggunakan rentang tebakan.

**Kesimpulan:** header IP yang dikirim BFF belum terbukti dipercaya backend. Jangan aktifkan
registrasi OTP web sampai pemilik/infra membuktikan origin web tidak dapat dibypass, request API
melewati jalur yang dipilih, serta konfigurasi trusted peer backend menolak request langsung yang
memalsukan `CF-Connecting-IP`. Perubahan runtime `TRUSTED_PROXY_IPS` atau backend di masa depan
memerlukan approval terpisah dan tidak dilakukan pada Gate 0.

## 10A. Verifikasi source backend dan kontrak aplikasi

Bagian ini merupakan bukti source code lokal dan test source. Ia tidak membuktikan konfigurasi
staging/production, koneksi database, atau perilaku deployment.

### Refresh token dan G0-06

`Settings.refresh_token_ttl_days` memiliki default 30 hari dan batas 1–365 hari
([config.py](../../backend/app/core/config.py#L76)). Nilai ini dibaca dari
environment Pydantic; `backend/.env.example` dan `.env.staging.example` menyatakan 30 hari.
Saat login maupun refresh, token baru dibuat dengan `expires_at = now + configured days`
([authentication.py](../../backend/app/services/authentication.py#L292),
[authentication.py](../../backend/app/services/authentication.py#L384)).
Karena itu:

- **TTL source/default aktual:** 30 hari.
- **TTL deployment aktual:** **OPEN**. Nilai environment Render/staging belum diperiksa dan tidak
  boleh diasumsikan sama dengan default.
- **Kebijakan absolute 30 hari staging:** hanya boleh dikonfigurasi jika deployment backend
  membuktikan refresh-token TTL minimal 30 hari. Jika setting aktual lebih pendek, BFF absolute
  TTL harus lebih pendek.

Tidak ada token JWT refresh; refresh token adalah random opaque 48-byte URL-safe, hanya hash SHA-256
yang disimpan (`authentication.py`:42, `authentication.py`:292). Access token tetap JWT dengan TTL
access 15 menit dari source default.

### Rotasi, reuse detection, logout, dan G0-07

Refresh mengambil row refresh dengan `SELECT ... FOR UPDATE`, mengeluarkan token baru, menandai
incoming `ROTATED`, dan menyimpan `replaced_by_session_id`
([authentication.py](../../backend/app/services/authentication.py#L334)).
Jika token yang sudah `ROTATED` dipakai ulang, backend mengubah semua row aktif dalam family
menjadi `REUSE`; token lama dan token baru dalam family tersebut ditolak
([authentication.py](../../backend/app/services/authentication.py#L355)).
Test source memverifikasi satu success dan satu rejection pada concurrent refresh, serta replay
token lama yang menghapus kemampuan token baru
[test_auth_identity.py](../../backend/tests/integration/test_auth_identity.py#L289),
[test_auth_identity.py](../../backend/tests/integration/test_auth_identity.py#L370).

Logout memerlukan Bearer access token dan refresh token. Ia hanya mencabut row refresh milik
`current_user_id`; token yang tidak ditemukan adalah idempotent, sedangkan row aktif ditandai
`LOGOUT` ([authentication.py](../../backend/app/services/authentication.py#L431),
[auth.py](../../backend/app/api/auth.py#L85)). Tidak ada logout-all atau
access-token revocation.

Jika refresh request timeout atau hasilnya ambigu, FastAPI tidak memiliki mekanisme untuk
mengetahui apakah backend telah berhasil memutar token. BFF Phase 3.1 membatalkan callback,
menandai session `UNCERTAIN`, menghapus ciphertext, dan tidak mengulang refresh lama
[refresh-coordinator.ts](../../web/src/lib/bff/refresh-coordinator.ts#L144),
[session-infrastructure.test.ts](../../web/src/lib/bff/session-infrastructure.test.ts#L791).
Karena itu G0-07 dinyatakan **VERIFIED untuk kontrak source**; pengujian deployment FastAPI aktual
tetap diperlukan sebelum Phase 3.2.

### Kontrak registrasi OTP

Urutan source yang benar:

1. `POST /api/v1/registration/otp/request` membuat challenge `PENDING`, purpose
   `REGISTRATION`, expiry 300 detik dari setting default, lalu mengirim OTP
   ([account_registration.py](../../backend/app/services/account_registration.py#L205)).
2. `POST /api/v1/registration/otp/verify` adalah optional explicit verification. Ia memerlukan
   challenge `PENDING`, mengubahnya menjadi `VERIFIED`, dan menolak expiry/attempt/purpose/key
   ([account_registration.py](../../backend/app/services/account_registration.py#L294)).
3. `POST /api/v1/registration/account` tidak mengharuskan pemanggilan verify terpisah. Service
   `register_personal_account()` memanggil `verify_registration_otp()` sendiri, lalu mencari
   challenge `VERIFIED`, mengonsumsi dengan status `CONSUMED`, dan membuat user + personal workspace
   ([account_registration.py](../../backend/app/services/account_registration.py#L559),
   [account_registration.py](../../backend/app/services/account_registration.py#L582)).

| Endpoint | Request | Status/response aktual |
|---|---|---|
| `POST /api/v1/registration/otp/request` | `{email}`; `CF-Connecting-IP` wajib jika source cloudflare | `202` generic status; `400` client identity; `429` rate/cooldown; `503` email unavailable |
| `POST /api/v1/registration/otp/verify` | `{email, otp}` | `200` `{"status":"VERIFIED"}`; `410` expired; `429` attempt limit; `422` invalid |
| `POST /api/v1/registration/account` | `{email, otp, password, confirm_password}` | `200` id/email/global_role; `409` duplicate; `422` registration/OTP error; `500` provisioning failed |

Request OTP baru dengan cooldown telah lewat mengubah challenge `PENDING` lama menjadi
`INVALIDATED`, lalu membuat challenge baru `PENDING`
([account_registration.py](../../backend/app/services/account_registration.py#L230)).
Challenge purpose dibatasi `REGISTRATION` atau `INVITATION_ACCEPTANCE`; status dibatasi
`PENDING`, `VERIFIED`, `EXPIRED`, `CONSUMED`, atau `INVALIDATED`
([auth.py](../../backend/app/db/models/auth.py#L206)).

Jika email gagal dikirim, challenge sudah di-commit sebagai `PENDING` sebelum sender dipanggil.
API mengembalikan `503 Email service is unavailable`
([account_registration.py](../../backend/app/services/account_registration.py#L276),
[account_registration.py](../../backend/app/api/account_registration.py#L73)).
Unit test source membuktikan mapping `503`; persistence challenge setelah failure belum diuji
karena database integration lokal tidak tersedia
[test_registration_client_ip_api.py](../../backend/tests/unit/test_registration_client_ip_api.py#L53).

### Kontrak autentikasi dan workspace yang tersedia

| Endpoint | Request | Response/error aktual | Otorisasi |
|---|---|---|---|
| `POST /api/v1/auth/login` | `{email, password}`; extra fields ditolak | `200` TokenResponse; `401` invalid credentials; `503` database/runtime | Publik |
| `POST /api/v1/auth/refresh` | `{refresh_token}` | `200` TokenResponse; `401` invalid/expired/reused; `503` database/runtime | Publik |
| `POST /api/v1/auth/logout` | Bearer access + `{refresh_token}` | `204`; refresh tidak ditemukan tetap idempotent | Bearer access aktif |
| `GET /api/v1/auth/me` | Bearer access | `200` user id/email/global_role/status/last_login; `401` missing/invalid/expired; `403` inactive | Bearer access aktif |
| `GET /api/v1/workspaces` | Tidak ada body | `200` personal + team workspace summaries | Bearer access aktif |
| `GET /api/v1/workspaces/{workspace_id}` | Path UUID | `200` detail; `404` workspace tidak ditemukan/tidak berhak | Personal owner atau active team member; SUPER_ADMIN dapat melihat active/closed team workspace |

`SUPER_ADMIN` dapat list/detail semua team workspace, bahkan tanpa membership; workspace role
menjadi `null` jika tidak menjadi member
[workspaces.py](../../backend/app/api/workspaces.py#L71),
[workspaces.py](../../backend/app/api/workspaces.py#L160).
Global role `ADMIN` bukan bypass untuk list/detail. Untuk mutasi workspace, `ADMIN` hanya dapat
administrasi melalui active `WorkspaceAdminScope`, sedangkan workspace `OWNER`/`ADMIN` dapat
administrasi berdasarkan membership
[auth.py](../../backend/app/api/dependencies/auth.py#L130).
Global role `MEMBER` dan `PERSONAL` mengikuti membership/personal ownership. `OWNER` adalah
workspace role, bukan global role.

### Hasil test source verification

- 48 unit test backend lulus untuk OTP API, OTP verifier, client IP, dan config.
- 37 integration test backend relevan **SKIPPED** karena `TUNTAS_TEST_DATABASE_URL` tidak
  dikonfigurasi. Karena itu refresh rotation/reuse, OTP lifecycle, account provisioning, dan
  workspace authorization belum dijalankan pada database terisolasi.
- Web lint/typecheck/test dan `git diff --check` dijalankan pada langkah verifikasi berikutnya.

## 11. Environment variables

Phase 3.1 memvalidasi variabel runtime berikut. Tidak ada nilai secret, DSN, role, origin, atau
TTL yang dibuat dalam repository. Kebijakan TTL pada bagian 13 hanya keputusan staging, bukan
konfigurasi produksi.

| Variable | Status | Fungsi |
|---|---|---|
| `API_BASE_URL` | Sudah ada, server-only | Base API `/api/v1`; host yang dipakai BFF harus ditetapkan dan diuji. |
| `BFF_APP_ORIGIN` | Wajib saat aktivasi BFF | Exact public origin; hostname staging belum dibuktikan. HTTPS di production. |
| `BFF_SESSION_DATABASE_URL` | Wajib, secret | Runtime DSN ke Supabase session pooler dengan least-privilege role; bukan `DATABASE_URL` backend atau kredensial owner. |
| `BFF_SESSION_MIGRATION_DATABASE_URL` | Wajib untuk migrasi, secret | One-shot DSN dengan DDL hanya pada `web_bff`; terpisah dari runtime. |
| `BFF_SESSION_KEY_CURRENT_ID` | Wajib saat aktivasi BFF | ID key yang digunakan untuk encryption baru. |
| `BFF_SESSION_KEY_CURRENT_BASE64` | Wajib, secret | Canonical base64 dari key AES 32-byte acak; tidak dibuat di repository. |
| `BFF_SESSION_KEY_PREVIOUS_ID` | Opsional saat rotasi | ID key lama yang hanya boleh dipakai decrypt. |
| `BFF_SESSION_KEY_PREVIOUS_BASE64` | Opsional saat rotasi, secret | Key lama decrypt-only; dihapus setelah tidak ada row lama. |
| `BFF_CSRF_SECRET` | Wajib, secret | Canonical base64 32 byte, terpisah dari semua encryption keys. |
| `BFF_SESSION_IDLE_TTL_SECONDS` | Wajib | Tidak ada default; staging policy 604800 detik. |
| `BFF_SESSION_ABSOLUTE_TTL_SECONDS` | Wajib | Tidak ada default; staging 2592000 detik hanya jika refresh-token TTL aktual ≥30 hari. |
| `BFF_BACKEND_REFRESH_TOKEN_TTL_SECONDS` | Wajib | Masa berlaku aktual yang harus diverifikasi pada konfigurasi/kontrak staging backend. |
| `BFF_CSRF_TOKEN_TTL_SECONDS` | Wajib | Tidak ada default; nilai harus ditentukan sebelum aktivasi. |
| `BFF_SESSION_DB_POOL_MAX` | Wajib | Nilai menunggu pengukuran batas koneksi Supabase dan jumlah instance. |
| `BFF_SESSION_DB_CONNECT_TIMEOUT_MS` | Wajib | Timeout koneksi database eksplisit. |
| `BFF_SESSION_MIGRATION_CONNECT_TIMEOUT_MS` | Wajib untuk migrasi | Timeout runner eksplisit. |
| `BFF_REFRESH_HTTP_TIMEOUT_MS` | Wajib | Timeout HTTP refresh eksplisit. |
| `BFF_REFRESH_LOCK_LEASE_SECONDS` | Wajib | Harus lebih panjang dari timeout refresh dan diselaraskan dengan batas request platform. |
| `BFF_REFRESH_WAIT_TIMEOUT_MS` | Wajib | Batas tunggu request paralel; nilai operasional harus diuji. |
| `BFF_INGRESS_SECRET` | Opsi desain, belum dipilih | Hanya jika edge dapat menghapus nilai dari client lalu menyuntikkan secret dan origin tidak bisa dibatasi secara network. |
| `API_OTP_BASE_URL` | BLOCKED/opsional | Hanya jika jalur direct/private ke FastAPI berbeda dari `API_BASE_URL`; hostname aktual belum ada. |
| `TRUSTED_PROXY_IPS` | Backend saat ini kosong | Rentang immediate peer yang harus diverifikasi sebelum dipakai; jangan salin CIDR tebakan. |
| `BFF_SESSION_TEST_DB_ISOLATED` | Opsional, integration test | Hanya nilai konfirmasi `CONFIRMED_DISPOSABLE_STAGING`; tidak mengubah runtime config. |
| `BFF_SESSION_TEST_MIGRATION_DATABASE_URL` | Opsional, secret integration test | DSN staging/test migrator yang TLS-verified. |
| `BFF_SESSION_TEST_RUNTIME_DATABASE_URL` | Opsional, secret integration test | DSN role runtime yang berbeda, ke database staging/test yang sama. |
| `BFF_SESSION_TEST_CONNECT_TIMEOUT_MS` | Opsional, integration test | Timeout koneksi eksplisit untuk harness. |

`NEXT_PUBLIC_*` hanya untuk konfigurasi publik. Jangan memasukkan database URL, key, backend
token, session ID, atau OTP ke `NEXT_PUBLIC_*`. Nilai nyata hanya boleh dibuat/dikelola pemilik
di secret store provider setelah Gate 0 disetujui.

## 12. Risiko yang belum terselesaikan dan bukti yang dibutuhkan

| ID | Status | Hasil aktual/bukti yang tersedia | Bukti yang dibutuhkan dan cara memperolehnya | Pemilik tindakan |
|---|---|---|---|---|
| G0-01 | **BLOCKED** | Pemeriksaan lokal hanya menunjukkan variabel runtime/test DSN tidak dikonfigurasi. Tidak ada koneksi atau pemeriksaan Supabase. | Pemilik memastikan project reference staging/test-only; secara read-only memeriksa region, pooler, TLS/CA, baseline schema, dan batas koneksi. Jalankan koneksi TLS dari lingkungan uji setelah kredensial disimpan di secret store; jangan bagikan DSN. | Pemilik proyek/Supabase administrator. |
| G0-02 | **BLOCKED** | Dua template SQL staging disiapkan, belum dijalankan; keberadaan role/schema/grant belum diverifikasi. | Setelah target dikonfirmasi, owner menjalankan provisioning. Harness membuktikan migration/runtime identity berbeda, runtime DDL ditolak, migration registry tidak dapat dibaca runtime, dan runtime tidak memiliki SELECT pada tabel bisnis. | Supabase administrator dan web operator. |
| G0-03 | **BLOCKED** | Tidak ada pemeriksaan Render/Cloudflare atau direct-origin request. Tidak ada perubahan DNS/infrastruktur. | Buktikan hostname/Proxy/TLS dan origin restriction. Uji dari klien eksternal terhadap hostname Cloudflare dan direct Render `onrender.com`; direct access harus ditolak oleh mekanisme yang disetujui. Simpan hasil redacted. | Cloudflare dan Render owner. |
| G0-04 | **BLOCKED** | Immediate peer FastAPI dan trusted header chain belum diamati; `TRUSTED_PROXY_IPS` harus tetap kosong. | Dari staging, rekam peer socket dan header chain secara redacted; uji spoof `CF-Connecting-IP` dan `X-Forwarded-For` melalui edge serta bypass. Aktifkan trust hanya melalui approval backend terpisah setelah peer range pasti. | Backend/FastAPI owner. |
| G0-05 | **BLOCKED** | Jalur BFF→FastAPI belum diuji; kode tidak meneruskan header IP browser. | Kirim controlled request dari BFF staging ke FastAPI, cocokkan client/peer/header chain, dan buktikan rute serta hasil spoof resistance. Jangan meneruskan `CF-Connecting-IP` dari browser. | Web, Render, dan backend owner. |
| G0-06 | **OPEN** | Source config/default menyatakan 30 hari dan setting environment dapat menggantinya. `backend/.env.staging.example` juga menyatakan 30 hari. Deployment staging/production belum dibuktikan. | Backend owner mengambil redacted evidence dari deployment/config actual; verifikasi `REFRESH_TOKEN_TTL_DAYS` dan response refresh; pemilik menyetujui nilai staging. | Product/security owner dan backend owner. |
| G0-07 | **VERIFIED** | Source FastAPI membuktikan refresh non-idempotent, old token `ROTATED`, replay family `REUSE`, dan logout revoke. BFF source/unit test membuktikan ambiguous timeout menjadi `UNCERTAIN` dan no-retry. | Deployment test tetap diperlukan untuk FastAPI timeout/response ambiguity; ini bukan blocker source-contract, tetapi tetap blocker sebelum Phase 3.2. | Backend/FastAPI owner dan web operator. |
| G0-08 | **BLOCKED** | Tidak ada database staging terisolasi/DSN test; tidak ada p95 atau pengukuran pool. | Setelah database terisolasi tersedia, uji beban terbatas dengan total instance dan pool API+web; ukur koneksi aggregate, p95, timeout dan readiness. Sesuaikan pool budget tanpa mengubah kapasitas production. | Supabase, Render, dan web operator. |
| G0-09 | **RISK** | Store down saat logout tidak dapat menjamin row terhapus; cookie clear tidak mencabut salinan cookie yang dicuri. | Fail-closed 503, pemulihan row `REFRESHING`/expired, dan kebijakan operasi untuk revokasi setelah database pulih. |

Backup/restore harus memperlakukan session BFF sebagai state authentication yang dapat dibuang:
restore business data tidak boleh menghidupkan kembali session lama. Backup workflow existing
menargetkan `public`; jika cakupannya berubah, session schema harus dikecualikan atau diinvalidasi
setelah restore.

## 13. Urutan implementasi Phase 3.1–3.6

Gate 0 belum ditutup. Source backend untuk refresh TTL/rotation/reuse, OTP, auth, dan workspace
telah diverifikasi. Provisioning SQL dan migration tidak dijalankan. G0-01 sampai G0-05 serta
G0-08 tetap BLOCKED; G0-06 tetap OPEN menunggu bukti deployment TTL; G0-07 VERIFIED untuk
kontrak source, tetapi deployment test masih diperlukan sebelum Phase 3.2. Rincian hasil dan
blocker ada di
[PHASE_3_1_SESSION_INFRASTRUCTURE.md](./PHASE_3_1_SESSION_INFRASTRUCTURE.md).

### Phase 3.1 — Session infrastructure

Urutan implementasi dan file:

1. Pemilik database menyediakan schema/role dengan
   `web/db/provisioning/0001_staging_roles_and_schema.sql`; setelah verifikasi, migration terpisah
   `web/scripts/migrate-bff-sessions.mjs` menjalankan `web/db/migrations/0001_create_sessions.sql`.
   Runner tidak membuat schema, bukan Alembic, dan bukan auto-run pada startup.
2. `web/src/lib/bff/config.ts`, `crypto.ts`, `session-store.ts`,
   `postgres-session-store.ts`, `postgres-pool.ts`, `session-service.ts`,
   `session-runtime.ts`, `refresh-coordinator.ts`, `cookies.ts`, `csrf.ts`, dan `origin.ts`.
3. Setelah migration, provisioning runtime grants melalui
   `web/db/provisioning/0002_staging_runtime_sessions_grants.sql`.
4. Unit tests memakai test double dan query mocks. Integration harness terpisah
   `web/scripts/run-bff-postgres-integration.mjs` hanya berjalan setelah disposable DB dan dua
   role terverifikasi.

Exit gate: migration hanya membuat objek di `web_bff`; role runtime least-privilege; encryption,
TTL, cookie, storage outage, refresh single-flight dua instance, crash recovery, dan no-retry lulus.
Status executable/infra Gate 0 tidak berubah hanya karena scaffolding kode tersedia.

### Phase 3.2 — Login

Buat/ubah Route Handler login dan service backend client; validasi input; panggil login lalu
`/auth/me`; simpan session sebelum set cookie; response hanya profil aman. Tidak ada auto-retry
login. Jika session store gagal, jangan set cookie dan best-effort revoke backend session.

### Phase 3.3 — Registrasi OTP

Hanya buka setelah G0-03/G0-04/G0-05 terverifikasi. Route BFF menerima request OTP dan meneruskan
IP client tervalidasi hanya melalui jalur yang telah disetujui. Flow backend saat ini adalah
request OTP lalu mengirim OTP langsung ke `/registration/account`; jangan panggil
`/registration/otp/verify` lebih dulu karena account endpoint memverifikasi OTP lagi. Jangan membuat
API `verify` web sampai kontrak backend diubah/diuji.

### Phase 3.4 — Logout

Route logout memvalidasi Origin/CSRF, invalidasi row lokal dan clear cookie, lalu mencoba revoke
backend melalui `/auth/logout`. Jika backend revoke gagal, session lokal tetap mati; log aman dan
jelaskan residual backend token. Jika session store tidak tersedia, jangan melaporkan logout sukses.

### Phase 3.5 — Proteksi dashboard

Gunakan `web/src/proxy.ts` hanya untuk redirect optimistis berbasis keberadaan cookie. Server layout
dan page tetap wajib memvalidasi session store, idle/absolute TTL, backend identity, dan akses
workspace melalui API backend. `404` workspace dipertahankan; jangan mengotorisasi berdasarkan
UUID/role cookie atau profil cache.

### Phase 3.6 — Hardening dan E2E

Selesaikan CSP/security headers, rate limit berbagi store, audit log redacted, recovery/cleanup,
multi-tab, aksesibilitas, dependency/secret scan, dan bukti live Cloudflare/Render. Jangan tandai
OTP web atau staging siap sebelum semua test acceptance dan infrastruktur lulus.

## 14. Acceptance criteria dan test plan

### Database/migration

- Migration web berjalan pada database disposable dan membuat hanya `web_bff.*`; tidak menjalankan
  atau mengubah Alembic.
- Running migration dua kali aman, concurrent migration terserialisasi, dan downgrade tidak
  menyentuh tabel bisnis.
- Runtime role gagal membaca/menulis `public.users`, gagal DDL, dan hanya mengakses tabel session
  yang diperlukan.
- Pool max/timeout tidak melampaui budget aggregate backend + web; DB unavailable menghasilkan
  `503`, tanpa fallback.
- Session DB restore mengharuskan session invalidation/force-login, bukan resurrect session lama.

### Session, cookie, dan crypto

- Cookie berisi opaque ID saja: `HttpOnly`, `Secure`, `SameSite=Lax`, `Path=/`, tanpa `Domain`.
- Session ID di database hanya hash; access/refresh token tidak muncul pada row plaintext, response,
  HTML, RSC payload, browser storage, URL, atau log.
- Nonce unik, AAD terikat row/key/version, key lama dapat decrypt selama rotasi; ciphertext korup
  atau key hilang gagal closed.
- Idle TTL bergerak saat activity, absolute TTL tidak bergerak saat refresh; kedua expiry dicek
  dari waktu database.
- Logout/expired/inactive/reuse menginvalidasi row dan menghapus cookie.

### Lock dan refresh failure

- Simulasikan minimal dua instance dan puluhan request paralel untuk satu session: maksimal satu
  request memakai refresh token, semua request lain membaca hasil tersimpan atau menerima error
  sementara.
- Simulasikan worker crash sebelum panggilan, setelah backend commit sebelum DB update, timeout,
  5xx, response malformed, dan store write failure. Tidak satu pun mengulang token lama; lease
  expired berakhir `UNCERTAIN`/login ulang.
- Simulasikan fencing: worker lama tidak dapat menimpa hasil worker baru.
- Simulasikan backend reuse/401: hapus session lokal, clear cookie, tidak retry.

### CSRF, route, dan IP

- Origin mismatch/missing/null, CSRF salah/expired/session lain, open redirect, cookie/header
  injection, dan body invalid ditolak.
- Protected routes menolak cookie tanpa row, row expired/revoked, dan store failure.
- `proxy.ts` tidak pernah menjadi satu-satunya route guard dan tidak mengakses global session
  state.
- Melalui hostname Cloudflare, kirim spoofed `CF-Connecting-IP`/`X-Forwarded-For`; BFF memakai IP
  yang edge verifikasi dan meneruskan header yang dibangun ulang.
- Akses langsung ke `onrender.com` gagal atau edge-secret tidak valid. FastAPI menolak peer yang
  tidak ada pada trusted ingress; request client IP dan immediate peer dibuktikan di deployment.
- Jalankan tes ini hanya setelah service staging dan DNS/config disetujui; tidak ada tes live
  dilakukan pada Gate 0.

## 15. Keputusan/approval dan langkah berikutnya

| Keputusan | Rekomendasi | Status |
|---|---|---|
| Session store | Supabase PostgreSQL existing, schema terpisah `web_bff` | **RECOMMENDED; akses/identity/role BLOCKED** |
| Migration | Riwayat dan runner terpisah dari Alembic, dimiliki aplikasi web | **RECOMMENDED; tidak dibuat** |
| Cookie/token | Opaque session cookie; token backend AES-256-GCM di server | **RECOMMENDED** |
| Lock/retry | PostgreSQL lease + fencing; tidak retry refresh ambigu | **RECOMMENDED** |
| TTL | Idle 7 hari; absolute 30 hari dan ≤ refresh backend | **MINTA APPROVAL** |
| Cloudflare/Render ingress | Edge-only dengan jalur IP tervalidasi, origin bypass tertutup | **BLOCKED: capability dan endpoint belum dibuktikan** |
| Aktivasi OTP BFF | Jangan aktifkan sampai peer trust backend terbukti | **BLOCKED** |

Rekomendasi tindakan:

1. Pemilik mengonfirmasi project Supabase staging yang tepat dan mengizinkan pemeriksaan read-only;
   jangan mengirim credential melalui chat.
2. Konfirmasi role least-privilege, pooler/TLS/CA, schema access, dan connection limit. Jika role
   BFF tidak dapat dibatasi pada `web_bff`, jangan gunakan database yang sama untuk session store.
3. Verifikasi opsi ingress Render/Cloudflare dan direct/private BFF→FastAPI. Tetapkan peer/trusted
   ingress berdasarkan bukti, bukan perkiraan.
4. Pemilik menyetujui schema name, TTL, key rotation/restore policy, dan deployment secret handling.
5. Setelah Gate 0 terbuka, implementasikan Phase 3.1 dahulu dan jalankan tes concurrency serta crash
   recovery sebelum login/OTP.

Tidak ada migration, secret, konfigurasi, provider, database, backend, Android, DNS, Render, atau
Cloudflare yang dibuat/diubah pada keputusan ini. Tidak ada commit atau push.
