-- Run only after the web-owned migration succeeds, as the table owner or database owner.
-- This grants no access to schema_migrations, other schemas, or future tables.

GRANT SELECT, INSERT, UPDATE, DELETE
    ON TABLE web_bff.sessions
    TO formyjob_bff_staging_runtime;

REVOKE ALL PRIVILEGES
    ON TABLE web_bff.schema_migrations
    FROM formyjob_bff_staging_runtime;
