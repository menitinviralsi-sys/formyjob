# PHASE M-10 — OWNER DECISION RECORDING REPORT

| Field | Value |
|---|---|
| Project | FormyJob |
| Phase | **M-10 — Android Separate-Installation Policy** |
| Report type | Documentation-only implementation report |
| Report date | 2026-12-08 |
| Verdict | **M-10 OPTION A RECORDED — DOCUMENTATION COMPLETE — R04 IMPLEMENTATION NOT AUTHORIZED** |
| R04 source implementation | **NOT STARTED** |
| Android build or tests | **NOT RUN** |

## 1. M-10 decision status

**APPROVED — M-10 Option A.**

The controlling decision record is
[`M-10_OWNER_DECISION_RECORD.md`](M-10_OWNER_DECISION_RECORD.md). It records the exact approved
scope: FormyJob is a separate Android installation, and no private TUNTAS data is automatically
transferred.

## 2. Approved Option A summary

- FormyJob and TUNTAS are separate installed applications.
- TUNTAS private data is preserved and is not cleared, moved, modified, or deleted.
- FormyJob authenticates normally through the existing backend.
- FormyJob cache is reconstructed through supported API and synchronization flows.
- TUNTAS-only local data that is not present in the backend is not guaranteed to appear in
  FormyJob.
- Room v7, database name `tuntas_local_cache`, migrations 1–7, backend, API, JWT, role, workspace,
  and synchronization behavior remain preserved.
- M-10 does not approve R04 implementation or testing.

## 3. New files

| File | Purpose |
|---|---|
| `M-10_OWNER_DECISION_RECORD.md` | Controlling approved M-10 Option A record |
| `PHASE_M-10_OWNER_DECISION_RECORDING_REPORT.md` | This completion report |

## 4. Updated files

| File | Update |
|---|---|
| `M-10_OWNER_DECISION_PREPARATION.md` | Status updated to approved and cross-reference to the decision record |
| `../../roadmap/R04_READINESS_AUDIT.md` | M-10 status and direct dependency conclusions updated |
| `../../roadmap/R04_OWNER_DECISION_CHECKLIST.md` | M-10 Option A decisions marked decided while R04 implementation gates remain blocked |
| `../../roadmap/R04_IMPLEMENTATION_PREPARATION_PLAN.md` | M-10 precondition updated without executing implementation stages |
| `../../roadmap/R04_READINESS_REPORT.md` | M-10 status and readiness conclusion reconciled |

## 5. Historical documents unchanged

- R03C implementation and closure reports
- R03C.4 technical QA and owner acceptance reports
- R03C-CI implementation, QA, evidence, and closure records
- Canonical website files
- `github-pages-release/`
- Android, backend, database, migration, API, JWT, and provider source
- Git history and repository configuration

## 6. Gate status before and after

| Gate | Before | After |
|---|---|---|
| M-10 owner decision | PENDING | **APPROVED — Option A** |
| Separate-installation policy | PENDING | **DECIDED** |
| Automatic private-data transfer | Not decided | **NOT ALLOWED** |
| TUNTAS data preservation | PENDING | **REQUIRED** |
| Room v7 preservation | PENDING | **REQUIRED** |
| Migrations 1–7 preservation | PENDING | **REQUIRED** |
| Backend and authorization preservation | PENDING | **REQUIRED** |
| R04 source implementation | NOT AUTHORIZED | **NOT AUTHORIZED** |
| R04 implementation start | BLOCKED — M-10 pending | **BLOCKED — SEPARATE OWNER AUTHORIZATION REQUIRED** |

## 7. Explicit non-authorization

R04 source implementation was not started. No Android Java, XML, Gradle, Manifest, resource,
Room, schema, migration, test, backend, PostgreSQL, Alembic, API, JWT, role, synchronization,
website, asset, DNS, TLS, deployment, or provider change was made.

No build or test was run. No TUNTAS or FormyJob app data was accessed or modified. No Git operation
was performed.

## 8. Validation

Markdown headings and tables were reviewed. Relative links in the new and updated M-10/R04 documents
were checked. Document consistency was checked for:

- Option A approval;
- no automatic private-data transfer;
- TUNTAS preservation;
- Room v7 and migrations 1–7;
- backend and authorization preservation;
- R04 implementation remaining blocked.

## 9. SHA-256

The following hashes were measured after the final documentation edits. The implementation report
does not embed its own self-referential hash.

| Document | SHA-256 |
|---|---|
| `M-10_OWNER_DECISION_RECORD.md` | `cd508c6c27d9acadb12cbbe2354050f0e352840ad8bad57914aab906127c5804` |
| `M-10_OWNER_DECISION_PREPARATION.md` | `e11cd913e75d99a91899588338621aeb29d084ff528c04570bdd55e1fe43d687` |
| `../../roadmap/R04_READINESS_AUDIT.md` | `63534940c6031bb87a1edece780cd1c71d62313a5e7c41dab5d024afccc730b5` |
| `../../roadmap/R04_OWNER_DECISION_CHECKLIST.md` | `d34e4891bb030d9d77a78e6ab5b2c18503d5c5b2794c96c7dd4f32db20a04523` |
| `../../roadmap/R04_IMPLEMENTATION_PREPARATION_PLAN.md` | `0d9facee7d3dd54c2e6bafd65e7fbca6917867cc1521445bccedef3215bc346c` |
| `../../roadmap/R04_READINESS_REPORT.md` | `d7036b9333901f942dc6910def7c652a0b842b22cd428421eb28d4d7a45c47bd` |

## 10. Remaining blockers

- Separate R04 implementation authorization remains required.
- Build and test scope remains unapproved.
- Controlled device or AVD remains unnamed.
- Pre-R04 backup and Room schema-export handling remain unresolved.
- The M-03 launcher asset, R04 acceptance scope, Git write scope, and runtime environment remain
  separate owner decisions.
