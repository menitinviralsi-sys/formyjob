# PHASE R03C.2.5 — Final Owner Copy Review

| Field | Value |
|---|---|
| Project | FormyJob |
| Date | 2026-12-06 |
| Mode | Documentation and owner copy review only |
| Copy status | Approved exact strings are separated from proposed copy below |
| Website/source status | Not modified; R03C.3 remains unauthorized |

This is the complete proposed landing-page copy in reading order. Every new heading, paragraph,
navigation label, CTA, and footer line is **PROPOSED — PENDING OWNER APPROVAL** unless it is
explicitly identified as an exact owner-approved string. Approval of wording does not authorize
source integration, asset publication, deployment, or release.

## Page metadata review — before visible page content

| Field | Copy / value | Status | Boundary |
|---|---|---|---|
| HTML page title | `FormyJob — Atur Pekerjaan dan Tindak Lanjut` | **PROPOSED — PENDING OWNER APPROVAL** | The title is new copy. Do not publish it until reviewed. |
| SEO description | `FormyJob membantu individu dan tim mengatur pekerjaan, tugas, proyek, serta tindak lanjut secara terorganisasi.` | **APPROVED — EXACT SEO DESCRIPTION (111 characters)** | SEO Option 2. Preserve exactly. Text approval does not authorize editing source or publication. |
| Intended canonical URL | `https://formyjob.my.id/` | **HOST SELECTED — OPERATIONAL VERIFICATION PENDING** | Do not add/change a live canonical until DNS, hosting/custom-domain configuration, and TLS are verified and the implementation is separately authorized. |
| Social image | Candidate B — Dark Flow | **OWNER SELECTED — NOT PRODUCTION AUTHORIZED** | Do not place it in website metadata or copy it to a production directory. |

## Complete visible page copy

### 1. Navigation

- **Proposed heading / accessible label:** `Navigasi utama`
- **Proposed body:** `Beranda` · `Pekerjaan` · `Ruang Kerja` · `Cara Kerja` · `Prinsip` · `Status Pengembangan`
- **CTA:** None.
- **Feature evidence:** Indonesian is the approved primary public language; the website is a static landing page only. See the [R03C.2.1 owner decision record](PHASE_R03C_2_1_OWNER_DECISION_RECORD.md) and [R03C.3 implementation plan](PHASE_R03C_3_IMPLEMENTATION_PLAN.md).
- **Approval status:** **PROPOSED — PENDING OWNER APPROVAL**.
- **Overclaim risk:** Navigation labels are not evidence of implemented sections. If approved and later implemented, every navigation target must resolve to real page content.

### 2. Hero

- **Proposed heading:** `Organize Work. Move Forward Together.`
- **Proposed body:** `Satu alur untuk menata pekerjaan, tugas, proyek, dan tindak lanjut.`
- **CTA:** `Jelajahi alur kerja`
- **Feature evidence:** The tagline wording is owner-approved exactly; the product scope is stated in the approved product description. The supporting line and placement are new copy.
- **Approval status:** Tagline **APPROVED — EXACT WORDING**. Heading placement, supporting body, and CTA **PROPOSED — PENDING OWNER APPROVAL**.
- **Overclaim risk:** Keep the tagline in English without translation or punctuation changes. The supporting sentence must not imply public availability or completed synchronization.

### 3. Product introduction

- **Proposed heading:** `Pekerjaan, proyek, tugas, dan tindak lanjut dalam satu alur terorganisasi`
- **Proposed body:** `FormyJob adalah platform yang sedang dikembangkan untuk membantu individu dan tim mengelola pekerjaan, proyek, tugas, serta tindak lanjut dalam satu alur kerja yang terorganisasi.`
- **CTA:** None.
- **Feature evidence:** The body is the previously owner-approved exact product description. See the [R03C.2.1 owner decision record](PHASE_R03C_2_1_OWNER_DECISION_RECORD.md).
- **Approval status:** Product-description wording **APPROVED — EXACT (179 characters)**. The proposed heading and section placement **PROPOSED — PENDING OWNER APPROVAL**.
- **Overclaim risk:** Retain `sedang dikembangkan`; do not shorten this approved string or use it to imply a completed/public product.

### 4. Problems addressed

