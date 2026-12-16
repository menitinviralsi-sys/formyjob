# FormyJob Web - Phase 3.4 Rencana Integrasi API

Tanggal: 16 Desember 2026

Status: **AUDIT KONTRAK DAN FONDASI API CLIENT SELESAI; INTEGRASI PRODUKSI BELUM AKTIF - GATE 0 TERBUKA**

## 1. Tujuan dan batas Phase 3.4

Phase 3.4 menyiapkan fondasi integrasi web dengan backend FastAPI yang sudah ada tanpa
mengaktifkan autentikasi produksi atau mengganti sumber data halaman. Backend target adalah
`https://formyjob-api-staging.onrender.com` dengan prefix `/api/v1`.

Pekerjaan yang dilakukan:

1. Audit kontrak API dari source backend dan OpenAPI staging (read-only).
2. Verifikasi konektivitas staging melalui endpoint health, respons tanpa autentikasi, dan
   dokumen OpenAPI. Tidak ada kredensial, akun, atau data bisnis yang dikirim/dibuat.
3. Menambahkan typed API client server-only, validasi environment, normalisasi error, logging
   aman, dan wrapper endpoint di `web/src/lib/api/`.
4. Menambahkan seam repository di `web/src/lib/data/` agar halaman dapat berpindah dari data
   preview ke API tanpa menulis ulang seluruh UI.
5. Menambahkan unit test mock dan dokumentasi. Repository preview tetap menjadi sumber data
   halaman.

Batas yang tidak dilanggar pada fase ini:

- Tidak ada backend FastAPI baru, database bisnis baru, perubahan schema, migration, atau
  perubahan kontrak API.
- Tidak ada perubahan Supabase, Render, DNS, Cloudflare, Resend, email, atau project Android.
- Tidak ada Route Handler autentikasi, login/refresh/logout/OTP aktif, session cookie, atau
  pemanggilan backend dengan kredensial nyata sebelum Gate 0 selesai.
- Tidak ada respons API palsu atau data dummy yang ditampilkan sebagai data produksi. Halaman
  tetap berlabel `PREVIEW` dan form preview tidak mengirim data.
- Test unit dengan `fetch` mock bukan bukti integrasi produksi.

## 2. Bukti audit dan konektivitas staging

Audit source dilakukan terhadap `backend/app/api/router.py`, `backend/app/api/*.py`,
`backend/app/schemas/*.py`, `backend/app/services/*.py`, dan
`backend/app/api/dependencies/auth.py`. OpenAPI staging diambil read-only dari
`https://formyjob-api-staging.onrender.com/openapi.json`.

Hasil pemeriksaan staging read-only pada 16 Desember 2026:

| Pemeriksaan | URL | HTTP | Waktu total | TLS verify | Respons/header |
|---|---|---:|---:|---:|---|
| Health live | `https://formyjob-api-staging.onrender.com/api/v1/health/live` | 200 | 24.797990 s | 0 | `{"status":"alive"}` |
| Health ready | `https://formyjob-api-staging.onrender.com/api/v1/health/ready` | 200 | 0.623638 s | 0 | `{"status":"ready"}` |
| Protected endpoint tanpa Bearer | `https://formyjob-api-staging.onrender.com/api/v1/workspaces` | 401 | 0.241938 s | 0 | `{"detail":"Authentication required"}`, `WWW-Authenticate: Bearer`, `Server: cloudflare`, `x-render-origin-server: uvicorn`, `CF-RAY` hadir |
| Path tidak dikenal | `https://formyjob-api-staging.onrender.com/api/v1/does-not-exist` | 404 | 0.407602 s | 0 | `{"detail":"Not Found"}` |
| OpenAPI | `https://formyjob-api-staging.onrender.com/openapi.json` | 200 | 2.272796 s | 0 | `info.title = FormyJob API`, `info.version = 0.1.0`, 35 path, 48 operasi |

Catatan operasional:

- Request pertama `/health/live` mengalami Render cold start 24.798 detik. Request berikutnya
  jauh lebih cepat (`/health/ready` 0.624 detik). Timeout default client Phase 3.4 adalah
  10.000 ms, sehingga saat aktivasi staging perlu timeout lebih tinggi melalui
  `API_REQUEST_TIMEOUT_MS` (maksimum 120.000 ms, misalnya 30.000-60.000 ms) atau mekanisme
  pemanasan/health check yang disetujui. Default tidak diubah pada fase ini.
- TLS terverifikasi (`ssl_verify_result = 0`) dan base URL staging memuat prefix `/api/v1`.
- `API_BASE_URL` divalidasi sebagai URL absolut http(s) tanpa credential, query, atau fragment.
  Prefix `/api/v1` tidak dipaksakan oleh validator, sehingga operator wajib mengisi URL lengkap
  termasuk `/api/v1` seperti pada `.env.example`.
