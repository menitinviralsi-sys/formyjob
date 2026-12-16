import { isIP } from "node:net";

import { ApiError } from "./errors";

/**
 * Validates a single IPv4/IPv6 address suitable for the backend's
 * `CF-Connecting-IP` handling. Callers must only pass an IP already resolved
 * from a trusted edge; this helper never reads browser headers.
 */
export function normalizeClientIp(value: string): string {
  const trimmed = typeof value === "string" ? value.trim() : "";
  if (
    trimmed.length === 0 ||
    trimmed.includes(",") ||
    /[\s\u0000-\u001f\u007f]/.test(trimmed)
  ) {
    throw new ApiError({
      kind: "configuration",
      code: "API_CONFIGURATION_ERROR",
      message: "Client IP must be a single valid IPv4 or IPv6 address.",
    });
  }

  if (isIP(trimmed) === 0) {
    throw new ApiError({
      kind: "configuration",
      code: "API_CONFIGURATION_ERROR",
      message: "Client IP must be a single valid IPv4 or IPv6 address.",
    });
  }

  return trimmed;
}
