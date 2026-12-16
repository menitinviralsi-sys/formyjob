import { afterEach, describe, expect, it, vi } from "vitest";

import { PRODUCTION_APP_URL, resolvePublicAppUrl } from "./public";

describe("resolvePublicAppUrl", () => {
  it("falls back to the canonical production origin when unset or localhost in production", () => {
    expect(resolvePublicAppUrl(undefined, "production")).toBe(
      PRODUCTION_APP_URL,
    );
    expect(resolvePublicAppUrl("   ", "production")).toBe(PRODUCTION_APP_URL);
    expect(resolvePublicAppUrl("http://localhost:3000", "production")).toBe(
      PRODUCTION_APP_URL,
    );
    expect(resolvePublicAppUrl("http://localhost:3000/", "production")).toBe(
      PRODUCTION_APP_URL,
    );
  });

  it.each([
    "http://127.0.0.1:3000",
    "http://127.0.0.2:3000",
    "http://[::1]:3000",
    "http://0.0.0.0:3000",
    "http://localhost.localdomain:3000",
    "http://app.localhost:3000",
    "http://formyjob.my.id",
    "not-a-url",
    "ftp://formyjob.my.id",
    "https://user:pass@formyjob.my.id",
  ])(
    "never lets unsafe production value %s reach metadata",
    (rawValue) => {
      expect(resolvePublicAppUrl(rawValue, "production")).toBe(
        PRODUCTION_APP_URL,
      );
    },
  );

  it("accepts an explicitly configured HTTPS production origin", () => {
    expect(
      resolvePublicAppUrl("https://staging.formyjob.my.id/some-path", "production"),
    ).toBe("https://staging.formyjob.my.id");
  });

  it("keeps localhost defaults for non-production environments", () => {
    expect(resolvePublicAppUrl(undefined, "development")).toBe(
      "http://localhost:3000",
    );
    expect(resolvePublicAppUrl("http://localhost:3000", "development")).toBe(
      "http://localhost:3000",
    );
    expect(resolvePublicAppUrl("http://127.0.0.1:3010/", "test")).toBe(
      "http://127.0.0.1:3010",
    );
  });

  it("rejects an invalid explicit URL outside production", () => {
    expect(() =>
      resolvePublicAppUrl("http://user:pass@localhost:3000", "development"),
    ).toThrow(/NEXT_PUBLIC_APP_URL/);
  });
});

describe("publicEnv production resolution", () => {
  afterEach(() => {
    vi.unstubAllEnvs();
    vi.resetModules();
  });

  it("ignores a localhost NEXT_PUBLIC_APP_URL when NODE_ENV is production", async () => {
    vi.stubEnv("NODE_ENV", "production");
    vi.stubEnv("NEXT_PUBLIC_APP_URL", "http://localhost:3000");
    vi.resetModules();

    const { publicEnv } = await import("./public");

    expect(publicEnv.NEXT_PUBLIC_APP_URL).toBe(PRODUCTION_APP_URL);
  });

  it("uses the production canonical origin when NEXT_PUBLIC_APP_URL is missing", async () => {
    vi.stubEnv("NODE_ENV", "production");
    vi.stubEnv("NEXT_PUBLIC_APP_URL", "");
    vi.resetModules();

    const { publicEnv } = await import("./public");

    expect(publicEnv.NEXT_PUBLIC_APP_URL).toBe(PRODUCTION_APP_URL);
  });
});
