package id.mfahmifauzy.formyjob.core.update;

import android.content.Context;
import android.content.pm.PackageInfo;
import android.content.pm.PackageManager;
import android.os.Build;

public final class AndroidInstalledAppVersionProvider implements InstalledAppVersionProvider {
    private final Context context;

    public AndroidInstalledAppVersionProvider(Context context) {
        this.context = context.getApplicationContext();
    }

    @Override
    public Integer getInstalledVersionCode() {
        try {
            PackageManager packageManager = context.getPackageManager();
            PackageInfo info = packageManager.getPackageInfo(context.getPackageName(), 0);
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.P) {
                return (int) info.getLongVersionCode();
            }
            return info.versionCode;
        } catch (PackageManager.NameNotFoundException | RuntimeException exception) {
            return null;
        }
    }
}
