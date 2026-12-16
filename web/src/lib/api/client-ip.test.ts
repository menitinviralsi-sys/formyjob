import { describe, expect, it } from "vitest";

import { normalizeClientIp } from "./client-ip";
import { ApiError } from "./errors";

describe("normalizeClientIp", () => {
  it("accepts single IPv4 and IPv6 values and trims outer whitespace", () => {
    expect(normalizeClientIp(" 203.0.113.10 ")).toBe("203.0.113.10");
    expect(normalizeClientIp("2001:db8::1")).toBe("2001:db8::1");
    expect(normalizeClientIp("::ffff:203.0.113.10")).toBe("::ffff:203.0.113.10");
  });

  it.each([
    "",
    "   ",
    "unknown",
    "203.0.113.10, 198.51.100.7",
    "203.0.113.10 198.51.100.7",
    "203.0.113.10\nX-Forwarded-For: 198.51.100.7",
    "999.999.999.999",
  ])("rejects invalid client IP %s", (value) => {
    try {
      normalizeClientIp(value);
      throw new Error("Expected normalizeClientIp to throw.");
    } catch (error) {
      expect(error).toBeInstanceOf(ApiError);
      expect((error as ApiError).kind).toBe("configuration");
      expect((error as ApiError).code).toBe("API_CONFIGURATION_ERROR");
    }
  });
});