- **Proposed heading:** `Menjaga konteks pekerjaan tetap jelas`
- **Proposed body:** `Saat pekerjaan, tugas, proyek, dan tindak lanjut berjalan terpisah, konteks serta langkah berikutnya dapat sulit diikuti. FormyJob dirancang untuk membantu menatanya dalam satu alur kerja.`
- **CTA:** None.
- **Feature evidence:** The product specification connects Matter, Task, and Follow-up through a work lifecycle. This is a proposed summary of that scope, not user research.
- **Approval status:** **PROPOSED — PENDING OWNER APPROVAL**.
- **Overclaim risk:** The statement is a general product problem framing, not a measured customer outcome. Do not add statistics, customer quotes, or claims that FormyJob eliminates missed work.

### 5. Product workflow

- **Proposed heading:** `Dari Pekerjaan ke langkah berikutnya`
- **Proposed body:** `Gunakan Pekerjaan (Matter) sebagai konteks, susun Tugas (Task), catat Tindak Lanjut (Follow-up), lalu perbarui statusnya sesuai akses yang berlaku.`
- **CTA:** `Lihat cara kerja`
- **Feature evidence:** The [product specification](../../docs/PRODUCT_SPECIFICATION.md), [API contract](../../docs/API_CONTRACT.md), and [implementation status](../../docs/IMPLEMENTATION_STATUS.md) document Matter, Task, and FollowUp lifecycles and authorization.
- **Approval status:** **PROPOSED — PENDING OWNER APPROVAL**.
- **Overclaim risk:** This is a conceptual workflow description. It does not claim that every lifecycle step or synchronization scenario is complete.

### 6. Personal Workspace

- **Proposed heading:** `Ruang kerja pribadi`
- **Proposed body:** `Personal Workspace (ruang kerja pribadi) membantu Anda menata pekerjaan pribadi dalam ruang milik akun Anda. Data pribadi tetap terpisah dari ruang kerja tim.`
- **CTA:** None.
- **Feature evidence:** The [product specification](../../docs/PRODUCT_SPECIFICATION.md) and [security guidelines](../../docs/SECURITY_GUIDELINES.md) define owner-only Personal Workspace access and privacy boundaries.
- **Approval status:** **PROPOSED — PENDING OWNER APPROVAL**.
- **Overclaim risk:** Do not imply that team membership or a privileged role grants access to another person's private workspace.

### 7. Team Workspace

- **Proposed heading:** `Ruang kerja tim`
- **Proposed body:** `Team Workspace (ruang kerja tim) menyediakan konteks bersama bagi anggota yang berwenang. Akses ke setiap Pekerjaan mengikuti keanggotaan dan izin yang berlaku.`
- **CTA:** None.
- **Feature evidence:** The [architecture](../../docs/ARCHITECTURE.md), [product specification](../../docs/PRODUCT_SPECIFICATION.md), and [security guidelines](../../docs/SECURITY_GUIDELINES.md) separate workspace membership from matter-level permission.
- **Approval status:** **PROPOSED — PENDING OWNER APPROVAL**.
- **Overclaim risk:** Do not imply that membership alone exposes all team matters or that every member can perform every action.

### 8. Matter management

- **Proposed heading:** `Kelola Pekerjaan sebagai konteks utama`
- **Proposed body:** `Pekerjaan (Matter) dapat memuat pemilik, kategori, prioritas, status, dan tenggat sebagai konteks bagi tugas serta tindak lanjut terkait.`
- **CTA:** None.
- **Feature evidence:** Matter fields and lifecycle are described in the [product specification](../../docs/PRODUCT_SPECIFICATION.md) and implemented Matter contract in the [API contract](../../docs/API_CONTRACT.md).
- **Approval status:** **PROPOSED — PENDING OWNER APPROVAL**.
- **Overclaim risk:** Do not suggest evidence submission, formal review, or approval workflows are available; those remain outside the implemented MVP scope.

### 9. Task management

- **Proposed heading:** `Uraikan Pekerjaan menjadi Tugas`
- **Proposed body:** `Tugas (Task) membantu membagi Pekerjaan menjadi langkah yang dapat diberi penanggung jawab, status, dan tenggat sesuai izin.`
- **CTA:** None.
- **Feature evidence:** Task fields, status transitions, assignment boundaries, and authorization are specified in the [product specification](../../docs/PRODUCT_SPECIFICATION.md) and [API contract](../../docs/API_CONTRACT.md).
- **Approval status:** **PROPOSED — PENDING OWNER APPROVAL**.
- **Overclaim risk:** Assignment does not itself grant mutation permission. Do not describe a separate formal task-review or approval workflow.

### 10. Follow-up management

