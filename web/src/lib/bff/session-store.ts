import "server-only";

import type { EncryptedCredentials } from "./crypto";

export type SessionState = "READY" | "REFRESHING" | "UNCERTAIN" | "REVOKED";

export type RevokeReason =
  | "LOGOUT"
  | "EXPIRED"
  | "REFRESH_REUSE"
  | "UNCERTAIN"
  | "DECRYPTION_FAILURE";

export interface SessionRecord {
  readonly sessionIdHash: Buffer;
  readonly userId: string;
  readonly encryptedCredentials: EncryptedCredentials | null;
  readonly accessExpiresAt: Date;
  readonly createdAt: Date;
  readonly lastSeenAt: Date;
  readonly idleExpiresAt: Date;
  readonly absoluteExpiresAt: Date;
  readonly refreshState: SessionState;
  readonly lockOwner: string | null;
  readonly lockLeaseUntil: Date | null;
  readonly fencingVersion: string;
  readonly rowVersion: string;
  readonly credentialsVersion: string;
  readonly revokedAt: Date | null;
  readonly revokeReason: RevokeReason | null;
}

export interface CreateSessionRecord {
  readonly sessionIdHash: Buffer;
  readonly userId: string;
  readonly encryptedCredentials: EncryptedCredentials;
  readonly accessExpiresAt: Date;
  readonly idleTtlSeconds: number;
  readonly absoluteTtlSeconds: number;
}

export interface RefreshLease {
  readonly sessionIdHash: Buffer;
  readonly ownerId: string;
  readonly fencingVersion: string;
}

export type AcquireRefreshLeaseResult =
  | { readonly status: "acquired"; readonly lease: RefreshLease; readonly session: SessionRecord }
  | { readonly status: "busy"; readonly credentialsVersion: string }
  | { readonly status: "ready"; readonly credentialsVersion: string }
  | { readonly status: "uncertain" }
  | { readonly status: "inactive" };

export type RefreshInspection =
  | { readonly status: "ready"; readonly session: SessionRecord }
  | { readonly status: "refreshing"; readonly credentialsVersion: string }
  | { readonly status: "uncertain" }
  | { readonly status: "inactive" };

export interface SessionStore {
  create(input: CreateSessionRecord): Promise<SessionRecord>;
  read(sessionIdHash: Buffer): Promise<SessionRecord | null>;
  inspectRefresh(sessionIdHash: Buffer): Promise<RefreshInspection>;
  touch(
    sessionIdHash: Buffer,
    idleTtlSeconds: number,
  ): Promise<boolean>;
  revoke(
    sessionIdHash: Buffer,
    reason: RevokeReason,
  ): Promise<void>;
  purgeExpired(batchSize: number): Promise<number>;
  rotateCredentials(
    sessionIdHash: Buffer,
    expectedRowVersion: string,
    encryptedCredentials: EncryptedCredentials,
  ): Promise<boolean>;
  acquireRefreshLease(
    sessionIdHash: Buffer,
    ownerId: string,
    leaseSeconds: number,
  ): Promise<AcquireRefreshLeaseResult>;
  completeRefresh(
    lease: RefreshLease,
    encryptedCredentials: EncryptedCredentials,
    accessExpiresAt: Date,
  ): Promise<boolean>;
  releaseRefreshLease(lease: RefreshLease): Promise<boolean>;
  markRefreshUncertain(lease: RefreshLease): Promise<boolean>;
}

export class SessionStoreUnavailableError extends Error {
  readonly statusCode = 503;

  constructor() {
    super("Session storage is unavailable.");
    this.name = "SessionStoreUnavailableError";
  }
}
