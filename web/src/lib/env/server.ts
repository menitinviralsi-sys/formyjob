import "server-only";

import { z } from "zod";

export const DEFAULT_API_REQUEST_TIMEOUT_MS = 10_000;
export const MIN_API_REQUEST_TIMEOUT_MS = 1_000;
export const MAX_API_REQUEST_TIMEOUT_MS = 120_000;

function isSafeApiBaseUrl(value: string): boolean {
  try {
    const url = new URL(value);
    return (
      (url.protocol === "http:" || url.protocol === "https:") &&
      Boolean(url.hostname) &&
      !url.username &&
      !url.password &&
      !url.search &&
      !url.hash
    );
  } catch {
    return false;
  }
}

const apiBaseUrlSchema = z
  .string()
  .trim()
  .url("API_BASE_URL must be an absolute URL.")
  .refine(
    isSafeApiBaseUrl,
    "API_BASE_URL must be an absolute http(s) URL without credentials, query, or fragment.",
  );

const apiRequestTimeoutSchema = z
  .string()
  .trim()
  .regex(
    /^\d+$/,
    "API_REQUEST_TIMEOUT_MS must be an integer number of milliseconds.",
  )
  .transform(Number)
  .pipe(
    z
      .number()
      .int()
      .min(
        MIN_API_REQUEST_TIMEOUT_MS,
        `API_REQUEST_TIMEOUT_MS must be at least ${MIN_API_REQUEST_TIMEOUT_MS}.`,
      )
      .max(
        MAX_API_REQUEST_TIMEOUT_MS,
        `API_REQUEST_TIMEOUT_MS must be at most ${MAX_API_REQUEST_TIMEOUT_MS}.`,
      ),
  );

const serverEnvSchema = z.object({
  API_BASE_URL: apiBaseUrlSchema.optional(),
  API_REQUEST_TIMEOUT_MS: apiRequestTimeoutSchema.optional(),
});

export interface ServerEnv {
  readonly API_BASE_URL: string | undefined;
  readonly API_REQUEST_TIMEOUT_MS: number;
}

export function parseServerEnv(
  env: Readonly<Record<string, string | undefined>> = process.env,
): ServerEnv {
  const parsed = serverEnvSchema.safeParse({
    API_BASE_URL: env.API_BASE_URL || undefined,
    API_REQUEST_TIMEOUT_MS: env.API_REQUEST_TIMEOUT_MS?.trim() || undefined,
  });

  if (!parsed.success) {
    const details = parsed.error.issues
      .map((issue) => `${issue.path.join(".")}: ${issue.message}`)
      .join("; ");
    throw new Error(`Invalid server environment variables: ${details}`);
  }

  return {
    API_BASE_URL: parsed.data.API_BASE_URL?.replace(/\/+$/, ""),
    API_REQUEST_TIMEOUT_MS:
      parsed.data.API_REQUEST_TIMEOUT_MS ?? DEFAULT_API_REQUEST_TIMEOUT_MS,
  };
}

export const serverEnv: ServerEnv = parseServerEnv();

export function getApiBaseUrl(): string {
  if (!serverEnv.API_BASE_URL) {
    throw new Error(
      "API_BASE_URL is required before server-side API integration can run.",
    );
  }

  return serverEnv.API_BASE_URL;
}

export function getApiRequestTimeoutMs(): number {
  return serverEnv.API_REQUEST_TIMEOUT_MS;
}
