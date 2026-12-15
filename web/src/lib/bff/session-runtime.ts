import "server-only";

import { getBffConfig } from "./config";
import { getBffSessionPool } from "./postgres-pool";
import { PostgresSessionStore } from "./postgres-session-store";
import { SessionService } from "./session-service";

export function getBffSessionService(): SessionService {
  const config = getBffConfig();
  const store = new PostgresSessionStore(getBffSessionPool());

  return new SessionService(store, {
    sessionIdleTtlSeconds: config.sessionIdleTtlSeconds,
    sessionAbsoluteTtlSeconds: config.sessionAbsoluteTtlSeconds,
    encryptionKeyring: {
      currentKeyId: config.currentKeyId,
      currentKey: config.currentEncryptionKey,
      decryptionKeys: config.decryptionKeys,
    },
  });
}
