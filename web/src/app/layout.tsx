import "@fontsource-variable/inter";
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
    icon: [{ url: "/brand/favicon.ico" }],
    apple: [{ url: "/brand/apple-touch-icon.png" }],
  },
  openGraph: {
    title: "FormyJob: Platform Pengelolaan Pekerjaan dan Proyek",
    description:
      "FormyJob mengelola pekerjaan, tugas, tindak lanjut, dan workspace untuk individu maupun tim.",
    siteName: "FormyJob",
    locale: "id_ID",
    type: "website",
    images: [{ url: "/brand/og-image.png", width: 1200, height: 630 }],
  },
};

export const viewport: Viewport = {
  themeColor: "#172554",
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
