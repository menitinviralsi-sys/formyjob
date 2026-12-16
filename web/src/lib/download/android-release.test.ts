import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import {
  ANDROID_RELEASE_METADATA_TIMEOUT_MS,
  buildAndroidReleaseDownloadUrl,
  getActiveAndroidRelease,
  readAndroidReleaseSupabaseConfig,
} from "./android-release";

const SUPABASE_URL = "https://project-ref.supabase.co";
const ANON_KEY = "sb_publishable_test_key";
const NOW = new Date("2026-12-16T12:00:00.000Z");
const ENV = {
  SUPABASE_URL: `${SUPABASE_URL}/`,
  SUPABASE_ANON_KEY: ANON_KEY,
} as const;

const ACTIVE_ROW = {
  id: "00000000-0000-4000-8000-000000000001",
  platform: "android",
  version_code: 1,
  version_name: "1.0",
  file_path: "releases/1.0/FormyJob.apk",
  file_size: 25_165_824,
  sha256: "a".repeat(64),
  min_sdk: 24,
  release_notes: "Rilis pertama FormyJob untuk Android.",
  is_active: true,
  published_at: "2026-12-16T10:00:00+00:00",
  created_at: "2026-12-16T10:00:00+00:00",
} as const;

function encodeJwtPart(value: unknown): string {
  return Buffer.from(JSON.stringify(value)).toString("base64url");
}

function createFetchMock(
  handler: (url: string, init?: RequestInit) => Promise<Response> | Response,
) {
  const calls: Array<{ url: string; init?: RequestInit }> = [];
  const fetchImpl = (async (input: RequestInfo | URL, init?: RequestInit) => {
    const url = String(input);
    calls.push({ url, init });
    return handler(url, init);
  }) as typeof fetch;
  return { fetchImpl, calls };
}

function jsonResponse(body: unknown, status = 200): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "content-type": "application/json" },
  });
}

describe("readAndroidReleaseSupabaseConfig", () => {
  it("returns not-configured when both Supabase variables are absent or blank", () => {
    expect(readAndroidReleaseSupabaseConfig({})).toEqual({
      status: "not-configured",
    });
    expect(
      readAndroidReleaseSupabaseConfig({
        SUPABASE_URL: "   ",
        SUPABASE_ANON_KEY: "",
      }),
    ).toEqual({ status: "not-configured" });
  });

  it("accepts an HTTPS project URL and anon/publishable key", () => {
    expect(readAndroidReleaseSupabaseConfig(ENV)).toEqual({
      status: "configured",
      config: { supabaseUrl: SUPABASE_URL, anonKey: ANON_KEY },
    });

    const anonJwt = [
      encodeJwtPart({ alg: "HS256", typ: "JWT" }),
      encodeJwtPart({ role: "anon" }),
      "signature",
    ].join(".");
    expect(
      readAndroidReleaseSupabaseConfig({
        SUPABASE_URL,
        SUPABASE_ANON_KEY: anonJwt,
      }),
    ).toEqual({
      status: "configured",
      config: { supabaseUrl: SUPABASE_URL, anonKey: anonJwt },
    });
  });

  it.each([
    "not-a-url",
    "http://project-ref.supabase.co",
    "https://user:super-secret@project-ref.supabase.co",
    "https://project-ref.supabase.co/rest/v1",
    "https://project-ref.supabase.co/?key=super-secret",
    "https://project-ref.supabase.co/#fragment",
  ])("rejects invalid SUPABASE_URL without echoing it: %s", (value) => {
    const result = readAndroidReleaseSupabaseConfig({
      SUPABASE_URL: value,
      SUPABASE_ANON_KEY: ANON_KEY,
    });
    expect(result).toEqual({ status: "invalid" });
    expect(JSON.stringify(result)).not.toContain("super-secret");
  });

  it("rejects partial configuration and service-role-like keys", () => {
    expect(
      readAndroidReleaseSupabaseConfig({ SUPABASE_URL }),
    ).toEqual({ status: "invalid" });
    expect(
      readAndroidReleaseSupabaseConfig({ SUPABASE_ANON_KEY: ANON_KEY }),
    ).toEqual({ status: "invalid" });

    const serviceJwt = [
      encodeJwtPart({ alg: "HS256", typ: "JWT" }),
      encodeJwtPart({ role: "service_role" }),
      "signature",
    ].join(".");

    for (const invalidKey of [
      "sb_secret_super-secret",
      serviceJwt,
      "key with spaces",
      "line\nbreak",
    ]) {
      const result = readAndroidReleaseSupabaseConfig({
        SUPABASE_URL,
        SUPABASE_ANON_KEY: invalidKey,
      });
      expect(result).toEqual({ status: "invalid" });
      expect(JSON.stringify(result)).not.toContain("super-secret");
    }
  });
});

