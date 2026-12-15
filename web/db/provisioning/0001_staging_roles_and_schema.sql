-- Run once, manually, as the verified staging database owner.
-- Do not add passwords or execute this against production.

CREATE ROLE formyjob_bff_staging_migrator LOGIN;
CREATE ROLE formyjob_bff_staging_runtime LOGIN;

DO $$
BEGIN
    EXECUTE format(
        'GRANT CONNECT ON DATABASE %I TO formyjob_bff_staging_migrator',
        current_database()
    );
    EXECUTE format(
        'GRANT CONNECT ON DATABASE %I TO formyjob_bff_staging_runtime',
        current_database()
    );
END
$$;

CREATE SCHEMA web_bff;

REVOKE ALL ON SCHEMA web_bff FROM PUBLIC;
GRANT USAGE, CREATE ON SCHEMA web_bff
    TO formyjob_bff_staging_migrator;
GRANT USAGE ON SCHEMA web_bff
    TO formyjob_bff_staging_runtime;
