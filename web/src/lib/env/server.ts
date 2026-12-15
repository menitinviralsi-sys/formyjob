import "server-only";

import { z } from "zod";

const serverEnvSchema = z.object({
  API_BASE_URL: z
    .string()
    .trim()
    .url("API_BASE_URL must be an absolute URL.")
    .optional(),
});

const parsed = serverEnvSchema.safeParse({
  API_BASE_URL: process.env.API_BASE_URL || undefined,
});

if (!parsed.success) {
  const details = parsed.error.issues
    .map((issue) => `${issue.path.join(".")}: ${issue.message}`)
    .join("; ");
  throw new Error(`Invalid server environment variables: ${details}`);
}

export const serverEnv = parsed.data;

export function getApiBaseUrl(): string {
  if (!serverEnv.API_BASE_URL) {
    throw new Error(
      "API_BASE_URL is required before server-side API integration can run.",
    );
  }

  return serverEnv.API_BASE_URL.replace(/\/+$/, "");
}
