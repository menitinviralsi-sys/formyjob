# FormyJob Web — Phase 2: Audit Kontrak API dan Desain BFF

Tanggal: 15 Desember 2026

Status: **READ-ONLY / DESIGN ONLY**

Baseline: branch `main`, HEAD `e473c31` (`feat(web): add phase 1 web foundation`), sama dengan `origin/main` saat audit. Worktree sudah memiliki perubahan lokal sebelum audit; kontrak diverifikasi dari file yang sedang ada, dan tidak ada perubahan selain laporan ini yang dibuat oleh tugas.

Dokumen ini adalah hasil audit statis terhadap kode backend dan dokumentasi yang ada, lalu
dilanjutkan dengan desain Next.js BFF. Tidak ada endpoint, request, response, header, atau perilaku
yang dikarang. Setiap klaim diberi sumber file. Perilaku yang tidak dapat dibuktikan dari kode
ditandai **GAP**. Tidak ada backend, database, Android, Supabase, Resend, Cloudflare, DNS, atau
Render yang diubah.

## 0. Ringkasan eksekutif

Kontrak autentikasi yang benar-benar tersedia adalah:

- Login email/password yang mengembalikan access token JWT dan refresh token opaque.
- Refresh token rotation dengan reuse detection berbasis family.
- Logout yang hanya mencabut satu refresh session dan membutuhkan access token yang masih valid.
- Profil read-only melalui `GET /auth/me`.
- Registrasi publik dengan OTP email dan provisioning Personal Workspace.
- Workspace list/detail read-only yang memakai bearer token.

Kontrak tersebut **cukup** untuk membangun BFF dengan cookie sesi opaque, asalkan tiga hal
diselesaikan lebih dahulu:

1. **Session store server-side yang durable belum ada.** BFF tidak boleh menyimpan token di
   cookie, localStorage, atau memori proses. Diperlukan Redis/KV atau tabel session yang disetujui.
2. **Pemanggilan berurutan `/registration/otp/verify` lalu `/registration/account` gagal.**
   Verify mengubah challenge menjadi `VERIFIED`, sedangkan pembuatan akun memverifikasi OTP lagi
   dengan mencari challenge `PENDING`. BFF dapat memakai flow yang tersedia sekarang—request OTP,
   lalu kirim OTP langsung ke `/registration/account`; perubahan backend hanya diperlukan jika UI
   memang mensyaratkan langkah verify terpisah.
3. **Rantai `CF-Connecting-IP` dari browser ke BFF ke backend belum aman.** Backend mempercayai
   header tersebut dan `TRUSTED_PROXY_IPS` default kosong. BFF juga tidak boleh meneruskannya
   melalui Cloudflare karena Cloudflare akan menimpanya dengan IP egress BFF.

Tanpa penyelesaian tiga hal di atas, Phase 3 berisiko menghasilkan sesi yang tidak dapat di-revoke,
refresh yang saling mencabut family, atau rate limit OTP yang bisa dilewati.

### Verdict

**Layak dilanjutkan ke Phase 3 setelah keputusan arsitektur dan pemilihan flow OTP.** Flow OTP dapat
menggunakan endpoint yang ada tanpa perubahan backend jika UI mengirim OTP langsung bersama
permintaan pembuatan akun.

Phase 3 tidak boleh dimulai dengan asumsi bahwa session store dapat dibuat sambil jalan. Session
store, kunci enkripsi, topologi IP, dan keputusan alur registrasi harus disetujui lebih dahulu.

## 1. Metode audit dan batas bukti

Sumber utama:

| Area | File |
|---|---|
| Aturan repo | `AGENTS.md`, `web/AGENTS.md` |
| Dokumentasi backend/web | `backend/README.md`, `web/README.md` |
| Route autentikasi | `backend/app/api/auth.py` |
| Service autentikasi | `backend/app/services/authentication.py` |
| Token JWT | `backend/app/core/tokens.py` |
| Schema autentikasi | `backend/app/schemas/auth.py` |
| Route registrasi/OTP | `backend/app/api/account_registration.py` |
| Service registrasi/OTP | `backend/app/services/account_registration.py` |
| Schema registrasi | `backend/app/schemas/account_registration.py` |
| Client IP | `backend/app/core/client_ip.py` |
| Konfigurasi | `backend/app/core/config.py` |
| Workspace | `backend/app/api/workspaces.py`, `backend/app/schemas/workspaces.py` |
| Otorisasi bearer | `backend/app/api/dependencies/auth.py` |
| Bukti Android | `android/app/src/main/java/id/mfahmifauzy/formyjob/feature/auth/RegistrationActivity.java` |
| Bukti tes kontrak | `backend/tests/integration/test_auth_identity.py`, `backend/tests/integration/test_otp_expiry_and_lifecycle.py`, `backend/tests/unit/test_registration_client_ip_api.py` |
| Dokumen deployment | `docs/deployment/ENVIRONMENT_VARIABLES.md` |
| Kontrak yang didokumentasikan | `docs/API_CONTRACT.md` |
| Fondasi web | `docs/web/PHASE_1_FOUNDATION.md`, `web/src/lib/api/client.ts` |
| Konvensi Next.js 16 | `web/node_modules/next/dist/docs/app/api-reference/file-conventions/proxy.md` |

Batas bukti:

- Tidak ada request HTTP yang dijalankan ke backend.
- Tidak ada database, Redis, Supabase, Resend, Cloudflare, atau Render yang diakses.
- Status code dan bentuk error dibaca dari handler, exception, dan schema Pydantic.
- File autentikasi backend tidak berbeda dari HEAD; perubahan lokal yang relevan pada `backend/app/core/config.py` dan `backend/app/main.py` hanya menambah validasi origin `FRONTEND_URL` dan CORS. Perubahan lokal lain di Android/backend/docs tetap dipertahankan dan tidak menjadi dasar untuk mengubah kontrak backend.
- Perilaku runtime Cloudflare/Render belum diverifikasi; bagian tersebut ditandai **GAP**.
- Pengujian otomatis Phase 2 tidak dijalankan karena tidak ada kode yang diubah.

## 2. Kontrak endpoint aktual

Base path: `/api/v1`.

Semua request dan response menggunakan JSON kecuali respons `204 No Content`. FastAPI menghasilkan
error `HTTPException` dalam bentuk:

```json
{ "detail": "pesan" }
```

Error validasi Pydantic menggunakan `detail` berupa array:

```json
{
  "detail": [
    {
      "loc": ["body", "email"],
      "msg": "value is not a valid email address",
      "type": "value_error"
    }
  ]
}
```

BFF tidak boleh menganggap semua error selalu JSON. Proxy, timeout, atau Render dapat menghasilkan
HTML/teks. Karena itu BFF wajib memeriksa `Content-Type` sebelum mem-parse body.

Status di tabel adalah status yang ditangani eksplisit oleh endpoint/dependency. Error database,
runtime, atau kegagalan tak terduga lain tidak dinormalisasi sebagai kontrak endpoint dan dapat
menghasilkan respons `500` dari framework atau infrastruktur; bentuk body upstream tersebut adalah **GAP**.

### 2.1 Tabel ringkas endpoint

| Method | Path | Auth | Request | Success | Error utama | `operation_id` |
|---|---|---|---|---|---|---|
| `POST` | `/auth/login` | Tidak | `{email, password}` | `200 TokenResponse` | `401`, `422`, `503` | Tidak |
| `POST` | `/auth/refresh` | Tidak | `{refresh_token}` | `200 TokenResponse` | `401`, `422`, `503` | Tidak |
| `POST` | `/auth/logout` | Bearer access | `{refresh_token}` | `204` | `401`, `403`, `422` | Tidak |
| `GET` | `/auth/me` | Bearer access | — | `200 CurrentUserResponse` | `401`, `403` | Tidak |
| `POST` | `/registration/otp/request` | Tidak | `{email}` | `202 {status}` | `400`, `422`, `429`, `503` | Tidak |
| `POST` | `/registration/otp/verify` | Tidak | `{email, otp}` | `200 {status:"VERIFIED"}` | `400`, `410`, `422`, `429` | Tidak |
| `POST` | `/registration/account` | Tidak | `{email, otp, password, confirm_password}` | `200 RegistrationResponse` | `409`, `422`, `500` | Tidak |
| `GET` | `/workspaces` | Bearer access | — | `200 WorkspaceSummary[]` | `401`, `403` | Tidak |
| `GET` | `/workspaces/{workspace_id}` | Bearer access | UUID path | `200 WorkspaceDetail` | `401`, `403`, `404` | Tidak |

`operation_id` tidak dipakai oleh autentikasi, registrasi, maupun workspace read. Detailnya ada di
bagian 2.6.

### 2.2 Token, lifetime, dan header

| Item | Nilai aktual | Sumber |
|---|---|---|
| Access token | JWT HS256 | `backend/app/core/tokens.py` |
| Access TTL default | 15 menit | `ACCESS_TOKEN_TTL_MINUTES=15` |
| Access TTL range | 1–1440 menit | `backend/app/core/config.py` |
| Access claims | `sub`, `email`, `global_role`, `type="access"`, `iss`, `aud`, `iat`, `exp`, `jti` | `backend/app/core/tokens.py` |
| Issuer default | `TUNTAS` | `JWT_ISSUER` |
| Audience default | `tuntas-api` | `JWT_AUDIENCE` |
| Refresh token | Opaque `token_urlsafe(48)` | `backend/app/services/authentication.py` |
| Refresh TTL default | 30 hari | `REFRESH_TOKEN_TTL_DAYS=30` |
| Refresh TTL range | 1–365 hari | `backend/app/core/config.py` |
| Refresh storage | SHA-256 hash, bukan token mentah | `auth_refresh_sessions.token_hash` |
| Refresh family | Satu `family_id` per login, dipertahankan saat rotasi | `auth_refresh_sessions.family_id` |
| `expires_in` | Hanya access token, dalam detik | `create_access_token` |
| `token_type` | `"bearer"` | `TokenResponse` |
| Login header | `Content-Type: application/json` | Route |
| Protected header | `Authorization: Bearer <access_token>` | `HTTPBearer` |
| Refresh 401 header | `WWW-Authenticate: Bearer` | `backend/app/api/auth.py` |
| `/auth/me` 401 header | `WWW-Authenticate: Bearer` | `backend/app/api/dependencies/auth.py` |
| Login 401 header | Tidak ada | `backend/app/api/auth.py` |

