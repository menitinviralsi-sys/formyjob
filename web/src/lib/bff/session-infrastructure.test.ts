import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import {
  CredentialDecryptionError,
  CredentialEncryptionError,
  decryptTokenPair,
  encryptTokenPair,
  generateOpaqueSessionId,
  hashSessionId,
  type EncryptedCredentials,
  type EncryptionKeyring,
  type TokenPair,
} from "./crypto";
import {
  assertValidCsrfToken,
  createCsrfToken,
  CsrfValidationError,
} from "./csrf";
import { parseBffConfig, BffConfigurationError } from "./config";
import {
  createClearedSessionCookie,
  createSessionCookie,
} from "./cookies";
import { assertSameOrigin, OriginValidationError } from "./origin";
import {
  runSingleRefresh,
  RefreshLockTimeoutError,
  RefreshOutcomeUncertainError,
  RefreshRequestNotDispatchedError,
  type RefreshResult,
} from "./refresh-coordinator";
import {
  SessionNotUsableError,
  SessionService,
  type SessionServiceConfig,
} from "./session-service";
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
import { PostgresSessionStore } from "./postgres-session-store";
import type { SessionDatabase } from "./postgres-session-store";
import { SessionStoreUnavailableError } from "./session-store";

const currentKey = Buffer.alloc(32, 0x31);
const previousKey = Buffer.alloc(32, 0x42);
const csrfSecret = Buffer.alloc(32, 0x53);
const currentKeyring: EncryptionKeyring = {
  currentKeyId: "current",
  currentKey,
  decryptionKeys: new Map([
    ["current", currentKey],
    ["previous", previousKey],
  ]),
};
const pair: TokenPair = {
  accessToken: "server-only-access",
  refreshToken: "server-only-refresh",
};
const userId = "6a2af9fc-8f7f-4b3b-b10a-7fd2719b6513";

class MemorySessionStore implements SessionStore {
  readonly sessions = new Map<string, SessionRecord>();
  now = Date.now();

  private key(hash: Buffer): string {
    return hash.toString("hex");
  }

  private set(
    record: SessionRecord,
    changes: Partial<SessionRecord>,
  ): SessionRecord {
    const updated = { ...record, ...changes };
    this.sessions.set(this.key(record.sessionIdHash), updated);
    return updated;
  }

  private expire(record: SessionRecord): SessionRecord {
    if (
      (record.refreshState === "READY" ||
        record.refreshState === "REFRESHING") &&
      (record.idleExpiresAt.getTime() <= this.now ||
        record.absoluteExpiresAt.getTime() <= this.now)
    ) {
      return this.set(record, {
        refreshState: "REVOKED",
        encryptedCredentials: null,
        lockOwner: null,
        lockLeaseUntil: null,
        revokedAt: new Date(this.now),
        revokeReason: "EXPIRED",
        rowVersion: String(BigInt(record.rowVersion) + 1n),
      });
    }

    if (
      record.refreshState === "REFRESHING" &&
      record.lockLeaseUntil &&
      record.lockLeaseUntil.getTime() <= this.now
    ) {
      return this.set(record, {
        refreshState: "UNCERTAIN",
        encryptedCredentials: null,
        lockOwner: null,
        lockLeaseUntil: null,
        revokedAt: new Date(this.now),
        revokeReason: "UNCERTAIN",
        rowVersion: String(BigInt(record.rowVersion) + 1n),
      });
    }

    return record;
  }

  async create(input: CreateSessionRecord): Promise<SessionRecord> {
    const createdAt = new Date(this.now);
    const absoluteExpiresAt = new Date(
      this.now + input.absoluteTtlSeconds * 1000,
    );
    const session: SessionRecord = {
      sessionIdHash: input.sessionIdHash,
      userId: input.userId,
      encryptedCredentials: input.encryptedCredentials,
      accessExpiresAt: input.accessExpiresAt,
      createdAt,
      lastSeenAt: createdAt,
      idleExpiresAt: new Date(
        Math.min(
          this.now + input.idleTtlSeconds * 1000,
          absoluteExpiresAt.getTime(),
        ),
      ),
      absoluteExpiresAt,
      refreshState: "READY",
      lockOwner: null,
      lockLeaseUntil: null,
      fencingVersion: "0",
      rowVersion: "0",
      credentialsVersion: "0",
      revokedAt: null,
      revokeReason: null,
    };
    this.sessions.set(this.key(input.sessionIdHash), session);
    return session;
  }