describe("buildAndroidReleaseDownloadUrl", () => {
  it("builds the public Supabase Storage object URL for a validated path", () => {
    expect(
      buildAndroidReleaseDownloadUrl(
        SUPABASE_URL,
        "releases/1.0/FormyJob.apk",
      ),
    ).toBe(
      "https://project-ref.supabase.co/storage/v1/object/public/android-releases/releases/1.0/FormyJob.apk",
    );
  });

  it.each([
    "releases/../1.0/FormyJob.apk",
    "/releases/1.0/FormyJob.apk",
    "releases/1.0/FormyJob.apk?download=1",
    "releases/1.0/FormyJob.apk#fragment",
    "releases/1.0/FormyJob.zip",
  ])("rejects an unsafe file path: %s", (filePath) => {
    expect(() =>
      buildAndroidReleaseDownloadUrl(SUPABASE_URL, filePath),
    ).toThrow(/file path/i);
  });

  it.each([
    "http://project-ref.supabase.co",
    "https://user:pass@project-ref.supabase.co",
    "https://project-ref.supabase.co/rest/v1",
  ])("rejects an unsafe Supabase base URL: %s", (baseUrl) => {
    expect(() =>
      buildAndroidReleaseDownloadUrl(baseUrl, "releases/1.0/FormyJob.apk"),
    ).toThrow();
  });
});