Catatan penting:

- `expires_in` **tidak** memberi tahu umur refresh token. BFF harus memakai TTL konfigurasinya
  sendiri atau tidak bergantung pada nilai itu; backend tetap menjadi penentu validitas.
- Backend tidak memiliki batas absolut per family. Setiap rotasi memperpanjang refresh session
  selama `REFRESH_TOKEN_TTL_DAYS`. BFF harus menerapkan absolute session cap sendiri agar sesi
  tidak hidup tanpa batas.
- Access token tidak dapat dicabut. Logout hanya mencabut refresh session. Access token yang sudah
  bocor tetap berlaku sampai `exp`.
- `global_role` di dalam JWT adalah snapshot saat token dibuat. Otorisasi backend tetap memakai
  user dari database pada setiap request, jadi perubahan role berlaku pada request berikutnya,
  tetapi UI tidak boleh memakai klaim JWT sebagai sumber otorisasi.

### 2.3 Autentikasi

#### `POST /auth/login`

Request:

```json
{
  "email": "user@example.com",
  "password": "rahasia-minimal-1-karakter"
}
```

Validasi: `email` harus `EmailStr`; `password` 1–1024 karakter; `extra="forbid"`.

Response `200`:

```json
{
  "access_token": "<jwt>",
  "refresh_token": "<opaque>",
  "token_type": "bearer",
  "expires_in": 900
}
```

Error:

| Status | Body | Kondisi |
|---|---|---|
| `401` | `{"detail":"Invalid email or password"}` | Password salah, email tidak ada, akun tidak aktif, akun dihapus, atau sedang lockout |
| `422` | `{"detail":[...]}` | Validasi schema gagal |
| `503` | `{"detail":"Authentication is unavailable"}` | `RuntimeError` saat login, termasuk JWT secret tidak tersedia |

Perilaku tambahan:

- Lockout default: 5 percobaan gagal dalam 15 menit, blokir 15 menit.
- Respons lockout sengaja tidak dibedakan dari kredensial salah.
- Login sukses menghapus counter kegagalan dan memperbarui `last_login_at`.
- Setiap login membuat refresh session baru dengan `family_id` baru.
- Login tidak memerlukan `CF-Connecting-IP`.
- Login tidak mengembalikan profil user. Profil harus diambil melalui `/auth/me`.

#### `POST /auth/refresh`

Request:

```json
{ "refresh_token": "<opaque 32-512 karakter>" }
```

Response `200`: sama dengan `TokenResponse`, tetapi kedua token baru.

Error:

| Status | Body | Kondisi |
|---|---|---|
| `401` | `{"detail":"Invalid refresh session"}` + `WWW-Authenticate: Bearer` | Token tidak dikenal, sudah revoked, expired, akun tidak aktif/dihapus, atau reuse |
| `422` | `{"detail":[...]}` | Panjang token di luar 32–512 |
| `503` | `{"detail":"Authentication is unavailable"}` | `RuntimeError` saat refresh |

Perilaku rotasi:

1. Token masuk di-hash SHA-256.
2. Row dicari dengan `SELECT ... FOR UPDATE`.
3. Jika token masih aktif dan user `ACTIVE`, dibuat refresh session baru dengan `family_id` yang
   sama, expiry baru sesuai `REFRESH_TOKEN_TTL_DAYS` (default 30 hari), dan token lama ditandai
   `revoked_reason="ROTATED"`, `rotated_at`, serta `replaced_by_session_id`.
4. Jika token lama yang sudah `ROTATED` dipakai lagi, semua session aktif dalam family tersebut
   dicabut dengan `revoked_reason="REUSE"`, lalu request menghasilkan `401`.
5. Jika token sudah `LOGOUT` atau `REVOKED`, request menghasilkan `401` tanpa mencabut family.
6. Jika token expired, row ditandai `REVOKED` dan menghasilkan `401`.
7. Jika akun tidak aktif/dihapus, row ditandai `ACCOUNT_REVOKED` dan menghasilkan `401`.

Konsekuensi untuk BFF: dua refresh paralel dengan token yang sama **tidak aman**. Request pertama
akan merotasi token; request kedua melihat token `ROTATED` dan mencabut seluruh family. BFF wajib
melakukan single-flight per session, termasuk antar-tab dan antar-instance.

#### `POST /auth/logout`

Header: `Authorization: Bearer <access_token>`.

Request:

```json
{ "refresh_token": "<opaque>" }
```

Response: `204 No Content`, tanpa body.

Perilaku:

- Access token harus valid dan akun harus `ACTIVE`; jika tidak, `401` atau `403`.
- Refresh token dicari berdasarkan hash **dan** `user_id` pemilik access token.
- Token tidak dikenal atau milik user lain menghasilkan `204` (idempotent, tidak membocorkan
  keberadaan token).
- Hanya session yang cocok yang dicabut dengan `revoked_reason="LOGOUT"`.
- Family lain, session lain, dan access token tidak dicabut.
- Tidak ada endpoint logout-all, session list, atau revoke-by-id.

Implikasi BFF: jika access token sudah expired saat user menekan logout, BFF harus refresh terlebih
dahulu untuk mendapatkan access token baru, lalu memanggil logout. Jika refresh gagal, sesi backend
sudah tidak dapat dipakai; BFF tetap menghapus sesi lokal dan cookie.

#### `GET /auth/me`

Header: `Authorization: Bearer <access_token>`.

Response `200`:

```json
{
  "id": "UUID",
  "email": "user@example.com",
  "global_role": "PERSONAL",
  "account_status": "ACTIVE",
  "last_login_at": "2026-12-15T08:00:00Z"
}
```

`last_login_at` dapat `null`.

Error:

| Status | Body | Kondisi |
|---|---|---|
| `401` | `{"detail":"Authentication required"}` | Header bearer tidak ada |
| `401` | `{"detail":"Invalid or expired access token"}` | Token invalid/expired/user dihapus |
| `403` | `{"detail":"Account is not active"}` | `account_status != ACTIVE` |

Tidak ada endpoint update profil, avatar, nama, telepon, atau password di kontrak saat ini.

### 2.4 Registrasi dan OTP

#### `POST /registration/otp/request`

Request:

```json
{ "email": "user@example.com" }
```

Header yang relevan: `CF-Connecting-IP` (wajib di staging/production).

Response `202`:

```json
{ "status": "If the email is eligible, a verification code has been sent" }
```

Error:

| Status | Body | Kondisi |
|---|---|---|
| `400` | `{"detail":"Client identity could not be verified"}` | Header IP hilang, duplikat, malformed, atau peer tidak tepercaya |
| `422` | `{"detail":[...]}` | Email tidak valid |
| `429` | `{"detail":"Please wait before requesting another code"}` | Resend cooldown atau rate limit |
| `503` | `{"detail":"Email service is unavailable"}` | Pengiriman email gagal |

Perilaku:

- OTP default 8 digit, expiry 5 menit, maksimum 5 percobaan per challenge, cooldown resend 60 detik.
- Rate limit: 10 request per email per 15 menit; 20 request per IP per 15 menit; pelanggaran
  memblokir 15 menit.
- Request baru setelah cooldown akan menginvalidasi challenge `PENDING` sebelumnya.
- Challenge disimpan sebelum email dikirim. Jika email gagal, endpoint `503` tetapi challenge dan
  cooldown sudah terbentuk.
- Endpoint ini **tidak** memeriksa apakah email sudah memiliki akun. Email yang sudah terdaftar
  tetap dapat menerima kode; duplicate baru terdeteksi di `/registration/account`.
- Respons `202` bersifat generik untuk mengurangi enumerasi.

#### `POST /registration/otp/verify`

Request:

```json
{ "email": "user@example.com", "otp": "12345678" }
```

Header: `CF-Connecting-IP` (wajib di staging/production).

Response `200`:

```json
{ "status": "VERIFIED" }
```

Error:

| Status | Body | Kondisi |
|---|---|---|
| `400` | `{"detail":"Client identity could not be verified"}` | IP tidak tepercaya |
| `410` | `{"detail":"Verification code has expired"}` | Challenge expired |
| `422` | `{"detail":"Invalid verification code"}` | Kode salah, challenge tidak ada, atau purpose/key tidak valid |
| `429` | `{"detail":"Verification attempt limit reached"}` | Attempt limit atau rate limit |
| `422` | `{"detail":[...]}` | Validasi schema gagal |

Perilaku: kode yang benar mengubah challenge `PENDING` menjadi `VERIFIED` dan mengisi
`verified_at`. Endpoint tidak mengembalikan grant, token, atau ID challenge. Verify memakai counter
rate limit terpisah: 10 percobaan per email dan 20 per IP dalam 15 menit, ditambah maksimum 5
percobaan per challenge.

**GAP kritis:** `/registration/account` memanggil `register_personal_account`, yang pada gilirannya
memanggil `verify_registration_otp`. Fungsi itu hanya mencari challenge berstatus `PENDING`. Setelah
`/registration/otp/verify`, challenge sudah `VERIFIED`, sehingga pemanggilan account berikutnya
mendapat `422` (`OtpInvalid`). Android saat ini tidak memanggil verify sebelum account; ia mengirim
OTP langsung ke `/registration/account`. Lihat
`android/.../RegistrationActivity.java` baris 167–172 dan
`backend/app/services/account_registration.py` baris 559–573.

