# Encrypted database backup and restore

**Status: PREPARED, NOT EXECUTED.** No real Supabase export, upload, checksum verification,
decryption, or isolated restore has been performed. Do not describe this as a working backup until
the evidence in this document has been captured.

## Why this design

Supabase Free has no automatic backups. Render Free has no durable disk, shell access, or scheduled
one-off jobs. The backup therefore runs from a separate GitHub Actions runner and stores only an
encrypted artifact:

1. `pg_dump` exports the `public` schema through the Supabase **session pooler** over TLS.
2. `age` encrypts the custom-format dump with an owner-controlled public key before upload.
3. The encrypted dump and its SHA-256 checksum are uploaded to a private GitHub Release in the
   application repository.
4. The workflow downloads the object it just uploaded and verifies its SHA-256.
5. A fixed number of dated backups is retained; older assets are deleted.
6. A separate manual workflow downloads, verifies, decrypts, and restores the latest backup into an
   ephemeral PostgreSQL 19 service container, then checks the Alembic revision and table count.

GitHub Releases is the proposed free destination because it needs no new paid service or separate
storage account. It is separate from Supabase and Render but shares the GitHub account with the
source repository. If the owner requires provider isolation, replace the upload/download steps with
a private S3-compatible bucket such as Cloudflare R2 (free tier, but R2 requires an R2 subscription
checkout). That substitution is not implemented here.

## Required repository secrets

| Secret | Used by | Purpose |
|---|---|---|
| `SUPABASE_BACKUP_DATABASE_URL` | Backup | Session-pooler URL using `postgresql://`, `sslmode=verify-full`, and no `sslrootcert`. Never the direct IPv6 endpoint. |
| `SUPABASE_CA_CERT` | Backup | Supabase CA certificate PEM content. Mounted into the dump container and used with `PGSSLROOTCERT`. |
| `AGE_PUBLIC_KEY` | Backup | Age recipient public key. The private key is not needed to create backups. |
| `AGE_IDENTITY` | Restore only | Age private identity. Store it only in the protected `backup-restore` environment, with required reviewers. |

The built-in `GITHUB_TOKEN` is used for release upload/download. It is not a long-lived secret.

Do not put the database password, CA private material, age identity, or a populated `.env` in source,
documentation, chat, logs, or a workflow file.

## Retention and integrity

- Backup asset name: `tuntas-staging-YYYYMMDDTHHMMSSZ.dump.age`
- Checksum asset name: `tuntas-staging-YYYYMMDDTHHMMSSZ.dump.age.sha256`
- Default retention: 14 backups (28 assets including checksums). The newest assets are kept.
- The checksum is verified by downloading the uploaded asset, not by trusting `pg_dump` exit status.
- The unencrypted dump is shredded immediately after encryption and again by the exit trap.

## Why the session pooler

Supabase's direct database endpoint is IPv6-only on Free. Standard GitHub-hosted runners do not
guarantee IPv6 connectivity. The shared session pooler is IPv4-reachable and supports session-mode
features. Supabase documentation recommends a direct connection for `pg_dump`; using the session
pooler for this workflow is **unverified** and must be proven by a real run before the backup gate
can close. If `pg_dump` fails through the pooler, do not silently switch to a paid IPv4 add-on or a
production database. Record the failure and choose an approved alternative.

## Running

The backup runs daily at 02:17 UTC and can be started manually. The restore test is manual-only and
requires approval of the `backup-restore` environment.

Before enabling the schedule:

1. Create a dedicated backup database credential with read-only access to the `public` schema.
2. Confirm the session-pooler hostname and the `postgres.<PROJECT_REF>` user shape.
3. Store the four secrets above in the repository or protected environment.
4. Run the backup workflow manually and capture sanitized evidence.
5. Run the restore workflow manually against the same asset and capture the restored revision and
   table count.
6. Only then mark the backup gate as verified.

## Known limitations

- GitHub Actions scheduled workflows are disabled after 60 days without repository activity.
- Release assets share the availability and access-control boundary of the GitHub repository.
- A backup is not a restore until the restore workflow succeeds.
- The workflow has not been run against a real Supabase project or a real backup artifact.
- The dump is restricted to the `public` schema; Supabase-managed schemas are intentionally excluded.
- The restore workflow uses `POSTGRES_HOST_AUTH_METHOD=trust` in an ephemeral service container. The
  restore script also rejects any target other than `127.0.0.1` or `localhost`.
