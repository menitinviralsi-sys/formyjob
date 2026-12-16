import { expect, test, type Page } from "@playwright/test";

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

async function assertNoHorizontalOverflow(page: Page) {
  const dimensions = await page.evaluate(() => ({
    scrollWidth: document.documentElement.scrollWidth,
    clientWidth: document.documentElement.clientWidth,
  }));
  expect(dimensions.scrollWidth).toBeLessThanOrEqual(dimensions.clientWidth);
}

test.describe("Android APK download through Supabase release metadata", () => {
  test("homepage exposes the unavailable release state without fake download links", async ({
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

    const downloadControl = page.getByRole("button", {
      name: "Download APK Terbaru",
    });
    await expect(downloadControl).toBeVisible();
    await expect(downloadControl).toBeDisabled();

    const infoLink = page.getByRole("link", { name: "Informasi unduhan" });
    await expect(infoLink).toBeVisible();
    await expect(infoLink).toHaveAttribute("href", "/download");

    await expect(
      page.getByText("Status rilis Android: Belum tersedia", { exact: false }).first(),
    ).toBeVisible();
    await expect(page.getByRole("link", { name: "Masuk" })).toHaveAttribute(
      "href",
      "/login",
    );
    await expect(page.getByRole("link", { name: "Daftar" })).toHaveAttribute(
      "href",
      "/register",
    );

    const html = await page.content();
    expect(html).not.toMatch(/github\.com\/menitinviralsi-sys\/formyjob/i);
    expect(html).not.toMatch(/GitHub Releases/i);

    await assertNoHorizontalOverflow(page);
    expect(runtime.consoleErrors).toEqual([]);
    expect(runtime.failedRequests).toEqual([]);
  });

  test("/download shows the unavailable release state, metadata fields, and disabled download actions", async ({
    page,
  }) => {
    const runtime = attachRuntimeChecks(page);

    await page.goto("/download");
    await page.waitForLoadState("networkidle");

    await expect(
      page.getByRole("heading", {
        level: 1,
        name: "Download APK FormyJob Terbaru",
      }),
    ).toBeVisible();

    await expect(
      page.getByRole("heading", { level: 2, name: "Informasi rilis Android" }),
    ).toBeVisible();
    for (const label of [
      "Status ketersediaan",
      "Versi",
      "Ukuran file",
      "Tanggal rilis",
    ]) {
      await expect(page.getByText(label, { exact: true })).toBeVisible();
    }

    await expect(page.getByText("Nama aplikasi", { exact: true })).toBeVisible();
    await expect(page.getByText("Platform", { exact: true })).toBeVisible();
    await expect(page.getByText("Format", { exact: true })).toBeVisible();
    await expect(
      page.getByText("Persyaratan minimum", { exact: true }),
    ).toBeVisible();
    await expect(
      page.getByText("Android 7.0 (API level 24)", { exact: true }),
    ).toBeVisible();

    await expect(
      page.getByRole("heading", { level: 2, name: "Cara instalasi" }),
    ).toBeVisible();
    await expect(
      page.getByText(/setelah rilis aktif tersedia untuk mengunduh berkas APK/i),
    ).toBeVisible();

    await expect(
      page.getByText("Peringatan izin instalasi dari sumber ini", {
        exact: true,
      }),
    ).toBeVisible();
    await expect(
      page.getByText(/Android mungkin meminta izin untuk menginstal aplikasi dari sumber ini/i),
    ).toBeVisible();

    await expect(
      page.getByText("Rilis APK belum tersedia", { exact: true }),
    ).toBeVisible();
    await expect(
      page.getByText("Belum tersedia", { exact: true }).first(),
    ).toBeVisible();
    await expect(
      page.getByText(/Belum tersedia rilis APK aktif untuk diunduh saat ini/i),
    ).toBeVisible();
    await expect(
      page
        .getByText(/Nomor versi, ukuran, dan tanggal rilis tidak ditampilkan/i)
        .first(),
    ).toBeVisible();

    const downloadButtons = page.getByRole("button", {
      name: "Download APK Terbaru",
    });
    const buttonCount = await downloadButtons.count();
    expect(buttonCount).toBeGreaterThanOrEqual(2);
    for (let index = 0; index < buttonCount; index += 1) {
      await expect(downloadButtons.nth(index)).toBeDisabled();
    }

    const downloadLinks = page.getByRole("link", {
      name: "Download APK Terbaru",
    });
    await expect(downloadLinks).toHaveCount(0);

    await expect(
      page.getByText(/tidak memerlukan akun atau login FormyJob/i),
    ).toBeVisible();

    const html = await page.content();
    expect(html).not.toMatch(/github\.com\/menitinviralsi-sys\/formyjob/i);
    expect(html).not.toMatch(/GitHub Releases/i);
    expect(html).not.toMatch(/\/storage\/v1\/object\/public\/android-releases\//i);

    await assertNoHorizontalOverflow(page);
    expect(runtime.consoleErrors).toEqual([]);
    expect(runtime.failedRequests).toEqual([]);
  });
});