#### `POST /registration/account`

Request:

```json
{
  "email": "user@example.com",
  "otp": "12345678",
  "password": "minimal-12-karakter",
  "confirm_password": "minimal-12-karakter"
}
```

Validasi:

- `email`: `EmailStr`.
- `otp`: 6–10 karakter (kode aktual 8 digit).
- `password` dan `confirm_password`: 12–1024 karakter dan harus sama.
- `extra="forbid"`.

Response `200`:

```json
{
  "id": "UUID",
  "email": "user@example.com",
  "global_role": "PERSONAL"
}
```

Error:

| Status | Body | Kondisi |
|---|---|---|
| `409` | `{"detail":"Registration is not available"}` | Email sudah memiliki akun |
| `422` | `{"detail":"Registration could not be completed"}` | OTP invalid/expired, password policy, atau kegagalan registrasi lain |
| `422` | `{"detail":[...]}` | Validasi schema/password mismatch |
| `500` | `{"detail":"Account provisioning failed"}` | User tidak ditemukan setelah pembuatan |

Perilaku:

- Endpoint ini **tidak** memakai `CF-Connecting-IP`.
- Endpoint ini **tidak** mengembalikan access/refresh token.
- Akun dibuat dengan `global_role="PERSONAL"`, `account_status="ACTIVE"`, dan Personal Workspace.
- Challenge diubah menjadi `CONSUMED`.
- Klien harus login terpisah setelah registrasi berhasil.
- Jika email sudah terdaftar tetapi OTP tidak valid, error yang muncul bisa `422`, bukan `409`,
  karena verifikasi OTP dilakukan sebelum pengecekan duplicate.

Alur yang benar untuk Phase 3 saat ini:

```text
POST /registration/otp/request
        ↓
POST /registration/account  (kirim OTP di sini; jangan panggil /otp/verify)
        ↓
200 {id,email,global_role}
        ↓
POST /auth/login
```

Jika produk memerlukan langkah UI "verifikasi OTP" terpisah, backend harus diubah lebih dahulu agar
`/registration/account` menerima challenge `VERIFIED` atau `/registration/otp/verify` mengembalikan
grant yang dapat dipakai. Perubahan itu **di luar Phase 2** dan memerlukan approval.

#### Catatan invitation

Endpoint invitation memang tersedia (`/invitations/otp/request`, `/invitations/otp/verify`,
`/invitations/available`, `/invitations/{id}/accept`), dan verify invitation mengembalikan
`grant_id`. Namun alur invitation bukan bagian dari urutan Phase 3 yang diminta. Registrasi publik
di `/registration/account` selalu membuat `PERSONAL`, bukan role invitation. Jika web nanti harus
mendukung undangan, diperlukan desain terpisah; jangan mencampurkannya dengan form registrasi publik.

### 2.5 Workspace

#### `GET /workspaces`

Header: `Authorization: Bearer <access_token>`.

Response `200`: array `WorkspaceSummary`:

```json
[
  {
    "id": "UUID",
    "workspace_type": "PERSONAL",
    "name": "Personal Workspace",
    "status": "ACTIVE",
    "workspace_role": "OWNER",
    "revision": 1,
    "mutations_allowed": true,
    "organization_position": "OWNER"
  }
]
```

Field:

| Field | Tipe | Catatan |
|---|---|---|
| `id` | UUID | ID workspace |
| `workspace_type` | string | `PERSONAL` atau `TEAM` |
| `name` | string | Personal selalu `"Personal Workspace"` |
| `status` | string | Personal `ACTIVE`; Team `ACTIVE`/`CLOSED` (SUSPENDED disembunyikan) |
| `workspace_role` | string/null | `OWNER`/`ADMIN`/`MEMBER`; null untuk SUPER_ADMIN yang bukan member |
| `revision` | integer | Revisi workspace |
| `mutations_allowed` | boolean | `true` hanya jika Team `ACTIVE`; Personal selalu `true` |
| `organization_position` | string/null | `OWNER`/`MANAGER`/`SPV`/`STAFF` atau null |

Perilaku otorisasi:

- Personal Workspace hanya muncul untuk owner dan jika belum dihapus.
- Team Workspace hanya muncul jika user memiliki membership `ACTIVE` dan Team tidak dihapus serta
  berstatus `ACTIVE` atau `CLOSED`.
- `SUPER_ADMIN` melihat semua Team Workspace `ACTIVE`/`CLOSED`, meskipun bukan member. Karena itu,
  `workspace_role` bisa null dan `mutations_allowed` harus dihormati.
- Team `SUSPENDED` dan soft-deleted tidak muncul.
- Team `CLOSED` tetap dapat dibaca dengan `mutations_allowed=false`.

Error: `401`/`403` dari dependency autentikasi.

#### `GET /workspaces/{workspace_id}`

Response `200`:

```json
{
  "id": "UUID",
  "workspace_type": "TEAM",
  "name": "Nama Tim",
  "status": "ACTIVE",
  "workspace_role": "MEMBER",
  "revision": 3,
  "mutations_allowed": true,
  "owner_user_id": "UUID",
  "updated_at": "2026-12-15T08:00:00Z",
  "organization_position": "STAFF"
}
```

Error:

| Status | Body | Kondisi |
|---|---|---|
| `404` | `{"detail":"Workspace not found"}` | Workspace tidak ada, soft-deleted, SUSPENDED, atau user bukan member |
| `401` | `{"detail":"Authentication required"}` / invalid token | Bearer tidak ada/invalid |
| `403` | `{"detail":"Account is not active"}` | Akun tidak aktif |

Catatan: non-member dan workspace yang tidak ada sama-sama `404` untuk mengurangi kebocoran
keberadaan workspace. BFF harus mempertahankan perilaku ini, bukan mengubahnya menjadi `403`.

### 2.6 `operation_id`

`operation_id` **tidak berlaku** untuk:

- `/auth/login`, `/auth/refresh`, `/auth/logout`, `/auth/me`.
- `/registration/otp/request`, `/registration/otp/verify`, `/registration/account`.
- `GET /workspaces`, `GET /workspaces/{workspace_id}`.

`operation_id` berlaku untuk mutasi yang membutuhkan idempotensi, misalnya:

- `POST /workspaces` — field `operation_id` (UUID) di body.
- Mutasi matter/task/follow-up — field `operation_id` sesuai schema masing-masing.
- `POST /sync/conflicts/{id}/resolve` — `resolution_operation_id`.

Aturan untuk BFF Phase 3 dan seterusnya:

- `operation_id` adalah UUID yang dibuat klien, bukan header.
- Satu `operation_id` mewakili satu niat pengguna dan harus dipakai ulang pada retry niat yang sama.
- Jangan membuat `operation_id` baru untuk setiap percobaan HTTP; itu merusak idempotensi.
- Jangan memakai `operation_id` sebagai session ID atau CSRF token.

### 2.7 Endpoint yang tidak tersedia

Tidak ditemukan endpoint untuk:

- Logout semua session / revoke semua refresh token.
- Daftar session aktif atau refresh-token introspection.
- Update profil, nama, avatar, telepon, atau password.
- Refresh token dengan grant/idempotency key.
- Cek status OTP tanpa mengubah state.
- Workspace read yang dapat di-cache publik.

Semua fitur di atas tidak boleh muncul di UI Phase 3 sebagai tombol yang terlihat berfungsi.

## 3. Diagram alur login dan refresh

### 3.1 Login melalui BFF

```mermaid
sequenceDiagram
    autonumber
    participant B as Browser
    participant W as Next.js BFF
    participant S as Session Store
    participant A as FastAPI

    B->>W: GET /login
    W-->>B: HTML + CSRF token (no-store)
    B->>W: POST /api/bff/auth/login + Origin + X-CSRF-Token
    W->>W: validasi origin, CSRF, Zod, rate limit
    W->>A: POST /api/v1/auth/login
    alt 200
        A-->>W: access_token, refresh_token, expires_in
        W->>A: GET /api/v1/auth/me (Bearer access)
        alt /auth/me 200
            A-->>W: user
            W->>S: buat session baru (token terenkripsi, TTL)
            W-->>B: 200 {user} + Set-Cookie __Host-fj_session
        else /auth/me gagal
            W->>A: POST /api/v1/auth/logout (best effort)
            W->>S: hapus session (jika sudah dibuat)
            W-->>B: 502/503 (tanpa cookie sesi)
        end
    else 401
        A-->>W: 401 Invalid email or password
        W-->>B: 401 error generik
    else 503/timeout
        A-->>W: 503 / tidak ada respons
        W-->>B: 503 AUTH_UPSTREAM_UNAVAILABLE
    end
```

Catatan desain:

- BFF memanggil `/auth/me` setelah login agar profil yang dikembalikan ke browser berasal dari
  backend, bukan dari decoding JWT yang belum diverifikasi.
- Jika `/auth/me` gagal karena `401`, login dianggap gagal dan refresh session baru dicabut.
- Jika `/auth/me` gagal karena `503`/timeout, BFF tidak boleh mengembalikan cookie setengah jadi.
  Session dihapus dan user diminta mencoba lagi.
- Login tidak boleh membuat session sebelum access/refresh token berhasil disimpan.

### 3.2 Refresh single-flight

