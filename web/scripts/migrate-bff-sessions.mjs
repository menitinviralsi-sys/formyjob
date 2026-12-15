import { createHash } from "node:crypto";
import { readdir, readFile } from "node:fs/promises";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";
import pg from "pg";

const { Pool } = pg;
const scriptDirectory = dirname(fileURLToPath(import.meta.url));
const migrationsDirectory = join(scriptDirectory, "..", "db", "migrations");
const migrationConnectTimeout = process.env.BFF_SESSION_MIGRATION_CONNECT_TIMEOUT_MS;

function getMigrationConfig() {
  const connectionString = process.env.BFF_SESSION_MIGRATION_DATABASE_URL;
  const timeout = Number(migrationConnectTimeout);

  if (
    !connectionString ||
    !Number.isSafeInteger(timeout) ||
    timeout <= 0
  ) {
    throw new Error("Migration configuration is missing or invalid.");
  }

  let url;
  try {
    url = new URL(connectionString);
  } catch {
    throw new Error("Migration database URL is invalid.");
  }

  if (
    (url.protocol !== "postgres:" && url.protocol !== "postgresql:") ||
    !url.hostname ||
    !url.username ||
    !url.password
  ) {
    throw new Error("Migration database URL is invalid.");
  }

  if (
    process.env.NODE_ENV === "production" &&
    (url.searchParams.get("sslmode") !== "verify-full" ||
      !url.searchParams.get("sslrootcert"))
  ) {
    throw new Error("Migration database TLS configuration is invalid.");
  }

  return { connectionString, connectionTimeoutMillis: timeout };
}

function safeErrorCode(error) {
  if (error && typeof error === "object" && "code" in error) {
    const code = error.code;
    if (typeof code === "string" && /^[A-Z0-9_]{1,32}$/.test(code)) {
      return code;
    }
  }
  return "UNKNOWN";
}

async function migrate() {
  const pool = new Pool({
    ...getMigrationConfig(),
    max: 1,
    application_name: "formyjob-web-bff-migrations",
  });
  let client;
  let transactionOpen = false;
  let succeeded = false;

  try {
    client = await pool.connect();
    await client.query("BEGIN");
    transactionOpen = true;
    await client.query(
      "SELECT pg_advisory_xact_lock(hashtextextended('formyjob-web-bff-migrations', 0))",
    );
    const schema = await client.query(
      "SELECT 1 FROM pg_namespace WHERE nspname = $1",
      ["web_bff"],
    );
    if (schema.rowCount !== 1) {
      throw new Error("The web_bff schema must be provisioned by the database owner.");
    }
    await client.query(`
      CREATE TABLE IF NOT EXISTS web_bff.schema_migrations (
        version TEXT PRIMARY KEY,
        sha256 CHAR(64) NOT NULL,
        applied_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
      )
    `);
    await client.query("COMMIT");
    transactionOpen = false;

    const files = (await readdir(migrationsDirectory))
      .filter((name) => /^\d{4}_[a-z0-9_-]+\.sql$/.test(name))
      .sort();

    for (const filename of files) {
      const version = filename.slice(0, -4);
      const sql = await readFile(join(migrationsDirectory, filename), "utf8");
      const checksum = createHash("sha256").update(sql).digest("hex");

      await client.query("BEGIN");
      transactionOpen = true;
      await client.query(
        "SELECT pg_advisory_xact_lock(hashtextextended('formyjob-web-bff-migrations', 0))",
      );
      const applied = await client.query(
        "SELECT sha256 FROM web_bff.schema_migrations WHERE version = $1",
        [version],
      );

      if (applied.rows[0]) {
        if (applied.rows[0].sha256.trim() !== checksum) {
          throw new Error("Applied migration checksum does not match.");
        }
        await client.query("COMMIT");
        transactionOpen = false;
        continue;
      }

      await client.query(sql);
      await client.query(
        "INSERT INTO web_bff.schema_migrations (version, sha256) VALUES ($1, $2)",
        [version, checksum],
      );
      await client.query("COMMIT");
      transactionOpen = false;
      console.info("Applied BFF migration", { version });
    }

    succeeded = true;
    console.info("BFF session migrations are up to date.");
  } finally {
    if (client) {
      client.release(!succeeded && transactionOpen);
    }
    await pool.end();
  }
}

migrate().catch((error) => {
  console.error("BFF session migration failed.", {
    code: safeErrorCode(error),
  });
  process.exitCode = 1;
});
