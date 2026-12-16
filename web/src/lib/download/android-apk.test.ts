import { describe, expect, it } from "vitest";

import {
  ANDROID_APK_ASSET_NAME,
  ANDROID_APK_DOWNLOAD_URL,
  ANDROID_MIN_SDK,
  ANDROID_MIN_VERSION_NAME,
  ANDROID_RELEASE_STATUS,
  ANDROID_RELEASE_STATUS_LABEL,
} from "./android-apk";

describe("Android APK download configuration", () => {
  it("uses the permanent latest GitHub release asset URL", () => {
    expect(ANDROID_APK_ASSET_NAME).toBe("FormyJob.apk");
    expect(ANDROID_APK_DOWNLOAD_URL).toBe(
      "https://github.com/menitinviralsi-sys/formyjob/releases/latest/download/FormyJob.apk",
    );

    const url = new URL(ANDROID_APK_DOWNLOAD_URL);
    expect(url.protocol).toBe("https:");
    expect(url.hostname).toBe("github.com");
    expect(url.pathname).toBe(
      "/menitinviralsi-sys/formyjob/releases/latest/download/FormyJob.apk",
    );
    expect(url.origin).not.toMatch(/localhost|127\.0\.0\.1/);
  });

  it("describes the minimum Android version from minSdk 24", () => {
    expect(ANDROID_MIN_SDK).toBe(24);
    expect(ANDROID_MIN_VERSION_NAME).toBe("Android 7.0 (API level 24)");
  });

  it("keeps the public release status pending the first release", () => {
    expect(ANDROID_RELEASE_STATUS).toBe("pending-first-release");
    expect(ANDROID_RELEASE_STATUS_LABEL).toBe("Menunggu release pertama");
  });
});