```mermaid
sequenceDiagram
    autonumber
    participant B as Browser
    participant W as BFF instance
    participant L as Store + Lock
    participant A as FastAPI

    B->>W: Request terautentikasi (Cookie sesi)
    W->>L: load session + cek idle/absolute expiry
    alt access token masih > 60 detik
        W->>A: request dengan Bearer access
        A-->>W: response
        W-->>B: response (tanpa token)
    else access token hampir/sudah expired
        W->>L: acquire refresh lock (per session)
        W->>L: re-read session
        alt worker lain sudah refresh
            L-->>W: access token baru
            W->>A: ulangi request asli sekali (idempotent)
            A-->>W: response
            W-->>B: response (tanpa token)
        else masih perlu refresh
            W->>A: POST /auth/refresh {refresh_token}
            alt 200
                A-->>W: access + refresh baru
                W->>L: CAS update token terenkripsi + expiry
                W->>A: ulangi request asli sekali (idempotent)
                A-->>W: response
                W-->>B: response (tanpa token)
            else 401
                A-->>W: Invalid refresh session
                W->>L: hapus session
                W-->>B: 401 SESSION_EXPIRED + clear cookie
            else timeout / 5xx
                A-->>W: ambigu
                W->>L: tandai UNCERTAIN
                W-->>B: 503 (tanpa retry)
            end
        end
    end
```

Aturan:

- Hanya satu refresh per session pada satu waktu.
- Lock harus berlaku antar-tab (session yang sama) dan antar-instance BFF.
- Jika worker lain sudah menyelesaikan refresh, worker kedua memakai access token yang sudah
  diperbarui, bukan memanggil `/auth/refresh` lagi.
- Original request boleh diulang **satu kali** setelah refresh berhasil, tetapi hanya jika request
  itu idempotent (GET) atau memiliki `operation_id`/mekanisme idempotensi. Jangan retry POST
  non-idempotent secara otomatis.
- Jangan mengulang refresh. Jangan mengulang request yang gagal `401` setelah refresh.
- Jika refresh `401`, sesi dianggap mati. Hapus session dan cookie.
- Jika refresh timeout, jangan retry dengan refresh token lama. Tandai sesi tidak pasti dan minta
  user login ulang.

### 3.3 Reuse detection

```mermaid
flowchart TD
    R[Refresh token diterima] --> H[Hash token]
    H --> Q[SELECT ... FOR UPDATE]
    Q --> N{Row ditemukan?}
    N -- Tidak --> E[401 Invalid refresh session]
    N -- Ya --> V{revoked_at?}
    V -- Belum --> X{expired?}
    X -- Ya --> ER[Revoke REVOKED, 401]
    X -- Tidak --> U{User aktif?}
    U -- Tidak --> AR[Revoke ACCOUNT_REVOKED, 401]
    U -- Ya --> OK[Rotate: new token, family sama]
    V -- Sudah, ROTATED --> RE[Revoke semua session aktif di family sebagai REUSE]
    RE --> E
    V -- Sudah, LOGOUT/REVOKED --> E
```

Kesimpulan: replikasi refresh token ke dua request paralel bukan hanya menghasilkan error, tetapi
dapat mencabut seluruh family. Ini alasan utama single-flight wajib.

Protokol lock juga harus fail-closed saat worker mati: tulis state `REFRESHING` secara atomik
sebelum memanggil backend dan ikat lock ke owner/fencing version. Request lain menunggu lalu
membaca ulang record. Jika lease habis sementara hasil refresh belum tersimpan, ubah sesi menjadi
`UNCERTAIN`; lease yang habis **tidak** boleh memberi worker lain izin memakai refresh token lama.
Setelah lock owner mendapat respons sukses, simpan kedua token baru dengan compare-and-swap sebelum
melepaskan lock. Respons terlambat dari owner lama harus ditolak oleh fencing/version check.

## 4. Desain cookie dan session lifecycle

### 4.1 Prinsip

1. Browser **hanya** menerima satu cookie autentikasi: session ID opaque.
2. Access token dan refresh token tidak pernah dikirim ke browser, tidak masuk RSC payload, tidak
   masuk `localStorage`, `sessionStorage`, atau JavaScript.
3. Session ID bukan bearer token backend. Nilainya hanya berarti jika ada row session di store
   server-side.
4. Token backend disimpan terenkripsi di store, bukan plaintext.
5. Tidak ada fallback ke cookie yang berisi token terenkripsi. Jika store tidak tersedia, BFF
   fail-closed dengan `503`, bukan menebak sesi dari cookie.

### 4.2 Cookie

| Atribut | Nilai |
|---|---|
| Nama | `__Host-fj_session` |
| Nilai | 32 byte acak, base64url (opaque, bukan JWT) |
| `HttpOnly` | Ya |
| `Secure` | Ya |
| `SameSite` | `Lax` |
| `Path` | `/` |
| `Domain` | Tidak diset (wajib untuk prefix `__Host-`) |
| `Max-Age` | Absolute TTL, default usulan 30 hari; idle 7 hari tetap ditegakkan server-side |
| `Expires` | Tidak perlu jika `Max-Age` dipakai |
| `Priority` | `High` (opsional) |

Tidak ada cookie kedua untuk CSRF. CSRF token bukan cookie; ia dikirim melalui HTML server-rendered
atau endpoint same-origin dan disimpan hanya di memori/form. Dengan begitu, persyaratan "browser
hanya menerima session cookie" tetap terpenuhi.

Untuk pengembangan lokal, jika browser menolak `__Host-`/`Secure` pada `http://localhost`, gunakan
nama `fj_session` tanpa prefix dan tanpa `Secure` **hanya** saat `NODE_ENV=development`. Jangan
melonggarkan atribut ini di staging/production.

### 4.3 Session record

Minimal field yang harus disimpan:

| Field | Tujuan |
|---|---|
| `session_id_hash` | SHA-256 dari session ID; primary key |
| `user_id` | UUID user dari `/auth/me` |
| `email` | Cache profil untuk UI |
| `global_role` | Cache tampilan, bukan otorisasi |
| `access_token_ciphertext` | Access token terenkripsi |
| `access_token_iv` / `tag` | Nonce dan authentication tag AES-GCM |
| `access_expires_at` | Waktu expiry access |
| `refresh_token_ciphertext` | Refresh token terenkripsi |
| `refresh_token_iv` / `tag` | Nonce dan authentication tag |
| `refresh_expires_at` | Perkiraan expiry refresh (opsional, backend tetap penentu) |
| `created_at` | Waktu login |
| `last_seen_at` | Aktivitas terakhir |
| `idle_expires_at` | Batas idle |
| `absolute_expires_at` | Batas absolut sesi |
| `refresh_state` | `IDLE`, `REFRESHING`, atau `UNCERTAIN` |
| `version` | CAS untuk update paralel |
| `lock_owner` / `lock_expires_at` | Distributed lock (jika store mendukung) |

Enkripsi:

- AES-256-GCM.
- Key 32 byte dari secret `BFF_SESSION_ENCRYPTION_KEY`, tidak pernah di source code.
- Nonce acak 96-bit per enkripsi.
- AAD mengikat ciphertext ke `session_id_hash` dan nama field.
- Simpan `key_version` agar rotasi key mungkin dilakukan tanpa memutus semua sesi.
- Session ID di-hash dengan SHA-256 sebelum disimpan; kebocoran store tidak langsung memberi cookie
  yang valid.

### 4.4 Siklus hidup

| State | Trigger | Aksi BFF |
|---|---|---|
| Anonymous | Tidak ada cookie | Route publik; redirect ke login untuk route terproteksi |
| Authenticated | Login sukses | Buat session ID baru, simpan token, set cookie, rotasi CSRF |
| Active | Request dengan access valid | Update `last_seen_at`/idle expiry secara periodik |
| Refreshing | Access < 60 detik | Single-flight refresh, update token, retry request sekali |
| Expired | Idle/absolute expiry | Hapus session, clear cookie, `401 SESSION_EXPIRED` |
| Revoked | Refresh `401` | Hapus session, clear cookie, redirect login |
| Uncertain | Refresh timeout/5xx ambigu | Tandai `UNCERTAIN`, `503`, minta login ulang |
| Logged out | Logout | Revoke refresh backend, hapus session, clear cookie |
| Account inactive | `/auth/me` `403` | Hapus session, tampilkan status akun |

Usulan TTL (belum disetujui):

- Idle TTL: 7 hari.
- Absolute TTL: 30 hari.
- Access refresh threshold: 60 detik sebelum expiry.
- CSRF token TTL: 2 jam, diperbarui saat halaman auth dimuat.

Nilai ini harus dikonfirmasi owner. Jangan menganggapnya keputusan final.

### 4.5 Pembuatan sesi saat login

1. Validasi origin, CSRF, dan body.
2. Panggil backend login.
3. Panggil `/auth/me` dengan access token baru.
4. Buat session ID acak 32 byte; hash untuk store.
5. Enkripsi access dan refresh token.
6. Simpan record dengan `created_at`, `last_seen_at`, idle/absolute expiry.
7. Hapus session lama jika ada (session fixation).
8. Set cookie `__Host-fj_session`.
9. Kembalikan hanya profil user dan metadata aman.

Jangan menyimpan password di session store. Password hanya boleh berada di memori request selama
panggilan backend dan harus segera keluar dari scope.

### 4.6 Logout

Alur:

1. Validasi origin + CSRF.
2. Load session dari cookie.
3. Jika access token masih valid, panggil `POST /auth/logout` dengan refresh token.
4. Jika access token expired, coba refresh sekali, lalu logout.
5. Jika backend gagal atau timeout, tetap hapus session lokal dan clear cookie; catat error.
6. Selalu kembalikan `204` setelah sesi lokal dihapus, atau `503` jika store tidak dapat dihapus.
7. Clear cookie dengan atribut yang sama dan `Max-Age=0`.

Residual risk yang harus didokumentasikan:

- Jika backend logout gagal, refresh token di backend tetap aktif sampai expiry/rotasi. Karena BFF
  sudah menghapus token dari store, BFF tidak dapat mencoba lagi. Untuk hardening, simpan
  `pending_revocation` terenkripsi dengan TTL pendek dan retry job; ini memerlukan desain tambahan.
- Access token yang sudah dikeluarkan tetap valid sampai `exp` (maksimum 15 menit default), karena
  backend tidak memiliki access-token denylist.
- Logout tidak mencabut session lain di perangkat lain.

### 4.7 Pilihan session store

