import { describe, expect, it, vi } from "vitest";

import {
  createConsoleApiLogger,
  redactSecrets,
  sanitizeForLogging,
  sanitizeLogString,
} from "./logging";

describe("safe logging", () => {
  it("redacts bearer tokens, JWTs, URL credentials, and key/value secrets", () => {
    const jwt =
      "eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIxMjMifQ.signature-secret";
    const input = [
      "Authorization: Bearer abc.def.ghi",
      `token=${jwt}`,
      '{"password":"hunter2","refresh_token":"refresh-secret","email":"user@example.test"}',
      "https://user:pass-secret@example.test/api/v1?key=super-secret",
    ].join(" ");

    const redacted = redactSecrets(input);

    expect(redacted).not.toContain("abc.def.ghi");
    expect(redacted).not.toContain(jwt);
    expect(redacted).not.toContain("hunter2");
    expect(redacted).not.toContain("refresh-secret");
    expect(redacted).not.toContain("pass-secret");
    expect(redacted).toContain("[REDACTED]");
  });

  it("redacts sensitive nested keys and keeps safe metadata", () => {
    const sanitized = sanitizeForLogging({
      method: "POST",
      path: "/auth/login",
      password: "hunter2",
      accessToken: "access-secret",
      headers: {
        Authorization: "Bearer header-secret",
        Cookie: "bff_session=cookie-secret",
        Accept: "application/json",
      },
      nested: {
        grant_id: "grant-secret",
        detail: "Bearer detail-secret",
      },
    });

    const serialized = JSON.stringify(sanitized);
    expect(serialized).not.toContain("hunter2");
    expect(serialized).not.toContain("access-secret");
    expect(serialized).not.toContain("header-secret");
    expect(serialized).not.toContain("cookie-secret");
    expect(serialized).not.toContain("grant-secret");
    expect(serialized).not.toContain("detail-secret");
    expect(sanitized).toMatchObject({
      method: "POST",
      path: "/auth/login",
      headers: {
        Accept: "application/json",
      },
    });
  });

  it("handles errors, circular objects, arrays, and truncation", () => {
    const circular: Record<string, unknown> = { name: "safe" };
    circular.self = circular;

    const sanitizedCircular = sanitizeForLogging(circular);
    expect(sanitizedCircular).toEqual({
      name: "safe",
      self: "[CIRCULAR]",
    });

    const error = new Error("Bearer secret-token failed");
    expect(sanitizeForLogging(error)).toEqual({
      name: "Error",
      message: "Bearer [REDACTED] failed",
    });

    expect(
      sanitizeForLogging(Array.from({ length: 25 }, (_value, index) => index)),
    ).toHaveLength(20);

    expect(sanitizeLogString("a".repeat(600))).toBe(
      `${"a".repeat(500)}[truncated]`,
    );
    expect(sanitizeForLogging({ a: { b: { c: { d: { e: { f: "deep" } } } } } })).toMatchObject({
      a: { b: { c: { d: { e: "[MAX_DEPTH]" } } } },
    });
  });

  it("redacts console logger output", () => {
    const warn = vi.fn();
    const error = vi.fn();
    const logger = createConsoleApiLogger({ warn, error });

    logger.warn("failed with Bearer secret-token", {
      password: "hunter2",
      status: 401,
    });
    logger.error("failed", { access_token: "access-secret" });

    expect(JSON.stringify(warn.mock.calls)).not.toContain("secret-token");
    expect(JSON.stringify(warn.mock.calls)).not.toContain("hunter2");
    expect(JSON.stringify(error.mock.calls)).not.toContain("access-secret");
    expect(warn).toHaveBeenCalledWith(
      "[formyjob-api] failed with Bearer [REDACTED]",
      expect.objectContaining({ status: 401 }),
    );
  });
});
