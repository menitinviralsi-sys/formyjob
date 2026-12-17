package id.mfahmifauzy.formyjob.core.update;

import android.content.Context;
import android.content.pm.PackageInfo;
import android.content.pm.PackageManager;
import android.os.Build;

import java.io.File;
import java.io.IOException;

public final class AndroidApkPackageReader implements ApkPackageReader {
    private final Context context;

    public AndroidApkPackageReader(Context context) {
        this.context = context.getApplicationContext();
    }

    @Override
    public ApkPackageInfo read(File apkFile) throws IOException {
        PackageManager packageManager = context.getPackageManager();
        PackageInfo packageInfo;
        try {
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
                packageInfo = packageManager.getPackageArchiveInfo(
                        apkFile.getAbsolutePath(),
                        PackageManager.PackageInfoFlags.of(0)
                );
            } else {
                packageInfo = packageManager.getPackageArchiveInfo(
                        apkFile.getAbsolutePath(),
                        0
                );
            }
        } catch (RuntimeException exception) {
            throw new IOException("APK tidak dapat dibaca.", exception);
        }
        if (packageInfo == null || packageInfo.applicationInfo == null) {
            throw new IOException("APK tidak valid.");
        }
        long versionCode;
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.P) {
            versionCode = packageInfo.getLongVersionCode();
        } else {
            versionCode = packageInfo.versionCode;
        }
        return new ApkPackageInfo(
                packageInfo.packageName,
                versionCode,
                packageInfo.applicationInfo.minSdkVersion
        );
    }
}