  async read(sessionIdHash: Buffer): Promise<SessionRecord | null> {
    const record = this.sessions.get(this.key(sessionIdHash));
    if (!record) {
      return null;
    }
    return this.expire(record);
  }

  async inspectRefresh(sessionIdHash: Buffer): Promise<RefreshInspection> {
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
    return { status: "ready", session };
  }

  async touch(
    sessionIdHash: Buffer,
    idleTtlSeconds: number,
  ): Promise<boolean> {
    const session = await this.read(sessionIdHash);
    if (!session || session.refreshState !== "READY") {
      return false;
    }
    this.set(session, {
      lastSeenAt: new Date(this.now),
      idleExpiresAt: new Date(
        Math.min(
          this.now + idleTtlSeconds * 1000,
          session.absoluteExpiresAt.getTime(),
        ),
      ),
      rowVersion: String(BigInt(session.rowVersion) + 1n),
    });
    return true;
  }

  async revoke(
    sessionIdHash: Buffer,
    reason: RevokeReason,
  ): Promise<void> {
    const session = this.sessions.get(this.key(sessionIdHash));
    if (session) {
      this.set(session, {
        refreshState: "REVOKED",
        encryptedCredentials: null,
        lockOwner: null,
        lockLeaseUntil: null,
        revokedAt: new Date(this.now),
        revokeReason: reason,
        rowVersion: String(BigInt(session.rowVersion) + 1n),
      });
    }
  }

  async purgeExpired(batchSize: number): Promise<number> {
    let removed = 0;
    for (const [key, record] of this.sessions) {
      if (
        removed < batchSize &&
        (record.idleExpiresAt.getTime() <= this.now ||
          record.absoluteExpiresAt.getTime() <= this.now)
      ) {
        this.sessions.delete(key);
        removed += 1;
      }
    }
    return removed;
  }

  async rotateCredentials(
    sessionIdHash: Buffer,
    expectedRowVersion: string,
    encryptedCredentials: EncryptedCredentials,
  ): Promise<boolean> {
    const session = await this.read(sessionIdHash);
    if (
      !session ||
      session.refreshState !== "READY" ||
      session.rowVersion !== expectedRowVersion
    ) {
      return false;
    }
    this.set(session, {
      encryptedCredentials,
      rowVersion: String(BigInt(session.rowVersion) + 1n),
    });
    return true;
  }

  async acquireRefreshLease(
    sessionIdHash: Buffer,
    ownerId: string,
    leaseSeconds: number,
  ): Promise<AcquireRefreshLeaseResult> {
    const session = await this.read(sessionIdHash);
    if (!session || session.refreshState === "REVOKED") {
      return { status: "inactive" };
    }
    if (session.refreshState === "UNCERTAIN") {
      return { status: "uncertain" };
    }
    if (session.refreshState === "REFRESHING") {
      return {
        status: "busy",
        credentialsVersion: session.credentialsVersion,
      };
    }
    const updated = this.set(session, {
      refreshState: "REFRESHING",
      lockOwner: ownerId,
      lockLeaseUntil: new Date(this.now + leaseSeconds * 1000),
      fencingVersion: String(BigInt(session.fencingVersion) + 1n),
      rowVersion: String(BigInt(session.rowVersion) + 1n),
    });
    const lease = {
      sessionIdHash,
      ownerId,
      fencingVersion: updated.fencingVersion,
    };
    return { status: "acquired", session: updated, lease };
  }

  async completeRefresh(
    lease: RefreshLease,
    encryptedCredentials: EncryptedCredentials,
    accessExpiresAt: Date,
  ): Promise<boolean> {
    const session = await this.read(lease.sessionIdHash);
    if (
      !this.ownsLease(session, lease) ||
      !session?.lockLeaseUntil ||
      session.lockLeaseUntil.getTime() <= this.now
    ) {
      return false;
    }
    this.set(session, {
      encryptedCredentials,
      accessExpiresAt,
      refreshState: "READY",
      lockOwner: null,
      lockLeaseUntil: null,
      credentialsVersion: String(BigInt(session.credentialsVersion) + 1n),
      rowVersion: String(BigInt(session.rowVersion) + 1n),
    });
    return true;
  }

