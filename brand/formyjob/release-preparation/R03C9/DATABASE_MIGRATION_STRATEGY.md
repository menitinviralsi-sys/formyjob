# Database Migration Strategy

Alembic source migration history is preserved under `backend/alembic/versions/`. The known source
head is `c3e4f5a6b7c8`; this only describes source code and not any remote database.

R03C9 does not run migrations and declares no pre-deploy migration command. A remote migration
requires separate owner approval and all existing gates:

1. Push/verify the repaired remote repository tree.
2. Confirm the isolated Supabase project, pooler, TLS, CA, and network policy.
3. Complete an encrypted backup, uploaded checksum, and isolated restore test.
4. Record `alembic current` against the actual staging database.
5. Explicitly approve and run `upgrade head`.
6. Verify `current == heads` and the public table count.

No downgrade or manual schema change is authorized.
