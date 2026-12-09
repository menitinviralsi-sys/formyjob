# PHASE R03C.2.4 — Proposed Indonesian Public Copy

**Status:** PREPARED FOR OWNER REVIEW  
**Approval boundary:** All new copy below is **PROPOSED — PENDING OWNER APPROVAL**. No metadata or
website source is changed by this document.
**Public language:** Indonesian is primary; the exact approved English tagline is the explicit
exception.

## Approved exact strings — unchanged

### Tagline

**APPROVED — EXACT STRING**

```text
Organize Work. Move Forward Together.
```

Keep the tagline in English. Do not translate it or alter its punctuation.

### Product description

**APPROVED — EXACT STRING (179 characters)**

```text
FormyJob adalah platform yang sedang dikembangkan untuk membantu individu dan tim mengelola pekerjaan, proyek, tugas, serta tindak lanjut dalam satu alur kerja yang terorganisasi.
```

Keep this product description exactly as approved. Other proposed copy below does not replace or
shorten it.

## Page structure and copy proposals

Every item in this table is **PROPOSED — PENDING OWNER APPROVAL**.

| Placement | Proposed exact copy | Evidence / accuracy note | Status |
|---|---|---|---|
| Page title | `FormyJob — Atur Pekerjaan dan Tindak Lanjut` | Descriptive page title; makes no availability or feature-completion claim. | **PROPOSED — PENDING OWNER APPROVAL** |
| Hero heading | `Organize Work. Move Forward Together.` | Reuses the approved exact English tagline. The heading placement is proposed; the wording remains unchanged. | **PROPOSED — PENDING OWNER APPROVAL** for placement |
| Short introduction | `FormyJob adalah platform yang sedang dikembangkan untuk membantu individu dan tim mengelola pekerjaan, proyek, tugas, serta tindak lanjut dalam satu alur kerja yang terorganisasi.` | Reuses the approved exact product description without alteration. The placement is proposed. | **PROPOSED — PENDING OWNER APPROVAL** for placement |
| Supporting introduction | `Satu konteks untuk menata pekerjaan, tugas, proyek, dan langkah tindak lanjut.` | Summarizes the approved product scope without claiming release or completion. | **PROPOSED — PENDING OWNER APPROVAL** |
| Navigation | `Beranda` · `Cara Kerja` · `Fitur` · `Tentang FormyJob` · `Status Pengembangan` | Indonesian navigation. Any link targets must resolve to real page sections if later implemented. | **PROPOSED — PENDING OWNER APPROVAL** |
| Personal Workspace | `Ruang kerja pribadi untuk menata pekerjaan milik Anda. Informasi pribadi tetap terpisah dari ruang kerja tim.` | Product specification describes owner-only Personal Workspace data and isolation. | **PROPOSED — PENDING OWNER APPROVAL** |
| Team Workspace | `Ruang kerja bersama bagi anggota yang berwenang, dengan akses sesuai keanggotaan dan izin.` | Workspace membership and permissions are required; membership alone does not grant access to every Matter. | **PROPOSED — PENDING OWNER APPROVAL** |
| Matter / Pekerjaan | `Pekerjaan (Matter) menjadi konteks untuk tugas, penanggung jawab, status, prioritas, dan tenggat.` | Uses product-specification fields and the proposed Indonesian label; does not describe evidence or approval as available. | **PROPOSED — PENDING OWNER APPROVAL** |
| Task / Tugas | `Uraikan Pekerjaan menjadi Tugas yang dapat ditetapkan, diperbarui, dan diselesaikan sesuai izin.` | Task create/update and status transitions are in the API contract; wording does not imply the separate Phase 2 approval/review workflow. | **PROPOSED — PENDING OWNER APPROVAL** |
| Follow-up / Tindak Lanjut | `Catat tindak lanjut, tenggat, dan statusnya dalam konteks Pekerjaan.` | FollowUp records have due dates and statuses; no notification guarantee is claimed. | **PROPOSED — PENDING OWNER APPROVAL** |
| Offline-first | `FormyJob sedang mengembangkan alur offline-first agar perubahan pada perangkat dapat tetap tercatat dan disinkronkan saat koneksi tersedia kembali. Kesiapan alur ini masih diuji.` | Offline mutations/outbox and WorkManager sync are implemented, but offline/online end-to-end and runtime recovery acceptance remain incomplete. | **PROPOSED — PENDING OWNER APPROVAL** |
| Synchronization | `Alur sinkronisasi FormyJob sedang dikembangkan. Jika terjadi konflik, perubahan perlu diperiksa sesuai informasi dan izin yang berlaku.` | Describes the work as in development, consistent with incomplete runtime/end-to-end verification; does not promise automatic merge, guaranteed delivery, or completed conflict handling. | **PROPOSED — PENDING OWNER APPROVAL** |
| Development-status disclaimer | `FormyJob masih dikembangkan. Fitur dan ketersediaan dapat berubah. Halaman ini hanya memberikan informasi dan bukan aplikasi web untuk masuk atau mendaftar.` | Matches static landing-page scope and avoids public-release claims. | **PROPOSED — PENDING OWNER APPROVAL** |
| CTA labels | `Lihat fitur` · `Baca cara kerja` · `Pelajari status pengembangan` | Suggested labels only. If approved and implemented later, each must link to real content; no nonfunctional buttons are authorized. | **PROPOSED — PENDING OWNER APPROVAL** |
| Closing section | `Setiap pekerjaan memiliki langkah berikutnya. FormyJob sedang dikembangkan untuk membantu menatanya.` | Development-qualified closing; no registration, purchase, or release promise. | **PROPOSED — PENDING OWNER APPROVAL** |
| Closing CTA | `Lihat ringkasan fitur` | Must link to a real page section if later implemented. | **PROPOSED — PENDING OWNER APPROVAL** |
| Footer description | `FormyJob sedang dikembangkan untuk membantu individu dan tim menata pekerjaan, proyek, tugas, serta tindak lanjut.` | Proposed shortened footer copy; not a replacement for the exact approved product description. | **PROPOSED — PENDING OWNER APPROVAL** |
| Social sharing description | `FormyJob adalah platform yang sedang dikembangkan untuk membantu individu dan tim mengelola pekerjaan, proyek, tugas, serta tindak lanjut dalam satu alur kerja yang terorganisasi.` | Exact approved product-description wording reused; using it in social metadata is separately proposed. | **PROPOSED — PENDING OWNER APPROVAL** for metadata placement |