- Endpoint bisnis dan mutasi tidak diuji live karena memerlukan autentikasi, akun, data bisnis,
  atau efek samping. Ketersediaan operasi selain pemeriksaan di atas diverifikasi dari source
  backend dan OpenAPI staging, bukan dari eksekusi live.

## 3. Konvensi kontrak backend

- Prefix seluruh endpoint adalah `/api/v1`. Semua path pada bagian berikut relatif terhadap
  prefix tersebut.
- Request dan response menggunakan JSON. Schema Pydantic memakai `extra="forbid"`, sehingga
  field yang tidak dikenal pada body ditolak dengan HTTP 422.
- UUID dipakai untuk ID entity, `operation_id`, `grant_id`, dan `conflict_id`. Timestamp berupa
  ISO-8601 UTC/aware datetime.
- Autentikasi protected endpoint memakai `Authorization: Bearer <access token>` melalui
  `HTTPBearer(auto_error=False)`.
  - Tanpa header: `401 {"detail":"Authentication required"}` dengan `WWW-Authenticate: Bearer`.
  - Token tidak valid/kedaluwarsa: `401 {"detail":"Invalid or expired access token"}`.
  - Akun tidak aktif: `403 {"detail":"Account is not active"}`.
  - Otorisasi domain gagal: `403` dengan detail spesifik atau `404` untuk resource yang tidak
    boleh/tidak ditemukan. Soft-deleted matter/task/follow-up umumnya menghasilkan `404`.
- Format error umum:
  - `{"detail":"<pesan>"}` untuk error domain/HTTP.
  - `422` validasi FastAPI: `{"detail":[{"loc":[...],"msg":"...","type":"..."}]}`.
  - `409` konflik revisi: objek `SyncRevisionConflict` di level atas, bukan `detail`, dengan
    `error_code = "REVISION_CONFLICT"`.
- Pagination untuk list: query `limit` (default 100, range 1-500) dan `offset` (default 0,
  minimal 0). Respons berupa array langsung tanpa pembungkus dan tanpa total count. Workspace
  list, timeline, invitation list, dan invitation available juga mengembalikan array.
- Mutasi yang membawa `operation_id` bersifat idempotent terhadap replay operation yang sama,
  tetapi operasi dengan `operation_id` yang sama untuk payload berbeda atau hasil replay yang
  tidak tersedia dapat menghasilkan `409` dengan detail seperti
  `Operation ID was already used for a different request` atau `Operation result is unavailable`.
- Update matter/task/follow-up mensyaratkan body `operation_id`, `base_revision >= 1`, dan
  minimal satu field perubahan. Delete matter/task/follow-up memakai query `operation_id` dan
  `base_revision >= 1`, serta mengembalikan `200 SyncMutationAcknowledgement` (bukan `204`).
  Stale revision menghasilkan `409 SyncRevisionConflict`.
- Restore matter memakai body `{"operation_id":"..."}`; restore task dan follow-up memakai query
  `?operation_id=...` tanpa body. Ketiganya mengembalikan entity yang dipulihkan.
- Workspace dan membership mutation memakai `operation_id`, tetapi tidak memakai
  `base_revision`. Revoke member mengembalikan `204 No Content` dan hanya menerima query
  `operation_id`.
- Endpoint OTP publik (`/registration/otp/request`, `/registration/otp/verify`,
  `/invitations/otp/request`, `/invitations/otp/verify`) memerlukan sumber IP client yang dapat
  diverifikasi backend. Bila resolver client IP gagal, backend mengembalikan
  `400 {"detail":"Client identity could not be verified"}`.

## 4. Inventaris kontrak endpoint

### 4.1 Health dan autentikasi

| Method dan path | Auth | Request | Sukses | Error utama |
|---|---|---|---|---|
| `GET /health/live` | Publik | - | `200 {"status":"alive"}` | - |
| `GET /health/ready` | Publik | - | `200 {"status":"ready"}`; DB `SELECT 1` | `503 {"detail":"Database is unavailable"}` |
| `POST /auth/login` | Publik | `{email: EmailStr, password: 1..1024}` | `200 TokenResponse` `{access_token, refresh_token, token_type:"bearer", expires_in}` | `401 Invalid email or password`; `422`; `503 Authentication is unavailable` |
| `POST /auth/refresh` | Publik, non-idempotent | `{refresh_token: 32..512}` | `200 TokenResponse` dengan token baru | `401 Invalid refresh session`; `422`; `503 Authentication is unavailable` |
| `POST /auth/logout` | Bearer aktif | `{refresh_token: 32..512}` | `204` tanpa body; mencabut satu refresh session (idempotent bila token tidak ditemukan) | `401`; `422` |
| `GET /auth/me` | Bearer aktif | - | `200 {id, email, global_role, account_status, last_login_at|null}` | `401`; `403 Account is not active` |

Tidak ada endpoint logout-all, daftar sesi/perangkat, pencabutan access token, update profil,
atau ubah password.

### 4.2 Registrasi akun

