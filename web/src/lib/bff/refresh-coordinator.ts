import "server-only";

import { randomUUID } from "node:crypto";
import {
  decryptTokenPair,
  encryptTokenPair,
  type EncryptionKeyring,
  type TokenPair,
} from "./crypto";
import type {
  RefreshLease,
  SessionRecord,
  SessionStore,
} from "./session-store";

const REFRESH_POLL_INTERVAL_MS = 50;

export interface RefreshResult extends TokenPair {
  readonly accessExpiresAt: Date;
}

export interface RefreshCoordinatorConfig {
  readonly leaseSeconds: number;
  readonly httpTimeoutMs: number;
  readonly waitTimeoutMs: number;
  readonly encryptionKeyring: EncryptionKeyring;
}

export interface RefreshCoordinatorRuntime {
  readonly now?: () => number;
  readonly sleep?: (milliseconds: number) => Promise<void>;
  readonly createOwnerId?: () => string;
}

export class RefreshRequestNotDispatchedError extends Error {
  constructor() {
    super("Refresh request was not dispatched.");
    this.name = "RefreshRequestNotDispatchedError";
  }
}

export class RefreshLockTimeoutError extends Error {
  readonly statusCode = 503;

  constructor() {
    super("Refresh is already in progress.");
    this.name = "RefreshLockTimeoutError";
  }
}

export class RefreshOutcomeUncertainError extends Error {
  readonly statusCode = 401;

  constructor() {
    super("Refresh outcome is uncertain; sign-in is required.");
    this.name = "RefreshOutcomeUncertainError";
  }
}

export class RefreshSessionUnavailableError extends Error {
  readonly statusCode = 401;

  constructor() {
    super("Session is no longer available.");
    this.name = "RefreshSessionUnavailableError";
  }
}

function defaultSleep(milliseconds: number): Promise<void> {
  return new Promise((resolve) => setTimeout(resolve, milliseconds));
}

function hasNewerCredentials(
  currentVersion: string,
  observedVersion: string,
): boolean {
  return BigInt(currentVersion) > BigInt(observedVersion);
}

function decryptSessionCredentials(
  session: SessionRecord,
  keyring: EncryptionKeyring,
): TokenPair {
  if (!session.encryptedCredentials) {
    throw new RefreshOutcomeUncertainError();
  }
  return decryptTokenPair(
    session.sessionIdHash,
    session.encryptedCredentials,
    keyring,
  );
}

async function markUncertain(
  store: SessionStore,
  lease: RefreshLease,
): Promise<never> {
  try {
    await store.markRefreshUncertain(lease);
  } catch {
    throw new RefreshOutcomeUncertainError();
  }
  throw new RefreshOutcomeUncertainError();
}

async function returnAlreadyRotatedCredentials(
  session: SessionRecord,
  store: SessionStore,
  lease: RefreshLease,
  keyring: EncryptionKeyring,
): Promise<RefreshResult> {
  let credentials: TokenPair;
  try {
    credentials = decryptSessionCredentials(session, keyring);
  } catch {
    return markUncertain(store, lease);
  }
  const released = await store.releaseRefreshLease(lease);
  if (!released) {
    return markUncertain(store, lease);
  }
  return {
    ...credentials,
    accessExpiresAt: session.accessExpiresAt,
  };
}

async function completeOwnedRefresh(
  session: SessionRecord,
  lease: RefreshLease,
  store: SessionStore,
  keyring: EncryptionKeyring,
  httpTimeoutMs: number,
  refreshOnce: (
    credentials: TokenPair,
    signal: AbortSignal,
  ) => Promise<RefreshResult>,
): Promise<RefreshResult> {
  let result: RefreshResult;
  const controller = new AbortController();
  let timeout: ReturnType<typeof setTimeout> | undefined;

  try {
    const timeoutPromise = new Promise<never>((_resolve, reject) => {
      timeout = setTimeout(() => {
        controller.abort();
        reject(new Error("Refresh request timed out."));
      }, httpTimeoutMs);
    });
    result = await Promise.race([
      refreshOnce(
        decryptSessionCredentials(session, keyring),
        controller.signal,
      ),
      timeoutPromise,
    ]);
  } catch (error) {
    if (error instanceof RefreshRequestNotDispatchedError) {
      const released = await store.releaseRefreshLease(lease);
      if (!released) {
        return markUncertain(store, lease);
      }
      throw error;
    }
    return markUncertain(store, lease);
  } finally {
    if (timeout) {
      clearTimeout(timeout);
    }
  }

  if (
    typeof result.accessToken !== "string" ||
    !result.accessToken ||
    typeof result.refreshToken !== "string" ||
    !result.refreshToken ||
    !(result.accessExpiresAt instanceof Date) ||
    !Number.isFinite(result.accessExpiresAt.getTime()) ||
    result.accessExpiresAt.getTime() <= Date.now()
  ) {
    return markUncertain(store, lease);
  }

  let encrypted;
  try {
    encrypted = encryptTokenPair(
      session.sessionIdHash,
      {
        accessToken: result.accessToken,
        refreshToken: result.refreshToken,
      },
      keyring,
    );
  } catch {
    return markUncertain(store, lease);
  }

  let persisted: boolean;
  try {
    persisted = await store.completeRefresh(
      lease,
      encrypted,
      result.accessExpiresAt,
    );
  } catch {
    return markUncertain(store, lease);
  }

  if (!persisted) {
    return markUncertain(store, lease);
  }

  return result;
}

