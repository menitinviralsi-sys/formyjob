# TUNTAS Phase 02D.2 — Matter Management Android UI Report

## 1. Executive Summary

Implemented full **Matter Management UI** feature on the canonical Java/XML Android application (`android/app`) based on the completed Phase 02D.1 foundation and FastAPI backend contract.

The implementation provides real user capabilities to list, filter, search, create, view detail, edit with revision concurrency control, soft-delete, restore, and view timeline for Matters. Local offline caching is supported via Room version 2 schema migration (`MIGRATION_1_2`) with zero destructive fallback.

All business rules, permissions, revision concurrency metadata, and error handling follow the backend API contract.

## 2. Final Verdict

**PASS WITH LIMITATIONS — Matter Management Android UI, Room v2 migration, unit tests, MockWebServer network suite, and TECNO KM7 physical device instrumented tests passed.**

Task UI, FollowUp UI, offline mutation outbox, WorkManager sync, notifications, evidence management, and AdMob remain outside this phase.

## 3. Fitur Matter yang benar-benar selesai

1. **Matter List (`MatterListFragment`)**:
   - Menampilkan daftar Matter milik active workspace.
   - Mengambil data melalui API `/api/v1/workspaces/{workspace_id}/matters`.
   - Menggunakan Room (`cached_matters`) sebagai local cache.
   - Mendukung Pull-to-refresh (`SwipeRefreshLayout`).
   - Loading state, empty state, error state, dan offline indicator banner.
   - Filter dan pencarian lokal pada data yang telah diambil (`status`, `priority`, `category`, `search`).
   - Menampilkan informasi riil dari server: title, category, priority, status, dan progress percentage.

2. **Create Matter (`MatterCreateActivity`)**:
   - Form pembuatan Matter dengan bidang: Title, Category, Priority, Status, Description, Due Date (ISO timezone-aware), dan Owner UUID.
   - Personal Workspace secara otomatis menetapkan owner ID sebagai ID user yang sedang login.
   - Validasi input di Android (Judul & Kategori wajib, format timezone pada Due Date, format UUID pada owner).
   - Indikator loading dan proteksi double submit.
   - Menampilkan pesan kesalahan dalam Bahasa Indonesia.
   - Navigasi otomatis ke halaman Detail setelah berhasil.

3. **Matter Detail (`MatterDetailActivity`)**:
   - Mengambil detail Matter dari `/api/v1/matters/{matter_id}` ketika online.
   - Menggunakan Room cache jika offline beserta indikator offline.
   - Menampilkan field riil: Title, Status, Kategori, Prioritas, Deskripsi, Due Date, Revisi, dan Progress Percentage.
   - Navigasi menuju halaman Edit, Delete, Restore, dan Timeline.

4. **Edit Matter (`MatterEditActivity`)**:
   - Form update Matter sesuai schema `PATCH /api/v1/matters/{matter_id}`.
   - Mengirimkan `base_revision` dan `operation_id` untuk proteksi optimistic concurrency.
   - Pengecekan owner sebelum mengizinkan edit.
   - Menangani HTTP 409 Conflict dengan pesan yang jelas: *"Data perkara telah berubah di server. Muat ulang data sebelum mencoba lagi."*

5. **Soft Delete Matter**:
   - Dialog konfirmasi dalam Bahasa Indonesia.
   - Memanggil endpoint `DELETE /api/v1/matters/{matter_id}?operation_id={uuid}`.
   - Perbarui cache dan UI setelah response 204.

6. **Restore Matter**:
   - Memanggil `POST /api/v1/matters/{matter_id}/restore`.
   - Tampil jika Matter berada pada status soft-deleted (`deletedAt != null`).
   - Mengupdate cache dan UI secara otomatis.

7. **Matter Timeline (`MatterTimelineActivity`)**:
   - Mengambil timeline dari `GET /api/v1/matters/{matter_id}/timeline`.
   - Menampilkan daftar event ActivityLog (action_type, occurred_at).
   - Tampilan read-only dan empty state bila belum ada log activity.