| Method dan path | Auth | Request | Sukses | Error utama |
|---|---|---|---|---|
| `POST /registration/otp/request` | Publik + client IP tervalidasi | `{email}` | `202 {"status":"If the email is eligible, a verification code has been sent"}` | `400 Client identity could not be verified`; `422`; `429 Please wait before requesting another code`; `503 Email service is unavailable` |
| `POST /registration/otp/verify` | Publik + client IP tervalidasi | `{email, otp: 6..10}` | `200 {"status":"VERIFIED"}` | `400`; `410 Verification code has expired`; `422 Invalid verification code`; `429 Verification attempt limit reached` |
| `POST /registration/account` | Publik | `{email, otp: 6..10, password: 12..1024, confirm_password: sama dengan password}` | `200 {id, email, global_role:"PERSONAL"}` | `409 Registration is not available` (duplikat); `422 Registration could not be completed`; `500 Account provisioning failed` |

Catatan kontrak penting: `POST /registration/account` memanggil verifikasi OTP internal yang
mencari challenge `PENDING`, lalu mengonsumsi challenge `VERIFIED`. Bila web memanggil
`POST /registration/otp/verify` lebih dahulu, challenge berubah menjadi `VERIFIED` dan panggilan
`/registration/account` berikutnya gagal `422`. Alur web harus meminta OTP lalu mengirim OTP
langsung ke `/registration/account` tanpa memanggil `/registration/otp/verify` lebih dahulu.
Kontrak backend tidak diubah pada Phase 3.4; wrapper `registration.verifyOtp` tetap tersedia
untuk kelengkapan kontrak.

### 4.3 Workspace, posisi organisasi, dan anggota

| Method dan path | Auth | Request/query | Sukses | Error utama |
|---|---|---|---|---|
| `GET /workspaces` | Bearer | - | `200 WorkspaceSummary[]`: personal workspace milik user dan team workspace aktif/closed yang diikuti; `SUPER_ADMIN` melihat semua team workspace non-deleted | `401`; `403` |
| `GET /workspaces/{workspace_id}` | Bearer | Path UUID | `200 WorkspaceDetail` (`WorkspaceSummary` + `owner_user_id`, `updated_at`) | `401`; `404` (termasuk personal workspace untuk selain pemilik/SUPER_ADMIN) |
| `POST /workspaces` | Bearer | `{name: 1..200, owner_user_id?: UUID (harus user sendiri), operation_id: UUID}` | `201 {id, name, status, owner_user_id, revision}` | `403 The organization owner must be the authenticated user`; `404`; `409 Workspace creation could not be committed`; `422` |
| `GET /workspaces/{workspace_id}/organization-position` | Bearer member team | Path UUID | `200 {workspace_id, organization_position, workspace_role, can_invite_manager, can_invite_spv, can_invite_staff, can_manage_personnel}` | `401`; `403`; `404` |
| `GET /workspaces/{workspace_id}/members` | Bearer admin workspace atau SUPER_ADMIN | Query `limit?`, `offset?` | `200 MembershipResponse[]`; urut `created_at`, `id` | `401`; `403 Workspace administration is not authorized`; `404`; `422` |
| `POST /workspaces/{workspace_id}/members` | Bearer admin workspace atau SUPER_ADMIN | `{operation_id, workspace_role?: "ADMIN"\|"MEMBER" (default MEMBER), tepat satu dari user_id atau email}` | `201 MembershipResponse` | `403`; `404 User not found`/target ineligible; `409` (workspace closed/suspended, membership duplikat/lifecycle); `422` |
| `PATCH /workspaces/{workspace_id}/members/{user_id}` | Bearer admin workspace atau SUPER_ADMIN | `{operation_id, workspace_role?: "ADMIN"\|"MEMBER"\|"OWNER", status?: "ACTIVE"\|"SUSPENDED"\|"REVOKED"}`; tepat satu role atau status; role `OWNER` tidak boleh digabung status | `200 MembershipResponse` | `403` (termasuk transfer owner tidak sah); `404`; `409` (closed/lifecycle/transfer ownership required); `422` |
| `DELETE /workspaces/{workspace_id}/members/{user_id}` | Bearer admin workspace atau SUPER_ADMIN | Query `operation_id` | `204` tanpa body; mencabut membership | `403`; `404`; `409` (termasuk `Transfer ownership before revoking the OWNER`); `422` |

`WorkspaceSummary` berisi `id, workspace_type, name, status, workspace_role|null, revision,
mutations_allowed, organization_position|null`. `MembershipResponse` berisi `id, workspace_id,
user_id, workspace_role, status, revision, status_changed_at, revoked_at|null,
organization_position|null, reports_to_user_id|null`.

### 4.4 Matter dan timeline

`MatterResponse` berisi `id, owner_user_id, creator_user_id, personal_workspace_id|null,
team_workspace_id|null, category, priority, status, title, description|null, due_at|null,
revision, created_at, updated_at, deleted_at|null, deleted_by|null, total_tasks,
completed_tasks, pending_tasks, calculated_progress_percentage`.

