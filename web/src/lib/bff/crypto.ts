import "server-only";

import {
  createCipheriv,
  createDecipheriv,
  createHash,
  randomBytes,
} from "node:crypto";
import { z } from "zod";

const NONCE_BYTES = 12;
const AUTH_TAG_BYTES = 16;
const SESSION_ID_BYTES = 32;
const ENVELOPE_VERSION = 1;

const credentialPayloadSchema = z.object({
  version: z.literal(ENVELOPE_VERSION),
  accessToken: z.string().min(1),
  refreshToken: z.string().min(1),
});

export interface TokenPair {
  readonly accessToken: string;
  readonly refreshToken: string;
}

export interface EncryptedCredentials {
  readonly ciphertext: Buffer;
  readonly nonce: Buffer;
  readonly keyId: string;
}

export interface EncryptionKeyring {
  readonly currentKeyId: string;
  readonly currentKey: Buffer;
  readonly decryptionKeys: ReadonlyMap<string, Buffer>;
}

export class CredentialEncryptionError extends Error {
  constructor() {
    super("Session credentials could not be encrypted.");
    this.name = "CredentialEncryptionError";
  }
}

export class CredentialDecryptionError extends Error {
  constructor() {
    super("Session credentials could not be decrypted.");
    this.name = "CredentialDecryptionError";
  }
}

export class InvalidSessionIdError extends Error {
  constructor() {
    super("Session identifier is invalid.");
    this.name = "InvalidSessionIdError";
  }
}

export function generateOpaqueSessionId(): string {
  return randomBytes(SESSION_ID_BYTES).toString("base64url");
}

export function parseOpaqueSessionId(value: string): Buffer | null {
  if (!/^[A-Za-z0-9_-]{43}$/.test(value)) {
    return null;
  }

  const decoded = Buffer.from(value, "base64url");
  return decoded.byteLength === SESSION_ID_BYTES &&
    decoded.toString("base64url") === value
    ? decoded
    : null;
}

export function hashSessionId(sessionId: string): Buffer {
  const bytes = parseOpaqueSessionId(sessionId);
  if (!bytes) {
    throw new InvalidSessionIdError();
  }

  return createHash("sha256").update(bytes).digest();
}

function associatedData(sessionHash: Buffer, keyId: string): Buffer {
  if (sessionHash.byteLength !== 32 || !/^[A-Za-z0-9._-]{1,64}$/.test(keyId)) {
    throw new CredentialEncryptionError();
  }
  return Buffer.from(
    `formyjob-bff-session:v${ENVELOPE_VERSION}:${sessionHash.toString("hex")}:${keyId}`,
    "utf8",
  );
}

export function encryptTokenPair(
  sessionHash: Buffer,
  pair: TokenPair,
  keyring: EncryptionKeyring,
): EncryptedCredentials {
  if (
    keyring.currentKey.byteLength !== 32 ||
    !keyring.currentKeyId ||
    !pair.accessToken ||
    !pair.refreshToken
  ) {
    throw new CredentialEncryptionError();
  }

  const nonce = randomBytes(NONCE_BYTES);
  try {
    const cipher = createCipheriv(
      "aes-256-gcm",
      keyring.currentKey,
      nonce,
    );
    cipher.setAAD(associatedData(sessionHash, keyring.currentKeyId));
    const plaintext = Buffer.from(
      JSON.stringify({
        version: ENVELOPE_VERSION,
        accessToken: pair.accessToken,
        refreshToken: pair.refreshToken,
      }),
      "utf8",
    );
    const ciphertext = Buffer.concat([
      cipher.update(plaintext),
      cipher.final(),
      cipher.getAuthTag(),
    ]);

    return {
      ciphertext,
      nonce,
      keyId: keyring.currentKeyId,
    };
  } catch {
    throw new CredentialEncryptionError();
  }
}

export function decryptTokenPair(
  sessionHash: Buffer,
  encrypted: EncryptedCredentials,
  keyring: Pick<EncryptionKeyring, "decryptionKeys">,
): TokenPair {
  const key = keyring.decryptionKeys.get(encrypted.keyId);
  if (
    !key ||
    key.byteLength !== 32 ||
    encrypted.nonce.byteLength !== NONCE_BYTES ||
    encrypted.ciphertext.byteLength <= AUTH_TAG_BYTES
  ) {
    throw new CredentialDecryptionError();
  }

  try {
    const decipher = createDecipheriv(
      "aes-256-gcm",
      key,
      encrypted.nonce,
    );
    decipher.setAAD(associatedData(sessionHash, encrypted.keyId));
    decipher.setAuthTag(
      encrypted.ciphertext.subarray(
        encrypted.ciphertext.byteLength - AUTH_TAG_BYTES,
      ),
    );
    const plaintext = Buffer.concat([
      decipher.update(
        encrypted.ciphertext.subarray(
          0,
          encrypted.ciphertext.byteLength - AUTH_TAG_BYTES,
        ),
      ),
      decipher.final(),
    ]);
    const parsed: unknown = JSON.parse(plaintext.toString("utf8"));
    const result = credentialPayloadSchema.safeParse(parsed);

    if (!result.success) {
      throw new CredentialDecryptionError();
    }

    return {
      accessToken: result.data.accessToken,
      refreshToken: result.data.refreshToken,
    };
  } catch {
    throw new CredentialDecryptionError();
  }
}
