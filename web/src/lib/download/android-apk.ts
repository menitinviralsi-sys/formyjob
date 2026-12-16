/**
 * Public Android APK download source.
 *
 * The GitHub Releases latest/download URL is permanent: it always resolves to
 * the FormyJob.apk asset of the latest published release once one exists.
 * Release publication is still pending until release signing is approved.
 */
export const ANDROID_APP_NAME = "FormyJob";
export const ANDROID_PLATFORM = "Android";
export const ANDROID_PACKAGE_FORMAT = "APK";
export const ANDROID_APK_ASSET_NAME = "FormyJob.apk";
export const ANDROID_APK_DOWNLOAD_URL =
  "https://github.com/menitinviralsi-sys/formyjob/releases/latest/download/FormyJob.apk";

/** Derived from android/app/build.gradle.kts: minSdk = 24. */
export const ANDROID_MIN_SDK = 24;
export const ANDROID_MIN_VERSION_NAME = "Android 7.0 (API level 24)";

export const ANDROID_RELEASE_STATUS = "pending-first-release" as const;
export const ANDROID_RELEASE_STATUS_LABEL = "Menunggu release pertama";
