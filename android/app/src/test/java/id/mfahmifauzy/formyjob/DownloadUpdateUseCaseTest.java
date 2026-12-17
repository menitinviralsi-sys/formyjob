package id.mfahmifauzy.formyjob;

import org.junit.Before;
import org.junit.Rule;
import org.junit.Test;
import org.junit.rules.TemporaryFolder;

import java.io.File;
import java.io.FileOutputStream;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicBoolean;

import id.mfahmifauzy.formyjob.core.update.ApkDownloader;
import id.mfahmifauzy.formyjob.core.update.ApkPackageInfo;
import id.mfahmifauzy.formyjob.core.update.ApkPackageReader;
import id.mfahmifauzy.formyjob.core.update.DownloadProgressListener;
import id.mfahmifauzy.formyjob.core.update.DownloadUpdateUseCase;
import id.mfahmifauzy.formyjob.core.update.InstallerProtectionRegistry;
import id.mfahmifauzy.formyjob.core.update.UpdateConstants;
import id.mfahmifauzy.formyjob.core.update.UpdateDownloadException;
import id.mfahmifauzy.formyjob.core.update.UpdateStorageManager;
import id.mfahmifauzy.formyjob.domain.model.AndroidRelease;

import static org.junit.Assert.assertArrayEquals;
import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertThrows;
import static org.junit.Assert.assertTrue;

public class DownloadUpdateUseCaseTest {
    private static final int DEVICE_SDK = 34;

    @Rule
    public TemporaryFolder temporaryFolder = new TemporaryFolder();

    private File updatesDirectory;
    private ApkPackageReader validReader;

    @Before
    public void setUp() throws Exception {
        updatesDirectory = temporaryFolder.newFolder("updates");
        validReader = file -> new ApkPackageInfo(
                UpdateConstants.APP_PACKAGE_NAME,
                3L,
                24
        );
    }

    @Test
    public void matchingSizeHashPackageAndVersionSucceeds() throws Exception {
        byte[] apkBytes = AppUpdateTestFixtures.utf8("verified-apk-content");
        File source = AppUpdateTestFixtures.writeTempFile(
                temporaryFolder.getRoot(),
                "source.apk",
                apkBytes
        );
        AndroidRelease release = AppUpdateTestFixtures.releaseWithContent(source);
        List<String> events = new ArrayList<>();

        File verified = newUseCase(writingDownloader(apkBytes), validReader)
                .execute(release, 2, new RecordingListener(events));

        assertTrue(verified.isFile());
        assertEquals(updatesDirectory, verified.getParentFile());
        assertTrue(verified.getName().endsWith(".apk"));
        assertArrayEquals(apkBytes, Files.readAllBytes(verified.toPath()));
        assertTrue(events.contains("verifying"));
        assertNoLeftoverPartFiles();
    }

    @Test
    public void compatibleMetadataAndApkMinimumSdkAreAccepted() throws Exception {
        byte[] apkBytes = AppUpdateTestFixtures.utf8("compatible-sdk-apk");
        File source = AppUpdateTestFixtures.writeTempFile(
                temporaryFolder.getRoot(),
                "compatible-sdk.apk",
                apkBytes
        );
        AndroidRelease release = releaseWithMinSdk(source, DEVICE_SDK);
        ApkPackageReader compatibleReader = file -> new ApkPackageInfo(
                UpdateConstants.APP_PACKAGE_NAME,
                3L,
                DEVICE_SDK
        );

        File verified = newUseCase(
                writingDownloader(apkBytes),
                compatibleReader
        ).execute(release, 2, null);

        assertTrue(verified.isFile());
        assertNoLeftoverPartFiles();
    }