- **Proposed heading:** `Catat Tindak Lanjut`
- **Proposed body:** `Tindak Lanjut (Follow-up) mencatat langkah susulan, tenggat, dan status dalam konteks Pekerjaan atau Tugas terkait.`
- **CTA:** None.
- **Feature evidence:** FollowUp parent scope, due dates, and status values appear in the [product specification](../../docs/PRODUCT_SPECIFICATION.md) and [API contract](../../docs/API_CONTRACT.md).
- **Approval status:** **PROPOSED — PENDING OWNER APPROVAL**.
- **Overclaim risk:** Do not promise push notifications, reminders, or automatic overdue delivery; notification delivery remains unimplemented.

### 11. Offline-first operation

- **Proposed heading:** `Tetap menata pekerjaan saat koneksi terbatas`
- **Proposed body:** `Offline-first (penggunaan yang mengutamakan kerja lokal saat offline) sedang dikembangkan. Tujuannya adalah menjaga perubahan lokal tetap tercatat untuk proses sinkronisasi; pengujian menyeluruh masih dalam verifikasi.`
- **CTA:** None.
- **Feature evidence:** The [synchronization strategy](../../docs/SYNC_STRATEGY.md) defines Room, the outbox, and WorkManager. The [implementation status](../../docs/IMPLEMENTATION_STATUS.md) marks Phase 02D.5 in progress/blocked with runtime and end-to-end checks incomplete.
- **Approval status:** **PROPOSED — PENDING OWNER APPROVAL**.
- **Overclaim risk:** Do not claim complete offline availability, guaranteed local recovery, or fully verified offline-to-online behavior.

### 12. Synchronization

- **Proposed heading:** `Sinkronisasi dengan pemeriksaan akses dan revisi`
- **Proposed body:** `Alur sinkronisasi dirancang untuk memeriksa akses dan revisi pada server serta menampilkan konflik agar dapat ditangani secara eksplisit. Pengujian menyeluruh masih berlangsung.`
- **CTA:** None.
- **Feature evidence:** The [synchronization strategy](../../docs/SYNC_STRATEGY.md) and [API contract](../../docs/API_CONTRACT.md) define server validation, revisions, acknowledgement, and conflict handling; the current completion caveat is in the [implementation status](../../docs/IMPLEMENTATION_STATUS.md).
- **Approval status:** **PROPOSED — PENDING OWNER APPROVAL**.
- **Overclaim risk:** This describes intended behavior, not a guarantee of delivery, automatic merge, uninterrupted service, or completed conflict recovery.

### 13. How FormyJob works

- **Proposed heading:** `Alur kerja yang saling terhubung`
- **Proposed body:**
  1. `Buat Pekerjaan (Matter) sebagai konteks.`
  2. `Susun Tugas (Task) dan tetapkan status atau penanggung jawab sesuai izin.`
  3. `Catat Tindak Lanjut (Follow-up) dan tenggatnya.`
  4. `Perbarui status saat pekerjaan bergerak maju.`
- **CTA:** `Kembali ke ringkasan alur`
- **Feature evidence:** The [product specification](../../docs/PRODUCT_SPECIFICATION.md) and [API contract](../../docs/API_CONTRACT.md) document these entity relationships and operations.
- **Approval status:** **PROPOSED — PENDING OWNER APPROVAL**.
- **Overclaim risk:** Do not add automated assignment, notification, evidence, approval, or guaranteed synchronization steps.

### 14. Intended users

- **Proposed heading:** `Untuk individu dan tim`
- **Proposed body:** `FormyJob ditujukan bagi individu yang menata pekerjaan pribadi dan tim yang perlu mengelola pekerjaan bersama dengan konteks serta akses yang jelas.`
- **CTA:** None.
- **Feature evidence:** The approved product description identifies individuals and teams; the [product specification](../../docs/PRODUCT_SPECIFICATION.md) defines Personal and Team Workspace modes.
- **Approval status:** **PROPOSED — PENDING OWNER APPROVAL**.
- **Overclaim risk:** Do not add industries, company sizes, customer counts, testimonials, or claims of market adoption.

### 15. Development status

- **Proposed heading:** `FormyJob masih dikembangkan`
- **Proposed body:** `Fitur dan kesiapan alur sinkronisasi masih diverifikasi; pengalaman serta ketersediaan dapat berubah. Halaman ini hanya memberikan informasi statis dan bukan aplikasi untuk masuk atau mendaftar.`
- **CTA:** None.
- **Feature evidence:** The approved product description retains the development qualifier; the [implementation status](../../docs/IMPLEMENTATION_STATUS.md) records the current incomplete synchronization phase; M-13 limits the site to a static landing page.
- **Approval status:** **PROPOSED — PENDING OWNER APPROVAL**.
- **Overclaim risk:** Do not promise a release date, public availability, registration, or completion of blocked synchronization tests.

