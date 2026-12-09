# FormyJob Provider Identity

**Status:** R05C implementation record
**Last updated:** 2026-12-09
**Scope:** Resend, Supabase, and GitHub identity references

This document records how the three external providers identify the FormyJob project. It contains
variable names, placeholder shapes, and repository identity only. It must never contain a real API
key, password, project reference, certificate body, account identifier, or connection secret.

FormyJob was previously identified as TUNTAS. The provider identity changes below affect
user-facing presentation only; all protected TUNTAS technical compatibility identifiers remain in
place. Historical documents that mention `menitinviralsi-sys/tuntas` are evidence and are not
rewritten.

## 1. Resend — transactional email identity

| Item | Canonical value |
|---|---|
| Product display name | `FormyJob` |
| Sender identity | `FormyJob <no-reply@<VERIFIED_SENDING_DOMAIN>>` (owner-configured) |
| Transport endpoint | `https://api.resend.com/emails` (unchanged) |
| Configuration variables | `EMAIL_PROVIDER`, `RESEND_API_KEY`, `EMAIL_FROM_ADDRESS` |
| Verification email subject | `FormyJob account verification` |
| Invitation verification subject | `FormyJob invitation verification` |
| Invitation email subject | `FormyJob invitation` |
| Invitation email body | `Open FormyJob and accept invitation <invitation_id>.` |

Email flows implemented in the current backend:

- registration verification OTP;
- invitation-acceptance verification OTP;
- invitation notification.

Password-reset and general notification templates do not exist in the current backend. No such
flow was added in R05C.

The Resend sending domain is owner-reported as **PENDING**. No live email was sent from this
workspace, and no API key was inspected or printed. Domain verification and a controlled delivery
test remain owner actions.

## 2. Supabase — database and infrastructure identity

| Item | Canonical value |
|---|---|
| Provider role | PostgreSQL database and infrastructure |
| Project reference | Owner-provisioned; not stored in source. Templates use `<PROJECT_REF>` only. |
| Connection shape | Shared session pooler with `sslmode=verify-full` and a mounted CA via `sslrootcert` |
| Runtime variable | `DATABASE_URL` |
| Backup variables | `SUPABASE_BACKUP_DATABASE_URL`, `SUPABASE_CA_CERT` |
| Schema history | PostgreSQL schema and Alembic revisions preserved |
| Alembic head | `c3e4f5a6b7c8` |
| Alembic revision count | 9 |

No project reference, pooler hostname, password, or CA content is committed. The staging template
is placeholder-only. Supabase Auth/URL configuration is not used by this backend and was not
changed.

R05C performed no database migration, no schema change, and no destructive database operation.

## 3. GitHub — canonical source and workflow identity

| Item | Canonical value |
|---|---|
| Repository | `menitinviralsi-sys/formyjob` |
| Recovery remote | `https://github.com/menitinviralsi-sys/formyjob.git` |
| Default branch | `main` |
| Historical commits | Preserved (14 at the R05.2 baseline) |
| Backup workflow | `.github/workflows/database-backup.yml` |
| Restore-test workflow | `.github/workflows/database-restore-test.yml` |
| Repository reference in workflows | `${{ github.repository }}` (no hardcoded repository) |
| Backup secrets | `SUPABASE_BACKUP_DATABASE_URL`, `SUPABASE_CA_CERT`, `AGE_PUBLIC_KEY` |
| Restore secret | `AGE_IDENTITY` (protected `backup-restore` environment only) |
| Backup permissions | `contents: write` for release asset upload |
| Restore permissions | `contents: read` |

Workflow files reference secrets by name only. No secret value is stored in the repository, and no
workflow was executed in R05C. The workflows remain prepared, not verified against a live Supabase
project.

## 4. Compatibility guardrails

The following remain unchanged and are not provider-identity settings:

- API prefix `/api/v1`;
- JWT issuer `TUNTAS` and audience `tuntas-api`;
- PostgreSQL schema, Alembic revision IDs, and Alembic head `c3e4f5a6b7c8`;
- Room database `tuntas_local_cache`, version 7, migrations 1–7;
- SUPER_ADMIN, Personal/Team Workspace, and synchronization contracts;
- legacy environment variable names such as `TUNTAS_BOOTSTRAP_SUPER_ADMIN_EMAIL`,
  `TUNTAS_BOOTSTRAP_SUPER_ADMIN_PASSWORD`, and `TUNTAS_TEST_DATABASE_URL`;
- TUNTAS compatibility class names and historical Room schema exports.

## 5. Owner actions

1. Verify the FormyJob sending domain in Resend and configure
   `EMAIL_FROM_ADDRESS=FormyJob <no-reply@verified-domain>`.
2. Send one controlled verification and one invitation email to an owner-controlled mailbox, then
   record sanitized evidence. Do not use real user addresses for the first test.
3. Confirm the Supabase project reference, region, session-pooler host, and CA certificate path;
   store them only in the hosting provider's secret configuration.
4. Create the backup/restore repository secrets and run the prepared workflows manually before
   enabling the daily schedule.
5. Authorize any commit, push, deployment, or migration as a separate owner decision.

## 6. Related documents

- [Environment variables](./ENVIRONMENT_VARIABLES.md)
- [Deployment runbook](./DEPLOYMENT_RUNBOOK.md)
- [Encrypted backup and restore](../../scripts/backup/README.md)
- [Technical compatibility](../../brand/formyjob/documentation/TECHNICAL_COMPATIBILITY.md)
- [Backend branding migration](../rebranding/FORMYJOB_BACKEND_BRANDING_MIGRATION.md)