    @Test
    public void incompatibleMetadataMinimumSdkIsRejectedBeforeDownloading()
            throws Exception {
        byte[] apkBytes = AppUpdateTestFixtures.utf8("incompatible-metadata-apk");
        File source = AppUpdateTestFixtures.writeTempFile(
                temporaryFolder.getRoot(),
                "incompatible-metadata.apk",
                apkBytes
        );
        AndroidRelease release = releaseWithMinSdk(source, DEVICE_SDK + 1);
        File freshDirectory = new File(temporaryFolder.getRoot(), "not-created");
        AtomicBoolean downloadCalled = new AtomicBoolean(false);
        ApkDownloader trackingDownloader =
                (url, path, destination, size, listener) -> downloadCalled.set(true);

        UpdateDownloadException exception = assertThrows(
                UpdateDownloadException.class,
                () -> new DownloadUpdateUseCase(
                        trackingDownloader,
                        validReader,
                        freshDirectory,
                        DEVICE_SDK
                ).execute(release, 2, null)
        );

        assertFalse(downloadCalled.get());
        assertTrue(exception.getMessage().contains("Android API " + (DEVICE_SDK + 1)));
        assertTrue(exception.getMessage().contains("API " + DEVICE_SDK));
        assertFalse(freshDirectory.exists());
    }

    @Test
    public void incompatibleApkMinimumSdkFailsAndLeavesNoFinalApk() throws Exception {
        byte[] apkBytes = AppUpdateTestFixtures.utf8("incompatible-apk-sdk");
        File source = AppUpdateTestFixtures.writeTempFile(
                temporaryFolder.getRoot(),
                "incompatible-apk.apk",
                apkBytes
        );
        AndroidRelease release = AppUpdateTestFixtures.releaseWithContent(source);
        ApkPackageReader incompatibleReader = file -> new ApkPackageInfo(
                UpdateConstants.APP_PACKAGE_NAME,
                3L,
                DEVICE_SDK + 1
        );

        UpdateDownloadException exception = assertThrows(
                UpdateDownloadException.class,
                () -> newUseCase(
                        writingDownloader(apkBytes),
                        incompatibleReader
                ).execute(release, 2, null)
        );

        assertTrue(exception.getMessage().contains("Android API " + (DEVICE_SDK + 1)));
        assertNoArtifacts();
    }

    @Test
    public void insufficientStorageIsRejectedBeforeCreatingPartFile() throws Exception {
        byte[] apkBytes = AppUpdateTestFixtures.utf8("storage-apk");
        File source = AppUpdateTestFixtures.writeTempFile(
                temporaryFolder.getRoot(),
                "storage.apk",
                apkBytes
        );
        AndroidRelease release = AppUpdateTestFixtures.releaseWithContent(source);
        AtomicBoolean downloadCalled = new AtomicBoolean(false);
        ApkDownloader trackingDownloader =
                (url, path, destination, size, listener) -> downloadCalled.set(true);
        UpdateStorageManager storageManager = new UpdateStorageManager(
                directory -> 0L,
                System::currentTimeMillis,
                new InstallerProtectionRegistry(updatesDirectory)
        );

        UpdateDownloadException exception = assertThrows(
                UpdateDownloadException.class,
                () -> new DownloadUpdateUseCase(
                        trackingDownloader,
                        validReader,
                        updatesDirectory,
                        DEVICE_SDK,
                        storageManager
                ).execute(release, 2, null)
        );

        assertFalse(downloadCalled.get());
        assertTrue(exception.getMessage().toLowerCase().contains("ruang penyimpanan"));
        assertNoArtifacts();
    }

    @Test
    public void cleanupOnStartupRemovesStalePartFiles() throws Exception {
        File stalePart = AppUpdateTestFixtures.writeTempFile(
                updatesDirectory,
                "formyjob-update-3-stale.part",
                AppUpdateTestFixtures.utf8("partial")
        );
        File existingFinal = AppUpdateTestFixtures.writeTempFile(
                updatesDirectory,
                "formyjob-update-3-existing.apk",
                AppUpdateTestFixtures.utf8("complete")
        );

        new DownloadUpdateUseCase(
                null,
                null,
                updatesDirectory,
                DEVICE_SDK
        ).cleanupOnStartup();

        assertFalse(stalePart.exists());
        assertTrue(existingFinal.exists());
    }

