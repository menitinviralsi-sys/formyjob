package id.mfahmifauzy.formyjob.core.update;

public final class ApkPackageInfo {
    public final String packageName;
    public final long versionCode;
    public final int minSdk;

    public ApkPackageInfo(String packageName, long versionCode, int minSdk) {
        this.packageName = packageName;
        this.versionCode = versionCode;
        this.minSdk = minSdk;
    }
}