| Method dan path | Auth | Request/query | Sukses | Error utama |
|---|---|---|---|---|
| `GET /workspaces/{workspace_id}/matters` | Bearer dengan akses workspace | Query `limit?`, `offset?`, `status?`, `priority?`, `category?`, `owner_user_id?`, `due_before?`, `due_after?`, `search?` (maks 200) | `200 MatterResponse[]`; urut `created_at desc, id`; hanya matter yang boleh dibaca user | `401`; `403` (personal workspace: `SUPER_ADMIN cannot access private Personal Workspace`); `404`; `422` |
| `GET /matters/{matter_id}` | Bearer dengan `can_read_matter` | Path UUID | `200 MatterResponse` | `401`; `403`; `404 Matter not found` |
| `POST /workspaces/{workspace_id}/matters` | Bearer dengan akses workspace | `{operation_id, owner_user_id, category: 1..64, priority?: LOW\|MEDIUM\|HIGH\|CRITICAL (default MEDIUM), status?: DRAFT\|OPEN\|IN_PROGRESS\|COMPLETED\|REOPENED\|CANCELLED (default DRAFT), title: 1..200, description?, due_at?}` | `201 MatterResponse` | `401`; `403`; `404`; `409` (workspace closed/commit); `422` |
| `PATCH /matters/{matter_id}` | Bearer dengan otorisasi update | `{operation_id, base_revision >= 1, category?, priority?, status?, title?, description?, due_at?, owner_user_id?}`; minimal satu perubahan | `200 MatterResponse`; revision bertambah | `401`; `403`; `404`; `409 SyncRevisionConflict`/workspace closed/replay; `422` |
| `DELETE /matters/{matter_id}` | Bearer dengan otorisasi delete | Query `operation_id`, `base_revision >= 1` | `200 SyncMutationAcknowledgement` (soft delete) | `401`; `403`; `404`; `409 SyncRevisionConflict`/acknowledgement unavailable; `422` |
| `POST /matters/{matter_id}/restore` | Bearer dengan otorisasi restore | Body `{operation_id}` | `200 MatterResponse` | `401`; `403`; `404`; `409`; `422` |
| `GET /matters/{matter_id}/timeline` | Bearer dengan `can_read_matter(include_deleted=True)` | Query `limit?`, `offset?` | `200 MatterTimelineEntry[]`: `{id, action_type, actor_user_id, workspace_id|null, previous_state|null, resulting_state|null, correlation_id|null, occurred_at}`; urut `occurred_at desc, id` | `401`; `404`; `422` |

`SyncMutationAcknowledgement` berisi `operation_id, entity_type ("matter"|"task"|"follow_up"),
entity_id, status:"ACKNOWLEDGED", result_revision, acknowledged_at, deleted_at, deleted_by`.
`SyncRevisionConflict` berisi `error_code:"REVISION_CONFLICT", conflict_id, operation_id,
entity_type, entity_id, base_revision, server_revision, conflict_type
("CONCURRENT_UPDATE"|"DELETE_VS_UPDATE"|"UPDATE_VS_DELETE"), resolution_status
("PENDING"|"PROCESSING"|"RESOLVED"|"REJECTED"), server_entity, local_payload,
server_updated_at`.

### 4.5 Task

`TaskResponse` berisi `id, matter_id, assignee_user_id|null, title, description|null, status
("OPEN"|"IN_PROGRESS"|"COMPLETED"|"CANCELLED"), sequence_number|null, due_at|null, revision,
created_at, updated_at, deleted_at|null, deleted_by|null`. Tidak ada field priority atau nama
assignee.

| Method dan path | Auth | Request/query | Sukses | Error utama |
|---|---|---|---|---|
| `GET /matters/{matter_id}/tasks` | Bearer dengan `can_read_matter` | Query `limit?`, `offset?`, `status?`, `assignee_user_id?`, `due_before?`, `due_after?`, `search?` (maks 200) | `200 TaskResponse[]`; urut `sequence_number asc nulls last, created_at, id` | `401`; `404 Matter not found` (termasuk tidak berhak); `422` |
| `GET /tasks/{task_id}` | Bearer dengan akses matter | Path UUID | `200 TaskResponse` | `401`; `404 Task not found` |
| `POST /matters/{matter_id}/tasks` | Bearer dengan akses matter | `{operation_id, title: 1..200, description?, assignee_user_id?, status? (default OPEN), sequence_number?: >=0, due_at?}` | `201 TaskResponse` | `401`; `403`; `404`; `409` (matter soft-deleted/workspace closed/commit); `422` |
| `PATCH /tasks/{task_id}` | Bearer dengan otorisasi update | `{operation_id, base_revision >= 1, title?, description?, assignee_user_id?, status?, sequence_number?, due_at?}`; minimal satu field | `200 TaskResponse` | `401`; `403`; `404`; `409 SyncRevisionConflict`/replay; `422 At least one Task field must be provided` |
| `DELETE /tasks/{task_id}` | Bearer dengan otorisasi delete | Query `operation_id`, `base_revision >= 1` | `200 SyncMutationAcknowledgement` | `401`; `403`; `404`; `409`; `422` |
| `POST /tasks/{task_id}/restore` | Bearer dengan otorisasi restore | Query `operation_id` | `200 TaskResponse` | `401`; `403`; `404`; `409`; `422` |

