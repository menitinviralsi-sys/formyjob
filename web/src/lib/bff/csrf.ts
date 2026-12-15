import "server-only";

import { createHmac, randomBytes, timingSafeEqual } from "node:crypto";

const CSRF_VERSION = "v1";
const MUTATING_METHODS = new Set(["POST", "PUT", "PATCH", "DELETE"]);
const NONCE_PATTERN = /^[A-Za-z0-9_-]{22}$/;
const SIGNATURE_PATTERN = /^[A-Za-z0-9_-]{43}$/;

export class CsrfValidationError extends Error {
  readonly statusCode = 403;

  constructor() {
    super("CSRF token was rejected.");
    this.name = "CsrfValidationError";
  }
}

function csrfMessage(
  issuedAt: string,
  nonce: string,
  method: string,
  sessionHash: Buffer | null,
): string {
  return [
    CSRF_VERSION,
    issuedAt,
    nonce,
    method,
    sessionHash ? sessionHash.toString("hex") : "anonymous",
  ].join("\n");
}

function signature(
  secret: Buffer,
  message: string,
): Buffer {
  if (secret.byteLength !== 32) {
    throw new CsrfValidationError();
  }

  return createHmac("sha256", secret).update(message, "utf8").digest();
}

export function createCsrfToken(
  secret: Buffer,
  method: string,
  sessionHash: Buffer | null,
  ttlSeconds: number,
  now: Date = new Date(),
): string {
  const normalizedMethod = method.toUpperCase();
  const issuedAt = Math.floor(now.getTime() / 1000).toString();

  if (
    !MUTATING_METHODS.has(normalizedMethod) ||
    !Number.isSafeInteger(ttlSeconds) ||
    ttlSeconds <= 0 ||
    !Number.isFinite(now.getTime()) ||
    (sessionHash !== null && sessionHash.byteLength !== 32)
  ) {
    throw new CsrfValidationError();
  }

  const nonce = randomBytes(16).toString("base64url");
  const message = csrfMessage(
    issuedAt,
    nonce,
    normalizedMethod,
    sessionHash,
  );
  const mac = signature(secret, message).toString("base64url");
  return `${CSRF_VERSION}.${issuedAt}.${nonce}.${mac}`;
}

export function assertValidCsrfToken(
  token: string | null,
  secret: Buffer,
  method: string,
  sessionHash: Buffer | null,
  ttlSeconds: number,
  now: Date = new Date(),
): void {
  const normalizedMethod = method.toUpperCase();
  if (
    !token ||
    token.length > 128 ||
    !MUTATING_METHODS.has(normalizedMethod) ||
    !Number.isSafeInteger(ttlSeconds) ||
    ttlSeconds <= 0 ||
    !Number.isFinite(now.getTime()) ||
    (sessionHash !== null && sessionHash.byteLength !== 32)
  ) {
    throw new CsrfValidationError();
  }

  const parts = token.split(".");
  if (
    parts.length !== 4 ||
    parts[0] !== CSRF_VERSION ||
    !/^\d{1,12}$/.test(parts[1]) ||
    !NONCE_PATTERN.test(parts[2]) ||
    !SIGNATURE_PATTERN.test(parts[3])
  ) {
    throw new CsrfValidationError();
  }

  const issuedAtSeconds = Number(parts[1]);
  const nowSeconds = Math.floor(now.getTime() / 1000);
  if (
    !Number.isSafeInteger(issuedAtSeconds) ||
    issuedAtSeconds > nowSeconds ||
    nowSeconds - issuedAtSeconds > ttlSeconds
  ) {
    throw new CsrfValidationError();
  }

  const expected = signature(
    secret,
    csrfMessage(parts[1], parts[2], normalizedMethod, sessionHash),
  );
  const actual = Buffer.from(parts[3], "base64url");

  if (
    actual.byteLength !== expected.byteLength ||
    !timingSafeEqual(actual, expected)
  ) {
    throw new CsrfValidationError();
  }
}
