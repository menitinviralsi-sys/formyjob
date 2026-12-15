import "server-only";

import type {
  AcquireRefreshLeaseResult,
  CreateSessionRecord,
  RefreshInspection,
  RefreshLease,
  RevokeReason,
  SessionRecord,
  SessionState,
  SessionStore,
} from "./session-store";
import { SessionStoreUnavailableError } from "./session-store";
import type { EncryptedCredentials } from "./crypto";

interface QueryResult<Row> {
  readonly rows: Row[];
  readonly rowCount: number | null;
}

export interface SessionDatabase {
  query<Row extends Record<string, unknown> = Record<string, unknown>>(
    text: string,
    values?: unknown[],
  ): Promise<QueryResult<Row>>;
}

interface SessionRow extends Record<string, unknown> {
  sessionIdHash: Buffer;
  userId: string;
  credentialsCiphertext: Buffer | null;
  credentialsNonce: Buffer | null;
  encryptionKeyId: string | null;
  accessExpiresAt: Date;
  createdAt: Date;
  lastSeenAt: Date;
  idleExpiresAt: Date;
  absoluteExpiresAt: Date;
  refreshState: SessionState;
  lockOwner: string | null;
  lockLeaseUntil: Date | null;
  fencingVersion: string;
  rowVersion: string;
  credentialsVersion: string;
  revokedAt: Date | null;
  revokeReason: RevokeReason | null;
}

const SESSION_COLUMNS = `
  session_id_hash AS "sessionIdHash",
  user_id AS "userId",
  credentials_ciphertext AS "credentialsCiphertext",
  credentials_nonce AS "credentialsNonce",
  encryption_key_id AS "encryptionKeyId",
  access_expires_at AS "accessExpiresAt",
  created_at AS "createdAt",
  last_seen_at AS "lastSeenAt",
  idle_expires_at AS "idleExpiresAt",
  absolute_expires_at AS "absoluteExpiresAt",
  refresh_state AS "refreshState",
  lock_owner AS "lockOwner",
  lock_lease_until AS "lockLeaseUntil",
  fencing_version::text AS "fencingVersion",
  row_version::text AS "rowVersion",
  credentials_version::text AS "credentialsVersion",
  revoked_at AS "revokedAt",
  revoke_reason AS "revokeReason"
`;

const READABLE_SESSION_COLUMNS = `
  session_id_hash AS "sessionIdHash",
  user_id AS "userId",
  CASE WHEN refresh_state = 'READY'
       THEN credentials_ciphertext
       ELSE NULL
  END AS "credentialsCiphertext",
  CASE WHEN refresh_state = 'READY'
       THEN credentials_nonce
       ELSE NULL
  END AS "credentialsNonce",
  CASE WHEN refresh_state = 'READY'
       THEN encryption_key_id
       ELSE NULL
  END AS "encryptionKeyId",
  access_expires_at AS "accessExpiresAt",
  created_at AS "createdAt",
  last_seen_at AS "lastSeenAt",
  idle_expires_at AS "idleExpiresAt",
  absolute_expires_at AS "absoluteExpiresAt",
  refresh_state AS "refreshState",
  lock_owner AS "lockOwner",
  lock_lease_until AS "lockLeaseUntil",
  fencing_version::text AS "fencingVersion",
  row_version::text AS "rowVersion",
  credentials_version::text AS "credentialsVersion",
  revoked_at AS "revokedAt",
  revoke_reason AS "revokeReason"
`;

function mapSessionRow(row: SessionRow): SessionRecord {
  const encryptedCredentials =
    row.credentialsCiphertext &&
    row.credentialsNonce &&
    row.encryptionKeyId
      ? {
          ciphertext: row.credentialsCiphertext,
          nonce: row.credentialsNonce,
          keyId: row.encryptionKeyId,
        }
      : null;

  return {
    sessionIdHash: row.sessionIdHash,
    userId: row.userId,
    encryptedCredentials,
    accessExpiresAt: row.accessExpiresAt,
    createdAt: row.createdAt,
    lastSeenAt: row.lastSeenAt,
    idleExpiresAt: row.idleExpiresAt,
    absoluteExpiresAt: row.absoluteExpiresAt,
    refreshState: row.refreshState,
    lockOwner: row.lockOwner,
    lockLeaseUntil: row.lockLeaseUntil,
    fencingVersion: row.fencingVersion,
    rowVersion: row.rowVersion,
    credentialsVersion: row.credentialsVersion,
    revokedAt: row.revokedAt,
    revokeReason: row.revokeReason,
  };
}

