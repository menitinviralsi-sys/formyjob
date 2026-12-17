package id.mfahmifauzy.formyjob;

import org.junit.Rule;
import org.junit.Test;
import org.junit.rules.TemporaryFolder;

import java.io.File;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.util.List;

import id.mfahmifauzy.formyjob.core.update.InstallerProtectionRegistry;
import id.mfahmifauzy.formyjob.core.update.UpdateConstants;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertThrows;
import static org.junit.Assert.assertTrue;

public class InstallerProtectionRegistryTest {
    private static final long NOW = 1_800_000_000_000L;

    @Rule
    public TemporaryFolder temporaryFolder = new TemporaryFolder();

    @Test
    public void persistSavesAndReadsBackAllRequiredFields() throws Exception {
        File directory = updatesDirectory();
        InstallerProtectionRegistry registry = registry(directory);
        File apk = apk(directory, "formyjob-update-3-abc123.apk");

        registry.persistInstallerProtection(
                apk,
                UpdateConstants.APP_PACKAGE_NAME,
                3
        );

        InstallerProtectionRegistry.ReadResult result = registry.read();
        assertEquals(InstallerProtectionRegistry.ReadStatus.VALID, result.getStatus());
        assertTrue(result.isTrusted());
        assertEquals(1, result.getEntries().size());
        InstallerProtectionRegistry.Entry entry = result.getEntries().get(0);
        assertEquals("formyjob-update-3-abc123.apk", entry.fileName);
        assertEquals(UpdateConstants.APP_PACKAGE_NAME, entry.packageName);
        assertEquals(3, entry.versionCode);
        assertEquals(NOW, entry.launchedAtMillis);
        assertEquals(
                InstallerProtectionRegistry.STATUS_PENDING_INSTALLER,
                entry.status
        );
        assertTrue(registry.getRegistryFile().isFile());
        String raw = new String(
                Files.readAllBytes(registry.getRegistryFile().toPath()),
                StandardCharsets.UTF_8
        );
        assertTrue(raw.contains("\"file_name\""));
        assertTrue(raw.contains("\"package_name\""));
        assertTrue(raw.contains("\"version_code\""));
        assertTrue(raw.contains("\"launched_at_millis\""));
        assertTrue(raw.contains("\"status\""));
    }

    @Test
    public void registrySurvivesNewInstance() throws Exception {
        File directory = updatesDirectory();
        InstallerProtectionRegistry first = new InstallerProtectionRegistry(directory);
        File apk = apk(directory, "formyjob-update-3-survive.apk");
        first.persistInstallerProtection(
                apk,
                UpdateConstants.APP_PACKAGE_NAME,
                3
        );

        InstallerProtectionRegistry second = new InstallerProtectionRegistry(directory);

        assertEquals(first.getRegistryFile(), second.getRegistryFile());
        assertTrue(second.getRegistryFile().isFile());
        InstallerProtectionRegistry.ReadResult result = second.read();
        assertTrue(result.isTrusted());
        assertEquals(1, result.getEntries().size());
        assertEquals(apk.getName(), result.getEntries().get(0).fileName);
    }

    @Test
    public void startupReleasesEntryWhenInstalledVersionMatchesOrExceeds()
            throws Exception {
        File directory = updatesDirectory();
        File registryFile = new File(temporaryFolder.getRoot(), "registry.json");
        InstallerProtectionRegistry registry = registry(directory, registryFile);
        File apk = apk(directory, "formyjob-update-3-resolved.apk");
        registry.persistInstallerProtection(
                apk,
                UpdateConstants.APP_PACKAGE_NAME,
                3
        );

        InstallerProtectionRegistry.StartupResult startup =
                registry.reconcileOnStartup(3);

        assertTrue(startup.isCleanupAllowed());
        assertTrue(startup.getPendingEntries().isEmpty());
        assertTrue(registry.read().getEntries().isEmpty());
    }