| Opsi | Kelebihan | Kekurangan | Status |
|---|---|---|---|
| Redis/Render Key Value | TTL native, lock atomik, cepat, cocok multi-instance | Resource dan biaya baru; perlu approval; bukan bagian stack saat ini | **Rekomendasi utama** |
| PostgreSQL table | Transaksi dan row lock sudah dikenal | Perlu migration dan kepemilikan schema; backend Alembic harus menambah tabel atau web punya migration sendiri; network call ke DB saat refresh | Alternatif, perlu approval |
| Encrypted cookie | Tanpa store | Token berada di browser (walau terenkripsi); rotasi multi-tab rawan; logout/revocation sulit; tidak memenuhi semangat "token hanya di server" | Tidak direkomendasikan |
| In-memory process | Cepat untuk dev | Hilang saat restart, tidak bekerja multi-instance, tidak durable | Hanya dev/test |

**GAP blocker:** belum ada session store yang disetujui. Phase 3.1 tidak boleh dimulai sebelum
pilihan ini diputuskan. Jangan memakai `auth_refresh_sessions` backend sebagai session store BFF
tanpa API/migration yang disetujui; itu mencampur tanggung jawab backend dan web.

## 5. CSRF dan perlindungan route

### 5.1 CSRF

Gunakan **synchronizer token** yang ditandatangani, bukan cookie tambahan:

- Token format: `v1.<issued_at>.<nonce>.<hmac>`.
- HMAC-SHA256 dengan `BFF_CSRF_SECRET` (minimal 32 byte acak).
- TTL 2 jam.
- Untuk request terautentikasi, HMAC juga mengikat `session_id_hash`.
- Token dikirim ke browser melalui HTML server-rendered (`<meta name="csrf-token">`) atau
  `GET /api/bff/auth/csrf` dengan `Cache-Control: no-store`.
- Token disimpan hanya di memori React/form. Tidak di `localStorage` atau `sessionStorage`.
- Setiap request mutasi mengirim `X-CSRF-Token`.
- BFF memverifikasi HMAC, umur, binding session, dan kecocokan metode.

Mengapa bukan cookie CSRF: persyaratan hanya mengizinkan satu cookie autentikasi. Token CSRF bukan
bearer credential, tetapi menghindari cookie kedua membuat desain lebih mudah diaudit. XSS tetap
dapat membaca token dari DOM; CSRF bukan pertahanan terhadap XSS. Karena itu CSP dan sanitasi tetap
wajib.

Validasi tambahan:

- Tolak `GET` yang mencoba memutasi state.
- Tolak `Content-Type` selain `application/json` untuk route JSON.
- Batasi ukuran body.
- Jangan mengembalikan token di URL atau log.

### 5.2 Origin validation

Untuk semua `POST`/`PUT`/`PATCH`/`DELETE`:

1. Baca `Origin`.
2. Bandingkan persis dengan `BFF_APP_ORIGIN` (contoh `https://app.formyjob.my.id`).
3. Tolak `Origin: null`, origin tidak dikenal, atau origin yang hilang.
4. Jika `Sec-Fetch-Site` ada, hanya izinkan `same-origin`.
5. Jangan memakai `X-Forwarded-Host`, `Host`, atau `Referer` sebagai sumber kebenaran.
6. Jangan mengaktifkan CORS permisif di BFF. Tidak ada `Access-Control-Allow-Origin: *` dan tidak
   ada `Access-Control-Allow-Credentials`.
7. Preflight dari origin lain harus ditolak tanpa header CORS.

`SameSite=Lax` adalah pertahanan berlapis, bukan pengganti origin/CSRF. `Lax` memungkinkan cookie
terkirim pada navigasi top-level GET, tetapi tidak pada POST cross-site.

### 5.3 Perlindungan route

| Route | Akses | Pemeriksaan | Perilaku |
|---|---|---|---|
| `/` | Publik | — | Landing |
| `/login` | Publik | Jika session valid, redirect ke workspace pertama (atau `/` sampai halaman pemilih workspace ada) | Form login nyata |
| `/register` | Publik | Jika session valid, redirect | Form registrasi OTP |
| `/w/[workspaceId]/dashboard` | Terproteksi | `proxy.ts` cookie check + `requireSession()` + workspace access | Redirect login / 404 |
| `/api/bff/auth/session` | Terproteksi | Session valid | Profil + metadata, tanpa token |
| `/api/bff/auth/login` | Publik | Origin + CSRF | Set cookie |
| `/api/bff/auth/logout` | Terproteksi | Origin + CSRF + session | Clear cookie |
| `/api/bff/registration/*` | Publik | Origin + CSRF + rate limit | Proxy ke backend |
| `/api/bff/workspaces/*` | Terproteksi | Session + refresh single-flight | Proxy read-only |

Proxy dan perlindungan route:

- Untuk Next.js 16.5.1, konvensi yang tersedia di dokumentasi lokal adalah `web/src/proxy.ts`;
  gunakan hanya untuk memeriksa **keberadaan** cookie dan redirect optimistis. Proxy tidak boleh
  menjadi otorisasi dan tidak boleh mengakses session store atau backend.
- Server layout/page memanggil `requireSession()` yang memvalidasi store, expiry, dan (jika perlu)
  refresh.
- Jangan mengandalkan proxy untuk otorisasi. Cookie bisa ada tetapi session sudah revoked.
- `next` redirect parameter harus relatif (`/...`), bukan URL absolut, untuk mencegah open redirect.

Workspace guard:

- Validasi `workspaceId` sebagai UUID.
- Panggil backend `GET /workspaces/{id}`; jika `404`, tampilkan `notFound()`.
- Jangan memakai daftar workspace dari klien sebagai dasar otorisasi.
- `mutations_allowed=false` harus menonaktifkan aksi mutasi, bukan hanya menyembunyikannya.

## 6. Penanganan IP klien Cloudflare untuk OTP

### 6.1 Perilaku backend saat ini

`backend/app/core/client_ip.py`:

- `CLIENT_IP_SOURCE=direct`: memakai socket peer, mengabaikan header.
- `CLIENT_IP_SOURCE=cloudflare`: membaca tepat satu `CF-Connecting-IP`; menolak header duplikat,
  comma-separated, atau malformed; tidak pernah membaca `X-Forwarded-For`.
- `CLIENT_IP_REQUIRE_HEADER=true`: header hilang → `400`.
- `TRUSTED_PROXY_IPS` kosong secara default. Jika kosong, backend **tidak** memverifikasi bahwa
  request datang dari Cloudflare; siapa pun yang dapat menjangkau backend dapat mengirim
  `CF-Connecting-IP` palsu.
- Staging/production mewajibkan `CLIENT_IP_SOURCE=cloudflare` dan
  `CLIENT_IP_REQUIRE_HEADER=true` (`backend/app/core/config.py`).
- Hanya `/registration/otp/request` dan `/registration/otp/verify` yang memakai resolver ini.
  `/registration/account` tidak memakai IP.

### 6.2 Masalah BFF → backend

Jika BFF memanggil `https://api.formyjob.my.id` dan hostname itu di-proxy Cloudflare, Cloudflare
akan **menulis ulang** `CF-Connecting-IP` menjadi IP egress BFF, bukan IP end user. Backend kemudian
melihat semua pengguna sebagai satu IP BFF. Rate limit per IP menjadi tidak berguna dan dapat
memblokir semua pengguna setelah 20 request/15 menit.

Karena itu, BFF tidak boleh mengandalkan Cloudflare untuk meneruskan IP user ke backend.

### 6.3 Topologi yang direkomendasikan

```text
Browser
  │  HTTPS
  ▼
Cloudflare (app.formyjob.my.id, proxied)
  │  CF-Connecting-IP ditulis Cloudflare
  ▼
Next.js BFF (Render)
  │  koneksi privat/direct ke backend, bukan melalui Cloudflare
  │  CF-Connecting-IP = IP user yang sudah divalidasi BFF
  ▼
FastAPI backend
  │  TRUSTED_PROXY_IPS = rentang BFF/private yang terverifikasi
  ▼
PostgreSQL
```

Syarat:

1. Origin BFF hanya dapat dijangkau melalui Cloudflare. URL `onrender.com` langsung harus ditutup,
   dibatasi, atau dilindungi Cloudflare Tunnel/Authenticated Origin Pulls. Tanpa ini, penyerang
   dapat mengirim `CF-Connecting-IP` palsu langsung ke BFF.
2. BFF memiliki mode ingress eksplisit (`BFF_INGRESS_MODE=cloudflare`) dan hanya membaca
   `CF-Connecting-IP` jika mode tersebut aktif serta origin restriction terbukti.
3. BFF memvalidasi header dengan aturan yang sama seperti backend: tepat satu nilai, IP valid,
   tidak ada comma/whitespace, normalisasi IPv4-mapped IPv6.
4. BFF memanggil backend melalui URL direct/private, bukan hostname yang di-proxy Cloudflare.
5. Backend `TRUSTED_PROXY_IPS` diisi dengan rentang immediate peer BFF/private yang terverifikasi.
   Jangan menebak CIDR. Jika backend juga menerima traffic Cloudflare langsung (Android/web direct),
   allowlist harus mencakup peer Cloudflare dan BFF, dan ingress publik non-allowlist harus ditolak.
6. BFF hanya mengirim `CF-Connecting-IP` pada dua route OTP. Route auth/workspace tidak memerlukannya.
7. BFF menyusun header backend secara eksplisit. Jangan meneruskan `Cookie`, `Origin`, `Referer`,
   `Forwarded`, `X-Forwarded-*`, atau `CF-*` dari browser secara mentah.
8. Jangan mencatat IP mentah di log; gunakan hash atau redaksi.

Jika syarat 4–5 tidak dapat dipenuhi, ada dua alternatif yang memerlukan approval:

- Backend menerima header internal baru (misalnya `X-FormyJob-Client-IP`) plus autentikasi service,
  lalu `CLIENT_IP_HEADER` diubah. Ini perubahan backend.
- OTP tidak diproxy BFF; browser memanggil backend langsung melalui Cloudflare. Ini membuka backend
  ke browser, membutuhkan CORS, dan tidak sesuai tujuan BFF.

**GAP blocker:** topologi direct/private BFF → backend dan rentang `TRUSTED_PROXY_IPS` belum
terverifikasi. Jangan mengaktifkan form OTP web sebelum ada bukti bahwa header tidak dapat dipalsukan
dan IP user sampai ke backend.

### 6.4 Skenario serangan yang harus ditolak

| Skenario | Hasil yang diharapkan |
|---|---|
| Browser mengirim `CF-Connecting-IP: 1.2.3.4` ke BFF melalui Cloudflare | Cloudflare menimpanya; BFF memakai nilai Cloudflare, bukan nilai browser |
| Browser mengirim header langsung ke origin Render | Ditolak oleh ingress restriction/secret, bukan dipercaya |
| Browser mengirim `X-Forwarded-For` | Diabaikan |
| Header duplikat atau `1.2.3.4, 5.6.7.8` | `400 Client identity could not be verified` |
| IPv4-mapped IPv6 | Dinormalisasi |
| BFF lupa mengirim header | Backend `400` (karena `CLIENT_IP_REQUIRE_HEADER=true`) |
| BFF mengirim header lewat Cloudflare | Terdeteksi; gunakan direct/private URL |

## 7. Timeout, kegagalan backend, dan retry

### 7.1 Timeout yang diusulkan

| Operasi | Total timeout | Catatan |
|---|---|---|
| Login | 10 detik | Password hashing bisa lambat |
| Refresh | 10 detik | Jangan retry |
| Logout | 5 detik | Best effort |
| `/auth/me` | 5 detik | — |
| OTP request | 20 detik | Pengiriman email sinkron; BFF harus lebih sabar dari backend |
| OTP verify | 10 detik | — |
| Registration account | 15 detik | Password hashing + provisioning |
| Workspace list/detail | 10 detik | GET dapat retry sekali |

Gunakan `AbortSignal.timeout` atau kontrol timeout eksplisit. Jangan menggantung request tanpa batas.
Timeout harus lebih pendek dari batas platform (Render/Next) dan cukup panjang untuk backend.

### 7.2 Matriks retry

| Operasi | Retry otomatis | Alasan |
|---|---|---|
| `POST /auth/login` | Tidak | Membuat refresh session; hasil ambigu dapat meninggalkan session ganda |
| `POST /auth/refresh` | **Tidak pernah** | Rotasi + reuse detection; retry dapat mencabut family |
| `POST /auth/logout` | Maksimal 1x | Idempotent; aman diulang, tetapi tetap best effort |
| `POST /registration/otp/request` | Tidak | Mengirim email; retry memicu cooldown/duplikat |
| `POST /registration/otp/verify` | Tidak | Mengubah status challenge; retry setelah sukses menghasilkan `422` |
| `POST /registration/account` | Tidak | Membuat user; retry dapat `409` |
| `GET /auth/me` | 1x pada network/502/503/504 | Read-only |
| `GET /workspaces` | 1x pada network/502/503/504 | Read-only |
| `GET /workspaces/{id}` | 1x pada network/502/503/504 | Read-only |

Aturan tambahan:

- Retry GET memakai backoff pendek + jitter, bukan loop.
- Jangan retry `401`, `403`, `404`, `409`, `410`, `422`, `429`.
- Setelah refresh, request asli boleh diulang **satu kali** hanya jika idempotent (GET) atau
  memiliki `operation_id`/mekanisme idempotensi. Jangan retry POST non-idempotent secara otomatis.
- Jangan refresh lagi dalam request yang sama.
- Jika `429` memiliki `Retry-After`, hormati. Backend saat ini tidak mengirimnya.
- Circuit breaker opsional; jangan menambah kompleksitas sebelum ada metrik.

### 7.3 Ambiguitas refresh

Skenario paling berbahaya:

1. BFF mengirim refresh.
2. Backend merotasi token dan commit.
3. Respons hilang/timeout sebelum BFF menyimpan token baru.
4. BFF mengulang dengan token lama.
5. Backend melihat token `ROTATED`, mencabut seluruh family, dan mengembalikan `401`.

Karena itu:

- Timeout/5xx pada refresh **tidak boleh** di-retry.
- Tandai session `UNCERTAIN`, hapus token dari store, dan minta login ulang.
- Jangan mencoba "menebak" token baru.
- Jika store gagal menyimpan token baru setelah backend sukses, session juga harus dianggap mati;
  token lama sudah `ROTATED`.
- Backend belum menyediakan idempotency key atau status endpoint untuk refresh. Ini **GAP**.

### 7.4 Pemetaan error BFF

Gunakan envelope stabil:

```json
{
  "error": {
    "code": "AUTH_INVALID_CREDENTIALS",
    "message": "Email atau password tidak valid.",
    "requestId": "uuid"
  }
}
```

Kode yang diusulkan:

| HTTP | Code | Sumber |
|---|---|---|
| `400` | `CLIENT_IP_UNAVAILABLE` | BFF/backend OTP |
| `401` | `AUTH_INVALID_CREDENTIALS` | Login `401` |
| `401` | `AUTH_SESSION_EXPIRED` | Session/refresh `401` |
| `403` | `AUTH_ORIGIN_REJECTED` | Origin mismatch |
| `403` | `AUTH_CSRF_FAILED` | CSRF invalid/expired |
| `403` | `ACCOUNT_INACTIVE` | `/auth/me` `403` |
| `404` | `WORKSPACE_NOT_FOUND` | Workspace `404` |
| `409` | `REGISTRATION_DUPLICATE` | Account `409` |
| `410` | `REGISTRATION_OTP_EXPIRED` | Verify `410` |
| `422` | `VALIDATION_ERROR` | Zod/Pydantic |
| `422` | `REGISTRATION_OTP_INVALID` | Verify/account `422` |
| `422` | `REGISTRATION_FAILED` | Account `422` generik |
| `429` | `AUTH_RATE_LIMITED` / `OTP_RATE_LIMITED` | `429` |
| `500` | `INTERNAL_ERROR` | BFF tak terduga |
| `502` | `UPSTREAM_BAD_RESPONSE` | Backend response tidak valid |
| `503` | `AUTH_UPSTREAM_UNAVAILABLE` | Backend down/timeout |
| `503` | `SESSION_STORE_UNAVAILABLE` | Store down |

Jangan meneruskan `detail` backend mentah ke browser jika berisi detail internal. Untuk error yang
sudah aman (`Invalid email or password`, `Workspace not found`), BFF tetap dapat memetakan ke pesan
UI sendiri.

## 8. Struktur modul BFF dan file yang perlu dibuat

Rancangan ini belum dibuat. Semua file berada di `web/`.

```text
web/src/
├─ proxy.ts                                    # cek cookie, redirect optimistis; bukan otorisasi
├─ app/
│  ├─ (auth)/
│  │  ├─ login/page.tsx                       # form login nyata
│  │  └─ register/page.tsx                    # form OTP registrasi
│  ├─ (app)/
│  │  ├─ layout.tsx                           # requireSession
│  │  └─ w/[workspaceId]/
│  │     ├─ layout.tsx                        # validasi workspace
│  │     └─ dashboard/page.tsx                # data nyata
│  └─ api/
│     └─ bff/
│        ├─ auth/
│        │  ├─ login/route.ts
│        │  ├─ logout/route.ts
│        │  ├─ csrf/route.ts                  # token CSRF (no-store)
│        │  └─ session/route.ts               # profil, tanpa token
│        ├─ registration/
│        │  ├─ otp/request/route.ts
│        │  ├─ otp/verify/route.ts             # belum dibuat sampai backend fix
│        │  └─ account/route.ts
│        └─ workspaces/
│           ├─ route.ts
│           └─ [workspaceId]/route.ts
├─ lib/
│  ├─ api/
│  │  └─ client.ts                            # backendFetch: timeout, error aman
│  └─ bff/
│     ├─ config.ts                            # env server-only
│     ├─ crypto.ts                            # session ID, AES-GCM, HMAC
│     ├─ cookies.ts                           # set/clear cookie
│     ├─ csrf.ts                              # issue/verify token
│     ├─ origin.ts                            # exact origin check
│     ├─ errors.ts                            # envelope + kode
│     ├─ http.ts                              # JSON response, no-store, request ID
│     ├─ logging.ts                           # redaksi token/OTP/password
│     ├─ rate-limit.ts                        # best effort; butuh store
│     ├─ client-ip.ts                         # validasi CF-Connecting-IP
│     ├─ auth/
│     │  ├─ require-session.ts
│     │  └─ guards.ts
│     ├─ session/
│     │  ├─ types.ts
│     │  ├─ store.ts                          # interface
│     │  ├─ store-redis.ts                    # jika Redis disetujui
│     │  ├─ store-postgres.ts                 # alternatif
│     │  ├─ service.ts                        # create/load/touch/destroy
│     │  └─ refresh-lock.ts                   # single-flight + distributed lock
│     └─ backend/
│        ├─ auth.ts
│        ├─ registration.ts
│        ├─ workspaces.ts
│        ├─ schemas.ts                        # Zod response/request
│        └─ errors.ts
└─ components/
   ├─ auth/LoginForm.tsx
   ├─ auth/RegisterForm.tsx
   ├─ auth/LogoutButton.tsx
   ├─ app-shell/SessionBoundary.tsx
   └─ workspace/WorkspaceGuard.tsx
```

Test yang perlu ditambahkan (setelah dependency disetujui):

