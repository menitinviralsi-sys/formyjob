import { afterAll, beforeAll, describe, expect, it } from "vitest";
import { randomBytes, randomUUID } from "node:crypto";
import { Pool } from "pg";
import {
  runSingleRefresh,
  type RefreshResult,
} from "../../src/lib/bff/refresh-coordinator";
import {
  decryptTokenPair,
  hashSessionId,
  type EncryptionKeyring,
} from "../../src/lib/bff/crypto";
import { PostgresSessionStore } from "../../src/lib/bff/postgres-session-store";
import { SessionService } from "../../src/lib/bff/session-service";
import { SessionStoreUnavailableError } from "../../src/lib/bff/session-store";

const runtimeUrl = process.env.BFF_SESSION_TEST_RUNTIME_DATABASE_URL;
const connectionTimeout = Number(
  process.env.BFF_SESSION_TEST_CONNECT_TIMEOUT_MS,
);

if (!runtimeUrl || !Number.isSafeInteger(connectionTimeout) || connectionTimeout <= 0) {
  throw new Error("Integration test prerequisites were not supplied.");
}

const key = randomBytes(32);
const keyring: EncryptionKeyring = {
  currentKeyId: "ephemeral-integration-key",
  currentKey: key,
  decryptionKeys: new Map([["ephemeral-integration-key", key]]),
};
const pool = new Pool({
  connectionString: runtimeUrl,
  max: 4,
  connectionTimeoutMillis: connectionTimeout,
  application_name: "formyjob-bff-integration-test",
});
const store = new PostgresSessionStore(pool);
const sessions = new Set<string>();
const service = new SessionService(store, {
  sessionIdleTtlSeconds: 300,
  sessionAbsoluteTtlSeconds: 600,
  encryptionKeyring: keyring,
});

async function createSession() {
  const created = await service.create({
    userId: randomUUID(),
    credentials: {
      accessToken: "integration-access-token",
      refreshToken: "integration-refresh-token",
    },
    accessExpiresAt: new Date(Date.now() + 120_000),
  });
  const hash = hashSessionId(created.sessionId);
  sessions.add(hash.toString("hex"));
  return { sessionId: created.sessionId, hash };
}

function delay(milliseconds: number): Promise<void> {
  return new Promise((resolve) => setTimeout(resolve, milliseconds));
}

