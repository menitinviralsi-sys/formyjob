# PHASE R03C.2.6 — Owner Copy Approval Record

| Field | Value |
|---|---|
| Project | FormyJob |
| Decision date | 2026-12-06 |
| Mode | Documentation-only |
| Owner decision | **APPROVED — ALL 18 REVIEWED LANDING-PAGE COPY SECTIONS** |
| Source implementation | **NOT AUTHORIZED BY THIS RECORD** |

## 1. Owner decision recorded

The owner explicitly approved all 18 landing-page copy sections in
[`PHASE_R03C_2_5_PUBLIC_COPY_FINAL.md`](PHASE_R03C_2_5_PUBLIC_COPY_FINAL.md). Approval applies to
the section headings, body copy, CTA wording where present, and footer copy as recorded in that
review, subject to the two refinements below.

The R03C.2.5 review remains unchanged as the historical proposal that was presented for owner
review. This record supplies the later approval status; it does not rewrite the earlier
**PROPOSED — PENDING OWNER APPROVAL** labels in that historical document.

## 2. Approved section register

| # | Section in the reviewed copy package | Recorded status |
|---:|---|---|
| 1 | Navigation | **OWNER APPROVED**, with the anchor mapping in Section 3 below |
| 2 | Hero | **OWNER APPROVED**, including the exact approved tagline |
| 3 | Product introduction | **OWNER APPROVED**, including the exact approved product description |
| 4 | Problems addressed | **OWNER APPROVED** |
| 5 | Product workflow | **OWNER APPROVED** |
| 6 | Personal Workspace | **OWNER APPROVED** |
| 7 | Team Workspace | **OWNER APPROVED** |
| 8 | Matter management | **OWNER APPROVED** |
| 9 | Task management | **OWNER APPROVED** |
| 10 | Follow-up management | **OWNER APPROVED** |
| 11 | Offline-first operation | **OWNER APPROVED WITH THE REVISED PARAGRAPH IN SECTION 4** |
| 12 | Synchronization | **OWNER APPROVED** |
| 13 | How FormyJob works | **OWNER APPROVED** |
| 14 | Intended users | **OWNER APPROVED** |
| 15 | Development status | **OWNER APPROVED** |
| 16 | Product principles | **OWNER APPROVED** |
| 17 | Closing CTA | **OWNER APPROVED** |
| 18 | Footer | **OWNER APPROVED**, including its approved tagline wording |

Approval is limited to this reviewed copy package and the refinements explicitly recorded here. It
does not approve new or materially altered copy outside that scope.

## 3. Approved navigation mapping

The owner approved these exact navigation labels and fragment targets:

| Label | Approved target |
|---|---|
| Beranda | `#beranda` |
| Pekerjaan | `#pekerjaan` |
| Ruang Kerja | `#ruang-kerja` |
| Cara Kerja | `#cara-kerja` |
| Prinsip | `#prinsip` |
| Status Pengembangan | `#status` |

This mapping refines the Navigation section in the R03C.2.5 review. It does not authorize HTML edits
or removal/renaming of existing anchor IDs. The current page does not yet contain the approved
`#pekerjaan`, `#ruang-kerja`, and `#prinsip` targets; any future authorized implementation must make
all six approved targets resolve while preserving existing anchors.

## 4. Approved Offline-first refinement

For section 11, the following paragraph is the approved replacement for the earlier proposed
Offline-first explanation:

```text
Offline-first (pendekatan yang mengutamakan penyimpanan dan pengelolaan data secara lokal) sedang dikembangkan. Tujuannya adalah menjaga perubahan lokal tetap tercatat untuk proses sinkronisasi; pengujian menyeluruh masih dalam verifikasi.
```

Use this exact wording for the approved refinement. It preserves the development and verification
qualifiers and is not a claim that offline synchronization is complete.

## 5. Approved exact strings

### Tagline

```text
Organize Work. Move Forward Together.
```

Keep it in English, with exact wording and punctuation. Do not translate it.

### Product description

```text
FormyJob adalah platform yang sedang dikembangkan untuk membantu individu dan tim mengelola pekerjaan, proyek, tugas, serta tindak lanjut dalam satu alur kerja yang terorganisasi.
```

### SEO description

```text
FormyJob membantu individu dan tim mengatur pekerjaan, tugas, proyek, serta tindak lanjut secara terorganisasi.
```

SEO Option 2 is **OWNER APPROVED**. These exact strings remain distinct; the SEO description does
not replace or shorten the product description.

## 6. Approval boundaries

This copy approval:

- Closes M-05 **for the reviewed 18-section copy package only**.
- Does not approve the HTML page title; it remains **PENDING OWNER APPROVAL**.
- Does not approve new copy or copy changes outside this package.
- Does not grant rights, licensing, copyright, or trademark clearance.
- Does not expand the approved logo, favicon, or social-image asset scope.
- Does not change Candidate B's status: **OWNER SELECTED — NOT PRODUCTION AUTHORIZED**.
- Does not close M-03, trademark, separate web-icon scope, M-12 operational verification, M-14,
  M-18, or publication gates.
- Does not authorize website source changes, local R03C.3 implementation, release-mirror changes,
  metadata publication, DNS, hosting, TLS, deployment, or cutover.

See the [R03C.2.6 gate status](PHASE_R03C_2_6_GATE_STATUS.md) and
[implementation report](PHASE_R03C_2_6_IMPLEMENTATION_REPORT.md) for the separate readiness
assessment.

## 7. Related records

- [Original R03C.2.5 copy review](PHASE_R03C_2_5_PUBLIC_COPY_FINAL.md) — preserved historical copy package
- [R03C.0 readiness report](PHASE_R03C_READINESS_REPORT.md) — existing source-entry gates and accessibility requirements
- [R03C.3 implementation plan](PHASE_R03C_3_IMPLEMENTATION_PLAN.md) — planning only; implementation remains unauthorized
- [R03C.2.5 final gate register](PHASE_R03C_2_5_FINAL_GATE_REGISTER.md) — prior dated gate snapshot
- [R03C.2.4 asset approval matrix](PHASE_R03C_2_4_ASSET_APPROVAL_MATRIX.md) — exact asset scope and provenance boundaries

**Approval recorded: 2026-12-06.**