```text

Route/page Phase 1 yang sudah ada—termasuk `app/(auth)/login/page.tsx`,
`app/(auth)/register/page.tsx`, dashboard, dan `lib/api/client.ts`—perlu **diubah**, bukan dibuat
ulang. Handler API BFF, session modules, `proxy.ts`, dan form baru adalah file baru. Sebelum
implementasi, ikuti `web/AGENTS.md` dan baca panduan Next.js 16.5.1 lokal untuk route handlers,
cookies, dan Proxy; penggunaan Proxy tetap sekadar optimasi navigasi.text
web/src/lib/bff/**/*.test.ts
web/src/app/api/bff/**/*.test.ts
web/e2e/auth.spec.ts
web/e2e/registration.spec.ts
web/e2e/workspace-protection.spec.ts
web/e2e/refresh-concurrency.spec.ts
```

Tanggung jawab:

| Modul | Tanggung jawab | Larangan |
|---|---|---|
| `config.ts` | Validasi env server-only | Jangan ekspor secret ke client |
| `crypto.ts` | Enkripsi token, hash session, HMAC CSRF | Jangan log key/token |
| `cookies.ts` | Atribut cookie konsisten | Jangan set token di cookie |
| `csrf.ts` | Issue/verify token | Jangan simpan di localStorage |
| `origin.ts` | Exact origin | Jangan percaya `Host`/`X-Forwarded-Host` |
| `session/store.ts` | Interface durable | Jangan fallback ke memory di production |
| `session/service.ts` | Lifecycle + TTL | Jangan memanggil backend langsung |
| `refresh-lock.ts` | Single-flight/distributed | Jangan refresh paralel |
| `backend/*` | Kontrak FastAPI | Jangan meneruskan header mentah |
| `require-session.ts` | Guard server component | Jangan hanya cek cookie |
| `client-ip.ts` | Validasi IP OTP | Jangan percaya `X-Forwarded-For` |

Environment variable baru yang diusulkan (belum ditambahkan):

| Variable | Secret | Tujuan |
|---|---|---|
| `API_BASE_URL` | Tidak | Base backend yang ada; tetap dipakai |
| `API_OTP_BASE_URL` | Tidak | URL direct/private untuk OTP; jika berbeda dari `API_BASE_URL` |
| `BFF_APP_ORIGIN` | Tidak | Origin exact, mis. `https://app.formyjob.my.id` |
| `BFF_INGRESS_MODE` | Tidak | `cloudflare` atau `direct` |
| `BFF_SESSION_STORE_URL` | **Ya** | Koneksi Redis/KV atau DB |
| `BFF_SESSION_ENCRYPTION_KEY` | **Ya** | 32 byte base64 untuk AES-256-GCM |
| `BFF_CSRF_SECRET` | **Ya** | Minimal 32 byte acak |
| `BFF_SESSION_IDLE_TTL_SECONDS` | Tidak | Default usulan 604800 |
| `BFF_SESSION_ABSOLUTE_TTL_SECONDS` | Tidak | Default usulan 2592000 |
| `BFF_REQUIRE_CLIENT_IP` | Tidak | `true` di staging/production |

Jangan menaruh nilai secret di `.env.example`; gunakan placeholder kosong dan dokumentasi provider.

## 9. GAP dan risiko keamanan

| ID | Status | Severity | Temuan | Bukti/dampak | Tindakan |
|---|---|---|---|---|---|
| G-01 | **CONFIRMED** | High | Verify OTP lalu account gagal `422` | `/otp/verify` set `VERIFIED`; `register_personal_account` memanggil verifier yang hanya mencari `PENDING` | Jangan panggil verify di UI; atau perbaiki backend agar account menerima `VERIFIED`/grant |
| G-02 | **GAP** | Blocker | Belum ada durable session store | Token tidak boleh di cookie/memory; multi-instance Render | Setujui Redis/KV atau tabel session + migration |
| G-03 | **CONFIRMED** | High | Refresh timeout ambigu | Rotasi commit sebelum respons; retry memicu reuse | Jangan retry refresh; tandai `UNCERTAIN`; minta login ulang |
| G-04 | **GAP** | High | Lock refresh antar-instance belum ada | Dua instance dapat refresh bersamaan | Distributed lock + CAS, atau single-instance terbatas |
| G-05 | **GAP** | High | Rantai IP BFF→backend belum aman | Backend percaya `CF-Connecting-IP`; Cloudflare menimpa header BFF | Direct/private URL + `TRUSTED_PROXY_IPS` terverifikasi |
| G-06 | **GAP** | High | Origin Render dapat diakses langsung | Header `CF-Connecting-IP` dapat dipalsukan ke BFF | Tutup origin, Cloudflare Tunnel/AOP, atau secret ingress |
| G-07 | **CONFIRMED** | Medium | Tidak ada logout-all/session list/introspection | Hanya logout satu refresh session | Jangan tampilkan fitur "kelola perangkat"; tambah backend bila perlu |
| G-08 | **CONFIRMED** | Medium | Access token tidak dapat dicabut | Logout tidak membatalkan JWT ≤15 menit | Dokumentasikan; pertimbangkan denylist backend |
| G-09 | **CONFIRMED** | Low | Tidak ada update profil | `/auth/me` read-only | Jangan buat form profil |
| G-10 | **CONFIRMED** | Low | `expires_in` hanya access | Refresh expiry tidak dikembalikan | BFF pakai TTL sendiri; backend tetap penentu |
| G-11 | **CONFIRMED** | Medium | OTP request menyimpan challenge sebelum email | Email gagal → `503` tetapi cooldown/challenge ada | UI jelaskan; jangan auto-retry |
| G-12 | **CONFIRMED** | Medium | Verify registrasi tidak mengembalikan grant | Berbeda dari invitation verify | Perbaiki kontrak registrasi sebelum UI verify |
| G-13 | **GAP** | Medium | Belum ada pengujian runtime kontrak | Audit ini statis | Contract test dengan fixture/staging sebelum rilis |
| G-14 | **CONFIRMED** | Low | `422` registrasi digabung | UI tidak bisa membedakan OTP salah/expired/policy | Tampilkan pesan generik yang aman |
| G-15 | **GAP** | Medium | Rate limit BFF belum ada store | Backend punya limit; BFF belum | Tambah edge rate limit setelah store disetujui |
| G-16 | **DECISION** | Medium | Registrasi publik vs invitation | `/registration/account` selalu `PERSONAL` | Phase 3 batasi ke publik; invitation terpisah |
| G-17 | **CONFIRMED** | Low | Backend CORS `FRONTEND_URL` tidak diperlukan BFF | BFF server-to-server | Jangan tambahkan origin BFF; review CORS |
| G-18 | **GAP** | Medium | Belum ada CSP | XSS dapat membaca CSRF token/DOM | Tambah CSP nonce di hardening |
| G-19 | **CONFIRMED** | Low | `429` tanpa `Retry-After` | UI tidak tahu sisa cooldown | Gunakan durasi default yang terdokumentasi; jangan mengarang |
| G-20 | **GAP** | Low | Belum ada audit log BFF | Hanya backend yang mencatat auth | Tambah log redacted + request ID |
| G-21 | **CONFIRMED** | Medium | Tidak ada absolute expiry per refresh family | Setiap rotasi memperpanjang 30 hari | BFF menerapkan absolute session cap; pertimbangkan batas backend |
| G-22 | **CONFIRMED** | Medium | Token access dibuat setelah transaksi sesi refresh/login commit | Jika signing gagal (mis. secret tidak dikonfigurasi), login dapat meninggalkan refresh session yatim; refresh dapat merotasi token sebelum mengembalikan `503` | Validasi secret saat startup; BFF tidak retry refresh `503`, tandai sesi `UNCERTAIN`, minta login ulang |

Risiko yang diterima sementara jika Phase 3 dipaksakan tanpa G-02/G-05:

- Session hilang saat restart atau tidak konsisten antar-instance.
- Refresh paralel mencabut family dan memaksa semua tab logout.
- Rate limit OTP dapat dilewati dengan spoofing IP.
- Logout lokal berhasil tetapi refresh backend tetap aktif.

Risiko-risiko ini tidak dapat dimitigasi hanya di UI.

## 10. Rencana implementasi Phase 3

Urutan mengikuti permintaan: session infrastructure → login → registrasi OTP → logout → proteksi
dashboard. Setiap tahap memiliki gate dan bukti pengujian. Tidak ada tahap yang boleh dianggap
selesai tanpa test yang dijalankan.

### Gate 0 — Keputusan sebelum coding

Wajib disetujui:

1. Session store: Redis/KV atau PostgreSQL table.
2. Lokasi dan pengelolaan migration jika memilih PostgreSQL.
3. `BFF_SESSION_ENCRYPTION_KEY`, `BFF_CSRF_SECRET`, dan mekanisme rotasi key.
4. TTL idle/absolute.
5. Topologi ingress Cloudflare → BFF dan direct/private BFF → backend.
6. `TRUSTED_PROXY_IPS` yang terverifikasi (jangan menebak CIDR).
7. Keputusan registrasi: skip `/otp/verify` atau perbaiki backend.
8. Dependency test (Vitest/Playwright) dan batas biaya provider.

Tanpa Gate 0, implementasi session store tidak boleh dimulai.

### Phase 3.1 — Session infrastructure

Urutan file:

1. `web/src/lib/bff/config.ts` — schema env server-only.
2. `web/src/lib/bff/crypto.ts` — random session ID, SHA-256, AES-256-GCM, HMAC.
3. `web/src/lib/bff/session/types.ts` — tipe record/state.
4. `web/src/lib/bff/session/store.ts` — interface `create/load/touch/update/delete/acquireLock`.
5. `web/src/lib/bff/session/store-<approved>.ts` — implementasi store.
6. `web/src/lib/bff/session/service.ts` — lifecycle, TTL, fixation, cleanup.
7. `web/src/lib/bff/session/refresh-lock.ts` — single-flight + distributed lock.
8. `web/src/lib/bff/cookies.ts` — set/clear cookie.
9. `web/src/lib/bff/csrf.ts` — issue/verify.
10. `web/src/lib/bff/origin.ts` — exact origin.
11. `web/src/lib/bff/errors.ts`, `http.ts`, `logging.ts`.