  async releaseRefreshLease(lease: RefreshLease): Promise<boolean> {
    const session = await this.read(lease.sessionIdHash);
    if (
      !this.ownsLease(session, lease) ||
      !session?.lockLeaseUntil ||
      session.lockLeaseUntil.getTime() <= this.now
    ) {
      return false;
    }
    this.set(session, {
      refreshState: "READY",
      lockOwner: null,
      lockLeaseUntil: null,
      rowVersion: String(BigInt(session.rowVersion) + 1n),
    });
    return true;
  }

  async markRefreshUncertain(lease: RefreshLease): Promise<boolean> {
    const session = await this.read(lease.sessionIdHash);
    if (!this.ownsLease(session, lease)) {
      return false;
    }
    this.set(session, {
      refreshState: "UNCERTAIN",
      encryptedCredentials: null,
      lockOwner: null,
      lockLeaseUntil: null,
      revokedAt: new Date(this.now),
      revokeReason: "UNCERTAIN",
      rowVersion: String(BigInt(session.rowVersion) + 1n),
    });
    return true;
  }

  private ownsLease(
    session: SessionRecord | null,
    lease: RefreshLease,
  ): session is SessionRecord {
    return (
      session?.refreshState === "REFRESHING" &&
      session.lockOwner === lease.ownerId &&
      session.fencingVersion === lease.fencingVersion
    );
  }
}

function serviceConfig(
  keyring: EncryptionKeyring = currentKeyring,
  idleTtlSeconds = 120,
  absoluteTtlSeconds = 600,
): SessionServiceConfig {
  return {
    sessionIdleTtlSeconds: idleTtlSeconds,
    sessionAbsoluteTtlSeconds: absoluteTtlSeconds,
    encryptionKeyring: keyring,
  };
}

async function createSession(
  store: MemorySessionStore,
  config: SessionServiceConfig = serviceConfig(),
): Promise<{ service: SessionService; sessionId: string; hash: Buffer }> {
  const service = new SessionService(store, config);
  const created = await service.create({
    userId,
    credentials: pair,
    accessExpiresAt: new Date(Date.now() + 60_000),
  });
  return {
    service,
    sessionId: created.sessionId,
    hash: hashSessionId(created.sessionId),
  };
}