describe("getActiveAndroidRelease", () => {
  beforeEach(() => {
    vi.spyOn(console, "warn").mockImplementation(() => {});
  });

  afterEach(() => {
    vi.restoreAllMocks();
  });

  it("returns the active published release and its Supabase Storage download URL", async () => {
    const { fetchImpl, calls } = createFetchMock(() =>
      jsonResponse([ACTIVE_ROW]),
    );

    const result = await getActiveAndroidRelease({
      env: ENV,
      fetchImpl,
      now: NOW,
    });

    expect(result).toEqual({
      status: "available",
      release: {
        versionCode: 1,
        versionName: "1.0",
        filePath: "releases/1.0/FormyJob.apk",
        fileName: "FormyJob.apk",
        fileSize: 25_165_824,
        sha256: "a".repeat(64),
        minSdk: 24,
        releaseNotes: "Rilis pertama FormyJob untuk Android.",
        publishedAt: "2026-12-16T10:00:00+00:00",
        downloadUrl:
          "https://project-ref.supabase.co/storage/v1/object/public/android-releases/releases/1.0/FormyJob.apk",
      },
    });

    expect(calls).toHaveLength(1);
    const requestUrl = new URL(calls[0].url);
    expect(requestUrl.origin).toBe(SUPABASE_URL);
    expect(requestUrl.pathname).toBe("/rest/v1/app_releases");
    expect(requestUrl.searchParams.get("select")).toBe(
      "id,platform,version_code,version_name,file_path,file_size,sha256,min_sdk,release_notes,is_active,published_at,created_at",
    );
    expect(requestUrl.searchParams.get("platform")).toBe("eq.android");
    expect(requestUrl.searchParams.get("is_active")).toBe("eq.true");
    expect(requestUrl.searchParams.get("published_at")).toBe(
      `lte.${NOW.toISOString()}`,
    );
    expect(requestUrl.searchParams.get("order")).toBe(
      "published_at.desc,created_at.desc,version_code.desc",
    );
    expect(requestUrl.searchParams.get("limit")).toBe("1");

    const init = calls[0].init;
    expect(init?.method).toBe("GET");
    expect(init?.cache).toBe("no-store");
    expect(init?.redirect).toBe("error");
    expect(init?.signal).toBeInstanceOf(AbortSignal);
    expect(init?.headers).toMatchObject({
      Accept: "application/json",
      apikey: ANON_KEY,
      Authorization: `Bearer ${ANON_KEY}`,
    });
    expect(ANDROID_RELEASE_METADATA_TIMEOUT_MS).toBeGreaterThan(0);
  });

  it("returns unavailable/no-active-release when Supabase returns an empty list", async () => {
    const { fetchImpl } = createFetchMock(() => jsonResponse([]));

    await expect(
      getActiveAndroidRelease({ env: ENV, fetchImpl, now: NOW }),
    ).resolves.toEqual({
      status: "unavailable",
      reason: "no-active-release",
    });
  });

  it("returns unavailable/not-configured without fetching when env is absent", async () => {
    const { fetchImpl, calls } = createFetchMock(() => jsonResponse([]));

    await expect(
      getActiveAndroidRelease({ env: {}, fetchImpl, now: NOW }),
    ).resolves.toEqual({
      status: "unavailable",
      reason: "not-configured",
    });
    expect(calls).toHaveLength(0);
  });

  it("returns error when metadata fetching fails at the network or HTTP layer", async () => {
    const networkFailure = createFetchMock(() => {
      throw new Error(`connect ECONNREFUSED ${ANON_KEY}`);
    });
    await expect(
      getActiveAndroidRelease({
        env: ENV,
        fetchImpl: networkFailure.fetchImpl,
        now: NOW,
      }),
    ).resolves.toEqual({ status: "error" });

    const serverFailure = createFetchMock(() => jsonResponse({ error: "boom" }, 500));
    await expect(
      getActiveAndroidRelease({
        env: ENV,
        fetchImpl: serverFailure.fetchImpl,
        now: NOW,
      }),
    ).resolves.toEqual({ status: "error" });

    const invalidJson = createFetchMock(
      () => new Response("not-json", { status: 200 }),
    );
    await expect(
      getActiveAndroidRelease({
        env: ENV,
        fetchImpl: invalidJson.fetchImpl,
        now: NOW,
      }),
    ).resolves.toEqual({ status: "error" });
  });

  it("returns error without echoing secrets when configuration is invalid", async () => {
    const { fetchImpl, calls } = createFetchMock(() => jsonResponse([]));

    await expect(
      getActiveAndroidRelease({
        env: {
          SUPABASE_URL: "http://project-ref.supabase.co",
          SUPABASE_ANON_KEY: "super-secret-key",
        },
        fetchImpl,
        now: NOW,
      }),
    ).resolves.toEqual({ status: "error" });
    expect(calls).toHaveLength(0);

    const warnings = vi.mocked(console.warn).mock.calls.flat().join(" ");
    expect(warnings).not.toContain("super-secret-key");
    expect(warnings).not.toContain("project-ref");
  });

  it.each([
    ["uppercase sha256", { ...ACTIVE_ROW, sha256: "A".repeat(64) }],
    ["short sha256", { ...ACTIVE_ROW, sha256: "abc123" }],
    ["zero file size", { ...ACTIVE_ROW, file_size: 0 }],
    ["negative file size", { ...ACTIVE_ROW, file_size: -1024 }],
    ["fractional file size", { ...ACTIVE_ROW, file_size: 1024.5 }],
    ["oversized file", { ...ACTIVE_ROW, file_size: 2 * 1024 ** 3 }],
    ["traversal path", { ...ACTIVE_ROW, file_path: "releases/../1.0/FormyJob.apk" }],
    ["absolute path", { ...ACTIVE_ROW, file_path: "/releases/1.0/FormyJob.apk" }],
    ["non-https url in path", { ...ACTIVE_ROW, file_path: "https://evil.test/FormyJob.apk" }],
    ["inactive status", { ...ACTIVE_ROW, is_active: false }],
    ["wrong platform", { ...ACTIVE_ROW, platform: "ios" }],
    ["unsafe min sdk", { ...ACTIVE_ROW, min_sdk: 0 }],
    ["empty version name", { ...ACTIVE_ROW, version_name: "   " }],
    ["future published_at", { ...ACTIVE_ROW, published_at: "2026-12-16T12:00:01+00:00" }],
    ["invalid uuid", { ...ACTIVE_ROW, id: "not-a-uuid" }],
  ])("returns error for invalid metadata: %s", async (_label, row) => {
    const { fetchImpl } = createFetchMock(() => jsonResponse([row]));

    await expect(
      getActiveAndroidRelease({ env: ENV, fetchImpl, now: NOW }),
    ).resolves.toEqual({ status: "error" });
  });

  it("returns error for duplicated active rows or non-array payloads", async () => {
    const duplicated = createFetchMock(() =>
      jsonResponse([
        ACTIVE_ROW,
        {
          ...ACTIVE_ROW,
          id: "00000000-0000-4000-8000-000000000002",
        },
      ]),
    );
    await expect(
      getActiveAndroidRelease({
        env: ENV,
        fetchImpl: duplicated.fetchImpl,
        now: NOW,
      }),
    ).resolves.toEqual({ status: "error" });

    const objectPayload = createFetchMock(() => jsonResponse(ACTIVE_ROW));
    await expect(
      getActiveAndroidRelease({
        env: ENV,
        fetchImpl: objectPayload.fetchImpl,
        now: NOW,
      }),
    ).resolves.toEqual({ status: "error" });
  });
});
