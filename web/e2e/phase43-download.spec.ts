import { expect, test, type Page } from "@playwright/test";

const DOWNLOAD_URL =
  "https://github.com/menitinviralsi-sys/formyjob/releases/latest/download/FormyJob.apk";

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

test.describe("Phase 4.3 Android APK download", () => {
  test("homepage exposes the permanent APK download link and pending status", async ({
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

    const downloadLink = page.getByRole("link", {
      name: "Download APK Terbaru",
    });
    await expect(downloadLink).toBeVisible();
    await expect(downloadLink).toHaveAttribute("href", DOWNLOAD_URL);

    const infoLink = page.getByRole("link", { name: "Informasi unduhan" });
    await expect(infoLink).toBeVisible();
    await expect(infoLink).toHaveAttribute("href", "/download");

    await expect(
      page.getByText("menunggu release pertama", { exact: false }).first(),
    ).toBeVisible();
    await expect(page.getByRole("link", { name: "Masuk" })).toHaveAttribute(
      "href",
      "/login",
    );
    await expect(page.getByRole("link", { name: "Daftar" })).toHaveAttribute(
      "href",
      "/register",
    );

    await assertNoHorizontalOverflow(page);
    expect(runtime.consoleErrors).toEqual([]);
    expect(runtime.failedRequests).toEqual([]);
  });

  test("/download renders required Android APK information and real download links", async ({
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
      page.getByText(/buka URL GitHub Releases dan mengunduh berkas/i),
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
      page.getByText("Publikasi APK release menunggu release pertama", {
        exact: true,
      }),
    ).toBeVisible();
    await expect(
      page.getByText("Menunggu release pertama", { exact: true }).first(),
    ).toBeVisible();
    await expect(
      page.getByText(
        /APK release yang ditandatangani belum diterbitkan saat ini/i,
      ),
    ).toBeVisible();
    await expect(
      page.getByText(
        /Nomor versi, ukuran, dan tanggal rilis tidak ditampilkan/i,
      ),
    ).toBeVisible();

    const downloadLinks = page.getByRole("link", {
      name: "Download APK Terbaru",
    });
    const linkCount = await downloadLinks.count();
    expect(linkCount).toBeGreaterThanOrEqual(2);
    for (let index = 0; index < linkCount; index += 1) {
      await expect(downloadLinks.nth(index)).toHaveAttribute(
        "href",
        DOWNLOAD_URL,
      );
    }

    const permanentUrlLink = page.getByRole("link", { name: DOWNLOAD_URL });
    await expect(permanentUrlLink).toBeVisible();
    await expect(permanentUrlLink).toHaveAttribute("href", DOWNLOAD_URL);

    await expect(
      page.getByText(/tidak memerlukan akun atau login FormyJob/i),
    ).toBeVisible();

    await assertNoHorizontalOverflow(page);
    expect(runtime.consoleErrors).toEqual([]);
    expect(runtime.failedRequests).toEqual([]);
  });
});
