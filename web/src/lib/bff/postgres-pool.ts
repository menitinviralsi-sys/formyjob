import "server-only";

import { Pool } from "pg";
import { getBffConfig } from "./config";

let sessionPool: Pool | undefined;

export function getBffSessionPool(): Pool {
  if (sessionPool) {
    return sessionPool;
  }

  const config = getBffConfig();
  sessionPool = new Pool({
    connectionString: config.sessionDatabaseUrl,
    max: config.sessionDbPoolMax,
    connectionTimeoutMillis: config.sessionDbConnectTimeoutMs,
    application_name: "formyjob-web-bff",
  });
  sessionPool.on("error", (error: Error & { code?: string }) => {
    console.error("[bff-session-store] PostgreSQL pool error", {
      code: error.code ?? "UNKNOWN",
    });
  });

  return sessionPool;
}
