package id.mfahmifauzy.formyjob.core.update;

import android.app.Activity;
import android.content.ActivityNotFoundException;
import android.content.ClipData;
import android.content.Context;
import android.content.Intent;
import android.net.Uri;
import android.os.Build;
import android.provider.Settings;

import androidx.core.content.FileProvider;

import java.io.File;

public final class AndroidUpdateInstaller {
    private final Context context;
    private final ProtectedInstallerLauncher protectedLauncher;

    public AndroidUpdateInstaller(
            Context context,
            InstallerProtectionRegistry protectionRegistry
    ) {
        this.context = context.getApplicationContext();
        this.protectedLauncher = new ProtectedInstallerLauncher(protectionRegistry);
    }

    public boolean canRequestPackageInstalls() {
        if (Build.VERSION.SDK_INT < Build.VERSION_CODES.O) {
            return true;
        }
        return context.getPackageManager().canRequestPackageInstalls();
    }

    public void openInstallPermissionSettings(Activity activity) {
        if (Build.VERSION.SDK_INT < Build.VERSION_CODES.O) {
            return;
        }
        Uri packageUri = Uri.parse("package:" + activity.getPackageName());
        Intent intent = new Intent(
                Settings.ACTION_MANAGE_UNKNOWN_APP_SOURCES,
                packageUri
        );
        try {
            activity.startActivity(intent);
        } catch (ActivityNotFoundException exception) {
            Intent fallback = new Intent(
                    Settings.ACTION_APPLICATION_DETAILS_SETTINGS,
                    packageUri
            );
            activity.startActivity(fallback);
        }
    }

    public void launchInstaller(Activity activity, File apkFile, int apkVersionCode)
            throws InstallerProtectionRegistry.RegistryException {
        if (activity == null) {
            throw new IllegalStateException("Aktivitas pemasang tidak tersedia.");
        }
        if (apkFile == null || !apkFile.isFile()) {
            throw new IllegalStateException("File pembaruan tidak tersedia.");
        }
        protectedLauncher.launch(
                apkFile,
                activity.getPackageName(),
                apkVersionCode,
                file -> {
                    Uri apkUri = FileProvider.getUriForFile(
                            activity,
                            activity.getPackageName() + ".fileprovider",
                            file
                    );
                    Intent intent = new Intent(Intent.ACTION_VIEW);
                    intent.setDataAndType(apkUri, UpdateConstants.APK_MIME_TYPE);
                    intent.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
                    intent.setClipData(ClipData.newRawUri("FormyJob update", apkUri));
                    activity.startActivity(intent);
                }
        );
    }
}
