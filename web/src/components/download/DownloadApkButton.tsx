"use client";

import DownloadRoundedIcon from "@mui/icons-material/DownloadRounded";
import Button from "@mui/material/Button";
import type { ButtonProps } from "@mui/material/Button";

import { ANDROID_APK_DOWNLOAD_URL } from "@/lib/download/android-apk";

type DownloadApkButtonProps = Omit<ButtonProps<"a">, "component" | "href"> & {
  label?: string;
};

/**
 * Primary download action. It renders a real anchor to the permanent GitHub
 * Releases asset URL instead of a decorative or JavaScript-only button.
 */
export function DownloadApkButton({
  label = "Download APK Terbaru",
  ...props
}: DownloadApkButtonProps) {
  return (
    <Button
      component="a"
      href={ANDROID_APK_DOWNLOAD_URL}
      startIcon={<DownloadRoundedIcon aria-hidden="true" />}
      {...props}
    >
      {label}
    </Button>
  );
}
