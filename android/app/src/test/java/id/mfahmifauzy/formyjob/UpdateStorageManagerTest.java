package id.mfahmifauzy.formyjob;

import org.junit.Rule;
import org.junit.Test;
import org.junit.rules.TemporaryFolder;

import java.io.File;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.util.List;
import java.util.concurrent.TimeUnit;

import id.mfahmifauzy.formyjob.core.update.InstallerProtectionRegistry;
import id.mfahmifauzy.formyjob.core.update.UpdateConstants;
import id.mfahmifauzy.formyjob.core.update.UpdateDownloadException;
import id.mfahmifauzy.formyjob.core.update.UpdateStorageManager;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertThrows;
import static org.junit.Assert.assertTrue;

public class UpdateStorageManagerTest {
    private static final long NOW = 1_800_000_000_000L;
    private static final long OLD_ENOUGH = NOW
            - TimeUnit.HOURS.toMillis(48);
    private static final long RECENT = NOW
            - TimeUnit.HOURS.toMillis(1);

    @Rule
    public TemporaryFolder temporaryFolder = new TemporaryFolder();

    @Test
    public void sufficientSpaceAllowsExpectedSizePlusReserve() throws Exception {
        File directory = temporaryFolder.newFolder("updates");
        long expectedSize = 7_198_106L;
        long exactUsableSpace =
                expectedSize + UpdateStorageManager.MIN_FREE_SPACE_RESERVE_BYTES;
        UpdateStorageManager manager = managerWithUsableSpace(directory, exactUsableSpace);

        manager.ensureSufficientSpace(directory, expectedSize);
    }

    @Test
    public void insufficientSpaceIsRejected() throws Exception {
        File directory = temporaryFolder.newFolder("updates");
        long expectedSize = 7_198_106L;
        long tooSmallUsableSpace =
                expectedSize + UpdateStorageManager.MIN_FREE_SPACE_RESERVE_BYTES - 1L;
        UpdateStorageManager manager = managerWithUsableSpace(directory, tooSmallUsableSpace);

        UpdateDownloadException exception = assertThrows(
                UpdateDownloadException.class,
                () -> manager.ensureSufficientSpace(directory, expectedSize)
        );
        assertTrue(exception.getMessage().toLowerCase().contains("ruang penyimpanan"));
    }

    @Test
    public void stalePartFilesAreDeletedWithoutTouchingFinalApks() throws Exception {
        File directory = temporaryFolder.newFolder("updates");
        File stalePart = AppUpdateTestFixtures.writeTempFile(
                directory,
                "formyjob-update-3-old.part",
                AppUpdateTestFixtures.utf8("partial")
        );
        File stalledPart = AppUpdateTestFixtures.writeTempFile(
                directory,
                "formyjob-update-2-stalled.part",
                AppUpdateTestFixtures.utf8("partial")
        );
        File finalApk = AppUpdateTestFixtures.writeTempFile(
                directory,
                "formyjob-update-3-existing.apk",
                AppUpdateTestFixtures.utf8("complete")
        );

        managerWithUsableSpace(directory, Long.MAX_VALUE)
                .cleanupStalePartFiles(directory);

        assertFalse(stalePart.exists());
        assertFalse(stalledPart.exists());
        assertTrue(finalApk.exists());
    }

    @Test
    public void nonFormyJobPartFilesAreNeverDeleted() throws Exception {
        File directory = temporaryFolder.newFolder("updates");
        File unrelatedPart = AppUpdateTestFixtures.writeTempFile(
                directory,
                "other-app.part",
                AppUpdateTestFixtures.utf8("other")
        );
        File malformedPart = AppUpdateTestFixtures.writeTempFile(
                directory,
                "formyjob-update-not-version.part",
                AppUpdateTestFixtures.utf8("other")
        );
        File managedPart = AppUpdateTestFixtures.writeTempFile(
                directory,
                "formyjob-update-3-active.part",
                AppUpdateTestFixtures.utf8("managed")
        );

        managerWithUsableSpace(directory, Long.MAX_VALUE)
                .cleanupStalePartFiles(directory);

        assertTrue(unrelatedPart.exists());
        assertTrue(malformedPart.exists());
        assertFalse(managedPart.exists());
    }