    @Test
    public void startupRetainsEntryWhenInstalledVersionIsLower() throws Exception {
        File directory = updatesDirectory();
        File registryFile = new File(temporaryFolder.getRoot(), "registry.json");
        InstallerProtectionRegistry registry = registry(directory, registryFile);
        File apk = apk(directory, "formyjob-update-3-retained.apk");
        registry.persistInstallerProtection(
                apk,
                UpdateConstants.APP_PACKAGE_NAME,
                3
        );

        InstallerProtectionRegistry.StartupResult startup =
                registry.reconcileOnStartup(2);

        assertTrue(startup.isCleanupAllowed());
        assertEquals(1, startup.getPendingEntries().size());
        assertEquals(1, registry.read().getEntries().size());
    }

    @Test
    public void startupRetainsEntryWhenInstalledVersionIsUnknown() throws Exception {
        File directory = updatesDirectory();
        File registryFile = new File(temporaryFolder.getRoot(), "registry.json");
        InstallerProtectionRegistry registry = registry(directory, registryFile);
        File apk = apk(directory, "formyjob-update-3-unknown.apk");
        registry.persistInstallerProtection(
                apk,
                UpdateConstants.APP_PACKAGE_NAME,
                3
        );

        InstallerProtectionRegistry.StartupResult startup =
                registry.reconcileOnStartup(null);

        assertTrue(startup.isCleanupAllowed());
        assertEquals(1, startup.getPendingEntries().size());
        assertEquals(1, registry.read().getEntries().size());
    }

    @Test
    public void corruptRegistryIsFailSafeAndPreserved() throws Exception {
        File directory = updatesDirectory();
        File registryFile = new File(temporaryFolder.getRoot(), "corrupt.json");
        writeRaw(registryFile, "{not-valid-json");
        InstallerProtectionRegistry registry = registry(directory, registryFile);
        File apk = apk(directory, "formyjob-update-3-new.apk");

        InstallerProtectionRegistry.ReadResult result = registry.read();
        assertEquals(InstallerProtectionRegistry.ReadStatus.CORRUPT, result.getStatus());
        assertFalse(result.isTrusted());
        assertTrue(result.getEntries().isEmpty());
        InstallerProtectionRegistry.StartupResult startup =
                registry.reconcileOnStartup(99);
        assertFalse(startup.isCleanupAllowed());
        assertTrue(startup.getPendingEntries().isEmpty());

        InstallerProtectionRegistry.RegistryException exception = assertThrows(
                InstallerProtectionRegistry.RegistryException.class,
                () -> registry.persistInstallerProtection(
                        apk,
                        UpdateConstants.APP_PACKAGE_NAME,
                        3
                )
        );
        assertEquals(
                InstallerProtectionRegistry.Reason.CORRUPT,
                exception.getReason()
        );
        assertEquals("{not-valid-json", readRaw(registryFile));
    }

    @Test
    public void incompleteRegistryEntryIsRejected() throws Exception {
        File directory = updatesDirectory();
        File registryFile = new File(temporaryFolder.getRoot(), "incomplete.json");
        writeRaw(
                registryFile,
                "{\"schema_version\":1,\"entries\":[{\"file_name\":\"formyjob-update-3-x.apk\","
                        + "\"package_name\":\"" + UpdateConstants.APP_PACKAGE_NAME + "\"}]}"
        );
        InstallerProtectionRegistry registry = registry(directory, registryFile);

        InstallerProtectionRegistry.ReadResult result = registry.read();

        assertEquals(InstallerProtectionRegistry.ReadStatus.CORRUPT, result.getStatus());
        assertFalse(result.isTrusted());
        assertTrue(result.getEntries().isEmpty());
    }

    @Test
    public void pathOutsideUpdatesDirectoryIsRejected() throws Exception {
        File directory = updatesDirectory();
        File outside = AppUpdateTestFixtures.writeTempFile(
                temporaryFolder.getRoot(),
                "outside.apk",
                AppUpdateTestFixtures.utf8("outside")
        );
        File registryFile = new File(temporaryFolder.getRoot(), "outside-path.json");
        writeRaw(
                registryFile,
                rawRegistry(
                        "../outside.apk",
                        UpdateConstants.APP_PACKAGE_NAME,
                        3,
                        NOW
                )
        );
        InstallerProtectionRegistry registry = registry(directory, registryFile);

        InstallerProtectionRegistry.ReadResult result = registry.read();

        assertEquals(InstallerProtectionRegistry.ReadStatus.CORRUPT, result.getStatus());
        assertTrue(result.getEntries().isEmpty());
        assertTrue(outside.exists());

        File validApk = apk(directory, "formyjob-update-3-valid.apk");
        InstallerProtectionRegistry.RegistryException exception = assertThrows(
                InstallerProtectionRegistry.RegistryException.class,
                () -> registry.persistInstallerProtection(
                        outside,
                        UpdateConstants.APP_PACKAGE_NAME,
                        3
                )
        );
        assertEquals(
                InstallerProtectionRegistry.Reason.INVALID_FILE,
                exception.getReason()
        );
        assertTrue(validApk.exists());
    }

