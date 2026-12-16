# FormyJob Web - Phase 3.4 Laporan Integrasi API

Tanggal: 16 Desember 2026

Status: **AUDIT KONTRAK, KONEKTIVITAS STAGING READ-ONLY, DAN FONDASI API CLIENT SELESAI; INTEGRASI PRODUKSI BELUM AKTIF - GATE 0 TERBUKA**

## 1. Ringkasan hasil

Phase 3.4 menyiapkan fondasi integrasi web dengan backend FastAPI existing tanpa mengubah
backend, database, kontrak API, atau deployment. Pekerjaan utama:

- Audit source backend dan OpenAPI staging untuk seluruh operasi health, autentikasi,
  registrasi, undangan, workspace, anggota, matter, task, follow-up, dan sync conflict.
- Verifikasi konektivitas staging melalui pemeriksaan read-only: health live/ready, protected
  endpoint tanpa Bearer, path tidak dikenal, dan OpenAPI publik. Tidak ada kredensial, akun,
  atau data bisnis yang dikirim atau dibuat.
- Penambahan typed API client server-only, validasi environment, normalisasi error, logging
  aman, dan 45 wrapper endpoint di `web/src/lib/api/`.
- Penambahan seam `FormyJobRepository`, adapter preview async, dan mapper DTO API di
  `web/src/lib/data/`. Halaman tetap memakai repository preview dan data `PREVIEW`.
- Unit test mock, build produksi, dan e2e preview lulus. Bukti ini bukan bukti integrasi
  produksi atau autentikasi aktif.

Tidak ada Route Handler autentikasi, session cookie, login/refresh/logout/OTP aktif, perubahan
FastAPI, perubahan schema/database, perubahan Supabase/Render/Cloudflare/DNS/Resend/email, atau
perubahan Android pada fase ini.

## 2. Konektivitas staging

Pemeriksaan dilakukan pada 16 Desember 2026 terhadap
`https://formyjob-api-staging.onrender.com` dengan `curl` read-only:

| Pemeriksaan | Endpoint | HTTP | Waktu | TLS verify | Respons |
|---|---|---:|---:|---:|---|
| Health live | `GET /api/v1/health/live` | 200 | 24.797990 s | 0 | `{"status":"alive"}` |
| Health ready | `GET /api/v1/health/ready` | 200 | 0.623638 s | 0 | `{"status":"ready"}` |
| Protected tanpa auth | `GET /api/v1/workspaces` | 401 | 0.241938 s | 0 | `{"detail":"Authentication required"}`; `WWW-Authenticate: Bearer`; `Server: cloudflare`; `x-render-origin-server: uvicorn`; `CF-RAY` hadir |
| Path tidak dikenal | `GET /api/v1/does-not-exist` | 404 | 0.407602 s | 0 | `{"detail":"Not Found"}` |
| OpenAPI publik | `GET https://formyjob-api-staging.onrender.com/openapi.json` | 200 | 2.272796 s | 0 | `info.title = FormyJob API`; `info.version = 0.1.0`; 35 path; 48 operasi |

Kesimpulan konektivitas:

- Base URL staging dapat dijangkau melalui HTTPS dengan verifikasi TLS berhasil.
- `/health/live` dan `/health/ready` mengembalikan schema sesuai kontrak (`alive`/`ready`).
- Endpoint protected menolak request tanpa Bearer dengan `401` dan format `detail` FastAPI.
- Path tidak dikenal mengembalikan `404` JSON, bukan halaman HTML.
- OpenAPI staging tersedia dan memuat 35 path dengan 48 operasi.
- Cold start Render teramati 24.798 detik pada request pertama. Ini melebihi timeout default
  client 10.000 ms. Saat aktivasi staging, `API_REQUEST_TIMEOUT_MS` dapat dinaikkan (maksimum
  120.000 ms) atau dipakai mekanisme pemanasan/health check yang disetujui. Default tidak
  diubah pada Phase 3.4.
- Tidak ada endpoint bisnis ber-autentikasi, mutasi, OTP, atau akun yang diuji live. Ketersediaan
  operasi tersebut diverifikasi dari source backend dan OpenAPI, bukan eksekusi live.

## 3. Endpoint terverifikasi

OpenAPI staging dan source backend memuat **48 operasi pada 35 path**. Sebanyak **45 operasi**
sudah dibungkus typed endpoint di `web/src/lib/api/endpoints.ts`; 3 operasi sync conflict belum
dibungkus.