    @Test
    public void successfulDownloadCleansOldFinalApk() throws Exception {
        File oldFinal = AppUpdateTestFixtures.writeTempFile(
                updatesDirectory,
                "formyjob-update-2-old.apk",
                AppUpdateTestFixtures.utf8("old-apk")
        );
        long oldTimestamp = System.currentTimeMillis()
                - TimeUnit.HOURS.toMillis(48);
        assertTrue(oldFinal.setLastModified(oldTimestamp));

        byte[] apkBytes = AppUpdateTestFixtures.utf8("new-verified-apk");
        File source = AppUpdateTestFixtures.writeTempFile(
                temporaryFolder.getRoot(),
                "new-source.apk",
                apkBytes
        );
        AndroidRelease release = AppUpdateTestFixtures.releaseWithContent(source);

        File verified = newUseCase(writingDownloader(apkBytes), validReader)
                .execute(release, 2, null);

        assertTrue(verified.isFile());
        assertFalse(oldFinal.exists());
    }

    @Test
    public void mismatchingHashFailsAndDeletesTemporaryFile() throws Exception {
        byte[] apkBytes = AppUpdateTestFixtures.utf8("same-size-content");
        AndroidRelease release = new AndroidRelease(
                "android",
                3,
                "1.0.2",
                AppUpdateTestFixtures.FILE_PATH,
                apkBytes.length,
                AppUpdateTestFixtures.SAMPLE_SHA256,
                24,
                null,
                "Catatan",
                "2026-12-16T09:30:00Z",
                AppUpdateTestFixtures.DOWNLOAD_URL
        );

        UpdateDownloadException exception = assertThrows(
                UpdateDownloadException.class,
                () -> newUseCase(writingDownloader(apkBytes), validReader)
                        .execute(release, 2, null)
        );
        assertTrue(exception.getMessage().toLowerCase().contains("checksum"));
        assertNoArtifacts();
    }

    @Test
    public void mismatchingSizeFailsAndDeletesTemporaryFile() throws Exception {
        byte[] apkBytes = AppUpdateTestFixtures.utf8("short");
        byte[] biggerBytes = AppUpdateTestFixtures.utf8("longer-content");
        AndroidRelease release = new AndroidRelease(
                "android",
                3,
                "1.0.2",
                AppUpdateTestFixtures.FILE_PATH,
                biggerBytes.length,
                AppUpdateTestFixtures.SAMPLE_SHA256,
                24,
                null,
                "Catatan",
                "2026-12-16T09:30:00Z",
                AppUpdateTestFixtures.DOWNLOAD_URL
        );

        UpdateDownloadException exception = assertThrows(
                UpdateDownloadException.class,
                () -> newUseCase(writingDownloader(apkBytes), validReader)
                        .execute(release, 2, null)
        );
        assertTrue(exception.getMessage().toLowerCase().contains("ukuran"));
        assertNoArtifacts();
    }

    @Test
    public void packageIdMismatchFailsAndDeletesTemporaryFile() throws Exception {
        byte[] apkBytes = AppUpdateTestFixtures.utf8("verified-apk-content");
        File source = AppUpdateTestFixtures.writeTempFile(
                temporaryFolder.getRoot(),
                "package-source.apk",
                apkBytes
        );
        AndroidRelease release = AppUpdateTestFixtures.releaseWithContent(source);
        ApkPackageReader wrongPackage =
                file -> new ApkPackageInfo("com.other.package", 3L, 24);

        UpdateDownloadException exception = assertThrows(
                UpdateDownloadException.class,
                () -> newUseCase(writingDownloader(apkBytes), wrongPackage)
                        .execute(release, 2, null)
        );
        assertTrue(exception.getMessage().toLowerCase().contains("tidak valid"));
        assertNoArtifacts();
    }

    @Test
    public void apkVersionCodeMismatchWithMetadataFailsAndDeletesTemporaryFile()
            throws Exception {
        byte[] apkBytes = AppUpdateTestFixtures.utf8("verified-apk-content");
        File source = AppUpdateTestFixtures.writeTempFile(
                temporaryFolder.getRoot(),
                "version-source.apk",
                apkBytes
        );
        AndroidRelease release = AppUpdateTestFixtures.releaseWithContent(source);
        ApkPackageReader wrongVersion =
                file -> new ApkPackageInfo(UpdateConstants.APP_PACKAGE_NAME, 4L, 24);

        UpdateDownloadException exception = assertThrows(
                UpdateDownloadException.class,
                () -> newUseCase(writingDownloader(apkBytes), wrongVersion)
                        .execute(release, 2, null)
        );
        assertTrue(exception.getMessage().toLowerCase().contains("tidak valid"));
        assertNoArtifacts();
    }

