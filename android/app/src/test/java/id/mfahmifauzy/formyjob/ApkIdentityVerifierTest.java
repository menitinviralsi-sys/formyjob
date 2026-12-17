package id.mfahmifauzy.formyjob;

import org.junit.Rule;
import org.junit.Test;
import org.junit.rules.TemporaryFolder;

import java.io.File;
import java.io.IOException;

import id.mfahmifauzy.formyjob.core.update.ApkIdentityVerifier;
import id.mfahmifauzy.formyjob.core.update.ApkPackageInfo;
import id.mfahmifauzy.formyjob.core.update.ApkPackageReader;
import id.mfahmifauzy.formyjob.core.update.UpdateConstants;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertThrows;
import static org.junit.Assert.assertTrue;

public class ApkIdentityVerifierTest {
    private static final int DEVICE_SDK = 34;

    @Rule
    public TemporaryFolder temporaryFolder = new TemporaryFolder();

    @Test
    public void matchingPackageAndNewerVersionPasses() throws Exception {
        File apk = validApkFile();
        ApkIdentityVerifier.verify(
                apk,
                file -> new ApkPackageInfo(UpdateConstants.APP_PACKAGE_NAME, 3L, 24),
                UpdateConstants.APP_PACKAGE_NAME,
                3,
                2,
                DEVICE_SDK
        );
    }

    @Test
    public void compatibleApkMinimumSdkPasses() throws Exception {
        File apk = validApkFile();
        ApkIdentityVerifier.verify(
                apk,
                file -> new ApkPackageInfo(UpdateConstants.APP_PACKAGE_NAME, 3L, 34),
                UpdateConstants.APP_PACKAGE_NAME,
                3,
                2,
                DEVICE_SDK
        );
    }

    @Test
    public void apkMinimumSdkHigherThanDeviceIsRejected() throws Exception {
        File apk = validApkFile();
        ApkIdentityVerifier.IdentityException exception = assertThrows(
                ApkIdentityVerifier.IdentityException.class,
                () -> ApkIdentityVerifier.verify(
                        apk,
                        file -> new ApkPackageInfo(UpdateConstants.APP_PACKAGE_NAME, 3L, 35),
                        UpdateConstants.APP_PACKAGE_NAME,
                        3,
                        2,
                        DEVICE_SDK
                )
        );
        assertEquals(
                ApkIdentityVerifier.Reason.MIN_SDK_UNSUPPORTED,
                exception.getReason()
        );
        assertTrue(exception.getMessage().contains("Android API"));
    }

    @Test
    public void packageIdMismatchIsRejected() throws Exception {
        File apk = validApkFile();
        ApkIdentityVerifier.IdentityException exception = assertThrows(
                ApkIdentityVerifier.IdentityException.class,
                () -> ApkIdentityVerifier.verify(
                        apk,
                        file -> new ApkPackageInfo("com.other.app", 3L, 24),
                        UpdateConstants.APP_PACKAGE_NAME,
                        3,
                        2,
                        DEVICE_SDK
                )
        );
        assertEquals(ApkIdentityVerifier.Reason.PACKAGE_MISMATCH, exception.getReason());
    }

    @Test
    public void apkVersionCodeMismatchWithMetadataIsRejected() throws Exception {
        File apk = validApkFile();
        ApkIdentityVerifier.IdentityException exception = assertThrows(
                ApkIdentityVerifier.IdentityException.class,
                () -> ApkIdentityVerifier.verify(
                        apk,
                        file -> new ApkPackageInfo(
                                UpdateConstants.APP_PACKAGE_NAME,
                                4L,
                                24
                        ),
                        UpdateConstants.APP_PACKAGE_NAME,
                        3,
                        2,
                        DEVICE_SDK
                )
        );
        assertEquals(
                ApkIdentityVerifier.Reason.VERSION_CODE_MISMATCH,
                exception.getReason()
        );
    }

    @Test
    public void apkVersionNotNewerThanInstalledIsRejected() throws Exception {
        File apk = validApkFile();
        ApkIdentityVerifier.IdentityException exception = assertThrows(
                ApkIdentityVerifier.IdentityException.class,
                () -> ApkIdentityVerifier.verify(
                        apk,
                        file -> new ApkPackageInfo(
                                UpdateConstants.APP_PACKAGE_NAME,
                                3L,
                                24
                        ),
                        UpdateConstants.APP_PACKAGE_NAME,
                        3,
                        3,
                        DEVICE_SDK
                )
        );
        assertEquals(
                ApkIdentityVerifier.Reason.VERSION_NOT_NEWER,
                exception.getReason()
        );
    }

    @Test
    public void unreadableOrInvalidApkIsRejected() throws Exception {
        File missing = new File(temporaryFolder.getRoot(), "missing.apk");
        ApkIdentityVerifier.IdentityException missingException = assertThrows(
                ApkIdentityVerifier.IdentityException.class,
                () -> ApkIdentityVerifier.verify(
                        missing,
                        file -> new ApkPackageInfo(
                                UpdateConstants.APP_PACKAGE_NAME,
                                3L,
                                24
                        ),
                        UpdateConstants.APP_PACKAGE_NAME,
                        3,
                        2,
                        DEVICE_SDK
                )
        );
        assertEquals(
                ApkIdentityVerifier.Reason.APK_UNREADABLE,
                missingException.getReason()
        );

        File apk = validApkFile();
        ApkPackageReader brokenReader = file -> {
            throw new IOException("not an apk");
        };
        ApkIdentityVerifier.IdentityException invalidException = assertThrows(
                ApkIdentityVerifier.IdentityException.class,
                () -> ApkIdentityVerifier.verify(
                        apk,
                        brokenReader,
                        UpdateConstants.APP_PACKAGE_NAME,
                        3,
                        2,
                        DEVICE_SDK
                )
        );
        assertEquals(
                ApkIdentityVerifier.Reason.APK_UNREADABLE,
                invalidException.getReason()
        );
    }

    private File validApkFile() throws IOException {
        return AppUpdateTestFixtures.writeTempFile(
                temporaryFolder.getRoot(),
                "update.apk",
                AppUpdateTestFixtures.utf8("fake-apk-bytes")
        );
    }
}