    @Test
    public void packageIdMismatchIsRejected() throws Exception {
        File directory = updatesDirectory();
        File apk = apk(directory, "formyjob-update-3-package.apk");
        File registryFile = new File(temporaryFolder.getRoot(), "package.json");
        writeRaw(
                registryFile,
                rawRegistry(
                        apk.getName(),
                        "com.other.package",
                        3,
                        NOW
                )
        );
        InstallerProtectionRegistry registry = registry(directory, registryFile);

        InstallerProtectionRegistry.ReadResult result = registry.read();

        assertEquals(InstallerProtectionRegistry.ReadStatus.CORRUPT, result.getStatus());
        assertFalse(result.isTrusted());
        assertTrue(result.getEntries().isEmpty());
        assertFalse(registry.reconcileOnStartup(99).isCleanupAllowed());

        InstallerProtectionRegistry.RegistryException exception = assertThrows(
                InstallerProtectionRegistry.RegistryException.class,
                () -> registry.persistInstallerProtection(
                        apk,
                        "com.other.package",
                        3
                )
        );
        assertEquals(
                InstallerProtectionRegistry.Reason.PACKAGE_MISMATCH,
                exception.getReason()
        );
    }

    @Test
    public void excessPendingProtectionIsRejectedWithoutDeletingExistingFiles()
            throws Exception {
        File directory = updatesDirectory();
        File registryFile = new File(temporaryFolder.getRoot(), "capacity.json");
        InstallerProtectionRegistry registry = registry(directory, registryFile);
        File first = apk(directory, "formyjob-update-3-first.apk");
        File second = apk(directory, "formyjob-update-4-second.apk");
        File third = apk(directory, "formyjob-update-6-third.apk");
        File fourth = apk(directory, "formyjob-update-7-fourth.apk");
        registry.persistInstallerProtection(
                first,
                UpdateConstants.APP_PACKAGE_NAME,
                3
        );
        registry.persistInstallerProtection(
                second,
                UpdateConstants.APP_PACKAGE_NAME,
                4
        );
        registry.persistInstallerProtection(
                third,
                UpdateConstants.APP_PACKAGE_NAME,
                6
        );

        InstallerProtectionRegistry.RegistryException persistException = assertThrows(
                InstallerProtectionRegistry.RegistryException.class,
                () -> registry.persistInstallerProtection(
                        fourth,
                        UpdateConstants.APP_PACKAGE_NAME,
                        7
                )
        );
        InstallerProtectionRegistry.RegistryException downloadException = assertThrows(
                InstallerProtectionRegistry.RegistryException.class,
                registry::ensureCanCreateNewDownload
        );

        assertEquals(
                InstallerProtectionRegistry.Reason.TOO_MANY_PENDING,
                persistException.getReason()
        );
        assertEquals(
                InstallerProtectionRegistry.Reason.TOO_MANY_PENDING,
                downloadException.getReason()
        );
        assertTrue(first.exists());
        assertTrue(second.exists());
        assertTrue(third.exists());
        assertTrue(fourth.exists());
        assertEquals(3, registry.read().getEntries().size());
    }

    @Test
    public void registryWriteFailureIsReported() throws Exception {
        File directory = updatesDirectory();
        File blocker = AppUpdateTestFixtures.writeTempFile(
                temporaryFolder.getRoot(),
                "not-a-directory",
                AppUpdateTestFixtures.utf8("blocker")
        );
        File badRegistryFile = new File(blocker, "registry.json");
        InstallerProtectionRegistry registry = new InstallerProtectionRegistry(
                directory,
                badRegistryFile,
                () -> NOW
        );
        File apk = apk(directory, "formyjob-update-3-write-fail.apk");

        InstallerProtectionRegistry.RegistryException exception = assertThrows(
                InstallerProtectionRegistry.RegistryException.class,
                () -> registry.persistInstallerProtection(
                        apk,
                        UpdateConstants.APP_PACKAGE_NAME,
                        3
                )
        );

        assertEquals(
                InstallerProtectionRegistry.Reason.WRITE_FAILED,
                exception.getReason()
        );
        assertFalse(exception.getMessage().trim().isEmpty());
    }