### 3.1 Operasi yang dibungkus (45)

| Domain | Operasi |
|---|---|
| Health (2) | `GET /health/live`, `GET /health/ready` |
| Auth (4) | `POST /auth/login`, `POST /auth/refresh`, `POST /auth/logout`, `GET /auth/me` |
| Registration (3) | `POST /registration/otp/request`, `POST /registration/otp/verify`, `POST /registration/account` |
| Workspace dan member (8) | `GET /workspaces`, `POST /workspaces`, `GET /workspaces/{workspace_id}`, `GET /workspaces/{workspace_id}/organization-position`, `GET /workspaces/{workspace_id}/members`, `POST /workspaces/{workspace_id}/members`, `PATCH /workspaces/{workspace_id}/members/{user_id}`, `DELETE /workspaces/{workspace_id}/members/{user_id}` |
| Matter (7) | `GET /workspaces/{workspace_id}/matters`, `POST /workspaces/{workspace_id}/matters`, `GET /matters/{matter_id}`, `PATCH /matters/{matter_id}`, `DELETE /matters/{matter_id}`, `POST /matters/{matter_id}/restore`, `GET /matters/{matter_id}/timeline` |
| Task (6) | `GET /matters/{matter_id}/tasks`, `POST /matters/{matter_id}/tasks`, `GET /tasks/{task_id}`, `PATCH /tasks/{task_id}`, `DELETE /tasks/{task_id}`, `POST /tasks/{task_id}/restore` |
| Follow-up (6) | `GET /matters/{matter_id}/follow-ups`, `POST /matters/{matter_id}/follow-ups`, `GET /follow-ups/{follow_up_id}`, `PATCH /follow-ups/{follow_up_id}`, `DELETE /follow-ups/{follow_up_id}`, `POST /follow-ups/{follow_up_id}/restore` |
| Invitation (9) | `POST /invitations/otp/request`, `POST /invitations/otp/verify`, `POST /invitations`, `GET /invitations`, `GET /invitations/available`, `GET /invitations/mine`, `POST /invitations/{invitation_id}/resend`, `POST /invitations/{invitation_id}/revoke`, `POST /invitations/{invitation_id}/accept` |

Detail request, response, otorisasi, query, error, dan aturan revisi per endpoint berada di
`docs/web/PHASE_3_4_API_INTEGRATION_PLAN.md`.

### 3.2 Operasi yang belum dibungkus (3)

Ketiga operasi ini tersedia pada source dan OpenAPI staging, tetapi sengaja belum dibungkus:

- `GET /sync/conflicts`
- `GET /sync/conflicts/{conflict_id}`
- `POST /sync/conflicts/{conflict_id}/resolve`

API client sudah mengenali dan memetakan payload error `409 SyncRevisionConflict`.

## 4. Endpoint dan field yang tidak tersedia

Tidak ditemukan endpoint backend untuk:

- Logout-all, daftar sesi/perangkat, pencabutan access token, atau update profil/password.
- Settings/preferensi (bahasa, timezone, notifikasi email, pengingat tugas).
- Update/delete workspace atau deskripsi workspace.
- Direktori user/profil global untuk menampilkan nama/email anggota, owner matter, atau assignee.
- Priority task atau channel follow-up.
- Reset/forgot password.

Field yang tidak disediakan kontrak saat ini:

- Workspace: `description` tidak ada; `updated_at` hanya ada pada detail, tidak pada list.
- Matter: tidak ada `client` (hanya `category`) dan tidak ada nama owner (hanya UUID).
- Task: tidak ada `priority`; assignee hanya UUID tanpa nama.
- Follow-up: tidak ada `title` (hanya `note`) dan tidak ada `channel`; owner hanya UUID.
- Member: `MembershipResponse` hanya memuat `user_id`, tanpa nama/email.
- Profile: `/auth/me` tidak memuat display name atau timezone.
- Settings: tidak ada endpoint; nilai pengaturan preview tidak memiliki padanan API.

Mapper `web/src/lib/data/api-mappers.ts` menggunakan penanda eksplisit `TIDAK_TERSEDIA` untuk
gap tersebut dan tidak mengarang nilai. Halaman tetap memakai data preview sampai keputusan
produk dan Gate 0 tersedia.

Risiko kontrak yang dicatat tanpa mengubah backend:

