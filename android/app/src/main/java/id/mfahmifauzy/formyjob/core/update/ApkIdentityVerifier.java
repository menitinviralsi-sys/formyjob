package id.mfahmifauzy.formyjob.core.update;

import java.io.File;
import java.io.IOException;

public final class ApkIdentityVerifier {
    public enum Reason {
        APK_UNREADABLE,
        PACKAGE_MISMATCH,
        VERSION_CODE_MISMATCH,
        VERSION_NOT_NEWER,
        MIN_SDK_UNSUPPORTED
    }

    public static final class IdentityException extends Exception {
        private final Reason reason;

        public IdentityException(Reason reason, String message) {
            super(message);
            this.reason = reason;
        }

        public Reason getReason() {
            return reason;
        }
    }

    private ApkIdentityVerifier() {}

    public static void verify(
            File apkFile,
            ApkPackageReader reader,
            String expectedPackageName,
            int metadataVersionCode,
            int installedVersionCode,
            int deviceSdkInt
    ) throws IdentityException {
        if (apkFile == null || !apkFile.isFile() || !apkFile.canRead()
                || apkFile.length() < 1 || reader == null) {
            throw new IdentityException(
                    Reason.APK_UNREADABLE,
                    "APK pembaruan tidak dapat dibaca."
            );
        }
        ApkPackageInfo info;
        try {
            info = reader.read(apkFile);
        } catch (IOException | RuntimeException exception) {
            throw new IdentityException(
                    Reason.APK_UNREADABLE,
                    "APK pembaruan tidak valid."
            );
        }
        if (info == null || info.packageName == null || info.packageName.isEmpty()) {
            throw new IdentityException(
                    Reason.APK_UNREADABLE,
                    "APK pembaruan tidak valid."
            );
        }
        if (info.minSdk < 1) {
            throw new IdentityException(
                    Reason.APK_UNREADABLE,
                    "Informasi minimum SDK APK tidak valid."
            );
        }
        if (!expectedPackageName.equals(info.packageName)) {
            throw new IdentityException(
                    Reason.PACKAGE_MISMATCH,
                    "Package ID APK tidak sesuai."
            );
        }
        if (info.versionCode != metadataVersionCode) {
            throw new IdentityException(
                    Reason.VERSION_CODE_MISMATCH,
                    "Version code APK tidak sesuai metadata."
            );
        }
        if (info.versionCode <= installedVersionCode) {
            throw new IdentityException(
                    Reason.VERSION_NOT_NEWER,
                    "Versi APK tidak lebih baru dari versi terpasang."
            );
        }
        if (!UpdatePolicy.isSdkCompatible(info.minSdk, deviceSdkInt)) {
            throw new IdentityException(
                    Reason.MIN_SDK_UNSUPPORTED,
                    "APK pembaruan memerlukan Android API " + info.minSdk
                            + " atau lebih baru, sedangkan perangkat ini menggunakan API "
                            + deviceSdkInt + "."
            );
        }
    }
}
