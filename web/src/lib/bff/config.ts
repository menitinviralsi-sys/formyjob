import "server-only";

import { z } from "zod";

const positiveInteger = z
  .string()
  .regex(/^[1-9]\d*$/)
  .transform(Number)
  .pipe(z.number().int().safe());

const keyId = z.string().regex(/^[A-Za-z0-9._-]{1,64}$/);

function isExactOrigin(value: string): boolean {
  try {
    const url = new URL(value);
    return (
      (url.protocol === "https:" || url.protocol === "http:") &&
      url.origin === value &&
      !url.username &&
      !url.password
    );
  } catch {
    return false;
  }
}

function isPostgresUrl(value: string): boolean {
  try {
    const url = new URL(value);
    return (
      (url.protocol === "postgres:" || url.protocol === "postgresql:") &&
      Boolean(url.hostname) &&
      Boolean(url.username) &&
      Boolean(url.password)
    );
  } catch {
    return false;
  }
}

function isStrictTlsPostgresUrl(value: string): boolean {
  try {
    const url = new URL(value);
    return (
      url.searchParams.get("sslmode") === "verify-full" &&
      Boolean(url.searchParams.get("sslrootcert"))
    );
  } catch {
    return false;
  }
}

function decodeSecret(value: string): Buffer | null {
  try {
    const decoded = Buffer.from(value, "base64");
    return decoded.toString("base64") === value ? decoded : null;
  } catch {
    return null;
  }
}

const rawBffConfigSchema = z
  .object({
    BFF_APP_ORIGIN: z.string().refine(isExactOrigin),
    BFF_SESSION_DATABASE_URL: z.string().refine(isPostgresUrl),
    BFF_SESSION_KEY_CURRENT_ID: keyId,
    BFF_SESSION_KEY_CURRENT_BASE64: z.string().min(1),
    BFF_SESSION_KEY_PREVIOUS_ID: keyId.optional(),
    BFF_SESSION_KEY_PREVIOUS_BASE64: z.string().min(1).optional(),
    BFF_CSRF_SECRET: z.string().min(1),
    BFF_SESSION_IDLE_TTL_SECONDS: positiveInteger,
    BFF_SESSION_ABSOLUTE_TTL_SECONDS: positiveInteger,
    BFF_BACKEND_REFRESH_TOKEN_TTL_SECONDS: positiveInteger,
    BFF_CSRF_TOKEN_TTL_SECONDS: positiveInteger,
    BFF_SESSION_DB_POOL_MAX: positiveInteger,
    BFF_SESSION_DB_CONNECT_TIMEOUT_MS: positiveInteger,
    BFF_REFRESH_HTTP_TIMEOUT_MS: positiveInteger,
    BFF_REFRESH_LOCK_LEASE_SECONDS: positiveInteger,
    BFF_REFRESH_WAIT_TIMEOUT_MS: positiveInteger,
  })
  .superRefine((config, context) => {
    const currentKey = decodeSecret(config.BFF_SESSION_KEY_CURRENT_BASE64);
    const previousKey = config.BFF_SESSION_KEY_PREVIOUS_BASE64
      ? decodeSecret(config.BFF_SESSION_KEY_PREVIOUS_BASE64)
      : null;
    const csrfSecret = decodeSecret(config.BFF_CSRF_SECRET);

    if (!currentKey || currentKey.byteLength !== 32) {
      context.addIssue({
        code: "custom",
        path: ["BFF_SESSION_KEY_CURRENT_BASE64"],
        message: "Must be canonical base64 encoding of exactly 32 bytes.",
      });
    }

    if (
      (config.BFF_SESSION_KEY_PREVIOUS_ID === undefined) !==
      (config.BFF_SESSION_KEY_PREVIOUS_BASE64 === undefined)
    ) {
      context.addIssue({
        code: "custom",
        path: ["BFF_SESSION_KEY_PREVIOUS_ID"],
        message: "Previous key ID and value must be configured together.",
      });
    }

    if (
      config.BFF_SESSION_KEY_PREVIOUS_ID !== undefined &&
      config.BFF_SESSION_KEY_PREVIOUS_ID === config.BFF_SESSION_KEY_CURRENT_ID
    ) {
      context.addIssue({
        code: "custom",
        path: ["BFF_SESSION_KEY_PREVIOUS_ID"],
        message: "Current and previous key IDs must be different.",
      });
    }

    if (
      config.BFF_SESSION_KEY_PREVIOUS_BASE64 !== undefined &&
      (!previousKey || previousKey.byteLength !== 32)
    ) {
      context.addIssue({
        code: "custom",
        path: ["BFF_SESSION_KEY_PREVIOUS_BASE64"],
        message: "Must be canonical base64 encoding of exactly 32 bytes.",
      });
    }

    if (!csrfSecret || csrfSecret.byteLength !== 32) {
      context.addIssue({
        code: "custom",
        path: ["BFF_CSRF_SECRET"],
        message: "Must be canonical base64 encoding of exactly 32 bytes.",
      });
    }

    if (
      currentKey &&
      csrfSecret &&
      currentKey.equals(csrfSecret)
    ) {
      context.addIssue({
        code: "custom",
        path: ["BFF_CSRF_SECRET"],
        message: "Must be different from the session encryption key.",
      });
    }

    if (
      previousKey &&
      csrfSecret &&
      previousKey.equals(csrfSecret)
    ) {
      context.addIssue({
        code: "custom",
        path: ["BFF_CSRF_SECRET"],
        message: "Must be different from the previous encryption key.",
      });
    }

    if (
      currentKey &&
      previousKey &&
      currentKey.equals(previousKey)
    ) {
      context.addIssue({
        code: "custom",
        path: ["BFF_SESSION_KEY_PREVIOUS_BASE64"],
        message: "Previous key must differ from the current encryption key.",
      });
    }

    if (
      config.BFF_SESSION_IDLE_TTL_SECONDS >
      config.BFF_SESSION_ABSOLUTE_TTL_SECONDS
    ) {
      context.addIssue({
        code: "custom",
        path: ["BFF_SESSION_IDLE_TTL_SECONDS"],
        message: "Idle TTL cannot exceed absolute TTL.",
      });
    }

    if (
      config.BFF_SESSION_ABSOLUTE_TTL_SECONDS >
      config.BFF_BACKEND_REFRESH_TOKEN_TTL_SECONDS
    ) {
      context.addIssue({
        code: "custom",
        path: ["BFF_SESSION_ABSOLUTE_TTL_SECONDS"],
        message: "Absolute TTL cannot exceed the configured backend refresh-token TTL.",
      });
    }

    if (
      config.BFF_REFRESH_LOCK_LEASE_SECONDS * 1000 <=
      config.BFF_REFRESH_HTTP_TIMEOUT_MS
    ) {
      context.addIssue({
        code: "custom",
        path: ["BFF_REFRESH_LOCK_LEASE_SECONDS"],
        message: "Refresh lease must exceed the configured HTTP timeout.",
      });
    }
  });