### 4.6 Follow-up

`FollowUpResponse` berisi `id, matter_id, task_id|null, owner_user_id, note|null, status
("PENDING"|"COMPLETED"|"POSTPONED"|"CANCELLED"), due_at, previous_due_at|null, completed_at|null,
revision, created_at, updated_at, deleted_at|null, deleted_by|null`. Tidak ada field title,
channel, atau nama owner.

| Method dan path | Auth | Request/query | Sukses | Error utama |
|---|---|---|---|---|
| `GET /matters/{matter_id}/follow-ups` | Bearer dengan `can_read_matter` | Query `limit?`, `offset?`, `status?`, `owner_user_id?`, `task_id?`, `due_before?`, `due_after?`, `overdue?`, `upcoming?`, `search?` (maks 500) | `200 FollowUpResponse[]`; urut `due_at asc, created_at, id`; `overdue/upcoming` memakai waktu server dan status PENDING/POSTPONED | `401`; `404 Matter not found`; `422` |
| `GET /follow-ups/{follow_up_id}` | Bearer dengan akses matter | Path UUID | `200 FollowUpResponse` | `401`; `404 FollowUp not found` (termasuk soft-deleted) |
| `POST /matters/{matter_id}/follow-ups` | Bearer dengan akses matter | `{operation_id, task_id?, note?, status? (default PENDING), due_at (wajib)}` | `201 FollowUpResponse` | `401`; `403`; `404`; `409`; `422 Task must belong to the Matter and must not be soft-deleted` |
| `PATCH /follow-ups/{follow_up_id}` | Bearer dengan otorisasi update | `{operation_id, base_revision >= 1, task_id?, owner_user_id?, note?, status?, due_at?}`; minimal satu field | `200 FollowUpResponse` | `401`; `403`; `404`; `409 SyncRevisionConflict`/replay; `422 At least one FollowUp field must be provided` |
| `DELETE /follow-ups/{follow_up_id}` | Bearer dengan otorisasi delete | Query `operation_id`, `base_revision >= 1` | `200 SyncMutationAcknowledgement` | `401`; `403`; `404`; `409`; `422` |
| `POST /follow-ups/{follow_up_id}/restore` | Bearer dengan otorisasi restore | Query `operation_id` | `200 FollowUpResponse` | `401`; `403`; `404`; `409`; `422` |

### 4.7 Undangan personel dan OTP undangan

`InvitationResponse` berisi `id, email_normalized, invitation_type, global_role, workspace_role,
team_workspace_id, status, expires_at, resend_count, last_sent_at, accepted_at|null,
revoked_at|null, inviter_organization_position|null, target_organization_position|null,
supervisor_user_id|null`.

| Method dan path | Auth | Request/query | Sukses | Error utama |
|---|---|---|---|---|
| `POST /invitations/otp/request` | Publik + client IP tervalidasi | `{email}` | `202 {"status":"Jika undangan tersedia, kode verifikasi telah dikirim"}` | `400`; `422`; `429 Permintaan OTP terlalu sering`; `503 Layanan email tidak tersedia` |
| `POST /invitations/otp/verify` | Publik + client IP tervalidasi | `{email, otp: 6..10}` | `200 {"status":"VERIFIED", "grant_id": UUID}` | `400`; `410`; `422`; `429` |
| `POST /invitations` | Bearer; `invitation_type` wajib di query | Query `invitation_type=MANAGER\|SPV\|STAFF`; body `{email, team_workspace_ids: UUID[] min 1}` | `200 InvitationResponse` (bukan 201) | `403` (tidak berwenang); `422` (tipe/field tidak valid); `503 Email service is unavailable` |
| `GET /invitations/available` | Publik dengan grant undangan valid | Query `email`, `grant_id` | `200 InvitationResponse[]`; undangan `PENDING` belum kedaluwarsa untuk email tersebut | `401 Grant verifikasi undangan tidak valid`; `422` |
| `GET /invitations/mine` | Bearer aktif | - | `200 InvitationResponse[]`; undangan `PENDING` untuk email user saat ini | `401` |
| `GET /invitations` | Bearer | Query opsional `invitation_type` | `200 InvitationResponse[]`; `SUPER_ADMIN` melihat semua; `OWNER`/`MANAGER`/`SPV` atau admin scope melihat workspace yang berwenang | `401`; `403 Invitation management is not authorized` |
| `POST /invitations/{invitation_id}/resend` | Bearer dengan otorisasi | Path UUID | `200 {"status":"PENDING"}` | `403`; `404`; `429`; `503` |
| `POST /invitations/{invitation_id}/revoke` | Bearer dengan otorisasi | Path UUID | `200 {"status":"REVOKED"}` | `403`; `409` |
| `POST /invitations/{invitation_id}/accept` | Bearer opsional; bila header Bearer ada harus valid dan akun aktif | Body `{email, password?: 12..1024, confirm_password?: sama dengan password, grant_id?: UUID}` | `200 {"status":"ACCEPTED", "user_id": UUID}` | `401` (Bearer ada tetapi tidak valid); `403`; `422` (termasuk OTP/grant/invitation invalid); `503` |

