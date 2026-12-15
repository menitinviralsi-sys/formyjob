import "server-only";

import { z } from "zod";
import {
  decryptTokenPair,
  encryptTokenPair,
  generateOpaqueSessionId,
  hashSessionId,
  InvalidSessionIdError,
  type EncryptionKeyring,
  type TokenPair,
} from "./crypto";
import type { RevokeReason, SessionStore } from "./session-store";
import { CredentialDecryptionError } from "./crypto";

const createSessionInputSchema = z.object({
  userId: z.string().uuid(),
  credentials: z.object({
    accessToken: z.string().min(1),
    refreshToken: z.string().min(1),
  }),
  accessExpiresAt: z.date(),
});

export interface CreateSessionInput {
  readonly userId: string;
  readonly credentials: TokenPair;
  readonly accessExpiresAt: Date;
}

export interface CreatedSession {
  readonly sessionId: string;
  readonly absoluteExpiresAt: Date;
}

export interface SessionContext {
  readonly sessionIdHash: Buffer;
  readonly userId: string;
  readonly credentials: TokenPair;
  readonly accessExpiresAt: Date;
  readonly idleExpiresAt: Date;
  readonly absoluteExpiresAt: Date;
  readonly rowVersion: string;
  readonly credentialsVersion: string;
}

export interface SessionServiceConfig {
  readonly sessionIdleTtlSeconds: number;
  readonly sessionAbsoluteTtlSeconds: number;
  readonly encryptionKeyring: EncryptionKeyring;
}

export class SessionInputError extends Error {
  constructor() {
    super("Session input is invalid.");
    this.name = "SessionInputError";
  }
}

export class SessionNotUsableError extends Error {
  readonly statusCode = 401;

  constructor() {
    super("Session is not usable.");
    this.name = "SessionNotUsableError";
  }
}

export class SessionService {
  constructor(
    private readonly store: SessionStore,
    private readonly config: SessionServiceConfig,
  ) {}

  async create(input: CreateSessionInput): Promise<CreatedSession> {
    const parsedInput = createSessionInputSchema.safeParse(input);
    if (
      !parsedInput.success ||
      !Number.isFinite(input.accessExpiresAt.getTime()) ||
      input.accessExpiresAt.getTime() <= Date.now() ||
      !Number.isSafeInteger(this.config.sessionIdleTtlSeconds) ||
      !Number.isSafeInteger(this.config.sessionAbsoluteTtlSeconds) ||
      this.config.sessionIdleTtlSeconds <= 0 ||
      this.config.sessionAbsoluteTtlSeconds <
        this.config.sessionIdleTtlSeconds
    ) {
      throw new SessionInputError();
    }

    const sessionId = generateOpaqueSessionId();
    const sessionIdHash = hashSessionId(sessionId);
    const encryptedCredentials = encryptTokenPair(
      sessionIdHash,
      parsedInput.data.credentials,
      this.config.encryptionKeyring,
    );
    const session = await this.store.create({
      sessionIdHash,
      userId: parsedInput.data.userId,
      encryptedCredentials,
      accessExpiresAt: parsedInput.data.accessExpiresAt,
      idleTtlSeconds: this.config.sessionIdleTtlSeconds,
      absoluteTtlSeconds: this.config.sessionAbsoluteTtlSeconds,
    });

    return {
      sessionId,
      absoluteExpiresAt: session.absoluteExpiresAt,
    };
  }

  async lookup(sessionId: string | null | undefined): Promise<SessionContext | null> {
    if (!sessionId) {
      return null;
    }

    let sessionIdHash: Buffer;
    try {
      sessionIdHash = hashSessionId(sessionId);
    } catch (error) {
      if (error instanceof InvalidSessionIdError) {
        return null;
      }
      throw error;
    }
    const record = await this.store.read(sessionIdHash);
    if (!record || record.refreshState !== "READY") {
      return null;
    }
    const encryptedCredentials = record.encryptedCredentials;
    if (!encryptedCredentials) {
      return this.invalidateUnreadableSession(sessionIdHash);
    }

    let credentials: TokenPair;
    try {
      credentials = decryptTokenPair(
        sessionIdHash,
        encryptedCredentials,
        this.config.encryptionKeyring,
      );
    } catch (error) {
      if (!(error instanceof CredentialDecryptionError)) {
        throw error;
      }
      return this.invalidateUnreadableSession(sessionIdHash);
    }

    if (encryptedCredentials.keyId !== this.config.encryptionKeyring.currentKeyId) {
      const replacement = encryptTokenPair(
        sessionIdHash,
        credentials,
        this.config.encryptionKeyring,
      );
      await this.store.rotateCredentials(
        sessionIdHash,
        record.rowVersion,
        replacement,
      );
    }

    return {
      sessionIdHash,
      userId: record.userId,
      credentials,
      accessExpiresAt: record.accessExpiresAt,
      idleExpiresAt: record.idleExpiresAt,
      absoluteExpiresAt: record.absoluteExpiresAt,
      rowVersion: record.rowVersion,
      credentialsVersion: record.credentialsVersion,
    };
  }

  async touch(sessionIdHash: Buffer): Promise<boolean> {
    return this.store.touch(
      sessionIdHash,
      this.config.sessionIdleTtlSeconds,
    );
  }

  async revoke(
    sessionId: string | null | undefined,
    reason: RevokeReason,
  ): Promise<void> {
    if (!sessionId) {
      return;
    }
    const sessionIdHash = hashSessionId(sessionId);
    await this.store.revoke(sessionIdHash, reason);
  }

  private async invalidateUnreadableSession(
    sessionIdHash: Buffer,
  ): Promise<never> {
    await this.store.revoke(sessionIdHash, "DECRYPTION_FAILURE");
    throw new SessionNotUsableError();
  }
}

export function createSessionService(
  store: SessionStore,
  config: SessionServiceConfig,
): SessionService {
  return new SessionService(store, config);
}
