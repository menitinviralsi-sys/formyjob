import { describe, expect, it } from "vitest";

import {
  ANDROID_APP_NAME,
  ANDROID_MIN_SDK,
  ANDROID_MIN_VERSION_NAME,
  ANDROID_PACKAGE_FORMAT,
  ANDROID_PLATFORM,
  ANDROID_RELEASE_BUCKET,
  ANDROID_RELEASE_FILE_PATH_PATTERN,
  ANDROID_RELEASE_STATUS_LABELS,
  formatAndroidFileSize,
  formatAndroidReleaseDate,
  getAndroidReleaseStatusLabel,
} from "./android-apk";

describe("Android APK release configuration", () => {
  it("uses Supabase Storage bucket and app constants without a hardcoded release URL", () => {
    expect(ANDROID_APP_NAME).toBe("FormyJob");
    expect(ANDROID_PLATFORM).toBe("Android");
    expect(ANDROID_PACKAGE_FORMAT).toBe("APK");
    expect(ANDROID_RELEASE_BUCKET).toBe("android-releases");

    const source = [
      ANDROID_APP_NAME,
      ANDROID_PLATFORM,
      ANDROID_PACKAGE_FORMAT,
      ANDROID_RELEASE_BUCKET,
    ].join(" ");
    expect(source).not.toMatch(/github\.com|github releases/i);
  });

  it("describes the minimum Android version from minSdk 24", () => {
    expect(ANDROID_MIN_SDK).toBe(24);
    expect(ANDROID_MIN_VERSION_NAME).toBe("Android 7.0 (API level 24)");
  });

  it("accepts versioned APK object paths and rejects unsafe or non-APK paths", () => {
    expect(
      ANDROID_RELEASE_FILE_PATH_PATTERN.test("releases/1.0/FormyJob.apk"),
    ).toBe(true);
    expect(
      ANDROID_RELEASE_FILE_PATH_PATTERN.test(
        "releases/1.2.3/FormyJob-release.apk",
      ),
    ).toBe(true);

    for (const invalidPath of [
      "/releases/1.0/FormyJob.apk",
      "releases//FormyJob.apk",
      "releases/../1.0/FormyJob.apk",
      "releases/1.0/../FormyJob.apk",
      "releases\\1.0\\FormyJob.apk",
      "releases/1.0/FormyJob.apk?download=1",
      "releases/1.0/FormyJob.apk#fragment",
      "releases/1.0/FormyJob.zip",
      "releases/1 0/FormyJob.apk",
      "other/1.0/FormyJob.apk",
    ]) {
      expect(ANDROID_RELEASE_FILE_PATH_PATTERN.test(invalidPath)).toBe(false);
    }
  });

  it("formats verified file sizes in Indonesian units", () => {
    expect(formatAndroidFileSize(512)).toBe("512 B");
    expect(formatAndroidFileSize(1024)).toBe("1 KB");
    expect(formatAndroidFileSize(1_572_864)).toBe("1,5 MB");
    expect(formatAndroidFileSize(25_165_824)).toBe("24 MB");
    expect(formatAndroidFileSize(1024 ** 3)).toBe("1 GB");
    expect(formatAndroidFileSize(-1)).toBe("Belum tersedia");
  });

  it("formats release dates in WIB and handles invalid timestamps", () => {
    expect(formatAndroidReleaseDate("2026-12-16T10:00:00+00:00")).toBe(
      "16 Desember 2026",
    );
    expect(formatAndroidReleaseDate("2026-12-16T20:00:00Z")).toBe(
      "17 Desember 2026",
    );
    expect(formatAndroidReleaseDate("not-a-date")).toBe("");
  });

  it("shows available or unavailable status labels without fake release data", () => {
    expect(ANDROID_RELEASE_STATUS_LABELS).toEqual({
      available: "Tersedia",
      unavailable: "Belum tersedia",
    });
    expect(
      getAndroidReleaseStatusLabel({
        status: "available",
        release: {
          versionCode: 1,
          versionName: "1.0",
          filePath: "releases/1.0/FormyJob.apk",
          fileName: "FormyJob.apk",
          fileSize: 24_000_000,
          sha256: "a".repeat(64),
          minSdk: 24,
          releaseNotes: null,
          publishedAt: "2026-12-16T10:00:00+00:00",
          downloadUrl:
            "https://project-ref.supabase.co/storage/v1/object/public/android-releases/releases/1.0/FormyJob.apk",
        },
      }),
    ).toBe("Tersedia");
    expect(
      getAndroidReleaseStatusLabel({
        status: "unavailable",
        reason: "no-active-release",
      }),
    ).toBe("Belum tersedia");
    expect(getAndroidReleaseStatusLabel({ status: "error" })).toBe(
      "Belum tersedia",
    );
  });
});