    @Test
    public void downloadFailureLeavesNoTemporaryArtifact() throws Exception {
        byte[] apkBytes = AppUpdateTestFixtures.utf8("verified-apk-content");
        File source = AppUpdateTestFixtures.writeTempFile(
                temporaryFolder.getRoot(),
                "network-source.apk",
                apkBytes
        );
        AndroidRelease release = AppUpdateTestFixtures.releaseWithContent(source);
        ApkDownloader failingDownloader = (url, path, destination, size, listener) -> {
            try {
                Files.write(destination.toPath(), new byte[]{1, 2, 3});
            } catch (IOException exception) {
                throw new UpdateDownloadException("Gagal menulis file sementara.");
            }
            throw new UpdateDownloadException("Unduhan pembaruan gagal.");
        };

        UpdateDownloadException exception = assertThrows(
                UpdateDownloadException.class,
                () -> newUseCase(failingDownloader, validReader)
                        .execute(release, 2, null)
        );
        assertTrue(exception.getMessage().contains("Unduhan"));
        assertNoArtifacts();
    }

    @Test
    public void corruptRegistryStopsStartupCleanupWithoutTouchingFiles()
            throws Exception {
        File registryFile = new File(temporaryFolder.getRoot(), "corrupt-registry.json");
        Files.write(
                registryFile.toPath(),
                "{corrupt".getBytes(StandardCharsets.UTF_8)
        );
        File stalePart = AppUpdateTestFixtures.writeTempFile(
                updatesDirectory,
                "formyjob-update-3-stale.part",
                AppUpdateTestFixtures.utf8("partial")
        );
        File oldFinal = AppUpdateTestFixtures.writeTempFile(
                updatesDirectory,
                "formyjob-update-2-old.apk",
                AppUpdateTestFixtures.utf8("old")
        );
        InstallerProtectionRegistry registry = new InstallerProtectionRegistry(
                updatesDirectory,
                registryFile,
                System::currentTimeMillis
        );
        UpdateStorageManager storageManager = new UpdateStorageManager(
                directory -> Long.MAX_VALUE,
                System::currentTimeMillis,
                registry
        );

        new DownloadUpdateUseCase(
                null,
                null,
                updatesDirectory,
                DEVICE_SDK,
                storageManager,
                () -> 99
        ).cleanupOnStartup();

        assertTrue(stalePart.exists());
        assertTrue(oldFinal.exists());
        assertEquals(
                "{corrupt",
                new String(Files.readAllBytes(registryFile.toPath()), StandardCharsets.UTF_8)
        );
    }

    @Test
    public void startupCleanupUsesInstalledVersionProviderToReleaseRecord()
            throws Exception {
        File registryFile = new File(temporaryFolder.getRoot(), "startup-registry.json");
        InstallerProtectionRegistry registry = new InstallerProtectionRegistry(
                updatesDirectory,
                registryFile,
                System::currentTimeMillis
        );
        File pending = AppUpdateTestFixtures.writeTempFile(
                updatesDirectory,
                "formyjob-update-3-pending.apk",
                AppUpdateTestFixtures.utf8("pending")
        );
        assertTrue(pending.setLastModified(
                System.currentTimeMillis() - TimeUnit.HOURS.toMillis(48)
        ));
        File newest = AppUpdateTestFixtures.writeTempFile(
                updatesDirectory,
                "formyjob-update-4-newest.apk",
                AppUpdateTestFixtures.utf8("newest")
        );
        assertTrue(newest.setLastModified(
                System.currentTimeMillis() - TimeUnit.HOURS.toMillis(2)
        ));
        registry.persistInstallerProtection(
                pending,
                UpdateConstants.APP_PACKAGE_NAME,
                3
        );
        UpdateStorageManager storageManager = new UpdateStorageManager(
                directory -> Long.MAX_VALUE,
                System::currentTimeMillis,
                registry
        );

        new DownloadUpdateUseCase(
                null,
                null,
                updatesDirectory,
                DEVICE_SDK,
                storageManager,
                () -> 3
        ).cleanupOnStartup();

        assertTrue(registry.read().getEntries().isEmpty());
        assertFalse(pending.exists());
        assertTrue(newest.exists());
    }

