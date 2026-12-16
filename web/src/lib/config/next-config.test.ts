import { describe, expect, it } from "vitest";

import nextConfig from "../../../next.config";

describe("Next.js response header configuration", () => {
  it("keeps security headers and does not configure wildcard CORS", async () => {
    const rules = await nextConfig.headers?.();
    expect(rules).toBeDefined();

    const headers = (rules ?? []).flatMap((rule) => rule.headers);
    const byKey = new Map(
      headers.map((header) => [header.key.toLowerCase(), header.value]),
    );

    expect(byKey.get("x-content-type-options")).toBe("nosniff");
    expect(byKey.get("x-frame-options")).toBe("DENY");
    expect(byKey.get("referrer-policy")).toBe("strict-origin-when-cross-origin");
    expect(byKey.get("permissions-policy")).toBe(
      "camera=(), microphone=(), geolocation=()",
    );
    expect(byKey.has("x-powered-by")).toBe(false);

    const corsHeaders = [...byKey.keys()].filter((key) =>
      key.startsWith("access-control-"),
    );
    expect(corsHeaders).toEqual([]);
  });
});