function encryptedValues(credentials: EncryptedCredentials): unknown[] {
  return [credentials.ciphertext, credentials.nonce, credentials.keyId];
}

export class PostgresSessionStore implements SessionStore {
  constructor(private readonly database: SessionDatabase) {}

  private async query<Row extends Record<string, unknown>>(
    text: string,
    values: unknown[] = [],
  ): Promise<QueryResult<Row>> {
    try {
      return await this.database.query<Row>(text, values);
    } catch {
      throw new SessionStoreUnavailableError();
    }
  }

  private async expireSession(sessionIdHash: Buffer): Promise<void> {
    await this.query(
      `UPDATE web_bff.sessions
       SET refresh_state = 'REVOKED',
           credentials_ciphertext = decode('', 'hex'),
           credentials_nonce = NULL,
           encryption_key_id = NULL,
           lock_owner = NULL,
           lock_lease_until = NULL,
           revoked_at = COALESCE(revoked_at, NOW()),
           revoke_reason = 'EXPIRED',
           row_version = row_version + 1,
           updated_at = NOW()
       WHERE session_id_hash = $1
         AND refresh_state IN ('READY', 'REFRESHING')
         AND (idle_expires_at <= NOW() OR absolute_expires_at <= NOW())`,
      [sessionIdHash],
    );
  }

  private async expireLostRefreshLease(
    sessionIdHash: Buffer,
  ): Promise<void> {
    await this.query(
      `UPDATE web_bff.sessions
       SET refresh_state = 'UNCERTAIN',
           credentials_ciphertext = decode('', 'hex'),
           credentials_nonce = NULL,
           encryption_key_id = NULL,
           lock_owner = NULL,
           lock_lease_until = NULL,
           revoked_at = COALESCE(revoked_at, NOW()),
           revoke_reason = 'UNCERTAIN',
           row_version = row_version + 1,
           updated_at = NOW()
       WHERE session_id_hash = $1
         AND refresh_state = 'REFRESHING'
         AND lock_lease_until <= NOW()`,
      [sessionIdHash],
    );
  }

  async create(input: CreateSessionRecord): Promise<SessionRecord> {
    const result = await this.query<SessionRow>(
      `INSERT INTO web_bff.sessions (
         session_id_hash,
         user_id,
         credentials_ciphertext,
         credentials_nonce,
         encryption_key_id,
         access_expires_at,
         created_at,
         last_seen_at,
         idle_expires_at,
         absolute_expires_at,
         refresh_state
       )
       VALUES (
         $1, $2, $3, $4, $5, $6, NOW(), NOW(),
         LEAST(NOW() + ($7::double precision * INTERVAL '1 second'),
               NOW() + ($8::double precision * INTERVAL '1 second')),
         NOW() + ($8::double precision * INTERVAL '1 second'),
         'READY'
       )
       RETURNING ${SESSION_COLUMNS}`,
      [
        input.sessionIdHash,
        input.userId,
        ...encryptedValues(input.encryptedCredentials),
        input.accessExpiresAt,
        input.idleTtlSeconds,
        input.absoluteTtlSeconds,
      ],
    );

    const row = result.rows[0];
    if (!row) {
      throw new SessionStoreUnavailableError();
    }
    return mapSessionRow(row);
  }

  async read(sessionIdHash: Buffer): Promise<SessionRecord | null> {
    await this.expireSession(sessionIdHash);
    await this.expireLostRefreshLease(sessionIdHash);
    const result = await this.query<SessionRow>(
      `SELECT ${READABLE_SESSION_COLUMNS}
       FROM web_bff.sessions
       WHERE session_id_hash = $1`,
      [sessionIdHash],
    );
    return result.rows[0] ? mapSessionRow(result.rows[0]) : null;
  }