- `POST /registration/otp/verify` mengubah challenge `PENDING` menjadi `VERIFIED`, sedangkan
  `POST /registration/account` memverifikasi ulang challenge `PENDING` lalu mengonsumsi
  `VERIFIED`. Bila `/registration/otp/verify` dipanggil lebih dahulu, `/registration/account`
  dengan OTP yang sama gagal `422`. Alur aktivasi harus meminta OTP lalu langsung mengirim OTP
  ke `/registration/account`.
- Restore matter memakai body `operation_id`, sedangkan restore task/follow-up memakai query.
  Delete matter/task/follow-up mengembalikan `200 SyncMutationAcknowledgement`, bukan `204`.
- Jalur client IP OTP melalui Cloudflare -> Render Web -> FastAPI belum boleh diaktifkan sampai
  G0-03/G0-04/G0-05 terbukti.

## 5. Fondasi yang dibuat

| File | Perubahan |
|---|---|
| `web/src/lib/env/server.ts` | Validasi `API_BASE_URL` (absolut http(s), tanpa credential/query/fragment, trailing slash dihapus) dan `API_REQUEST_TIMEOUT_MS` (default 10000, range 1000-120000) |
| `web/src/lib/api/client.ts` | Typed API client server-only: allowlist header, timeout `AbortController` + race, tanpa retry/auto-refresh, normalisasi error, parsing 409 conflict, logging aman |
| `web/src/lib/api/endpoints.ts` | Factory endpoint dan 45 wrapper operasi backend |
| `web/src/lib/api/schemas.ts` | Schema Zod respons, tipe request/query, schema `SyncRevisionConflict` |
| `web/src/lib/api/errors.ts` | `ApiError` dan normalisasi error FastAPI/Zod/konflik revisi |
| `web/src/lib/api/logging.ts` | Redaksi token/secret/JWT/credential URL, sanitasi metadata dan logger |
| `web/src/lib/api/url.ts` | Normalisasi base URL/path, encoding segmen, query deterministik |
| `web/src/lib/api/client-ip.ts` | Validasi satu alamat IPv4/IPv6 untuk konteks OTP dari edge tepercaya |
| `web/src/lib/data/repository.ts` | Interface `FormyJobRepository`, adapter preview, `getFormyJobRepository()` yang tetap mengembalikan preview |
| `web/src/lib/data/api-mappers.ts` | Mapper DTO API ke tipe preview dengan penanda gap eksplisit |
| `web/src/lib/preview/types.ts` | Penambahan minimal `TIDAK_TERSEDIA` dan status follow-up `DIBATALKAN`; perilaku preview lama dipertahankan |
| `web/src/lib/api/*.test.ts`, `web/src/lib/env/server.test.ts`, `web/src/lib/data/*.test.ts` | Unit test mock untuk client, URL, header, timeout, error, redaksi, endpoint, env, repository, dan mapper |
| `web/.env.example`, `web/README.md` | Dokumentasi `API_REQUEST_TIMEOUT_MS`, base URL staging, struktur modul, dan batas Phase 3.4 |
| `docs/web/PHASE_3_4_API_INTEGRATION_PLAN.md` | Audit kontrak lengkap, desain fondasi, gap, risiko, rencana pengujian dan aktivasi |
| `docs/web/PHASE_3_4_INTEGRATION_REPORT.md` | Laporan hasil Phase 3.4 ini |

Halaman dan Route Handler tidak diubah. `getFormyJobRepository()` masih mengembalikan
`previewDataRepository`; tidak ada pemanggilan API dari halaman.

## 6. Pengujian yang dijalankan

Semua perintah dijalankan dari `web/` pada 16 Desember 2026, kecuali `git diff --check` dari
root repository.

| Perintah | Hasil |
|---|---|
| `npm run lint` | Lulus |
| `npm run typecheck` | Lulus |
| `npm test` | Lulus: 10 file test, 80 test |
| `npm run build` | Lulus; seluruh route preview berhasil dibangun |
| `npm run test:e2e` | Lulus: 12 test Playwright (desktop dan mobile) terhadap production build |
| `git diff --check` | Lulus |

Cakupan unit test antara lain:

- Validasi `API_BASE_URL`/`API_REQUEST_TIMEOUT_MS` dan redaksi pesan error.
- Konstruksi URL, prefix path, encoding segmen, query terurut, penolakan traversal/query di path.
- Header allowlist, Bearer, `CF-Connecting-IP`, dan penolakan header injeksi.
- Parsing JSON/204/body kosong/non-JSON/schema mismatch.
- Error FastAPI string/array/malformed, timeout, abort eksternal, kegagalan jaringan, error
  konfigurasi sebelum `fetch`.
- Pemetaan `409 SyncRevisionConflict`.
- Redaksi rahasia pada error dan log; metadata log bebas query/body/token.
- Seluruh 45 wrapper endpoint: method, path, query, body, auth, client IP, status, dan konflik.
- Seam repository preview dan mapper DTO beserta penanda field tidak tersedia.

Batasan bukti: seluruh unit test API client memakai `fetch` mock dan bukan bukti integrasi
produksi. Test e2e hanya memverifikasi halaman preview yang ada dan tidak menguji backend
staging, kredensial, atau alur autentikasi.

## 7. Item Gate 0 yang masih terbuka

| ID | Status | Dampak pada aktivasi |
|---|---|---|
| G0-01 | BLOCKED | Project/role/koneksi TLS Supabase session store BFF belum diverifikasi |
| G0-02 | BLOCKED | Provisioning schema/role least-privilege `web_bff` belum dijalankan/dibuktikan |
| G0-03 | BLOCKED | Proteksi origin Cloudflare/Render dan penolakan bypass langsung belum dibuktikan |
| G0-04 | BLOCKED | Trusted peer/`TRUSTED_PROXY_IPS` FastAPI dan resistensi spoof IP belum dibuktikan |
| G0-05 | BLOCKED | Jalur BFF -> FastAPI untuk IP client OTP belum diuji; staging saat ini melalui Cloudflare |
| G0-06 | OPEN | TTL refresh token deployment aktual belum dibuktikan; approval TTL absolut pending |
| G0-07 | VERIFIED source; deployment test pending | Kontrak rotasi/reuse/no-retry sudah terverifikasi source, tetapi uji timeout deployment diperlukan |
| G0-08 | BLOCKED | Kapasitas pool/koneksi dan p95 pada database terisolasi belum diukur |
| G0-09 | RISK | Residual risk kegagalan session store saat logout dan pemulihan session |

Karena Gate 0 belum ditutup, Route Handler autentikasi BFF, session cookie, dan integrasi API
produksi tetap tidak dibuat/diaktifkan.

## 8. Rencana aktivasi setelah Gate 0

1. Tutup bukti G0-01 sampai G0-09 dan setujui schema session, TTL, key management, serta jalur
   ingress Cloudflare -> Render Web -> FastAPI.
2. Implementasikan session infrastructure dan Route Handler login/logout/refresh sesuai desain
   Phase 3.1/3.2: cookie opaque `HttpOnly; Secure; SameSite=Lax`, token backend hanya di server
   dalam ciphertext, CSRF/Origin check, refresh lock/fencing, dan no-retry refresh ambigu.
3. Aktifkan registrasi/OTP hanya setelah G0-03/G0-04/G0-05 terbukti. Gunakan alur OTP langsung
   ke `/registration/account`; jangan meneruskan header IP dari browser.
4. Implementasikan repository berbasis API di seam `FormyJobRepository` memakai wrapper dan
   mapper yang sudah ada. Selesaikan keputusan produk untuk gap field; jangan fallback ke data
   preview ketika API gagal, tetapi tampilkan loading/empty/success/error state nyata.
5. Pindahkan halaman dari preview ke API bertahap setelah approval. Tetapkan timeout operasional
   yang memperhitungkan cold start staging.
6. Jalankan test integrasi dengan kredensial dan data uji terisolasi dari secret store, lalu
   regression lint/typecheck/unit/build/e2e dan dokumentasikan bukti aktualnya.
7. Bungkus endpoint sync conflict dan buat UX resolusi hanya bila alur konflik disetujui.

## 9. Kesimpulan

Kontrak backend existing telah diaudit, konektivitas dasar staging telah diverifikasi secara
read-only, dan fondasi typed API client server-only beserta seam repository telah tersedia
dengan unit test yang lulus. Namun integrasi API produksi **belum aktif**, halaman masih memakai
data `PREVIEW`, dan aktivasi tetap terblokir Gate 0. Tidak ada klaim keberhasilan integrasi
produksi berdasarkan mock test.
