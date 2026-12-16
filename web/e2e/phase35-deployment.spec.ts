import { expect, test, type Page } from "@playwright/test";

const brandAssets = [
  "/brand/apple-touch-icon.png",
  "/brand/favicon.ico",
  "/brand/favicon.svg",
  "/brand/formyjob-horizontal-dark.png",
  "/brand/formyjob-horizontal-dark.svg",
  "/brand/formyjob-horizontal-light.png",
  "/brand/formyjob-horizontal-light.svg",
  "/brand/formyjob-symbol-dark.svg",
  "/brand/formyjob-symbol.png",
  "/brand/formyjob-symbol.svg",
  "/brand/icon-192.png",
  "/brand/icon-512.png",
  "/brand/og-image.png",
] as const;

function attachRuntimeChecks(page: Page) {
  const consoleErrors: string[] = [];
  const failedRequests: string[] = [];

  page.on("console", (message) => {
    if (message.type() === "error") {
      consoleErrors.push(message.text());
    }
  });
  page.on("requestfailed", (request) => {
    const failure = request.failure();
    if (failure?.errorText !== "net::ERR_ABORTED") {
      failedRequests.push(
        `${request.method()} ${request.url()} ${failure?.errorText ?? "failed"}`,
      );
    }
  });
  page.on("response", (response) => {
    if (response.status() >= 400) {
      failedRequests.push(`${response.status()} ${response.url()}`);
    }
  });

  return { consoleErrors, failedRequests };
}

async function assertNoOverflow(page: Page) {
  const dimensions = await page.evaluate(() => ({
    scrollWidth: document.documentElement.scrollWidth,
    clientWidth: document.documentElement.clientWidth,
  }));
  expect(dimensions.scrollWidth).toBeLessThanOrEqual(dimensions.clientWidth);
}

test.describe("Phase 3.5 deployment readiness", () => {
  test("renders landing and auth pages in PREVIEW without runtime errors", async ({
    page,
  }) => {
    const runtime = attachRuntimeChecks(page);

    await page.goto("/");
    await expect(
      page.getByRole("heading", {
        level: 1,
        name: "Atur pekerjaan. Jaga tindak lanjut.",
      }),
    ).toBeVisible();
    await expect(page.getByText("PREVIEW", { exact: true }).first()).toBeVisible();
    await expect(
      page.getByText("tidak ada data yang dikirim atau disimpan ke server", {
        exact: false,
      }),
    ).toBeVisible();
    await assertNoOverflow(page);

    await page.goto("/login");
    await expect(
      page.getByRole("heading", { level: 1, name: "Masuk ke FormyJob" }),
    ).toBeVisible();
    await expect(page.getByText("PREVIEW", { exact: true }).first()).toBeVisible();
    await expect(page.getByText("Belum aktif", { exact: true })).toBeVisible();
    await assertNoOverflow(page);

    await page.goto("/register");
    await expect(
      page.getByRole("heading", { level: 1, name: "Buat akun FormyJob" }),
    ).toBeVisible();
    await expect(page.getByText("PREVIEW", { exact: true }).first()).toBeVisible();
    await expect(page.getByText("Belum aktif", { exact: true })).toBeVisible();
    await assertNoOverflow(page);

    expect(runtime.consoleErrors).toEqual([]);
    expect(runtime.failedRequests).toEqual([]);
  });

  test("serves branding assets and security headers", async ({ request }) => {
    const home = await request.get("/");
    expect(home.status()).toBe(200);
    const headers = home.headers();
    expect(headers["x-content-type-options"]).toBe("nosniff");
    expect(headers["x-frame-options"]).toBe("DENY");
    expect(headers["referrer-policy"]).toBe("strict-origin-when-cross-origin");
    expect(headers["permissions-policy"]).toBe(
      "camera=(), microphone=(), geolocation=()",
    );
    expect(headers["x-powered-by"]).toBeUndefined();

    const html = await home.text();
    expect(html).toContain("/brand/favicon.svg");
    expect(html).toContain("/brand/og-image.png");

    for (const asset of brandAssets) {
      const response = await request.get(asset);
      expect(response.status(), asset).toBe(200);
      const contentType = response.headers()["content-type"] ?? "";
      expect(contentType, asset).toMatch(/^image\//);
      expect((await response.body()).byteLength, asset).toBeGreaterThan(0);
    }
  });
});
