import { describe, expect, it } from "vitest";

import {
  DEFAULT_API_REQUEST_TIMEOUT_MS,
  parseServerEnv,
} from "./server";

describe("parseServerEnv", () => {
  it("uses the default timeout and leaves API_BASE_URL optional", () => {
    expect(parseServerEnv({})).toEqual({
      API_BASE_URL: undefined,
      API_REQUEST_TIMEOUT_MS: DEFAULT_API_REQUEST_TIMEOUT_MS,
    });
  });

  it("accepts a safe base URL and strips trailing slashes", () => {
    expect(
      parseServerEnv({
        API_BASE_URL: " https://formyjob-api-staging.onrender.com/api/v1/// ",
        API_REQUEST_TIMEOUT_MS: "2500",
      }),
    ).toEqual({
      API_BASE_URL: "https://formyjob-api-staging.onrender.com/api/v1",
      API_REQUEST_TIMEOUT_MS: 2500,
    });
  });

  it("accepts timeout bounds 1000 and 120000", () => {
    expect(
      parseServerEnv({
        API_REQUEST_TIMEOUT_MS: "1000",
      }).API_REQUEST_TIMEOUT_MS,
    ).toBe(1000);
    expect(
      parseServerEnv({
        API_REQUEST_TIMEOUT_MS: "120000",
      }).API_REQUEST_TIMEOUT_MS,
    ).toBe(120000);
  });

  it.each(["0", "999", "120001", "abc", "10.5", "-100"])(
    "rejects invalid timeout value %s",
    (value) => {
      expect(() => parseServerEnv({ API_REQUEST_TIMEOUT_MS: value })).toThrow(
        /API_REQUEST_TIMEOUT_MS/,
      );
    },
  );

  it.each([
    "not-a-url",
    "ftp://example.test/api/v1",
    "https://user:super-secret@example.test/api/v1",
    "https://example.test/api/v1?key=super-secret",
    "https://example.test/api/v1#fragment",
  ])("rejects unsafe API_BASE_URL without echoing secrets", (value) => {
    expect(() => parseServerEnv({ API_BASE_URL: value })).toThrow(
      /API_BASE_URL/,
    );
    try {
      parseServerEnv({ API_BASE_URL: value });
    } catch (error) {
      expect(String(error)).not.toContain("super-secret");
    }
  });
});