    @Test
    public void excessPendingInstallerFilesBlockNewDownloadBeforeCreatingPart()
            throws Exception {
        File registryFile = new File(temporaryFolder.getRoot(), "capacity-registry.json");
        InstallerProtectionRegistry registry = new InstallerProtectionRegistry(
                updatesDirectory,
                registryFile,
                System::currentTimeMillis
        );
        List<File> pendingFiles = new ArrayList<>();
        for (int index = 0; index < InstallerProtectionRegistry.MAX_PENDING_INSTALLER_APKS; index++) {
            File pending = AppUpdateTestFixtures.writeTempFile(
                    updatesDirectory,
                    "formyjob-update-" + (index + 3) + "-pending" + index + ".apk",
                    AppUpdateTestFixtures.utf8("pending-" + index)
            );
            pendingFiles.add(pending);
            registry.persistInstallerProtection(
                    pending,
                    UpdateConstants.APP_PACKAGE_NAME,
                    index + 3
            );
        }
        byte[] apkBytes = AppUpdateTestFixtures.utf8("new-download");
        File source = AppUpdateTestFixtures.writeTempFile(
                temporaryFolder.getRoot(),
                "capacity-source.apk",
                apkBytes
        );
        AndroidRelease release = AppUpdateTestFixtures.releaseWithContent(source);
        AtomicBoolean downloadCalled = new AtomicBoolean(false);
        ApkDownloader trackingDownloader = (url, path, destination, size, listener) ->
                downloadCalled.set(true);
        UpdateStorageManager storageManager = new UpdateStorageManager(
                directory -> Long.MAX_VALUE,
                System::currentTimeMillis,
                registry
        );

        UpdateDownloadException exception = assertThrows(
                UpdateDownloadException.class,
                () -> new DownloadUpdateUseCase(
                        trackingDownloader,
                        validReader,
                        updatesDirectory,
                        DEVICE_SDK,
                        storageManager,
                        () -> 2
                ).execute(release, 2, null)
        );

        assertTrue(exception.getMessage().contains("Terlalu banyak"));
        assertFalse(downloadCalled.get());
        for (File pending : pendingFiles) {
            assertTrue(pending.exists());
        }
        assertNoLeftoverPartFiles();
        assertEquals(
                InstallerProtectionRegistry.MAX_PENDING_INSTALLER_APKS,
                registry.read().getEntries().size()
        );
    }