### 4.8 Sync conflict

Ketiga operasi berikut ada pada source dan OpenAPI staging, tetapi **belum dibungkus** oleh
`web/src/lib/api/endpoints.ts` pada Phase 3.4. Schema error `SyncRevisionConflict` sudah
ditangani API client. Endpoint ini memerlukan desain UX resolusi konflik tersendiri sebelum
diaktifkan.

| Method dan path | Auth | Request/query | Sukses | Error utama |
|---|---|---|---|---|
| `GET /sync/conflicts` | Bearer | Query opsional `resolution_status=PENDING\|PROCESSING\|RESOLVED\|REJECTED` | `200 SyncConflictSummary[]` | `401`; `403`; `422` |
| `GET /sync/conflicts/{conflict_id}` | Bearer | Path UUID | `200 SyncConflictSummary` termasuk `current_server_snapshot` | `401`; `404 Conflict not found` |
| `POST /sync/conflicts/{conflict_id}/resolve` | Bearer | Body `{action:"ACCEPT_SERVER"\|"REAPPLY_LOCAL"\|"MANUAL", expected_server_revision, resolution_operation_id?, changes?}` sesuai aturan action | `200 SyncConflictSummary` | `401`; `403`; `404`; `409` (state/konflik/replay); `422` |

### 4.9 Ringkasan cakupan wrapper

| Domain | Operasi OpenAPI/source | Dibungkus `endpoints.ts` |
|---|---:|---:|
| Health | 2 | 2 |
| Auth | 4 | 4 |
| Registration | 3 | 3 |
| Workspace + position + member | 8 | 8 |
| Matter + timeline | 7 | 7 |
| Task | 6 | 6 |
| Follow-up | 6 | 6 |
| Invitation | 9 | 9 |
| Sync conflict | 3 | 0 |
| **Total** | **48** | **45** |

## 5. Ketersediaan kontrak dan gap view-model

Backend belum menyediakan endpoint atau field berikut. Phase 3.4 tidak mengarang endpoint atau
mengisi data palsu.

Endpoint/kapabilitas yang tidak tersedia:

- Logout-all, daftar sesi, pencabutan access token, ubah password/profil, dan preferensi akun.
- Endpoint settings (bahasa, timezone, notifikasi email, pengingat tugas).
- Update/delete workspace atau deskripsi workspace; daftar direktori user/profil user.
- Pencarian profil global untuk menampilkan nama/email anggota, owner matter, atau assignee.
- Endpoint khusus task priority atau follow-up channel.
- Reset password/forgot password dan verifikasi email di luar alur registrasi/undangan yang ada.

Field yang tidak dikembalikan kontrak saat ini:

| View model preview | Gap kontrak API |
|---|---|
| Workspace | `description` tidak ada; `updatedAt` tidak ada pada list (hanya detail) |
| Matter | `client` tidak ada; hanya `category`; nama owner tidak tersedia (hanya UUID) |
| Task | `priority` tidak ada; `assignee` hanya UUID, bukan nama |
| Follow-up | `title` tidak ada (hanya `note`); `channel` tidak ada; nama owner hanya UUID |
| Member | `name` dan `email` tidak ada pada `MembershipResponse` (hanya `user_id`) |
| Profile | display name dan timezone tidak ada; `/auth/me` hanya email/role/status/last_login |
| Settings | tidak ada endpoint; nilai preview tidak dapat dipetakan ke API |

Mapper DTO di `web/src/lib/data/api-mappers.ts` memetakan field yang tersedia dan memakai
penanda eksplisit `TIDAK_TERSEDIA` untuk field yang tidak tersedia (role workspace null,
priority task, channel follow-up), `DIBATALKAN` untuk follow-up `CANCELLED`, serta string
kosong untuk field teks yang tidak ada. Sebelum aktivasi, produk perlu memutuskan apakah UI
menyembunyikan field tersebut, menampilkan label tidak tersedia, atau menunggu kontrak backend
baru melalui approval terpisah.

Temuan kontrak yang harus ditangani saat aktivasi:

1. Ketidakcocokan alur `registration/otp/verify` lalu `registration/account` seperti dijelaskan
   pada bagian 4.2. Flow web harus langsung mengirim OTP ke `/registration/account`.
