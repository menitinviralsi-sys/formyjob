import { z } from "zod";

/**
 * Canonical production origin for FormyJob web metadata.
 *
 * Production builds must never emit localhost/loopback URLs in metadata
 * (favicon, Open Graph, title/description, canonical) even when
 * NEXT_PUBLIC_APP_URL is unset or copied from a local environment file.
 */
export const PRODUCTION_APP_URL = "https://formyjob.my.id";

const DEVELOPMENT_APP_URL = "http://localhost:3000";

function isLoopbackHostname(hostname: string): boolean {
  const normalized = hostname.toLowerCase().replace(/^\[|\]$/g, "");
  return (
    normalized === "localhost" ||
    normalized.endsWith(".localhost") ||
    normalized === "0.0.0.0" ||
    normalized === "::" ||
    normalized === "::1" ||
    /^127(?:\.\d{1,3}){3}$/.test(normalized)
  );
}

function parseHttpUrl(rawValue: string): URL | null {
  try {
    const url = new URL(rawValue);
    if (url.protocol !== "https:" && url.protocol !== "http:") {
      return null;
    }
    if (url.username || url.password) {
      return null;
    }
    return url;
  } catch {
    return null;
  }
}

/**
 * Resolves a production-safe public app origin.
 *
 * - Production: requires an absolute HTTPS URL on a non-loopback host;
 *   missing, invalid, non-HTTPS, or loopback values fall back to
 *   PRODUCTION_APP_URL instead of failing the deploy or emitting localhost.
 * - Non-production: localhost defaults remain available for development.
 */
export function resolvePublicAppUrl(
  rawAppUrl: string | undefined,
  nodeEnv: string | undefined = process.env.NODE_ENV,
): string {
  const trimmed = rawAppUrl?.trim();

  if (nodeEnv === "production") {
    if (!trimmed) {
      return PRODUCTION_APP_URL;
    }
    const url = parseHttpUrl(trimmed);
    if (
      !url ||
      url.protocol !== "https:" ||
      isLoopbackHostname(url.hostname)
    ) {
      return PRODUCTION_APP_URL;
    }
    return url.origin;
  }

  const url = parseHttpUrl(trimmed || DEVELOPMENT_APP_URL);
  if (!url) {
    throw new Error(
      "Invalid public environment variables: NEXT_PUBLIC_APP_URL must be an absolute HTTP(S) URL without credentials.",
    );
  }
  return url.origin;
}

const appNameSchema = z.string().trim().min(1).default("FormyJob");
const parsedAppName = appNameSchema.safeParse(process.env.NEXT_PUBLIC_APP_NAME);

if (!parsedAppName.success) {
  const details = parsedAppName.error.issues
    .map((issue) => `${issue.path.join(".")}: ${issue.message}`)
    .join("; ");
  throw new Error(`Invalid public environment variables: ${details}`);
}

export const publicEnv = {
  NEXT_PUBLIC_APP_NAME: parsedAppName.data,
  NEXT_PUBLIC_APP_URL: resolvePublicAppUrl(process.env.NEXT_PUBLIC_APP_URL),
};
