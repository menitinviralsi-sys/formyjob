package id.mfahmifauzy.formyjob;

import org.junit.Rule;
import org.junit.Test;
import org.junit.rules.TemporaryFolder;

import java.io.File;
import java.util.concurrent.atomic.AtomicBoolean;

import id.mfahmifauzy.formyjob.core.update.InstallerProtectionRegistry;
import id.mfahmifauzy.formyjob.core.update.ProtectedInstallerLauncher;
import id.mfahmifauzy.formyjob.core.update.UpdateConstants;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertThrows;
import static org.junit.Assert.assertTrue;

public class ProtectedInstallerLauncherTest {
    private static final long NOW = 1_800_000_000_000L;

    @Rule
    public TemporaryFolder temporaryFolder = new TemporaryFolder();

    @Test
    public void protectionIsPersistedBeforeInstallerLaunch() throws Exception {
        File directory = temporaryFolder.newFolder("updates");
        File registryFile = new File(temporaryFolder.getRoot(), "registry.json");
        InstallerProtectionRegistry registry = new InstallerProtectionRegistry(
                directory,
                registryFile,
                () -> NOW
        );
        ProtectedInstallerLauncher launcher = new ProtectedInstallerLauncher(registry);
        File apk = AppUpdateTestFixtures.writeTempFile(
                directory,
                "formyjob-update-3-verified.apk",
                AppUpdateTestFixtures.utf8("apk")
        );
        AtomicBoolean launched = new AtomicBoolean(false);

        launcher.launch(
                apk,
                UpdateConstants.APP_PACKAGE_NAME,
                3,
                file -> {
                    assertTrue(registryFile.isFile());
                    InstallerProtectionRegistry fresh =
                            new InstallerProtectionRegistry(
                                    directory,
                                    registryFile,
                                    () -> NOW
                            );
                    InstallerProtectionRegistry.ReadResult result = fresh.read();
                    assertTrue(result.isTrusted());
                    assertEquals(1, result.getEntries().size());
                    assertEquals(file.getName(), result.getEntries().get(0).fileName);
                    assertEquals(3, result.getEntries().get(0).versionCode);
                    launched.set(true);
                }
        );

        assertTrue(launched.get());
        assertEquals(1, registry.read().getEntries().size());
    }

    @Test
    public void failedRegistryStoragePreventsInstallerLaunch() throws Exception {
        File directory = temporaryFolder.newFolder("updates");
        File blocker = AppUpdateTestFixtures.writeTempFile(
                temporaryFolder.getRoot(),
                "blocker",
                AppUpdateTestFixtures.utf8("not-a-directory")
        );
        File invalidRegistryFile = new File(blocker, "registry.json");
        InstallerProtectionRegistry registry = new InstallerProtectionRegistry(
                directory,
                invalidRegistryFile,
                () -> NOW
        );
        ProtectedInstallerLauncher launcher = new ProtectedInstallerLauncher(registry);
        File apk = AppUpdateTestFixtures.writeTempFile(
                directory,
                "formyjob-update-3-launch.apk",
                AppUpdateTestFixtures.utf8("apk")
        );
        AtomicBoolean launched = new AtomicBoolean(false);

        InstallerProtectionRegistry.RegistryException exception = assertThrows(
                InstallerProtectionRegistry.RegistryException.class,
                () -> launcher.launch(
                        apk,
                        UpdateConstants.APP_PACKAGE_NAME,
                        3,
                        file -> launched.set(true)
                )
        );

        assertFalse(launched.get());
        assertEquals(
                InstallerProtectionRegistry.Reason.WRITE_FAILED,
                exception.getReason()
        );
        assertTrue(exception.getMessage().contains("tidak dibuka"));
    }

    @Test
    public void mismatchingPackagePreventsInstallerLaunch() throws Exception {
        File directory = temporaryFolder.newFolder("updates");
        InstallerProtectionRegistry registry = new InstallerProtectionRegistry(
                directory,
                new File(temporaryFolder.getRoot(), "registry.json"),
                () -> NOW
        );
        ProtectedInstallerLauncher launcher = new ProtectedInstallerLauncher(registry);
        File apk = AppUpdateTestFixtures.writeTempFile(
                directory,
                "formyjob-update-3-package.apk",
                AppUpdateTestFixtures.utf8("apk")
        );
        AtomicBoolean launched = new AtomicBoolean(false);

        InstallerProtectionRegistry.RegistryException exception = assertThrows(
                InstallerProtectionRegistry.RegistryException.class,
                () -> launcher.launch(
                        apk,
                        "com.other.package",
                        3,
                        file -> launched.set(true)
                )
        );

        assertFalse(launched.get());
        assertEquals(
                InstallerProtectionRegistry.Reason.PACKAGE_MISMATCH,
                exception.getReason()
        );
    }
}
