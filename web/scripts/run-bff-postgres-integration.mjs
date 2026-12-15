import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";

const scriptDirectory = dirname(fileURLToPath(import.meta.url));
const webDirectory = join(scriptDirectory, "..");
const migrationUrl = process.env.BFF_SESSION_TEST_MIGRATION_DATABASE_URL;
const runtimeUrl = process.env.BFF_SESSION_TEST_RUNTIME_DATABASE_URL;
const isolationConfirmation = process.env.BFF_SESSION_TEST_DB_ISOLATED;
const connectionTimeout = process.env.BFF_SESSION_TEST_CONNECT_TIMEOUT_MS;

function parseDatabaseUrl(value) {
  let url;
  try {
    url = new URL(value);
  } catch {
    return null;
  }

  if (
    (url.protocol !== "postgres:" && url.protocol !== "postgresql:") ||
    !url.hostname ||
    !url.username ||
    !url.password ||
    url.searchParams.get("sslmode") !== "verify-full" ||
    !url.searchParams.get("sslrootcert")
  ) {
    return null;
  }
  return url;
}

function verifyIntegrationEnvironment() {
  if (
    isolationConfirmation !== "CONFIRMED_DISPOSABLE_STAGING" ||
    !connectionTimeout ||
    !/^[1-9]\d*$/.test(connectionTimeout)
  ) {
    throw new Error(
      "BLOCKED: explicitly confirm an isolated staging database and set the integration connection timeout.",
    );
  }

  const migration = parseDatabaseUrl(migrationUrl ?? "");
  const runtime = parseDatabaseUrl(runtimeUrl ?? "");
  if (!migration || !runtime) {
    throw new Error(
      "BLOCKED: separate TLS-verified migration and runtime test DSNs are required.",
    );
  }

  if (
    migration.username === runtime.username ||
    migration.hostname !== runtime.hostname ||
    migration.port !== runtime.port ||
    migration.pathname !== runtime.pathname
  ) {
    throw new Error(
      "BLOCKED: test DSNs must target the same database with distinct roles.",
    );
  }

  return { migration, runtime };
}

function spawn(command, args, env) {
  const result = spawnSync(command, args, {
    cwd: webDirectory,
    env,
    stdio: "inherit",
  });
  if (result.error || result.status !== 0) {
    throw new Error("BFF PostgreSQL integration command failed.");
  }
}

function sanitizedEnvironment() {
  const environment = { ...process.env };
  for (const name of [
    "BFF_SESSION_DATABASE_URL",
    "BFF_SESSION_MIGRATION_DATABASE_URL",
    "BFF_SESSION_KEY_CURRENT_BASE64",
    "BFF_SESSION_KEY_PREVIOUS_BASE64",
    "BFF_CSRF_SECRET",
    "BFF_SESSION_TEST_MIGRATION_DATABASE_URL",
    "BFF_SESSION_TEST_RUNTIME_DATABASE_URL",
    "BFF_SESSION_TEST_DB_ISOLATED",
    "BFF_SESSION_TEST_CONNECT_TIMEOUT_MS",
    "DATABASE_URL",
  ]) {
    delete environment[name];
  }
  return environment;
}

try {
  const { migration, runtime } = verifyIntegrationEnvironment();
  const timeoutMs = String(Number(connectionTimeout));
  const migrationEnvironment = sanitizedEnvironment();
  migrationEnvironment.NODE_ENV = "production";
  migrationEnvironment.BFF_SESSION_MIGRATION_DATABASE_URL =
    migration.toString();
  migrationEnvironment.BFF_SESSION_MIGRATION_CONNECT_TIMEOUT_MS = timeoutMs;

  console.info("Running the web-owned migration on the confirmed isolated database.");
  spawn(
    process.execPath,
    [join(webDirectory, "scripts", "migrate-bff-sessions.mjs")],
    migrationEnvironment,
  );

  const testEnvironment = sanitizedEnvironment();
  testEnvironment.NODE_ENV = "test";
  testEnvironment.BFF_SESSION_TEST_RUNTIME_DATABASE_URL =
    runtime.toString();
  testEnvironment.BFF_SESSION_TEST_CONNECT_TIMEOUT_MS = timeoutMs;

  spawn(
    process.execPath,
    [
      join(webDirectory, "node_modules", "vitest", "vitest.mjs"),
      "run",
      "--config",
      "vitest.integration.config.mts",
    ],
    testEnvironment,
  );
} catch (error) {
  const message =
    error instanceof Error ? error.message : "Integration preflight failed.";
  console.error(message);
  process.exitCode = message.startsWith("BLOCKED:") ? 78 : 1;
}
