import "@fontsource-variable/plus-jakarta-sans";
import type { Metadata, Viewport } from "next";
import type { ReactNode } from "react";

import { publicEnv } from "@/lib/env/public";
import { ThemeRegistry } from "@/theme/ThemeRegistry";

import "./globals.css";

export const metadata: Metadata = {
  metadataBase: new URL(publicEnv.NEXT_PUBLIC_APP_URL),
  title: {
    default: "FormyJob: Platform Pengelolaan Pekerjaan dan Proyek",
    template: "%s | FormyJob",
  },
  description:
    "FormyJob mengelola pekerjaan, tugas, tindak lanjut, dan workspace untuk individu maupun tim.",
  applicationName: "FormyJob",
  icons: {
    icon: [
      { url: "/brand/favicon.svg", type: "image/svg+xml" },
      { url: "/brand/favicon.ico", sizes: "any" },
    ],
    apple: [{ url: "/brand/apple-touch-icon.png" }],
  },
  openGraph: {
    title: "FormyJob: Platform Pengelolaan Pekerjaan dan Proyek",
    description:
      "FormyJob mengelola pekerjaan, tugas, tindak lanjut, dan workspace untuk individu maupun tim.",
    siteName: "FormyJob",
    locale: "id_ID",
    type: "website",
    images: [
      {
        url: "/brand/og-image.png",
        width: 1200,
        height: 630,
        alt: "FormyJob — Atur pekerjaan. Jaga tindak lanjut.",
      },
    ],
  },
};

export const viewport: Viewport = {
  themeColor: "#082B65",
  colorScheme: "light",
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="id">
      <body>
        <ThemeRegistry>{children}</ThemeRegistry>
      </body>
    </html>
  );
}