describe("BFF session infrastructure", () => {
  let store: MemorySessionStore;

  beforeEach(() => {
    store = new MemorySessionStore();
  });

  afterEach(() => {
    vi.unstubAllEnvs();
  });

  it("creates an opaque session and looks up decrypted server-side credentials", async () => {
    const { service, sessionId } = await createSession(store);

    expect(sessionId).toMatch(/^[A-Za-z0-9_-]{43}$/);
    expect(await service.lookup(sessionId)).toMatchObject({
      userId,
      credentials: pair,
    });
    expect([...store.sessions.values()][0].sessionIdHash).not.toEqual(
      Buffer.from(sessionId),
    );
  });

  it("rejects expired sessions and applies idle and absolute TTL bounds", async () => {
    const { service, hash, sessionId } = await createSession(
      store,
      serviceConfig(currentKeyring, 2, 4),
    );
    const created = store.sessions.get(hash.toString("hex"));
    if (!created) {
      throw new Error("Test session was not created.");
    }
    expect(created.idleExpiresAt.getTime()).toBe(
      created.createdAt.getTime() + 2_000,
    );
    expect(created.absoluteExpiresAt.getTime()).toBe(
      created.createdAt.getTime() + 4_000,
    );

    store.now += 1_500;
    expect(await service.touch(hash)).toBe(true);
    const touched = store.sessions.get(hash.toString("hex"));
    if (!touched) {
      throw new Error("Touched test session was not found.");
    }
    expect(touched.idleExpiresAt.getTime()).toBe(
      touched.createdAt.getTime() + 3_500,
    );

    store.now += 1_500;
    expect(await service.touch(hash)).toBe(true);
    const capped = store.sessions.get(hash.toString("hex"));
    if (!capped) {
      throw new Error("Capped test session was not found.");
    }
    expect(capped.idleExpiresAt.getTime()).toBe(
      capped.absoluteExpiresAt.getTime(),
    );

    store.now += 1_000;
    expect(await service.lookup(sessionId)).toBeNull();
    expect(store.sessions.get(hash.toString("hex"))?.revokeReason).toBe(
      "EXPIRED",
    );
  });

  it("encrypts with AES-GCM and decrypts old key versions during rotation", () => {
    const sessionHash = Buffer.alloc(32, 0x75);
    const oldKeyring: EncryptionKeyring = {
      currentKeyId: "previous",
      currentKey: previousKey,
      decryptionKeys: new Map([["previous", previousKey]]),
    };
    const encryptedWithOldKey = encryptTokenPair(
      sessionHash,
      pair,
      oldKeyring,
    );

    expect(decryptTokenPair(sessionHash, encryptedWithOldKey, currentKeyring)).toEqual(
      pair,
    );

    const reencrypted = encryptTokenPair(
      sessionHash,
      pair,
      currentKeyring,
    );
    expect(reencrypted.keyId).toBe("current");
    expect(decryptTokenPair(sessionHash, reencrypted, currentKeyring)).toEqual(
      pair,
    );
  });

  it("rewrites a session ciphertext with the current key after lookup", async () => {
    const oldKeyring: EncryptionKeyring = {
      currentKeyId: "previous",
      currentKey: previousKey,
      decryptionKeys: new Map([["previous", previousKey]]),
    };
    const oldService = new SessionService(
      store,
      serviceConfig(oldKeyring),
    );
    const created = await oldService.create({
      userId,
      credentials: pair,
      accessExpiresAt: new Date(Date.now() + 60_000),
    });
    const hash = hashSessionId(created.sessionId);

    await new SessionService(
      store,
      serviceConfig(currentKeyring),
    ).lookup(created.sessionId);

    expect(
      store.sessions.get(hash.toString("hex"))?.encryptedCredentials?.keyId,
    ).toBe("current");
  });

  it("fails closed for invalid encryption keys and corrupted ciphertext", () => {
    const sessionHash = Buffer.alloc(32, 0x21);
    expect(() =>
      encryptTokenPair(sessionHash, pair, {
        currentKeyId: "bad",
        currentKey: Buffer.alloc(31),
        decryptionKeys: new Map(),
      }),
    ).toThrow(CredentialEncryptionError);

    const encrypted = encryptTokenPair(sessionHash, pair, currentKeyring);
    expect(() =>
      decryptTokenPair(
        sessionHash,
        { ...encrypted, ciphertext: Buffer.alloc(64) },
        currentKeyring,
      ),
    ).toThrow(CredentialDecryptionError);
  });

  it("requires complete TTL and secret configuration without production defaults", () => {
    const requiredEnv: NodeJS.ProcessEnv = {
      BFF_APP_ORIGIN: "https://app.example.test",
      BFF_SESSION_DATABASE_URL:
        "postgresql://runtime:placeholder@db.example.test/app?sslmode=verify-full&sslrootcert=C%3A%5Cca.pem",
      BFF_SESSION_KEY_CURRENT_ID: "key-current",
      BFF_SESSION_KEY_CURRENT_BASE64: currentKey.toString("base64"),
      BFF_CSRF_SECRET: csrfSecret.toString("base64"),
      BFF_SESSION_IDLE_TTL_SECONDS: "60",
      BFF_SESSION_ABSOLUTE_TTL_SECONDS: "300",
      BFF_BACKEND_REFRESH_TOKEN_TTL_SECONDS: "300",
      BFF_CSRF_TOKEN_TTL_SECONDS: "120",
      BFF_SESSION_DB_POOL_MAX: "2",
      BFF_SESSION_DB_CONNECT_TIMEOUT_MS: "1000",
      BFF_REFRESH_HTTP_TIMEOUT_MS: "1000",
      BFF_REFRESH_LOCK_LEASE_SECONDS: "2",
      BFF_REFRESH_WAIT_TIMEOUT_MS: "500",
      NODE_ENV: "production",
    };

    expect(() => parseBffConfig({ ...requiredEnv })).not.toThrow();
    const missingIdleTtl = { ...requiredEnv };
    delete (missingIdleTtl as Partial<typeof requiredEnv>)
      .BFF_SESSION_IDLE_TTL_SECONDS;
    expect(() => parseBffConfig(missingIdleTtl)).toThrow(
      BffConfigurationError,
    );
  });

  it("builds secure cookie options without putting backend tokens in the cookie", () => {
    vi.stubEnv("NODE_ENV", "production");
    const cookie = createSessionCookie(
      generateOpaqueSessionId(),
      new Date("2030-01-01T00:00:00.000Z"),
      new Date("2029-12-31T23:59:00.000Z"),
    );

    expect(cookie.name).toBe("__Host-fj_session");
    expect(cookie.options).toEqual({
      httpOnly: true,
      secure: true,
      sameSite: "lax",
      path: "/",
      maxAge: 60,
    });
    expect(cookie.value).not.toContain(pair.accessToken);
    expect(cookie.value).not.toContain(pair.refreshToken);
    expect(createClearedSessionCookie().options.maxAge).toBe(0);
  });

  it("requires exact same-origin mutating requests", () => {
    const origin = "https://app.example.test";
    expect(() =>
      assertSameOrigin(
        new Request(`${origin}/api/mutate`, {
          method: "POST",
          headers: { origin, "sec-fetch-site": "same-origin" },
        }),
        origin,
      ),
    ).not.toThrow();

    const invalidHeaders: Record<string, string>[] = [
      {},
      { origin: "null" },
      { origin: "https://evil.example.test" },
      { origin, "sec-fetch-site": "cross-site" },
    ];
    for (const headers of invalidHeaders) {
      expect(() =>
        assertSameOrigin(
          new Request(`${origin}/api/mutate`, {
            method: "POST",
            headers,
          }),
          origin,
        ),
      ).toThrow(OriginValidationError);
    }
  });

  it("binds CSRF tokens to method, session and configured TTL", () => {
    const now = new Date("2030-01-01T00:00:00.000Z");
    const sessionHash = Buffer.alloc(32, 0x67);
    const token = createCsrfToken(
      csrfSecret,
      "POST",
      sessionHash,
      120,
      now,
    );

    expect(() =>
      assertValidCsrfToken(
        token,
        csrfSecret,
        "POST",
        sessionHash,
        120,
        new Date(now.getTime() + 119_000),
      ),
    ).not.toThrow();
    expect(() =>
      assertValidCsrfToken(
        token,
        csrfSecret,
        "DELETE",
        sessionHash,
        120,
        now,
      ),
    ).toThrow(CsrfValidationError);
    expect(() =>
      assertValidCsrfToken(
        token,
        csrfSecret,
        "POST",
        Buffer.alloc(32, 0x68),
        120,
        now,
      ),
    ).toThrow(CsrfValidationError);
    expect(() =>
      assertValidCsrfToken(
        token,
        csrfSecret,
        "POST",
        sessionHash,
        120,
        new Date(now.getTime() + 121_000),
      ),
    ).toThrow(CsrfValidationError);
  });

  it("serializes concurrent refreshes and returns the first rotated credentials", async () => {
    const { hash } = await createSession(store);
    let refreshCalls = 0;
    let enterRefresh: (() => void) | undefined;
    let finishRefresh: (() => void) | undefined;
    const entered = new Promise<void>((resolve) => {
      enterRefresh = resolve;
    });
    const blocked = new Promise<void>((resolve) => {
      finishRefresh = resolve;
    });
    const refreshOnce = async (): Promise<RefreshResult> => {
      refreshCalls += 1;
      enterRefresh?.();
      await blocked;
      return {
        accessToken: "rotated-access",
        refreshToken: "rotated-refresh",
        accessExpiresAt: new Date(Date.now() + 60_000),
      };
    };
    const config = {
      leaseSeconds: 30,
      httpTimeoutMs: 1_000,
      waitTimeoutMs: 2_000,
      encryptionKeyring: currentKeyring,
    };

    const first = runSingleRefresh(hash, "0", store, config, refreshOnce);
    await entered;
    const second = runSingleRefresh(hash, "0", store, config, async () => {
      refreshCalls += 1;
      return {
        accessToken: "unexpected",
        refreshToken: "unexpected",
        accessExpiresAt: new Date(Date.now() + 60_000),
      };
    });
    finishRefresh?.();

    const [firstResult, secondResult] = await Promise.all([first, second]);
    expect(refreshCalls).toBe(1);
    expect(firstResult.accessToken).toBe("rotated-access");
    expect(secondResult.refreshToken).toBe("rotated-refresh");
  });

  it("times out waiting for an existing distributed lease without refreshing", async () => {
    const { hash } = await createSession(store);
    await store.acquireRefreshLease(hash, crypto.randomUUID(), 30);
    let now = 0;
    let refreshCalls = 0;

    await expect(
      runSingleRefresh(
        hash,
        "0",
        store,
        {
          leaseSeconds: 30,
          httpTimeoutMs: 1_000,
          waitTimeoutMs: 100,
          encryptionKeyring: currentKeyring,
        },
        async () => {
          refreshCalls += 1;
          return {
            accessToken: "unused",
            refreshToken: "unused",
            accessExpiresAt: new Date(Date.now() + 60_000),
          };
        },
        {
          now: () => now,
          sleep: async (milliseconds) => {
            now += milliseconds;
          },
        },
      ),
    ).rejects.toThrow(RefreshLockTimeoutError);
    expect(refreshCalls).toBe(0);
  });

  it("releases a lease only when the refresh request is confirmed not dispatched", async () => {
    const { hash } = await createSession(store);
    let dispatchAttempts = 0;
    await expect(
      runSingleRefresh(
        hash,
        "0",
        store,
        {
          leaseSeconds: 30,
          httpTimeoutMs: 1_000,
          waitTimeoutMs: 100,
          encryptionKeyring: currentKeyring,
        },
        async () => {
          dispatchAttempts += 1;
          throw new RefreshRequestNotDispatchedError();
        },
      ),
    ).rejects.toThrow(RefreshRequestNotDispatchedError);

    expect(
      store.sessions.get(hash.toString("hex"))?.refreshState,
    ).toBe("READY");
    const result = await runSingleRefresh(
      hash,
      "0",
      store,
      {
        leaseSeconds: 30,
        httpTimeoutMs: 1_000,
        waitTimeoutMs: 100,
        encryptionKeyring: currentKeyring,
      },
      async () => {
        dispatchAttempts += 1;
        return {
          accessToken: "rotated",
          refreshToken: "rotated-refresh",
          accessExpiresAt: new Date(Date.now() + 60_000),
        };
      },
    );
    expect(dispatchAttempts).toBe(2);
    expect(result.accessToken).toBe("rotated");
  });

  it("marks an ambiguous refresh uncertain and never invokes the old token again", async () => {
    const { hash } = await createSession(store);
    let refreshCalls = 0;
    const config = {
      leaseSeconds: 30,
      httpTimeoutMs: 1_000,
      waitTimeoutMs: 100,
      encryptionKeyring: currentKeyring,
    };

    await expect(
      runSingleRefresh(hash, "0", store, config, async () => {
        refreshCalls += 1;
        throw new Error("transport timeout");
      }),
    ).rejects.toThrow(RefreshOutcomeUncertainError);
    expect(
      store.sessions.get(hash.toString("hex"))?.refreshState,
    ).toBe("UNCERTAIN");
    expect(
      store.sessions.get(hash.toString("hex"))?.encryptedCredentials,
    ).toBeNull();
    await expect(
      runSingleRefresh(hash, "0", store, config, async () => {
        refreshCalls += 1;
        return {
          accessToken: "must-not-run",
          refreshToken: "must-not-run",
          accessExpiresAt: new Date(Date.now() + 60_000),
        };
      }),
    ).rejects.toThrow(RefreshOutcomeUncertainError);
    expect(refreshCalls).toBe(1);
  });

  it("aborts an HTTP timeout and treats the refresh result as ambiguous", async () => {
    const { hash } = await createSession(store);
    let capturedSignal: AbortSignal | undefined;

    await expect(
      runSingleRefresh(
        hash,
        "0",
        store,
        {
          leaseSeconds: 1,
          httpTimeoutMs: 10,
          waitTimeoutMs: 100,
          encryptionKeyring: currentKeyring,
        },
        (_credentials, signal) => {
          capturedSignal = signal;
          return new Promise<RefreshResult>((_resolve, reject) => {
            signal.addEventListener(
              "abort",
              () => reject(new Error("request aborted")),
              { once: true },
            );
          });
        },
      ),
    ).rejects.toThrow(RefreshOutcomeUncertainError);

    expect(capturedSignal?.aborted).toBe(true);
    expect(
      store.sessions.get(hash.toString("hex"))?.refreshState,
    ).toBe("UNCERTAIN");
  });

  it("fails closed when PostgreSQL is unavailable", async () => {
    const unavailableDatabase: SessionDatabase = {
      async query() {
        throw new Error("connection details must not escape");
      },
    };
    const postgresStore = new PostgresSessionStore(unavailableDatabase);

    await expect(postgresStore.read(Buffer.alloc(32))).rejects.toThrow(
      SessionStoreUnavailableError,
    );
  });

  it("invalidates sessions when credentials cannot be decrypted", async () => {
    const { service, hash, sessionId } = await createSession(store);
    const record = store.sessions.get(hash.toString("hex"));
    if (!record?.encryptedCredentials) {
      throw new Error("Test session was not created.");
    }
    store.sessions.set(hash.toString("hex"), {
      ...record,
      encryptedCredentials: {
        ...record.encryptedCredentials,
        ciphertext: Buffer.alloc(64, 0xff),
      },
    });

    await expect(service.lookup(sessionId)).rejects.toThrow(
      SessionNotUsableError,
    );
    expect(store.sessions.get(hash.toString("hex"))?.revokeReason).toBe(
      "DECRYPTION_FAILURE",
    );
  });

  it("revokes a session and prevents subsequent lookup", async () => {
    const { service, hash, sessionId } = await createSession(store);

    await service.revoke(sessionId, "LOGOUT");

    expect(await service.lookup(sessionId)).toBeNull();
    expect(store.sessions.get(hash.toString("hex"))?.revokeReason).toBe(
      "LOGOUT",
    );
  });

  it("uses a single conditional PostgreSQL update to acquire a fenced lease", async () => {
    const sessionHash = Buffer.alloc(32, 0x18);
    const encrypted = encryptTokenPair(
      sessionHash,
      pair,
      currentKeyring,
    );
    const timestamp = new Date();
    const row = {
      sessionIdHash: sessionHash,
      userId,
      credentialsCiphertext: encrypted.ciphertext,
      credentialsNonce: encrypted.nonce,
      encryptionKeyId: encrypted.keyId,
      accessExpiresAt: new Date(Date.now() + 60_000),
      createdAt: timestamp,
      lastSeenAt: timestamp,
      idleExpiresAt: new Date(Date.now() + 120_000),
      absoluteExpiresAt: new Date(Date.now() + 600_000),
      refreshState: "REFRESHING" as SessionState,
      lockOwner: "a7fd3816-2440-47e7-9e45-90c93ad447af",
      lockLeaseUntil: new Date(Date.now() + 30_000),
      fencingVersion: "1",
      rowVersion: "1",
      credentialsVersion: "0",
      revokedAt: null,
      revokeReason: null,
    };
    const statements: string[] = [];
    const database: SessionDatabase = {
      async query<Row extends Record<string, unknown>>(
        text: string,
      ) {
        statements.push(text);
        if (text.includes("RETURNING")) {
          return { rows: [row as unknown as Row], rowCount: 1 };
        }
        return { rows: [] as Row[], rowCount: 0 };
      },
    };
    const postgresStore = new PostgresSessionStore(database);
    const acquired = await postgresStore.acquireRefreshLease(
      sessionHash,
      row.lockOwner,
      30,
    );

    expect(acquired.status).toBe("acquired");
    const leaseUpdate = statements.find((sql) =>
      sql.includes("SET refresh_state = 'REFRESHING'"),
    );
    expect(leaseUpdate).toContain("refresh_state = 'READY'");
    expect(leaseUpdate).toContain("fencing_version = fencing_version + 1");
    expect(leaseUpdate).toContain("lock_lease_until = NOW()");
  });
});