export async function runSingleRefresh(
  sessionIdHash: Buffer,
  observedCredentialsVersion: string,
  store: SessionStore,
  config: RefreshCoordinatorConfig,
  refreshOnce: (
    credentials: TokenPair,
    signal: AbortSignal,
  ) => Promise<RefreshResult>,
  runtime: RefreshCoordinatorRuntime = {},
): Promise<RefreshResult> {
  if (
    sessionIdHash.byteLength !== 32 ||
    !/^(0|[1-9]\d*)$/.test(observedCredentialsVersion) ||
    !Number.isSafeInteger(config.leaseSeconds) ||
    config.leaseSeconds <= 0 ||
    !Number.isSafeInteger(config.httpTimeoutMs) ||
    config.httpTimeoutMs <= 0 ||
    config.leaseSeconds * 1000 <= config.httpTimeoutMs ||
    !Number.isSafeInteger(config.waitTimeoutMs) ||
    config.waitTimeoutMs <= 0
  ) {
    throw new RefreshSessionUnavailableError();
  }

  const now = runtime.now ?? Date.now;
  const sleep = runtime.sleep ?? defaultSleep;
  const createOwnerId = runtime.createOwnerId ?? randomUUID;
  const deadline = now() + config.waitTimeoutMs;
  let busyCredentialsVersion: string | undefined;

  while (now() < deadline) {
    const ownerId = createOwnerId();
    const acquired = await store.acquireRefreshLease(
      sessionIdHash,
      ownerId,
      config.leaseSeconds,
    );

    if (acquired.status === "uncertain") {
      throw new RefreshOutcomeUncertainError();
    }
    if (acquired.status === "inactive") {
      throw new RefreshSessionUnavailableError();
    }
    if (acquired.status === "busy") {
      busyCredentialsVersion ??= acquired.credentialsVersion;
      await sleep(
        Math.min(REFRESH_POLL_INTERVAL_MS, Math.max(0, deadline - now())),
      );
      const inspection = await store.inspectRefresh(sessionIdHash);
      if (inspection.status === "uncertain") {
        throw new RefreshOutcomeUncertainError();
      }
      if (inspection.status === "inactive") {
        throw new RefreshSessionUnavailableError();
      }
      if (inspection.status === "refreshing") {
        if (
          busyCredentialsVersion &&
          hasNewerCredentials(
            inspection.credentialsVersion,
            busyCredentialsVersion,
          )
        ) {
          busyCredentialsVersion = inspection.credentialsVersion;
        }
        continue;
      }
      if (
        busyCredentialsVersion &&
        hasNewerCredentials(
          inspection.session.credentialsVersion,
          busyCredentialsVersion,
        )
      ) {
        return {
          ...decryptSessionCredentials(
            inspection.session,
            config.encryptionKeyring,
          ),
          accessExpiresAt: inspection.session.accessExpiresAt,
        };
      }
      continue;
    }
    if (acquired.status === "ready") {
      if (
        busyCredentialsVersion &&
        hasNewerCredentials(
          acquired.credentialsVersion,
          busyCredentialsVersion,
        )
      ) {
        const inspection = await store.inspectRefresh(sessionIdHash);
        if (inspection.status === "ready") {
          return {
            ...decryptSessionCredentials(
              inspection.session,
              config.encryptionKeyring,
            ),
            accessExpiresAt: inspection.session.accessExpiresAt,
          };
        }
      }
      continue;
    }

    if (
      hasNewerCredentials(
        acquired.session.credentialsVersion,
        observedCredentialsVersion,
      )
    ) {
      return returnAlreadyRotatedCredentials(
        acquired.session,
        store,
        acquired.lease,
        config.encryptionKeyring,
      );
    }

    return completeOwnedRefresh(
      acquired.session,
      acquired.lease,
      store,
      config.encryptionKeyring,
      config.httpTimeoutMs,
      refreshOnce,
    );
  }

  throw new RefreshLockTimeoutError();
}