2. Perbedaan bentuk restore (matter memakai body, task/follow-up memakai query) dan delete
   (mengembalikan `200` acknowledgement, bukan `204`) harus dipertahankan di adapter.
3. Cold start Render staging dapat melampaui timeout default sehingga timeout operasional perlu
   ditetapkan saat aktivasi.
4. Client IP OTP belum dapat dibuktikan aman melalui Cloudflare -> Render Web -> FastAPI sampai
   Gate 0 G0-03/G0-04/G0-05 selesai.

## 6. Desain fondasi API client server-only

Modul yang ditambahkan di `web/src/lib/`:

| Modul | Tanggung jawab |
|---|---|
| `env/server.ts` | Parsing/validasi `API_BASE_URL` dan `API_REQUEST_TIMEOUT_MS` (default 10000, range 1000-120000); menolak URL dengan credential/query/fragment; menghapus trailing slash; `API_BASE_URL` boleh belum diisi selama halaman masih preview, tetapi wajib saat client dipakai |
| `api/url.ts` | Normalisasi base URL dan path, menolak query/fragment/traversal/segment ganda, encoding path segment, query string deterministik terurut dengan nilai `null`/`undefined` dilewati |
| `api/client-ip.ts` | Validasi satu alamat IPv4/IPv6 untuk konteks OTP; tidak pernah membaca header browser; pemanggil hanya boleh memberi IP hasil resolusi edge tepercaya |
| `api/logging.ts` | Redaksi Bearer token, JWT, credential URL, dan field sensitif; pembatasan panjang/depth; logger `warn`/`error` dengan metadata aman saja |
| `api/errors.ts` | Kelas `ApiError` dengan `kind`, `code`, `status`, `detail`, `issues`, `conflict`, `requestId`; sanitasi detail dan normalisasi issue Zod/FastAPI |
| `api/schemas.ts` | Schema Zod respons dan tipe request/query untuk seluruh operasi yang dibungkus |
| `api/client.ts` | `createApiClient`, `getApiClient`; `import "server-only"`; request JSON/void, timeout via `AbortController` + race, tanpa retry/auto-refresh, header allowlist, pemetaan error dan logging aman |
| `api/endpoints.ts` | `createApiEndpoints`, `getApiEndpoints`; 45 wrapper typed (health, auth, registration, workspaces/members, matters, tasks, follow-ups, invitations) |

Perilaku keamanan dan kegagalan client:

- Hanya berjalan di server (`import "server-only"`); tidak ada token/secret yang dikirim ke
  browser.
- Header yang dikirim hanya `Accept`, `Content-Type: application/json` bila ada body,
  `Authorization: Bearer` bila access token diberikan, dan `CF-Connecting-IP` bila IP client
  tervalidasi diberikan. Header lain seperti `Cookie`, `Origin`, atau `X-Forwarded-For` tidak
  pernah diteruskan.
- `cache: "no-store"` dan `redirect: "error"`; request tidak mengikuti redirect.
- Timeout memakai `AbortController` dan race; timeout per-request dapat ditimpa. External
  `AbortSignal` didukung. Tidak ada retry otomatis untuk request apa pun, termasuk refresh.
- Respons non-2xx dinormalisasi ke `ApiError`; `204` hanya diterima untuk operasi void
  (logout, revoke member). Body kosong, non-JSON, schema mismatch, dan 409 konflik ditangani
  eksplisit.
- Log kegagalan hanya memuat `method`, `path` tanpa query, `status`, `errorKind`, `errorCode`,
  `requestId` (`x-request-id` atau `cf-ray` bila valid), dan `durationMs`. Query, body, detail
  error, token, OTP, dan email tidak dicatat.

Pemetaan kode error:

| Kode | `kind` | Pemicu |
|---|---|---|
| `API_CONFIGURATION_ERROR` | `configuration` | Base URL/path/timeout/token/IP/body tidak valid sebelum request |
| `API_TIMEOUT` | `timeout` | Request melewati timeout |
| `API_REQUEST_ABORTED` | `network` | External signal sudah/tiba-tiba dibatalkan |
| `API_NETWORK_ERROR` | `network` | `fetch` gagal sebelum menerima response |
| `API_HTTP_ERROR` | `http` | HTTP non-2xx dengan payload error yang dinormalisasi |
| `API_INVALID_RESPONSE` | `invalid_response` | 204/200 tidak sesuai, body kosong/non-JSON, atau schema mismatch |
| `REVISION_CONFLICT` | `http` | HTTP 409 dengan payload `SyncRevisionConflict` valid; `error.conflict` terisi |

## 7. Seam repository dan dukungan aktivasi

- `web/src/lib/data/repository.ts` mendefinisikan `FormyJobRepository` async untuk workspace,
  matter, task, follow-up, member, profil, dan settings dengan tipe view-model preview.