    @Test
    public void oldFinalApkIsDeletedWhileNewestIsRetained() throws Exception {
        File directory = temporaryFolder.newFolder("updates");
        File oldFinal = finalApk(directory, "formyjob-update-2-old.apk", OLD_ENOUGH);
        File newestFinal = finalApk(
                directory,
                "formyjob-update-3-new.apk",
                NOW - TimeUnit.HOURS.toMillis(2)
        );
        File unrelated = AppUpdateTestFixtures.writeTempFile(
                directory,
                "other.apk",
                AppUpdateTestFixtures.utf8("unmanaged")
        );
        unrelated.setLastModified(OLD_ENOUGH);

        managerWithUsableSpace(directory, Long.MAX_VALUE)
                .cleanupOldFinalApks(directory, null);

        assertFalse(oldFinal.exists());
        assertTrue(newestFinal.exists());
        assertTrue(unrelated.exists());
    }

    @Test
    public void protectedFinalApkIsNeverDeleted() throws Exception {
        File directory = temporaryFolder.newFolder("updates");
        File protectedFinal = finalApk(
                directory,
                "formyjob-update-3-protected.apk",
                OLD_ENOUGH
        );
        File newestFinal = finalApk(
                directory,
                "formyjob-update-4-newest.apk",
                NOW - TimeUnit.HOURS.toMillis(2)
        );
        File anotherOldFinal = finalApk(
                directory,
                "formyjob-update-1-old.apk",
                NOW - TimeUnit.HOURS.toMillis(72)
        );

        managerWithUsableSpace(directory, Long.MAX_VALUE)
                .cleanupOldFinalApks(directory, protectedFinal);

        assertTrue(protectedFinal.exists());
        assertTrue(newestFinal.exists());
        assertFalse(anotherOldFinal.exists());
    }

    @Test
    public void recentExtraFinalIsRetainedButRetentionCountIsBounded() throws Exception {
        File directory = temporaryFolder.newFolder("updates");
        File newest = finalApk(
                directory,
                "formyjob-update-4-newest.apk",
                NOW - TimeUnit.HOURS.toMillis(1)
        );
        File recentExtra = finalApk(
                directory,
                "formyjob-update-3-recent.apk",
                NOW - TimeUnit.HOURS.toMillis(2)
        );
        File thirdRecent = finalApk(
                directory,
                "formyjob-update-2-extra.apk",
                NOW - TimeUnit.HOURS.toMillis(3)
        );

        managerWithUsableSpace(directory, Long.MAX_VALUE)
                .cleanupOldFinalApks(directory, null);

        assertTrue(newest.exists());
        assertTrue(recentExtra.exists());
        assertFalse(thirdRecent.exists());
    }

    @Test
    public void pendingInstallerApkIsRetainedDespiteAgeAndRetentionLimit()
            throws Exception {
        File directory = temporaryFolder.newFolder("updates");
        File pending = finalApk(
                directory,
                "formyjob-update-3-pending.apk",
                OLD_ENOUGH
        );
        File newest = finalApk(
                directory,
                "formyjob-update-5-newest.apk",
                NOW - TimeUnit.HOURS.toMillis(1)
        );
        File second = finalApk(
                directory,
                "formyjob-update-4-second.apk",
                NOW - TimeUnit.HOURS.toMillis(2)
        );
        File third = finalApk(
                directory,
                "formyjob-update-2-third.apk",
                NOW - TimeUnit.HOURS.toMillis(3)
        );
        InstallerProtectionRegistry registry = new InstallerProtectionRegistry(directory);
        registry.persistInstallerProtection(
                pending,
                UpdateConstants.APP_PACKAGE_NAME,
                3
        );

        managerWithRegistry(
                directory,
                Long.MAX_VALUE,
                registry
        ).cleanupOldFinalApks(directory, null);

        assertTrue(pending.exists());
        assertTrue(newest.exists());
        assertTrue(second.exists());
        assertFalse(third.exists());
        List<InstallerProtectionRegistry.Entry> entries = registry.read().getEntries();
        assertEquals(1, entries.size());
        assertEquals(pending.getName(), entries.get(0).fileName);
    }