    @Test
    public void invalidManagedFileNameIsRejectedOnPersist() throws Exception {
        File directory = updatesDirectory();
        File registryFile = new File(temporaryFolder.getRoot(), "invalid-name.json");
        InstallerProtectionRegistry registry = registry(directory, registryFile);
        File invalidName = AppUpdateTestFixtures.writeTempFile(
                directory,
                "random-update.apk",
                AppUpdateTestFixtures.utf8("apk")
        );

        InstallerProtectionRegistry.RegistryException exception = assertThrows(
                InstallerProtectionRegistry.RegistryException.class,
                () -> registry.persistInstallerProtection(
                        invalidName,
                        UpdateConstants.APP_PACKAGE_NAME,
                        3
                )
        );

        assertEquals(
                InstallerProtectionRegistry.Reason.INVALID_FILE,
                exception.getReason()
        );
    }

    @Test
    public void repersistingExistingProtectedApkAtCapacityAllowsRetry() throws Exception {
        File directory = updatesDirectory();
        File registryFile = new File(temporaryFolder.getRoot(), "retry-capacity.json");
        InstallerProtectionRegistry registry = registry(directory, registryFile);
        File first = apk(directory, "formyjob-update-3-retry.apk");
        registry.persistInstallerProtection(
                first,
                UpdateConstants.APP_PACKAGE_NAME,
                3
        );
        registry.persistInstallerProtection(
                apk(directory, "formyjob-update-4-other.apk"),
                UpdateConstants.APP_PACKAGE_NAME,
                4
        );
        registry.persistInstallerProtection(
                apk(directory, "formyjob-update-6-third.apk"),
                UpdateConstants.APP_PACKAGE_NAME,
                6
        );

        registry.persistInstallerProtection(
                first,
                UpdateConstants.APP_PACKAGE_NAME,
                3
        );

        List<InstallerProtectionRegistry.Entry> entries = registry.read().getEntries();
        assertEquals(InstallerProtectionRegistry.MAX_PENDING_INSTALLER_APKS, entries.size());
        assertEquals(first.getName(), entries.get(entries.size() - 1).fileName);
        assertTrue(first.exists());
    }

    private File updatesDirectory() throws Exception {
        return temporaryFolder.newFolder("updates-" + System.nanoTime());
    }

    private InstallerProtectionRegistry registry(File directory) {
        return new InstallerProtectionRegistry(
                directory,
                new File(temporaryFolder.getRoot(), "registry-" + System.nanoTime() + ".json"),
                () -> NOW
        );
    }

    private InstallerProtectionRegistry registry(File directory, File registryFile) {
        return new InstallerProtectionRegistry(directory, registryFile, () -> NOW);
    }

    private File apk(File directory, String name) throws Exception {
        return AppUpdateTestFixtures.writeTempFile(
                directory,
                name,
                AppUpdateTestFixtures.utf8("apk-content")
        );
    }

    private static String rawRegistry(
            String fileName,
            String packageName,
            int versionCode,
            long launchedAt
    ) {
        return "{\"schema_version\":1,\"entries\":[{\"file_name\":\""
                + fileName
                + "\",\"package_name\":\""
                + packageName
                + "\",\"version_code\":"
                + versionCode
                + ",\"launched_at_millis\":"
                + launchedAt
                + ",\"status\":\"PENDING_INSTALLER\"}]}";
    }

    private static void writeRaw(File file, String content) throws Exception {
        File parent = file.getParentFile();
        if (parent != null && !parent.exists() && !parent.mkdirs()) {
            throw new IllegalStateException("Parent registry gagal dibuat.");
        }
        Files.write(file.toPath(), content.getBytes(StandardCharsets.UTF_8));
    }

    private static String readRaw(File file) throws Exception {
        return new String(Files.readAllBytes(file.toPath()), StandardCharsets.UTF_8);
    }
}