- `createPreviewRepository()` membungkus `previewRepository` yang sudah ada. `getFormyJobRepository()`
  pada Phase 3.4 tetap mengembalikan adapter preview, sehingga seluruh halaman tidak berubah dan
  tetap memakai data `PREVIEW`.
- `web/src/lib/data/api-mappers.ts` menyediakan mapper murni DTO API ke tipe preview, termasuk
  format tanggal Asia/Jakarta dan penanganan gap field secara eksplisit. Mapper ini belum dipakai
  oleh halaman.
- Implementasi repository berbasis API belum dibuat karena membutuhkan session BFF, keputusan
  gap view-model, dan Gate 0. Saat aktivasi, implementasi baru dapat dipasang di seam
  `FormyJobRepository` tanpa mengubah komponen UI agar mengetahui detail HTTP.

## 8. Rencana pengujian

Unit test Phase 3.4 menggunakan Vitest dengan `fetch` mock dan logger palsu:

- Validasi environment (`API_BASE_URL`, timeout, batas nilai, redaksi pesan error).
- Konstruksi URL: base URL, prefix path, encoding segmen, query terurut, penolakan query/
  traversal di path.
- Header request: allowlist, Bearer, `CF-Connecting-IP`, penolakan header injeksi/tambahan.
- Parsing respons: JSON valid, 204 void, body kosong/non-JSON, schema mismatch, error FastAPI
  string/array, 409 `SyncRevisionConflict`.
- Timeout, abort eksternal, kegagalan jaringan, dan error konfigurasi sebelum `fetch`.
- Redaksi rahasia pada error dan log, metadata log aman tanpa query/body/token.
- Seluruh 45 wrapper endpoint: method, path, query, body, header auth/IP, status, dan konflik
  revisi.
- Seam repository preview dan mapper DTO, termasuk penanda field yang tidak tersedia.

Test unit ini hanya membuktikan perilaku client terhadap mock. Bukti integrasi staging nyata
dengan kredensial dan data uji terpisah tetap diperlukan setelah Gate 0.

## 9. Rencana aktivasi setelah Gate 0

Gate 0 masih terbuka. Status yang diwarisi dari `docs/web/PHASE_3_GATE_0_DECISIONS.md`:

| ID | Status | Prasyarat aktivasi |
|---|---|---|
| G0-01 | BLOCKED | Verifikasi project/role/koneksi TLS Supabase untuk session store BFF |
| G0-02 | BLOCKED | Provisioning schema/role least-privilege dan bukti pemisahan akses |
| G0-03 | BLOCKED | Bukti proteksi origin Cloudflare/Render dan penolakan bypass langsung |
| G0-04 | BLOCKED | Bukti immediate peer/trusted proxy FastAPI dan resistensi spoof header IP |
| G0-05 | BLOCKED | Uji jalur BFF -> FastAPI untuk client IP OTP tanpa meneruskan header browser |
| G0-06 | OPEN | Bukti TTL refresh token deployment aktual dan persetujuan TTL absolut |
| G0-07 | VERIFIED (source); deployment test pending | Uji timeout/ambiguitas refresh pada deployment |
| G0-08 | BLOCKED | Uji pool/koneksi dan p95 pada database terisolasi |
| G0-09 | RISK | Kebijakan kegagalan store saat logout dan pemulihan session |

Urutan aktivasi yang disarankan setelah approval:

1. Tutup bukti Gate 0 dan setujui schema `web_bff`, TTL, key management, serta jalur ingress.
2. Implementasikan session infrastructure dan Route Handler login/logout/refresh sesuai desain
   Phase 3.1/3.2 dengan session store PostgreSQL, cookie opaque `HttpOnly; Secure; SameSite=Lax`,
   enkripsi token di server, CSRF/Origin check, dan no-retry refresh ambigu.
3. Aktifkan registrasi/OTP hanya setelah G0-03/G0-04/G0-05 terbukti aman. Gunakan alur OTP
   langsung ke `/registration/account` dan jangan meneruskan header IP dari browser.
4. Implementasikan repository API di seam `FormyJobRepository` menggunakan endpoint wrapper dan
   mapper, lalu selesaikan keputusan produk untuk gap field. Jangan fallback ke data preview
   ketika API gagal; tampilkan loading, empty, success, dan error state yang nyata.
5. Pindahkan halaman dari preview ke repository API secara bertahap setelah BFF dan Gate 0
   disetujui. `getFormyJobRepository()` saat ini tetap preview sampai perubahan itu di-approve.
6. Tetapkan timeout staging/production yang memperhitungkan cold start, lalu jalankan test
   integrasi dengan kredensial dan data uji terisolasi dari secret store, bukan source code.
7. Bungkus endpoint sync conflict dan buat UX resolusi hanya bila alur konflik disetujui.
   Jalankan regression lint/typecheck/unit/build/e2e terhadap integrasi yang sudah aktif dan
   dokumentasikan bukti aktualnya.
