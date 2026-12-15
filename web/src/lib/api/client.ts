import "server-only";

import { getApiBaseUrl } from "@/lib/env/server";

/**
 * Server-only API entry point.
 *
 * Phase 1 intentionally does not call the backend. Phase 2 will add authenticated
 * BFF routes that use this helper after the API contract and session design are
 * reviewed. Tokens must remain on the server and must never enter browser storage.
 */
export async function apiFetch(
  path: string,
  init: RequestInit = {},
): Promise<Response> {
  const normalizedPath = path.startsWith("/") ? path : `/${path}`;
  const headers = new Headers(init.headers);
  headers.set("Accept", "application/json");

  return fetch(`${getApiBaseUrl()}${normalizedPath}`, {
    ...init,
    headers,
  });
}