## Terminology notes

The technical names should be paired with proposed Indonesian explanations where space permits:

- `Personal Workspace` — ruang kerja pribadi.
- `Team Workspace` — ruang kerja tim.
- `Matter` — Pekerjaan.
- `Task` — Tugas.
- `Follow-up` — Tindak Lanjut.
- `Offline-first` — pendekatan yang dirancang untuk tetap mencatat perubahan saat koneksi tidak
  tersedia; kesiapan alurnya masih dalam pengembangan.

These label choices are **PROPOSED — PENDING OWNER APPROVAL**. They do not change technical model
names or authorize a site implementation.

## Source evidence and copy safeguards

Evidence reviewed:

- [`docs/PRODUCT_SPECIFICATION.md`](../../docs/PRODUCT_SPECIFICATION.md) — Personal/Team Workspace,
  Matter lifecycle, Tasks, Follow-ups, authorization and offline/synchronization requirements.
- [`docs/API_CONTRACT.md`](../../docs/API_CONTRACT.md) — implemented Matter, Task and FollowUp
  endpoints, statuses, permissions and revision behavior.
- [`docs/SYNC_STRATEGY.md`](../../docs/SYNC_STRATEGY.md) — outbox retention, server acknowledgement,
  retries, permission validation and non-silent conflict handling.
- [`docs/IMPLEMENTATION_STATUS.md`](../../docs/IMPLEMENTATION_STATUS.md) — Matter/Task/FollowUp UI and
  APIs are implemented; Phase 02D.5 offline synchronization remains in progress and blocked pending
  runtime/end-to-end scenarios.
- [`PHASE_R03C_2_1_OWNER_DECISION_RECORD.md`](PHASE_R03C_2_1_OWNER_DECISION_RECORD.md) — Indonesian
  public language and exact tagline/product-description approval.

No proposed copy advertises evidence uploads, review/approval, notifications, analytics, pricing,
registration, testimonials, statistics, app downloads, certification, or public availability.