  async inspectRefresh(
    sessionIdHash: Buffer,
  ): Promise<RefreshInspection> {
    const session = await this.read(sessionIdHash);
    if (!session || session.refreshState === "REVOKED") {
      return { status: "inactive" };
    }
    if (session.refreshState === "UNCERTAIN") {
      return { status: "uncertain" };
    }
    if (session.refreshState === "REFRESHING") {
      return {
        status: "refreshing",
        credentialsVersion: session.credentialsVersion,
      };
    }
    if (!session.encryptedCredentials) {
      throw new SessionStoreUnavailableError();
    }
    return { status: "ready", session };
  }

  async touch(
    sessionIdHash: Buffer,
    idleTtlSeconds: number,
  ): Promise<boolean> {
    const result = await this.query(
      `UPDATE web_bff.sessions
       SET last_seen_at = NOW(),
           idle_expires_at = LEAST(
             NOW() + ($2::double precision * INTERVAL '1 second'),
             absolute_expires_at
           ),
           row_version = row_version + 1,
           updated_at = NOW()
       WHERE session_id_hash = $1
         AND refresh_state = 'READY'
         AND idle_expires_at > NOW()
         AND absolute_expires_at > NOW()`,
      [sessionIdHash, idleTtlSeconds],
    );
    return result.rowCount === 1;
  }

  async revoke(
    sessionIdHash: Buffer,
    reason: RevokeReason,
  ): Promise<void> {
    await this.query(
      `UPDATE web_bff.sessions
       SET refresh_state = 'REVOKED',
           credentials_ciphertext = decode('', 'hex'),
           credentials_nonce = NULL,
           encryption_key_id = NULL,
           lock_owner = NULL,
           lock_lease_until = NULL,
           revoked_at = COALESCE(revoked_at, NOW()),
           revoke_reason = $2,
           row_version = row_version + 1,
           updated_at = NOW()
       WHERE session_id_hash = $1
         AND refresh_state <> 'REVOKED'`,
      [sessionIdHash, reason],
    );
  }

  async purgeExpired(batchSize: number): Promise<number> {
    const result = await this.query(
      `WITH expired AS (
         SELECT session_id_hash
         FROM web_bff.sessions
         WHERE idle_expires_at <= NOW()
            OR absolute_expires_at <= NOW()
         ORDER BY absolute_expires_at
         FOR UPDATE SKIP LOCKED
         LIMIT $1
       )
       DELETE FROM web_bff.sessions AS sessions
       USING expired
       WHERE sessions.session_id_hash = expired.session_id_hash`,
      [batchSize],
    );
    return result.rowCount ?? 0;
  }

  async rotateCredentials(
    sessionIdHash: Buffer,
    expectedRowVersion: string,
    encryptedCredentials: EncryptedCredentials,
  ): Promise<boolean> {
    const result = await this.query(
      `UPDATE web_bff.sessions
       SET credentials_ciphertext = $3,
           credentials_nonce = $4,
           encryption_key_id = $5,
           row_version = row_version + 1,
           updated_at = NOW()
       WHERE session_id_hash = $1
         AND row_version = $2::bigint
         AND refresh_state = 'READY'
         AND idle_expires_at > NOW()
         AND absolute_expires_at > NOW()`,
      [
        sessionIdHash,
        expectedRowVersion,
        ...encryptedValues(encryptedCredentials),
      ],
    );
    return result.rowCount === 1;
  }