    @Test
    public void concurrentCleanupDoesNotDeleteActivePartDuringDownload()
            throws Exception {
        byte[] apkBytes = AppUpdateTestFixtures.utf8("active-part-payload");
        File source = AppUpdateTestFixtures.writeTempFile(
                temporaryFolder.getRoot(),
                "active-source.apk",
                apkBytes
        );
        AndroidRelease release = AppUpdateTestFixtures.releaseWithContent(source);
        File registryFile = new File(temporaryFolder.getRoot(), "active-registry.json");
        InstallerProtectionRegistry registry = new InstallerProtectionRegistry(
                updatesDirectory,
                registryFile,
                System::currentTimeMillis
        );
        UpdateStorageManager storageManager = new UpdateStorageManager(
                directory -> Long.MAX_VALUE,
                System::currentTimeMillis,
                registry
        );
        CountDownLatch partCreated = new CountDownLatch(1);
        CountDownLatch allowDownloadFinish = new CountDownLatch(1);
        ApkDownloader blockingDownloader = (url, path, destination, size, listener) -> {
            try (FileOutputStream output = new FileOutputStream(destination, false)) {
                output.write(apkBytes);
                output.flush();
            } catch (IOException exception) {
                throw new UpdateDownloadException("Gagal menulis file sementara.", exception);
            }
            partCreated.countDown();
            try {
                if (!allowDownloadFinish.await(5, TimeUnit.SECONDS)) {
                    throw new UpdateDownloadException("Waktu tunggu habis.");
                }
            } catch (InterruptedException exception) {
                Thread.currentThread().interrupt();
                throw new UpdateDownloadException("Unduhan terganggu.", exception);
            }
        };
        DownloadUpdateUseCase useCase = new DownloadUpdateUseCase(
                blockingDownloader,
                validReader,
                updatesDirectory,
                DEVICE_SDK,
                storageManager,
                () -> 2
        );
        ExecutorService executor = Executors.newFixedThreadPool(2);
        try {
            Future<File> downloadFuture = executor.submit(() -> {
                try {
                    return useCase.execute(release, 2, null);
                } catch (UpdateDownloadException exception) {
                    throw new RuntimeException(exception);
                }
            });
            assertTrue(partCreated.await(5, TimeUnit.SECONDS));
            File[] activeParts = updatesDirectory.listFiles(
                    (dir, name) -> name.startsWith("formyjob-update-")
                            && name.endsWith(".part")
            );
            assertTrue(activeParts != null && activeParts.length == 1);
            CountDownLatch cleanupStarted = new CountDownLatch(1);
            Future<?> cleanupFuture = executor.submit(() -> {
                cleanupStarted.countDown();
                storageManager.cleanupStalePartFiles(updatesDirectory);
                storageManager.cleanupOldFinalApks(updatesDirectory, null);
            });
            assertTrue(cleanupStarted.await(5, TimeUnit.SECONDS));
            Thread.sleep(150L);
            assertFalse(cleanupFuture.isDone());
            assertTrue(activeParts[0].exists());

            allowDownloadFinish.countDown();
            File finalFile = downloadFuture.get(5, TimeUnit.SECONDS);
            cleanupFuture.get(5, TimeUnit.SECONDS);

            assertTrue(finalFile.isFile());
            assertNoLeftoverPartFiles();
        } finally {
            allowDownloadFinish.countDown();
            executor.shutdownNow();
            executor.awaitTermination(5, TimeUnit.SECONDS);
        }
    }

    private DownloadUpdateUseCase newUseCase(
            ApkDownloader downloader,
            ApkPackageReader packageReader
    ) {
        return new DownloadUpdateUseCase(
                downloader,
                packageReader,
                updatesDirectory,
                DEVICE_SDK
        );
    }

    private AndroidRelease releaseWithMinSdk(File source, int minSdk) throws IOException {
        AndroidRelease release = AppUpdateTestFixtures.releaseWithContent(source);
        return new AndroidRelease(
                release.platform,
                release.versionCode,
                release.versionName,
                release.filePath,
                release.fileSize,
                release.sha256,
                minSdk,
                release.minimumSupportedVersionCode,
                release.releaseNotes,
                release.publishedAt,
                release.downloadUrl
        );
    }

    private ApkDownloader writingDownloader(byte[] bytes) {
        return (url, path, destination, size, listener) -> {
            try (FileOutputStream output = new FileOutputStream(destination, false)) {
                output.write(bytes);
                output.flush();
            } catch (IOException exception) {
                throw new UpdateDownloadException("Gagal menulis file sementara.");
            }
            if (listener != null) {
                listener.onProgress(bytes.length, size);
            }
        };
    }

    private void assertNoLeftoverPartFiles() {
        File[] files = updatesDirectory.listFiles();
        if (files == null) {
            return;
        }
        for (File file : files) {
            assertFalse(file.getName().endsWith(".part"));
        }
    }

    private void assertNoArtifacts() {
        File[] files = updatesDirectory.listFiles();
        if (files != null) {
            assertEquals(0, files.length);
        }
    }

    private static final class RecordingListener implements DownloadProgressListener {
        private final List<String> events;

        private RecordingListener(List<String> events) {
            this.events = events;
        }

        @Override
        public void onProgress(long bytesDownloaded, long totalBytes) {
            events.add("progress");
        }

        @Override
        public void onVerifying() {
            events.add("verifying");
        }
    }
}
