import { expect, test, type Page, type TestInfo } from "@playwright/test";

const workspaceId = "11111111-1111-1111-1111-111111111111";
const workspacePrefix = `/w/${workspaceId}`;

const routes = [
  { path: "/workspaces", heading: "Pilih workspace" },
  { path: `${workspacePrefix}/dashboard`, heading: "Dashboard" },
  { path: `${workspacePrefix}/matters`, heading: "Pekerjaan" },
  { path: `${workspacePrefix}/matters/new`, heading: "Buat pekerjaan preview" },
  {
    path: `${workspacePrefix}/matters/matter-creative-launch`,
    heading: "Peluncuran kampanye kreatif",
  },
  { path: `${workspacePrefix}/tasks`, heading: "Tugas" },
  { path: `${workspacePrefix}/tasks/new`, heading: "Buat tugas preview" },
  {
    path: `${workspacePrefix}/tasks/task-final-artwork`,
    heading: "Finalisasi artwork kampanye",
  },
  { path: `${workspacePrefix}/follow-ups`, heading: "Tindak lanjut" },
  {
    path: `${workspacePrefix}/follow-ups/followup-client-feedback`,
    heading: "Minta konfirmasi feedback klien",
  },
  { path: `${workspacePrefix}/members`, heading: "Anggota workspace" },
  { path: `${workspacePrefix}/profile`, heading: "Profil" },
  { path: `${workspacePrefix}/settings`, heading: "Pengaturan" },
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

async function assertNoTableOverflow(page: Page) {
  const table = page.locator("table").first();
  await table.waitFor();
  const dimensions = await table.evaluate((element) => ({
    scrollWidth: element.parentElement?.scrollWidth ?? 0,
    clientWidth: element.parentElement?.clientWidth ?? 0,
  }));
  expect(dimensions.scrollWidth).toBeLessThanOrEqual(dimensions.clientWidth);
}

async function captureScreenshot(
  page: Page,
  testInfo: TestInfo,
  name: string,
) {
  await page.screenshot({
    path: testInfo.outputPath(`${name}.png`),
    fullPage: true,
  });
}

test.describe("Phase 3.3 browser QA", () => {
  test("renders every route without overflow or runtime errors", async ({
    page,
    isMobile,
  }, testInfo) => {
    const runtime = attachRuntimeChecks(page);

    for (const route of routes) {
      await page.goto(route.path);
      await expect(
        page.getByRole("heading", { level: 1, name: route.heading }),
      ).toBeVisible();
      await expect(page.getByText("PREVIEW", { exact: true }).first()).toBeVisible();
      await assertNoOverflow(page);
      await captureScreenshot(
        page,
        testInfo,
        `${isMobile ? "mobile" : "desktop"}-${route.path
          .replace(/\W+/g, "-")
          .replace(/^-|-$/g, "")}`,
      );
    }

    await captureScreenshot(
      page,
      testInfo,
      isMobile ? "mobile-settings" : "desktop-settings",
    );
    expect(runtime.consoleErrors).toEqual([]);
    expect(runtime.failedRequests).toEqual([]);
  });

  test("navigates workspace switcher and sidebar/drawer", async ({
    page,
    isMobile,
  }, testInfo) => {
    await page.goto("/workspaces");
    await page.getByRole("link", { name: "Buka workspace" }).first().click();
    await expect(page).toHaveURL(`${workspacePrefix}/dashboard`);

    if (isMobile) {
      await page.getByRole("button", { name: "Buka navigasi" }).click();
      await captureScreenshot(page, testInfo, "mobile-drawer");
      await page
        .getByRole("link", { name: "Pekerjaan", exact: true })
        .click();
    } else {
      await page
        .getByRole("link", { name: "Pekerjaan", exact: true })
        .click();
    }

    await expect(page).toHaveURL(`${workspacePrefix}/matters`);
    await expect(
      page.getByRole("heading", { level: 1, name: "Pekerjaan" }),
    ).toBeVisible();
  });

  test("searches Matter, Task, and Follow-up lists", async ({ page }) => {
    await page.goto(`${workspacePrefix}/matters`);
    await assertNoTableOverflow(page);
    await page.getByPlaceholder("Cari pekerjaan preview").fill("kampanye");
    await expect(page.getByText("Peluncuran kampanye kreatif")).toBeVisible();
    await page.getByPlaceholder("Cari pekerjaan preview").fill("tidak ada");
    await expect(page.getByText("Belum ada pekerjaan preview")).toBeVisible();

    await page.goto(`${workspacePrefix}/tasks`);
    await assertNoTableOverflow(page);
    await page.getByPlaceholder("Cari tugas preview").fill("artwork");
    await expect(page.getByText("Finalisasi artwork kampanye")).toBeVisible();
    await page.getByPlaceholder("Cari tugas preview").fill("tidak ada");
    await expect(page.getByText("Belum ada tugas preview")).toBeVisible();

    await page.goto(`${workspacePrefix}/follow-ups`);
    await assertNoTableOverflow(page);
    await page.getByPlaceholder("Cari tindak lanjut preview").fill("feedback");
    await expect(page.getByText("Minta konfirmasi feedback klien")).toBeVisible();
    await page.getByPlaceholder("Cari tindak lanjut preview").fill("tidak ada");
    await expect(
      page.getByText("Belum ada tindak lanjut preview"),
    ).toBeVisible();
  });

  test("submits preview forms and keeps preview claims explicit", async ({
    page,
  }) => {
    await page.goto(`${workspacePrefix}/matters/new`);
    await page.getByLabel("Nama pekerjaan").fill("Pekerjaan QA");
    await page.getByLabel("Klien").fill("Klien QA");
    await page.getByLabel("Tenggat").fill("31 Des 2026");
    await page.getByLabel("Ringkasan").fill("Ringkasan QA preview");
    await page.getByRole("button", { name: "Pratinjau pekerjaan" }).click();
    await expect(
      page.getByText("Pratinjau saja — data tidak dikirim atau disimpan ke backend."),
    ).toBeVisible();

    await page.goto(`${workspacePrefix}/tasks/new`);
    await page.getByLabel("Nama tugas").fill("Tugas QA");
    await page.getByLabel("Pemilik").fill("QA");
    await page.getByLabel("Tenggat").fill("31 Des 2026");
    await page.getByLabel("Deskripsi").fill("Deskripsi QA preview");
    await page.getByRole("button", { name: "Pratinjau tugas" }).click();
    await expect(
      page.getByText("Pratinjau saja — data tidak dikirim atau disimpan ke backend."),
    ).toBeVisible();
  });

  test("opens detail links, breadcrumb, and unknown states", async ({
    page,
  }) => {
    await page.goto(`${workspacePrefix}/matters`);
    await page.getByRole("link", { name: "Peluncuran kampanye kreatif" }).click();
    await expect(page).toHaveURL(
      `${workspacePrefix}/matters/matter-creative-launch`,
    );
    await expect(page.getByRole("heading", { level: 1 })).toHaveText(
      "Peluncuran kampanye kreatif",
    );
    await expect(
      page
        .getByRole("navigation", { name: "Breadcrumb" })
        .getByText("Pekerjaan", { exact: true }),
    ).toBeVisible();

    await page.goto(`${workspacePrefix}/matters/unknown`);
    await expect(
      page.getByRole("heading", {
        level: 2,
        name: "Konten preview tidak ditemukan",
      }),
    ).toBeVisible();

    await page.goto("/w/unknown-workspace/dashboard");
    await expect(
      page.getByRole("heading", {
        level: 2,
        name: "Konten preview tidak ditemukan",
      }),
    ).toBeVisible();
  });

  test("keeps login/register explicitly non-authenticating", async ({
    page,
  }) => {
    await page.goto("/login");
    await expect(page.getByText("Belum aktif")).toBeVisible();
    await expect(
      page.getByText("Autentikasi belum diaktifkan", { exact: false }),
    ).toBeVisible();

    await page.goto("/register");
    await expect(page.getByText("Belum aktif")).toBeVisible();
    await expect(
      page.getByText("Registrasi belum diaktifkan", { exact: false }),
    ).toBeVisible();
  });
});