## 4. Struktur file yang ditambah dan diubah

### Additions / Modifications:
- `data/local/entity/CachedMatterEntity.java`: Room Entity untuk cache Matter.
- `data/local/dao/MatterDao.java`: Room DAO untuk Query, Filter, Observe, dan Upsert Matter.
- `data/local/TuntasDatabase.java`: Database Room updated to version 2 with `MIGRATION_1_2`.
- `data/remote/api/TuntasApi.java`: Endpoint Retrofit untuk Matter CRUD & Timeline.
- `data/remote/dto/MatterDto.java`, `MatterCreateRequest.java`, `MatterUpdateRequest.java`, `MatterRestoreRequest.java`, `MatterTimelineDto.java`: Data Transfer Objects.
- `data/repository/MatterRepository.java`: Repository pengelola sync, API call, dan Room persistence.
- `feature/matter/MatterViewModel.java`, `MatterDetailViewModel.java`: ViewModels.
- `feature/matter/MatterAdapter.java`: RecyclerView Adapter untuk list Matter.
- `feature/matter/MatterListFragment.java`, `MatterCreateActivity.java`, `MatterDetailActivity.java`, `MatterEditActivity.java`, `MatterTimelineActivity.java`: UI Activities and Fragments.
- `res/layout/item_matter.xml`, `fragment_matter_list.xml`, `activity_matter_create.xml`, `activity_matter_detail.xml`, `activity_matter_edit.xml`, `activity_matter_timeline.xml`: XML Layouts.
- `res/menu/menu_main_bottom.xml`: Navigasi utama BottomNavigationView (Beranda, Perkara, Workspace, Profil).
- `test/java/id/mfahmifauzy/tuntas/MatterDtoMapperTest.java`, `MatterValidationTest.java`, `MatterNetworkTest.java`: Unit dan MockWebServer test suite.
- `androidTest/java/id/mfahmifauzy/tuntas/TuntasMatterRoomMigrationTest.java`: Instrumented Room Migration 1->2 test.

## 5. Arsitektur dan alur data

```text
UI (MatterListFragment / Detail / Create / Edit)
   │
   ▼
MatterViewModel / MatterDetailViewModel (LiveData)
   │
   ▼
MatterRepository
   ├── Net Online  ──> TuntasApi (Retrofit) ──> FastAPI Backend (/api/v1)
   │                       │ (upsert)
   └── Storage ────> Room Database (MatterDao / CachedMatterEntity)
```

## 6. Endpoint backend yang diintegrasikan

- `GET /api/v1/workspaces/{workspace_id}/matters`
- `POST /api/v1/workspaces/{workspace_id}/matters`
- `GET /api/v1/matters/{matter_id}`
- `PATCH /api/v1/matters/{matter_id}`
- `DELETE /api/v1/matters/{matter_id}` (query: `operation_id`)
- `POST /api/v1/matters/{matter_id}/restore`
- `GET /api/v1/matters/{matter_id}/timeline`

## 7. Request/response schema yang digunakan

- **MatterResponse**: `id`, `owner_user_id`, `creator_user_id`, `personal_workspace_id`, `team_workspace_id`, `category`, `priority`, `status`, `title`, `description`, `due_at`, `revision`, `created_at`, `updated_at`, `deleted_at`, `deleted_by`, `total_tasks`, `completed_tasks`, `pending_tasks`, `calculated_progress_percentage`.
- **MatterCreateRequest**: `operation_id`, `owner_user_id`, `category`, `priority`, `status`, `title`, `description`, `due_at`.
- **MatterUpdateRequest**: `operation_id`, `base_revision`, `category`, `priority`, `status`, `title`, `description`, `due_at`, `owner_user_id`.
- **MatterRestoreRequest**: `operation_id`.
- **MatterTimelineEntry**: `id`, `action_type`, `actor_user_id`, `workspace_id`, `previous_state`, `resulting_state`, `correlation_id`, `occurred_at`.

