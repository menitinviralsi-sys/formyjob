CREATE TABLE web_bff.sessions (
    session_id_hash BYTEA PRIMARY KEY
        CHECK (octet_length(session_id_hash) = 32),
    user_id UUID NOT NULL,
    credentials_ciphertext BYTEA NOT NULL,
    credentials_nonce BYTEA,
    encryption_key_id TEXT,
    access_expires_at TIMESTAMPTZ NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    last_seen_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    idle_expires_at TIMESTAMPTZ NOT NULL,
    absolute_expires_at TIMESTAMPTZ NOT NULL,
    refresh_state TEXT NOT NULL DEFAULT 'READY'
        CHECK (refresh_state IN ('READY', 'REFRESHING', 'UNCERTAIN', 'REVOKED')),
    lock_owner UUID,
    lock_lease_until TIMESTAMPTZ,
    fencing_version BIGINT NOT NULL DEFAULT 0 CHECK (fencing_version >= 0),
    row_version BIGINT NOT NULL DEFAULT 0 CHECK (row_version >= 0),
    credentials_version BIGINT NOT NULL DEFAULT 0 CHECK (credentials_version >= 0),
    revoked_at TIMESTAMPTZ,
    revoke_reason TEXT
        CHECK (
            revoke_reason IS NULL OR
            revoke_reason IN (
                'LOGOUT',
                'EXPIRED',
                'REFRESH_REUSE',
                'UNCERTAIN',
                'DECRYPTION_FAILURE'
            )
        ),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CHECK (idle_expires_at <= absolute_expires_at),
    CHECK (created_at <= absolute_expires_at),
    CHECK (octet_length(credentials_nonce) = 12 OR credentials_nonce IS NULL),
    CHECK (
        (
            refresh_state IN ('READY', 'REFRESHING')
            AND octet_length(credentials_ciphertext) >= 16
            AND credentials_nonce IS NOT NULL
            AND encryption_key_id IS NOT NULL
        )
        OR
        (
            refresh_state IN ('UNCERTAIN', 'REVOKED')
            AND octet_length(credentials_ciphertext) = 0
            AND credentials_nonce IS NULL
            AND encryption_key_id IS NULL
        )
    ),
    CHECK (
        (
            refresh_state = 'REFRESHING'
            AND lock_owner IS NOT NULL
            AND lock_lease_until IS NOT NULL
        )
        OR
        (
            refresh_state <> 'REFRESHING'
            AND lock_owner IS NULL
            AND lock_lease_until IS NULL
        )
    ),
    CHECK (
        refresh_state <> 'REVOKED'
        OR (revoked_at IS NOT NULL AND revoke_reason IS NOT NULL)
    ),
    CHECK (
        refresh_state <> 'UNCERTAIN'
        OR (revoked_at IS NOT NULL AND revoke_reason = 'UNCERTAIN')
    )
);

CREATE INDEX sessions_idle_expires_at_idx
    ON web_bff.sessions (idle_expires_at);

CREATE INDEX sessions_absolute_expires_at_idx
    ON web_bff.sessions (absolute_expires_at);

CREATE INDEX sessions_refresh_lease_idx
    ON web_bff.sessions (lock_lease_until)
    WHERE refresh_state = 'REFRESHING';
