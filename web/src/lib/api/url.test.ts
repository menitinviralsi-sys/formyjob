import { describe, expect, it } from "vitest";

import { ApiError } from "./errors";
import {
  buildApiUrl,
  buildQueryString,
  encodePathSegment,
  normalizeApiBaseUrl,
  normalizeApiPath,
} from "./url";

describe("API URL construction", () => {
  it("normalizes a safe base URL and preserves the API prefix", () => {
    expect(
      normalizeApiBaseUrl(" https://formyjob-api-staging.onrender.com/api/v1/ "),
    ).toBe("https://formyjob-api-staging.onrender.com/api/v1");
    expect(normalizeApiBaseUrl("http://127.0.0.1:8000/api/v1")).toBe(
      "http://127.0.0.1:8000/api/v1",
    );
  });

  it.each([
    "",
    "relative/path",
    "ftp://example.test/api/v1",
    "https://user:secret@example.test/api/v1",
    "https://example.test/api/v1?x=1",
    "https://example.test/api/v1#fragment",
  ])("rejects unsafe base URL %s without echoing credentials", (value) => {
    expect(() => normalizeApiBaseUrl(value)).toThrow(ApiError);
    try {
      normalizeApiBaseUrl(value);
    } catch (error) {
      expect(error).toBeInstanceOf(ApiError);
      expect((error as ApiError).kind).toBe("configuration");
      expect((error as ApiError).code).toBe("API_CONFIGURATION_ERROR");
      expect((error as Error).message).not.toContain("secret");
    }
  });

  it("validates request paths against query and traversal injection", () => {
    expect(normalizeApiPath("/workspaces/abc/matters")).toBe(
      "/workspaces/abc/matters",
    );

    for (const invalid of [
      "workspaces",
      "/workspaces?limit=1",
      "/workspaces#fragment",
      "/workspaces//matters",
      "/workspaces/../auth",
      "/workspaces/./matters",
      "/workspaces\\matters",
      "/workspaces with space",
    ]) {
      expect(() => normalizeApiPath(invalid)).toThrow(ApiError);
    }
  });

  it("encodes path segments and rejects empty values", () => {
    expect(encodePathSegment("a/b c")).toBe("a%2Fb%20c");
    expect(encodePathSegment("11111111-1111-4111-8111-111111111111")).toBe(
      "11111111-1111-4111-8111-111111111111",
    );
    expect(() => encodePathSegment("")).toThrow(ApiError);
    expect(() => encodePathSegment("   ")).toThrow(ApiError);
    expect(() => encodePathSegment("id\nX-Injected: 1")).toThrow(ApiError);
  });

  it("builds deterministic query strings and skips empty values", () => {
    expect(
      buildQueryString({
        status: "OPEN",
        limit: 25,
        offset: 0,
        overdue: false,
        search: "cari pekerjaan",
        empty: undefined,
        absent: null,
      }),
    ).toBe(
      "?limit=25&offset=0&overdue=false&search=cari+pekerjaan&status=OPEN",
    );
    expect(buildQueryString({})).toBe("");
    expect(buildQueryString(undefined)).toBe("");
  });

  it("builds full API URLs with path and query", () => {
    expect(
      buildApiUrl(
        "https://formyjob-api-staging.onrender.com/api/v1/",
        "/matters/11111111-1111-4111-8111-111111111111/timeline",
        { limit: 100, offset: 0 },
      ),
    ).toBe(
      "https://formyjob-api-staging.onrender.com/api/v1/matters/11111111-1111-4111-8111-111111111111/timeline?limit=100&offset=0",
    );
  });
});