Tes:

- Session ID acak dan hash tidak reversibel.
- Enkripsi/decryption dengan AAD; ciphertext berbeda untuk plaintext sama.
- Cookie flags: `HttpOnly`, `Secure`, `SameSite=Lax`, `Path=/`, tanpa `Domain`.
- TTL idle/absolute; clock injection.
- Session fixation: login baru menghapus sesi lama.
- Store down → `503`, bukan `401`.
- CSRF: valid, expired, wrong HMAC, wrong session.
- Origin: exact match, missing, `null`, cross-site.
- Refresh lock: 20 request paralel → satu panggilan backend.
- Worker crash/lease expiry atau respons lama: tidak ada refresh-token reuse; fencing menolak
  update lama dan sesi berakhir `UNCERTAIN`.

Exit criteria: unit test lulus; tidak ada token di response/log; store dapat diuji tanpa backend.

### Phase 3.2 — Login

Urutan file:

1. `web/src/lib/api/client.ts` — `backendFetch` dengan timeout, `Content-Type` check, error class.
2. `web/src/lib/bff/backend/schemas.ts` — Zod `TokenResponse`, `CurrentUserResponse`.
3. `web/src/lib/bff/backend/auth.ts` — `login`, `me`, `logout`.
4. `web/src/app/api/bff/auth/login/route.ts`.
5. `web/src/app/api/bff/auth/session/route.ts`.
6. `web/src/lib/bff/auth/require-session.ts` — load/refresh/guard.
7. `web/src/app/(auth)/login/page.tsx` + `components/auth/LoginForm.tsx`.
8. Redirect setelah login ke workspace pertama; jika halaman pemilih workspace belum ada, redirect
   sementara ke `/` dan ganti di Phase 3.5.

Tes:

- Login sukses → cookie ada, body tidak mengandung token.
- Login `401` → pesan generik, tidak ada cookie.
- Login `503`/timeout → `503`, tidak ada cookie.
- `/auth/me` gagal → session dibersihkan.
- CSRF/origin salah → `403`.
- Session fixation: cookie lama tidak valid setelah login.
- Access token expiry → refresh otomatis, request berhasil.
- Refresh `401` → cookie dihapus, redirect login.
- Tidak ada token di `localStorage`, `sessionStorage`, HTML, atau RSC payload.

Exit criteria: user dapat login, session bertahan, refresh transparan, dan tidak ada token di browser.

### Phase 3.3 — Registrasi OTP

Urutan file:

1. `web/src/lib/bff/backend/registration.ts`.
2. `web/src/lib/bff/client-ip.ts`.
3. `web/src/app/api/bff/registration/otp/request/route.ts`.
4. `web/src/app/api/bff/registration/account/route.ts`.
5. `web/src/app/(auth)/register/page.tsx` + `components/auth/RegisterForm.tsx`.
6. Cooldown hook/resend timer.
7. `otp/verify/route.ts` hanya jika backend diperbaiki; jika tidak, jangan dibuat.

Tes:

- Request OTP `202` → pesan generik, cooldown 60 detik.
- `429` → UI menunggu, tidak auto-retry.
- `503` email → pesan yang menjelaskan coba lagi nanti.
- Client IP valid diteruskan; header duplikat/malformed ditolak; `X-Forwarded-For` diabaikan.
- Account sukses → `200`, redirect login dengan email terisi.
- Account `409` → pesan email sudah terdaftar.
- Account `422` → pesan generik (OTP salah/expired/policy).
- Password mismatch/min length divalidasi di klien dan server.
- Tidak ada panggilan `/otp/verify` sebelum account.
- Tidak ada token yang dibuat saat registrasi.

Exit criteria: registrasi publik `PERSONAL` berhasil end-to-end dengan OTP; tidak ada UI verify yang
mengarah ke alur rusak.

### Phase 3.4 — Logout

Urutan file:

1. `web/src/lib/bff/backend/auth.ts` — tambah `logout`.
2. `web/src/app/api/bff/auth/logout/route.ts`.
3. `web/src/components/auth/LogoutButton.tsx` + integrasi `TopBar`.
4. `web/src/lib/bff/session/service.ts` — `destroy` + best-effort revoke.

Tes:

- Logout dengan access valid → backend `204`, cookie hilang, session hilang.
- Logout dengan access expired → refresh lalu logout.
- Logout backend gagal → session lokal tetap dihapus, cookie hilang, error dicatat.
- Logout idempotent: dua klik tidak error.
- CSRF/origin salah → `403`, session tidak berubah.
- Setelah logout, route terproteksi redirect login.
- Tidak ada refresh token di response/log.

Exit criteria: logout berfungsi dan residual risk terdokumentasi.

### Phase 3.5 — Proteksi dashboard

Urutan file:

1. `web/src/proxy.ts` (konvensi Next.js 16; redirect optimistis saja).
2. `web/src/lib/bff/auth/guards.ts`.
3. `web/src/app/(app)/layout.tsx`.
4. `web/src/app/(app)/w/[workspaceId]/layout.tsx`.
5. `web/src/app/(app)/w/[workspaceId]/dashboard/page.tsx`.
6. `web/src/lib/bff/backend/workspaces.ts`.
7. `web/src/app/api/bff/workspaces/route.ts` dan `[workspaceId]/route.ts` jika diperlukan client.
8. Komponen loading/empty/error/read-only.

Tes:

- Tanpa cookie → redirect login dengan `next` relatif.
- Cookie ada tetapi session revoked → redirect login, cookie dihapus.
- Session expired idle/absolute → redirect login.
- Workspace ID invalid → `404`.
- Workspace bukan milik user → `404`.
- Workspace `CLOSED` → tampil read-only, `mutations_allowed=false`.
- Backend `503` → state error dengan retry, bukan redirect loop.
- `Cache-Control: no-store` pada response terautentikasi.
- Tidak ada token di RSC payload/HTML.

Exit criteria: dashboard hanya dapat diakses dengan session valid dan workspace yang diotorisasi
backend; placeholder Phase 1 diganti data nyata.

### Phase 3.6 — Hardening dan E2E

- CSP nonce-based, `frame-ancestors 'none'`, `connect-src 'self'`.
- Rate limit BFF untuk login/OTP (butuh store).
- Redaksi log: `authorization`, `cookie`, `set-cookie`, `password`, `otp`, `refresh_token`.
- Audit dependency dan secret scan.
- Playwright: login, refresh multi-tab, registrasi, logout, route protection.
- Uji konkurensi: 20 request paralel dengan access expired → satu refresh.
- Uji kegagalan: backend mati, store mati, timeout refresh.
- Aksesibilitas form dan error state.

## 11. Matriks pengujian

| Layer | Alat yang diusulkan | Fokus |
|---|---|---|
| Unit | Vitest | crypto, cookie, CSRF, origin, TTL, error mapping |
| Route handler | Vitest + fetch mock | status, envelope, no-store, cookie |
| Contract fixture | Vitest | Zod mem-parse contoh response aktual |
| Concurrency | Vitest + fake store | single-flight, CAS, lock expiry |
| E2E | Playwright | login, refresh, registrasi, logout, guard |
| Security | Playwright + manual | CSRF, origin, IP spoof, open redirect, cache |
| Accessibility | axe/Playwright | label, error announcement, keyboard |

Test tidak boleh:

- Mengirim email OTP nyata.
- Memakai kredensial produksi.
- Mengakses database produksi.
- Menganggap unit test sebagai bukti integrasi PostgreSQL/Cloudflare/Render.

## 12. Rekomendasi langkah berikutnya

1. **Setujui session store dan kunci enkripsi.** Tanpa ini, Phase 3.1 tidak dapat dimulai.
2. **Putuskan alur registrasi.** Untuk kontrak saat ini, UI harus mengirim OTP langsung ke
   `/registration/account` dan tidak memanggil `/otp/verify`. Jika langkah verify terpisah wajib,
   perbaiki backend lebih dahulu.
3. **Tutup origin BFF dan siapkan jalur direct/private BFF → backend.** Jangan mengaktifkan OTP web
   sebelum `CF-Connecting-IP` terbukti tidak dapat dipalsukan.
4. **Implementasikan session opaque + enkripsi token + single-flight refresh.** Ini fondasi semua
   route terproteksi.
5. **Baru setelah itu** login, registrasi, logout, dan dashboard, sesuai urutan Phase 3.1–3.5.
6. **Jangan commit atau push** perubahan Phase 2 selain dokumen ini. Working tree memiliki perubahan
   Android/backend/docs lain yang sudah ada sebelumnya dan tidak boleh dicampur.

## 13. Bukti pemeriksaan Phase 2

| Pemeriksaan | Hasil |
|---|---|
| `git status --short --branch` sebelum audit | HEAD `main`/`e473c31` sama dengan `origin/main`; ada perubahan Android/backend/docs dan file laporan target yang sudah ada sebagai untracked |
| `git status --short` sesudah audit | Perubahan lokal awal tetap ada; hanya konten laporan target yang disentuh dalam tugas ini; tidak ada file lain yang dibuat/diubah |
| File laporan | `docs/web/PHASE_2_BFF_DESIGN.md` (sudah ada sebagai untracked saat audit; ditinjau dan diperbarui) |
| Perubahan backend/Android/database/provider | Tidak ada |
| Commit/push | Tidak dilakukan |
| Uji runtime | Tidak dijalankan (read-only) |

Catatan: laporan ini tidak menggantikan pengujian integrasi. Sebelum Phase 3 dinyatakan selesai,
perilaku nyata backend, Cloudflare, Render, dan session store harus dibuktikan dengan test yang
dijalankan dan dicatat.