  async acquireRefreshLease(
    sessionIdHash: Buffer,
    ownerId: string,
    leaseSeconds: number,
  ): Promise<AcquireRefreshLeaseResult> {
    await this.expireSession(sessionIdHash);
    await this.expireLostRefreshLease(sessionIdHash);

    const result = await this.query<SessionRow>(
      `UPDATE web_bff.sessions
       SET refresh_state = 'REFRESHING',
           lock_owner = $2,
           lock_lease_until = NOW() + ($3::double precision * INTERVAL '1 second'),
           fencing_version = fencing_version + 1,
           row_version = row_version + 1,
           updated_at = NOW()
       WHERE session_id_hash = $1
         AND refresh_state = 'READY'
         AND idle_expires_at > NOW()
         AND absolute_expires_at > NOW()
       RETURNING ${SESSION_COLUMNS}`,
      [sessionIdHash, ownerId, leaseSeconds],
    );

    if (result.rows[0]) {
      const session = mapSessionRow(result.rows[0]);
      if (!session.encryptedCredentials) {
        await this.markRefreshUncertain({
          sessionIdHash,
          ownerId,
          fencingVersion: session.fencingVersion,
        });
        throw new SessionStoreUnavailableError();
      }
      return {
        status: "acquired",
        session,
        lease: {
          sessionIdHash,
          ownerId,
          fencingVersion: session.fencingVersion,
        },
      };
    }

    const current = await this.read(sessionIdHash);
    if (!current || current.refreshState === "REVOKED") {
      return { status: "inactive" };
    }
    if (current.refreshState === "UNCERTAIN") {
      return { status: "uncertain" };
    }
    if (current.refreshState === "REFRESHING") {
      return {
        status: "busy",
        credentialsVersion: current.credentialsVersion,
      };
    }
    return {
      status: "ready",
      credentialsVersion: current.credentialsVersion,
    };
  }

  async completeRefresh(
    lease: RefreshLease,
    encryptedCredentials: EncryptedCredentials,
    accessExpiresAt: Date,
  ): Promise<boolean> {
    const result = await this.query(
      `UPDATE web_bff.sessions
       SET credentials_ciphertext = $4,
           credentials_nonce = $5,
           encryption_key_id = $6,
           access_expires_at = $7,
           refresh_state = 'READY',
           lock_owner = NULL,
           lock_lease_until = NULL,
           credentials_version = credentials_version + 1,
           row_version = row_version + 1,
           updated_at = NOW()
       WHERE session_id_hash = $1
         AND lock_owner = $2
         AND fencing_version = $3::bigint
         AND refresh_state = 'REFRESHING'
         AND lock_lease_until > NOW()
         AND idle_expires_at > NOW()
         AND absolute_expires_at > NOW()`,
      [
        lease.sessionIdHash,
        lease.ownerId,
        lease.fencingVersion,
        ...encryptedValues(encryptedCredentials),
        accessExpiresAt,
      ],
    );
    return result.rowCount === 1;
  }

  async releaseRefreshLease(lease: RefreshLease): Promise<boolean> {
    const result = await this.query(
      `UPDATE web_bff.sessions
       SET refresh_state = 'READY',
           lock_owner = NULL,
           lock_lease_until = NULL,
           row_version = row_version + 1,
           updated_at = NOW()
       WHERE session_id_hash = $1
         AND lock_owner = $2
         AND fencing_version = $3::bigint
         AND refresh_state = 'REFRESHING'
         AND lock_lease_until > NOW()
         AND idle_expires_at > NOW()
         AND absolute_expires_at > NOW()`,
      [lease.sessionIdHash, lease.ownerId, lease.fencingVersion],
    );
    return result.rowCount === 1;
  }

  async markRefreshUncertain(lease: RefreshLease): Promise<boolean> {
    const result = await this.query(
      `UPDATE web_bff.sessions
       SET refresh_state = 'UNCERTAIN',
           credentials_ciphertext = decode('', 'hex'),
           credentials_nonce = NULL,
           encryption_key_id = NULL,
           lock_owner = NULL,
           lock_lease_until = NULL,
           revoked_at = COALESCE(revoked_at, NOW()),
           revoke_reason = 'UNCERTAIN',
           row_version = row_version + 1,
           updated_at = NOW()
       WHERE session_id_hash = $1
         AND lock_owner = $2
         AND fencing_version = $3::bigint
         AND refresh_state = 'REFRESHING'`,
      [lease.sessionIdHash, lease.ownerId, lease.fencingVersion],
    );
    return result.rowCount === 1;
  }
}