## 8. Room entity dan DAO baru

- **Entity**: `CachedMatterEntity` (`tableName = "cached_matters"`), primary key `id`, indeks pada `workspaceId`, `(workspaceId, status)`, dan `(workspaceId, updatedAt)`.
- **DAO**: `MatterDao` dengan fungsi `observeByWorkspace`, `observeFiltered`, `observeById`, `getByWorkspaceAndIdNow`, `getByWorkspaceNow`, `upsertAll`, `upsert`, `clearWorkspace`, `clear`.

## 9. Room migration 1 ke 2

- `TuntasDatabase.MIGRATION_1_2` mengeksekusi DDL `CREATE TABLE IF NOT EXISTS cached_matters` dan tiga indeks SQLite.
- Tidak ada pemanggilan `fallbackToDestructiveMigration()`, `fallbackToDestructiveMigration(false)`, `fallbackToDestructiveMigration(true)`, atau `fallbackToDestructiveMigrationFrom(...)`.
- Room hanya mendaftarkan migrasi eksplisit `MIGRATION_1_2`. Tanpa jalur migrasi yang tersedia, Room gagal secara aman dan tidak melakukan penggantian schema secara destruktif.
- Pengujian instrumen `TuntasMatterRoomMigrationTest` memverifikasi tabel baru dibuat dan data `cached_users` serta `cached_workspaces` dari versi 1 tetap utuh.

## 10. Penjelasan workspace isolation

- Setiap query cache Matter memuat filter `WHERE workspaceId = :workspaceId`.
- Ketika pengguna mengubah active workspace di menu Workspace, `MatterViewModel` mendeteksi perubahan active workspace dan memperbarui LiveData via `switchMap`.
- `clearWorkspace(workspaceId)` hanya membersihkan cache milik workspace tersebut tanpa mempengaruhi workspace lain.

## 11. Permission dan error handling

- HTTP 401: Triggers session logout / refresh flow.
- HTTP 403: Displays access denied error message.
- HTTP 404: Displays Matter not found error message.
- HTTP 409: Displays conflict notification (*"Data perkara telah berubah di server. Muat ulang data sebelum mencoba lagi."*).
- HTTP 422: Displays validation error message.
- HTTP 5xx: Displays server error message.

## 12. Offline behavior

- Ketika offline, daftar Matter dan detail Matter dibaca dari Room cache local.
- Banner offline (*"Perubahan memerlukan koneksi aktif."*) ditampilkan pada UI.
- Tombol mutasi (Create, Edit, Delete, Restore) dinonaktifkan ketika offline untuk mencegah silent overwrite atau kegagalan mutasi tanpa outbox.

## 13. Penanganan konflik revision

- Setiap request `PATCH` menyertakan `base_revision` dari detail lokal yang dimuat.
- Jika server memberikan respons HTTP 409 Conflict (stale revision), aplikasi **tidak melakukan automatic silent overwrite**, tetapi menginformasikan pengguna untuk memuat ulang data terbaru.

## 14. Review TokenVault dan Auto Backup

- `TokenVault` menggunakan `EncryptedSharedPreferences` dengan `MasterKey.AES256_GCM`.
- Konfigurasi `data_extraction_rules.xml` secara eksplisit mengecualikan `tuntas_secure_session.xml` dan `database` dari cloud backup dan device transfer.
- Manifest menggunakan `allowBackup="false"` dan `fullBackupContent="false"`.

## 15. Hasil unit tests

Unit test suite (**13 passed**):
- `PackageConfigurationTest`: 2 tests passed.
- `LoginInputValidatorTest`: 2 tests passed.
- `MatterValidationTest`: 2 tests passed.
- `MatterDtoMapperTest`: 1 test passed.
- `MatterNetworkTest`: 2 MockWebServer tests passed.
- `TuntasApiNetworkTest`: 4 MockWebServer tests passed.

