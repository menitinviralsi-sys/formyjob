import { expect, test } from "@playwright/test";

const PRODUCTION_ORIGIN = "https://formyjob.my.id";

type Attributes = Record<string, string>;

function parseAttributes(tag: string): Attributes {
  const attributes: Attributes = {};
  for (const match of tag.matchAll(/([a-zA-Z_:][-a-zA-Z0-9_:.]*)="([^"]*)"/g)) {
    attributes[match[1].toLowerCase()] = match[2];
  }
  return attributes;
}

function htmlTags(html: string, tagName: "meta" | "link"): Attributes[] {
  return [...html.matchAll(new RegExp(`<${tagName}\\b[^>]*>`, "gi"))].map(
    (match) => parseAttributes(match[0]),
  );
}

function metaContent(
  html: string,
  key: string,
  attribute: "name" | "property" = "name",
): string | undefined {
  return htmlTags(html, "meta").find((tag) => tag[attribute] === key)?.content;
}

function canonicalHref(html: string): string | undefined {
  return htmlTags(html, "link").find((tag) => tag.rel === "canonical")?.href;
}

function iconHrefs(html: string): string[] {
  return htmlTags(html, "link")
    .filter((tag) => tag.rel?.split(/\s+/).includes("icon"))
    .map((tag) => tag.href ?? "");
}

const pages = [
  { path: "/", canonicalPath: "/" },
  { path: "/download", canonicalPath: "/download" },
  { path: "/login", canonicalPath: "/login" },
  { path: "/register", canonicalPath: "/register" },
  { path: "/workspaces", canonicalPath: "/workspaces" },
] as const;

test.describe("Phase 4.1A production hardening", () => {
  for (const { path, canonicalPath } of pages) {
    test(`${path} metadata is production-safe and never uses localhost`, async ({
      request,
    }) => {
      const response = await request.get(path);
      expect(response.status()).toBe(200);

      const html = await response.text();
      expect(html).not.toContain("http://localhost");
      expect(html).not.toContain("http://127.0.0.1");

      const title = html.match(/<title>([^<]*)<\/title>/i)?.[1] ?? "";
      expect(title.trim().length).toBeGreaterThan(0);
      expect(title).not.toMatch(/localhost|127\.0\.0\.1/i);

      const description = metaContent(html, "description");
      expect(description).toBeTruthy();
      expect(description).not.toMatch(/localhost|127\.0\.0\.1/i);

      const applicationName = metaContent(html, "application-name");
      expect(applicationName).toBe("FormyJob");

      const ogTitle = metaContent(html, "og:title", "property");
      const ogDescription = metaContent(html, "og:description", "property");
      expect(ogTitle).toBeTruthy();
      expect(ogDescription).toBeTruthy();
      expect(ogTitle).not.toMatch(/localhost|127\.0\.0\.1/i);
      expect(ogDescription).not.toMatch(/localhost|127\.0\.0\.1/i);

      const expectedOgImage = `${PRODUCTION_ORIGIN}/brand/og-image.png`;
      expect(metaContent(html, "og:image", "property")).toBe(expectedOgImage);
      expect(metaContent(html, "twitter:image")).toBe(expectedOgImage);

      const canonical = canonicalHref(html);
      expect(canonical).toBeTruthy();
      expect(canonical).not.toMatch(/localhost|127\.0\.0\.1/i);
      const canonicalUrl = new URL(canonical ?? "");
      expect(canonicalUrl.origin).toBe(PRODUCTION_ORIGIN);
      expect(canonicalUrl.pathname).toBe(canonicalPath);

      const icons = iconHrefs(html);
      expect(icons.length).toBeGreaterThan(0);
      for (const href of icons) {
        expect(href).toBeTruthy();
        expect(href).not.toMatch(/localhost|127\.0\.0\.1/i);
        expect(
          href.startsWith("/") || href.startsWith(`${PRODUCTION_ORIGIN}/`),
        ).toBe(true);
      }
    });
  }

  test("keeps security headers and emits no wildcard CORS header from app runtime", async ({
    request,
  }) => {
    for (const path of ["/", "/download", "/login", "/workspaces"]) {
      const response = await request.get(path, {
        headers: { Origin: "https://example.com" },
      });
      expect(response.status(), path).toBe(200);

      const headers = response.headers();
      expect(headers["x-content-type-options"], path).toBe("nosniff");
      expect(headers["x-frame-options"], path).toBe("DENY");
      expect(headers["referrer-policy"], path).toBe(
        "strict-origin-when-cross-origin",
      );
      expect(headers["permissions-policy"], path).toBe(
        "camera=(), microphone=(), geolocation=()",
      );
      expect(headers["x-powered-by"], path).toBeUndefined();

      // The local Next.js production server must not add ACAO; the production
      // Vercel edge header is tracked separately in the Phase 4.1A report.
      expect(headers["access-control-allow-origin"], path).toBeUndefined();
    }
  });
});