export interface BffConfig {
  readonly appOrigin: string;
  readonly sessionDatabaseUrl: string;
  readonly sessionIdleTtlSeconds: number;
  readonly sessionAbsoluteTtlSeconds: number;
  readonly backendRefreshTokenTtlSeconds: number;
  readonly csrfSecret: Buffer;
  readonly csrfTokenTtlSeconds: number;
  readonly sessionDbPoolMax: number;
  readonly sessionDbConnectTimeoutMs: number;
  readonly refreshHttpTimeoutMs: number;
  readonly refreshLockLeaseSeconds: number;
  readonly refreshWaitTimeoutMs: number;
  readonly currentKeyId: string;
  readonly currentEncryptionKey: Buffer;
  readonly decryptionKeys: ReadonlyMap<string, Buffer>;
}

export class BffConfigurationError extends Error {
  constructor() {
    super("BFF session configuration is missing or invalid.");
    this.name = "BffConfigurationError";
  }
}

export function parseBffConfig(
  env: NodeJS.ProcessEnv = process.env,
): BffConfig {
  const parsed = rawBffConfigSchema.safeParse(env);

  if (!parsed.success) {
    throw new BffConfigurationError();
  }

  const raw = parsed.data;
  const currentEncryptionKey = decodeSecret(
    raw.BFF_SESSION_KEY_CURRENT_BASE64,
  );
  const csrfSecret = decodeSecret(raw.BFF_CSRF_SECRET);

  if (!currentEncryptionKey || !csrfSecret) {
    throw new BffConfigurationError();
  }

  if (
    env.NODE_ENV === "production" &&
    (!isStrictTlsPostgresUrl(raw.BFF_SESSION_DATABASE_URL) ||
      !raw.BFF_APP_ORIGIN.startsWith("https://"))
  ) {
    throw new BffConfigurationError();
  }

  const decryptionKeys = new Map<string, Buffer>([
    [raw.BFF_SESSION_KEY_CURRENT_ID, currentEncryptionKey],
  ]);

  if (
    raw.BFF_SESSION_KEY_PREVIOUS_ID &&
    raw.BFF_SESSION_KEY_PREVIOUS_BASE64
  ) {
    const previousKey = decodeSecret(raw.BFF_SESSION_KEY_PREVIOUS_BASE64);
    if (!previousKey) {
      throw new BffConfigurationError();
    }
    decryptionKeys.set(raw.BFF_SESSION_KEY_PREVIOUS_ID, previousKey);
  }

  return {
    appOrigin: raw.BFF_APP_ORIGIN,
    sessionDatabaseUrl: raw.BFF_SESSION_DATABASE_URL,
    sessionIdleTtlSeconds: raw.BFF_SESSION_IDLE_TTL_SECONDS,
    sessionAbsoluteTtlSeconds: raw.BFF_SESSION_ABSOLUTE_TTL_SECONDS,
    backendRefreshTokenTtlSeconds:
      raw.BFF_BACKEND_REFRESH_TOKEN_TTL_SECONDS,
    csrfSecret,
    csrfTokenTtlSeconds: raw.BFF_CSRF_TOKEN_TTL_SECONDS,
    sessionDbPoolMax: raw.BFF_SESSION_DB_POOL_MAX,
    sessionDbConnectTimeoutMs: raw.BFF_SESSION_DB_CONNECT_TIMEOUT_MS,
    refreshHttpTimeoutMs: raw.BFF_REFRESH_HTTP_TIMEOUT_MS,
    refreshLockLeaseSeconds: raw.BFF_REFRESH_LOCK_LEASE_SECONDS,
    refreshWaitTimeoutMs: raw.BFF_REFRESH_WAIT_TIMEOUT_MS,
    currentKeyId: raw.BFF_SESSION_KEY_CURRENT_ID,
    currentEncryptionKey,
    decryptionKeys,
  };
}

let cachedConfig: BffConfig | undefined;

export function getBffConfig(): BffConfig {
  cachedConfig ??= parseBffConfig();
  return cachedConfig;
}