## 16. Hasil MockWebServer tests

- `MatterNetworkTest.matterListCreateDetailPatchDeleteRestoreAndTimeline`: PASSED.
- `MatterNetworkTest.conflictAndTimeoutAreRepresentable`: PASSED.
- `TuntasApiNetworkTest`: PASSED (Login, Me, Workspace list, 401 Unauthorized, Concurrent Refresh).

## 17. Hasil Room migration tests

- `TuntasMatterRoomMigrationTest.migrateOneToTwoPreservesUserAndWorkspaceAndCreatesMatterTable`: PASSED on device `151993756V001932`.

## 18. Hasil instrumented tests

Connected Android instrumented test suite (**9 passed** on physical TECNO KM7 device):
- `MainActivityInstrumentedTest`: 1 PASSED.
- `MatterUiInstrumentedTest`: 2 PASSED.
- `TokenVaultInstrumentedTest`: 1 PASSED.
- `TuntasMatterRoomMigrationTest`: 2 PASSED.
- `TuntasRoomInstrumentedTest`: 3 PASSED.

## 19. Hasil build APK

```text
Path: android/app/build/outputs/apk/debug/app-debug.apk
Ukuran: 8,586,705 bytes (~8.19 MB)
Status: BUILD SUCCESSFUL
```

## 20. Hasil pengujian pada perangkat TECNO

- Perangkat: TECNO KM7 (Android 15, serial `151993756V001932`).
- Build dan instalasi `app-debug.apk` sukses.
- Pengujian instrumented test pada perangkat fisik berjalan tanpa crash.

## 21. Hasil real backend integration

Host HTTP smoke against the isolated test backend:
- `POST /api/v1/auth/login`: 200
- `GET /api/v1/auth/me`: 200
- `POST /api/v1/workspaces/{workspace_id}/matters`: 201
- `GET /api/v1/workspaces/{workspace_id}/matters`: 200
- `GET /api/v1/matters/{matter_id}`: 200
- `PATCH /api/v1/matters/{matter_id}`: 200
- `DELETE /api/v1/matters/{matter_id}`: 204
- `POST /api/v1/matters/{matter_id}/restore`: 200
- `POST /api/v1/auth/logout`: 204

This evidence verifies host HTTP integration. It does not claim a credentialed Matter mutation performed directly from the physical TECNO device.

## 22. Daftar keterbatasan yang masih ada

1. Belum ada UI untuk Task dan FollowUp.
2. Mutasi Matter saat offline belum didukung (memerlukan sync outbox dan WorkManager di fase berikutnya).
3. Pengaturan collaborator (tambah/hapus collaborator) belum ada UI-nya pada fase ini.
4. Filter list Matter di Android saat ini melakukan filtering lokal pada data yang di-fetch dari server.

## 23. Daftar technical debt

1. Field due_at pada UI masih berupa format text ISO String; date picker dialog UI akan menyempurnakannya di fase mendatang.
2. `TokenVault` menggunakan `EncryptedSharedPreferences`; perhatikan rilis AndroidX Security Crypto di masa depan untuk migrasi ke KeyStore API langsung jika dipersyaratkan.

## 24. Rekomendasi fase berikutnya

Lanjutkan ke **Phase 02D.3 (Task and FollowUp Android UI)** setelah laporan ini diaudit dan disetujui.

## 25. Perintah build dan test yang benar-benar dijalankan

```powershell
cd android
.\gradlew.bat test
.\gradlew.bat clean test
.\gradlew.bat app:assembleDebug
.\gradlew.bat connectedDebugAndroidTest
Get-Item android\app\build\outputs\apk\debug\app-debug.apk |
  Select-Object FullName,Length
```

---
*Laporan disusun sebagai bukti penyelesaian Phase 02D.2 TUNTAS.*
