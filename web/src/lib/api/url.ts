import { ApiError } from "./errors";

export type ApiQueryValue = string | number | boolean | null | undefined;
export type ApiQuery = Record<string, ApiQueryValue>;

function configurationError(message: string): ApiError {
  return new ApiError({
    kind: "configuration",
    code: "API_CONFIGURATION_ERROR",
    message,
  });
}

export function normalizeApiBaseUrl(value: string): string {
  const trimmed = typeof value === "string" ? value.trim() : "";
  if (!trimmed) {
    throw configurationError("API base URL is required.");
  }

  let parsed: URL;
  try {
    parsed = new URL(trimmed);
  } catch {
    throw configurationError(
      "API base URL must be an absolute http(s) URL without credentials, query, or fragment.",
    );
  }

  if (
    (parsed.protocol !== "http:" && parsed.protocol !== "https:") ||
    !parsed.hostname ||
    parsed.username ||
    parsed.password ||
    parsed.search ||
    parsed.hash
  ) {
    throw configurationError(
      "API base URL must be an absolute http(s) URL without credentials, query, or fragment.",
    );
  }

  return `${parsed.origin}${parsed.pathname.replace(/\/+$/, "")}`;
}

export function normalizeApiPath(path: string): string {
  if (typeof path !== "string" || !path.startsWith("/")) {
    throw configurationError("API request path must start with '/'.");
  }
  if (
    path.includes("?") ||
    path.includes("#") ||
    path.includes("//") ||
    path.includes("\\") ||
    /[\u0000-\u0020\u007f]/.test(path)
  ) {
    throw configurationError(
      "API request path must not contain whitespace, control characters, query strings, fragments, or double slashes.",
    );
  }
  const segments = path.split("/").slice(1);
  if (segments.some((segment) => segment === "." || segment === "..")) {
    throw configurationError("API request path must not contain dot segments.");
  }
  return path;
}

export function encodePathSegment(value: string): string {
  if (
    typeof value !== "string" ||
    value.length === 0 ||
    value.trim().length === 0 ||
    /[\u0000-\u001f\u007f]/.test(value)
  ) {
    throw configurationError("API path parameter must be a non-empty string.");
  }
  return encodeURIComponent(value);
}

export function buildQueryString(query?: ApiQuery): string {
  if (!query) {
    return "";
  }

  const params = new URLSearchParams();
  for (const key of Object.keys(query).sort()) {
    const value = query[key];
    if (value === undefined || value === null) {
      continue;
    }
    params.append(key, String(value));
  }

  const serialized = params.toString();
  return serialized ? `?${serialized}` : "";
}

export function buildApiUrl(baseUrl: string, path: string, query?: ApiQuery): string {
  const normalizedBaseUrl = normalizeApiBaseUrl(baseUrl);
  const normalizedPath = normalizeApiPath(path);
  return `${normalizedBaseUrl}${normalizedPath}${buildQueryString(query)}`;
}
