# R03C6 — Historical Path Sanitization Index

## Scope

Historical reports contain local paths and evidence references. Originals are preserved. R03C6
does not rewrite or delete them.

## Sanitization rule

Review copies must replace:

- Windows workspace roots with `[WORKSPACE_REDACTED]`;
- Windows backup paths with `[BACKUP_PATH_REDACTED]`;
- user-specific directories with `[USER_PATH_REDACTED]`;
- absolute project output paths with `[OUTPUT_PATH_REDACTED]`.

Review copies must retain:

- verdicts;
- test counts;
- hashes;
- dates;
- documented limitations;
- relative repository evidence names.

## R03C6-related review copies

| Original | Sanitized review copy | Status |
|---|---|---|
| `brand/formyjob/PHASE_R03C4_TECHNICAL_QA_CLOSURE_REPORT.md` | `SANITIZED_REVIEW_COPIES/PHASE_R03C4_TECHNICAL_QA_CLOSURE_REPORT.md` | Prepared |
| `brand/formyjob/PHASE_R03C4_EVIDENCE_MANIFEST.md` | `SANITIZED_REVIEW_COPIES/PHASE_R03C4_EVIDENCE_MANIFEST.md` | Prepared |
| `brand/formyjob/PHASE_R03C4_OWNER_ACCEPTANCE_AND_MILESTONE_CLOSURE.md` | `SANITIZED_REVIEW_COPIES/PHASE_R03C4_OWNER_ACCEPTANCE_AND_MILESTONE_CLOSURE.md` | Prepared |
| `brand/formyjob/release-preparation/R03C5/R03C5_EXECUTION_REPORT.md` | `SANITIZED_REVIEW_COPIES/R03C5_EXECUTION_REPORT.md` | Prepared |

## Broader historical index

A repository-wide Markdown scan identified 41 historical Markdown files containing Windows-style
path markers or absolute output paths. The set includes R03C and physical-device reports. These
files are preserved unchanged. Publishing or external review of that broader set requires
individual sanitized copies before exposure.