    @Test
    public void corruptRegistryStopsCleanupAndIsPreserved() throws Exception {
        File directory = temporaryFolder.newFolder("updates");
        File registryFile = temporaryFolder.newFile("corrupt-registry.json");
        File oldFinal = finalApk(directory, "formyjob-update-2-old.apk", OLD_ENOUGH);
        File part = AppUpdateTestFixtures.writeTempFile(
                directory,
                "formyjob-update-3-stale.part",
                AppUpdateTestFixtures.utf8("partial")
        );
        Files.write(
                registryFile.toPath(),
                "{not-valid-json".getBytes(StandardCharsets.UTF_8)
        );
        InstallerProtectionRegistry registry = new InstallerProtectionRegistry(
                directory,
                registryFile,
                () -> NOW
        );
        UpdateStorageManager manager = managerWithRegistry(
                directory,
                Long.MAX_VALUE,
                registry
        );

        manager.cleanupStalePartFiles(directory);
        manager.cleanupOldFinalApks(directory, null);
        manager.cleanupOnStartup(directory, 99);

        assertTrue(oldFinal.exists());
        assertTrue(part.exists());
        assertTrue(registryFile.isFile());
        assertEquals(
                "{not-valid-json",
                new String(Files.readAllBytes(registryFile.toPath()), StandardCharsets.UTF_8)
        );
    }

    @Test
    public void resolvedPendingEntryIsReleasedAndOldFileCanBeCleanedOnStartup()
            throws Exception {
        File directory = temporaryFolder.newFolder("updates");
        File pending = finalApk(
                directory,
                "formyjob-update-3-pending.apk",
                OLD_ENOUGH
        );
        File newest = finalApk(
                directory,
                "formyjob-update-4-newest.apk",
                NOW - TimeUnit.HOURS.toMillis(2)
        );
        InstallerProtectionRegistry registry = new InstallerProtectionRegistry(
                directory,
                new File(temporaryFolder.getRoot(), "registry.json"),
                () -> NOW
        );
        registry.persistInstallerProtection(
                pending,
                UpdateConstants.APP_PACKAGE_NAME,
                3
        );

        managerWithRegistry(
                directory,
                Long.MAX_VALUE,
                registry
        ).cleanupOnStartup(directory, 3);

        assertTrue(registry.read().getEntries().isEmpty());
        assertFalse(pending.exists());
        assertTrue(newest.exists());
    }

    @Test
    public void unresolvedPendingEntryRemainsProtectedOnStartup() throws Exception {
        File directory = temporaryFolder.newFolder("updates");
        File pending = finalApk(
                directory,
                "formyjob-update-3-pending.apk",
                OLD_ENOUGH
        );
        File newest = finalApk(
                directory,
                "formyjob-update-4-newest.apk",
                NOW - TimeUnit.HOURS.toMillis(2)
        );
        InstallerProtectionRegistry registry = new InstallerProtectionRegistry(
                directory,
                new File(temporaryFolder.getRoot(), "registry.json"),
                () -> NOW
        );
        registry.persistInstallerProtection(
                pending,
                UpdateConstants.APP_PACKAGE_NAME,
                3
        );

        managerWithRegistry(
                directory,
                Long.MAX_VALUE,
                registry
        ).cleanupOnStartup(directory, 2);

        assertEquals(1, registry.read().getEntries().size());
        assertTrue(pending.exists());
        assertTrue(newest.exists());
    }

    private UpdateStorageManager managerWithUsableSpace(
            File directory,
            long usableSpace
    ) {
        return managerWithRegistry(
                directory,
                usableSpace,
                new InstallerProtectionRegistry(directory)
        );
    }

    private UpdateStorageManager managerWithRegistry(
            File directory,
            long usableSpace,
            InstallerProtectionRegistry registry
    ) {
        return new UpdateStorageManager(
                ignored -> usableSpace,
                () -> NOW,
                registry
        );
    }

    private File finalApk(File directory, String name, long lastModified)
            throws Exception {
        File file = AppUpdateTestFixtures.writeTempFile(
                directory,
                name,
                AppUpdateTestFixtures.utf8("apk")
        );
        assertTrue(file.setLastModified(lastModified));
        return file;
    }
}
