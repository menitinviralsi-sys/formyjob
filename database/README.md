# Database Workspace

The database contract and design documents are under `docs/database/`. The executable PostgreSQL
schema is versioned through Alembic under `backend/alembic/versions/`; SQLAlchemy models live under
`backend/app/db/models/`.

- Database engine: PostgreSQL
- Migration tool: Alembic
- Source migration head: `c3e4f5a6b7c8`
- Integration test target: isolated PostgreSQL through `TUNTAS_TEST_DATABASE_URL`

No production or shared database credentials, dumps, or unencrypted backups belong in this
directory or anywhere else in the repository. Apply migrations only through Alembic and only after
the environment, backup, and approval gates are satisfied.