describe("BFF PostgreSQL integration", () => {
  beforeAll(async () => {
    const result = await pool.query<{ current_user: string }>(
      "SELECT current_user",
    );
    const configuredUser = decodeURIComponent(new URL(runtimeUrl).username);
    expect(result.rows[0]?.current_user).toBe(configuredUser);
  });

  afterAll(async () => {
    for (const hash of sessions) {
      await pool.query(
        "DELETE FROM web_bff.sessions WHERE session_id_hash = $1",
        [Buffer.from(hash, "hex")],
      );
    }
    await pool.end();
  });

  it("finds the migrated schema and all required indexes", async () => {
    const result = await pool.query<{ indexname: string }>(
      `SELECT indexname
       FROM pg_indexes
       WHERE schemaname = 'web_bff'
         AND tablename = 'sessions'`,
    );

    expect(result.rows.map((row) => row.indexname)).toEqual(
      expect.arrayContaining([
        "sessions_pkey",
        "sessions_idle_expires_at_idx",
        "sessions_absolute_expires_at_idx",
        "sessions_refresh_lease_idx",
      ]),
    );
  });

  it("denies runtime DDL and access to the migration registry", async () => {
    await pool.query("BEGIN");
    let ddlErrorCode: string | undefined;
    try {
      await pool.query(
        "CREATE TABLE web_bff.runtime_ddl_probe (id INTEGER)",
      );
    } catch (error) {
      if (error && typeof error === "object" && "code" in error) {
        ddlErrorCode = String(error.code);
      }
    } finally {
      await pool.query("ROLLBACK");
    }
    expect(ddlErrorCode).toBe("42501");

    const externalSchemaCreate = await pool.query<{ nspname: string }>(
      `SELECT n.nspname
       FROM pg_namespace AS n
       WHERE n.nspname NOT IN ('pg_catalog', 'information_schema', 'web_bff')
         AND has_schema_privilege(current_user, n.oid, 'CREATE')
       LIMIT 1`,
    );
    expect(externalSchemaCreate.rows).toHaveLength(0);

    await expect(
      pool.query("SELECT version FROM web_bff.schema_migrations"),
    ).rejects.toMatchObject({ code: "42501" });

    const businessTableAccess = await pool.query<{ relation_name: string }>(
      `SELECT c.relname AS relation_name
       FROM pg_class AS c
       JOIN pg_namespace AS n ON n.oid = c.relnamespace
       WHERE n.nspname = 'public'
         AND c.relkind IN ('r', 'p', 'v', 'm', 'f')
         AND has_table_privilege(current_user, c.oid, 'SELECT')
       LIMIT 1`,
    );
    expect(businessTableAccess.rows).toHaveLength(0);
  });

  it("creates, reads, touches, revokes, and stores only ciphertext", async () => {
    const { sessionId, hash } = await createSession();
    const record = await store.read(hash);
    expect(record?.refreshState).toBe("READY");
    expect(record?.encryptedCredentials).not.toBeNull();
    if (!record?.encryptedCredentials) {
      throw new Error("Persisted session credentials were not returned.");
    }
    expect(
      decryptTokenPair(hash, record.encryptedCredentials, keyring),
    ).toEqual({
      accessToken: "integration-access-token",
      refreshToken: "integration-refresh-token",
    });

    const persisted = await pool.query<{
      credentials_ciphertext: Buffer;
      credentials_nonce: Buffer;
    }>(
      `SELECT credentials_ciphertext, credentials_nonce
       FROM web_bff.sessions
       WHERE session_id_hash = $1`,
      [hash],
    );
    const ciphertext = persisted.rows[0]?.credentials_ciphertext;
    expect(ciphertext).toBeInstanceOf(Buffer);
    expect(ciphertext?.includes(Buffer.from("integration-access-token"))).toBe(
      false,
    );
    expect(persisted.rows[0]?.credentials_nonce.byteLength).toBe(12);
    expect(await service.lookup(sessionId)).not.toBeNull();
    expect(await service.touch(hash)).toBe(true);

    await service.revoke(sessionId, "LOGOUT");
    expect((await store.read(hash))?.refreshState).toBe("REVOKED");
  });

  it("serializes concurrent refresh callbacks across PostgreSQL connections", async () => {
    const { hash } = await createSession();
    let callbacks = 0;
    const refreshOnce = async (
      _credentials: { accessToken: string; refreshToken: string },
      signal: AbortSignal,
    ): Promise<RefreshResult> => {
      callbacks += 1;
      await new Promise<void>((resolve, reject) => {
        const timer = setTimeout(resolve, 150);
        signal.addEventListener(
          "abort",
          () => {
            clearTimeout(timer);
            reject(new Error("integration refresh aborted"));
          },
          { once: true },
        );
      });
      return {
        accessToken: "integration-rotated-access",
        refreshToken: "integration-rotated-refresh",
        accessExpiresAt: new Date(Date.now() + 120_000),
      };
    };
    const config = {
      leaseSeconds: 5,
      httpTimeoutMs: 2_000,
      waitTimeoutMs: 4_000,
      encryptionKeyring: keyring,
    };

    const results = await Promise.all([
      runSingleRefresh(hash, "0", store, config, refreshOnce),
      runSingleRefresh(hash, "0", store, config, refreshOnce),
    ]);

    expect(callbacks).toBe(1);
    expect(results.map((result) => result.accessToken)).toEqual([
      "integration-rotated-access",
      "integration-rotated-access",
    ]);
    const current = await store.read(hash);
    expect(current?.credentialsVersion).toBe("1");
  });

  it("marks a refresh lease uncertain after its database expiry", async () => {
    const { hash } = await createSession();
    const lease = await store.acquireRefreshLease(hash, randomUUID(), 1);
    expect(lease.status).toBe("acquired");

    await delay(1_200);
    const state = await store.inspectRefresh(hash);
    expect(state.status).toBe("uncertain");
  });

  it("maps a closed PostgreSQL pool to a fail-closed store error", async () => {
    const closedPool = new Pool({
      connectionString: runtimeUrl,
      max: 1,
      connectionTimeoutMillis: connectionTimeout,
    });
    await closedPool.end();
    const unavailableStore = new PostgresSessionStore(closedPool);

    await expect(unavailableStore.read(randomBytes(32))).rejects.toThrow(
      SessionStoreUnavailableError,
    );
  });
});