### 16. Product principles

- **Proposed heading:** `Prinsip dalam pengembangan`
- **Proposed body:**
  - `Privasi: ruang kerja pribadi tetap terpisah dari ruang kerja tim.`
  - `Akses: keanggotaan dan izin menentukan akses ke Pekerjaan tim.`
  - `Konteks: Tugas dan Tindak Lanjut terkait dengan Pekerjaan yang menaunginya.`
  - `Kehati-hatian data: konflik sinkronisasi perlu terlihat dan ditangani secara eksplisit.`
- **CTA:** None.
- **Feature evidence:** These are derived from the [architecture](../../docs/ARCHITECTURE.md), [security guidelines](../../docs/SECURITY_GUIDELINES.md), [database design](../../docs/DATABASE_DESIGN.md), and [synchronization strategy](../../docs/SYNC_STRATEGY.md).
- **Approval status:** **PROPOSED — PENDING OWNER APPROVAL**.
- **Overclaim risk:** Present these as design principles, not as a claim that every runtime scenario has passed acceptance testing.

### 17. Closing CTA

- **Proposed heading:** `Kenali langkah berikutnya`
- **Proposed body:** `Pelajari bagaimana FormyJob dirancang untuk membantu individu dan tim menata Pekerjaan, Tugas, dan Tindak Lanjut.`
- **CTA:** `Lihat cara kerja`
- **Feature evidence:** This summarizes the approved product scope and links conceptually to section 13 above.
- **Approval status:** **PROPOSED — PENDING OWNER APPROVAL**.
- **Overclaim risk:** CTA text does not authorize a button or action. If implemented later, its destination must be a real page section; do not add login, registration, pricing, or download actions.

### 18. Footer

- **Proposed heading:** `FormyJob`
- **Proposed body:** `FormyJob sedang dikembangkan untuk membantu individu dan tim menata pekerjaan, proyek, tugas, serta tindak lanjut.`
- **Tagline:** `Organize Work. Move Forward Together.`
- **CTA:** None.
- **Feature evidence:** The exact tagline and product scope are in the [R03C.2.1 owner decision record](PHASE_R03C_2_1_OWNER_DECISION_RECORD.md); the footer sentence is newly proposed.
- **Approval status:** Footer heading, body, and placement **PROPOSED — PENDING OWNER APPROVAL**. Tagline wording **APPROVED — EXACT**; footer placement is proposed.
- **Overclaim risk:** The proposed footer sentence is not the approved 179-character product description. Do not imply live hosting or add an unverified external destination.

## Terminology review

These Indonesian explanations preserve the established technical names and do not rename database
entities, API fields, Android classes, or other identifiers:

| Established term | Proposed Indonesian explanation | Status |
|---|---|---|
| Personal Workspace | ruang kerja pribadi | **PROPOSED — PENDING OWNER APPROVAL** |
| Team Workspace | ruang kerja tim | **PROPOSED — PENDING OWNER APPROVAL** |
| Matter | Pekerjaan | **PROPOSED — PENDING OWNER APPROVAL** |
| Task | Tugas | **PROPOSED — PENDING OWNER APPROVAL** |
| Follow-up | Tindak Lanjut | **PROPOSED — PENDING OWNER APPROVAL** |
| Offline-first | pendekatan yang mengutamakan pencatatan lokal saat offline | **PROPOSED — PENDING OWNER APPROVAL**; kesiapan alurnya masih dalam pengembangan |

## Evidence and approval references

- [Product specification](../../docs/PRODUCT_SPECIFICATION.md)
- [Architecture](../../docs/ARCHITECTURE.md)
- [Database design](../../docs/DATABASE_DESIGN.md)
- [API contract](../../docs/API_CONTRACT.md)
- [Security guidelines](../../docs/SECURITY_GUIDELINES.md)
- [Synchronization strategy](../../docs/SYNC_STRATEGY.md)
- [Implementation status](../../docs/IMPLEMENTATION_STATUS.md)
- [R03C.2 public copy deck](approval-candidates/R03C.2/PUBLIC_COPY_DECK.md)
- [R03C.2.1 owner decision record](PHASE_R03C_2_1_OWNER_DECISION_RECORD.md)
- [R03C.2.4 copy preparation](PHASE_R03C_2_4_PUBLIC_COPY_APPROVAL.md)
- [R03C.3 implementation plan](PHASE_R03C_3_IMPLEMENTATION_PLAN.md)

No copy in this document authorizes website source changes, live metadata changes, asset publication,
hosting configuration, or deployment.
