/**
 * Public Android APK release constants and formatting helpers.
 *
 * Release metadata (version, size, date, download URL) is read server-side from
 * Supabase for the active published release. Nothing here is a fallback URL or
 * fake release data: when no active release is available the UI disables the
 * download action and shows an unavailable status.
 */
export const ANDROID_APP_NAME = "FormyJob";
export const ANDROID_PLATFORM = "Android";
export const ANDROID_PACKAGE_FORMAT = "APK";
export const ANDROID_RELEASE_BUCKET = "android-releases";

/** Stored object path convention: releases/<version>/<filename>.apk */
export const ANDROID_RELEASE_FILE_PATH_PATTERN =
  /^releases\/[A-Za-z0-9][A-Za-z0-9._-]{0,63}\/[A-Za-z0-9][A-Za-z0-9._-]{0,120}\.apk$/;

/** Derived from android/app/build.gradle.kts: minSdk = 24. */
export const ANDROID_MIN_SDK = 24;
export const ANDROID_MIN_VERSION_NAME = "Android 7.0 (API level 24)";

export const ANDROID_RELEASE_STATUS_LABELS = {
  available: "Tersedia",
  unavailable: "Belum tersedia",
} as const;

export interface AndroidReleaseInfo {
  readonly versionCode: number;
  readonly versionName: string;
  readonly filePath: string;
  readonly fileName: string;
  readonly fileSize: number;
  readonly sha256: string;
  readonly minSdk: number;
  readonly releaseNotes: string | null;
  readonly publishedAt: string;
  readonly downloadUrl: string;
}

export type AndroidReleaseState =
  | {
      readonly status: "available";
      readonly release: AndroidReleaseInfo;
    }
  | {
      readonly status: "unavailable";
      readonly reason: "no-active-release" | "not-configured";
    }
  | {
      readonly status: "error";
    };

const INDONESIAN_MONTHS = [
  "Januari",
  "Februari",
  "Maret",
  "April",
  "Mei",
  "Juni",
  "Juli",
  "Agustus",
  "September",
  "Oktober",
  "November",
  "Desember",
] as const;

export function getAndroidReleaseStatusLabel(
  state: AndroidReleaseState,
): string {
  return state.status === "available"
    ? ANDROID_RELEASE_STATUS_LABELS.available
    : ANDROID_RELEASE_STATUS_LABELS.unavailable;
}

export function formatAndroidFileSize(bytes: number): string {
  if (!Number.isFinite(bytes) || bytes < 0) {
    return ANDROID_RELEASE_STATUS_LABELS.unavailable;
  }

  if (bytes < 1024) {
    return `${Math.trunc(bytes)} B`;
  }

  const units = ["KB", "MB", "GB"] as const;
  let value = bytes / 1024;
  let unitIndex = 0;
  while (value >= 1024 && unitIndex < units.length - 1) {
    value /= 1024;
    unitIndex += 1;
  }

  const rounded = Number(value.toFixed(2));
  const [whole, fraction] = String(rounded).split(".");
  const formatted = fraction ? `${whole},${fraction}` : whole;
  return `${formatted} ${units[unitIndex]}`;
}

export function formatAndroidReleaseDate(isoTimestamp: string): string {
  const timestamp = Date.parse(isoTimestamp);
  if (Number.isNaN(timestamp)) {
    return "";
  }

  // Display the release date in WIB (UTC+7, no daylight saving).
  const jakarta = new Date(timestamp + 7 * 60 * 60 * 1000);
  const day = jakarta.getUTCDate();
  const month = INDONESIAN_MONTHS[jakarta.getUTCMonth()] ?? "";
  const year = jakarta.getUTCFullYear();
  return `${day} ${month} ${year}`;
}
