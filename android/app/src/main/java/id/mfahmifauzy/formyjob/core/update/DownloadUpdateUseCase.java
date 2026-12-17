package id.mfahmifauzy.formyjob.core.update;

import android.os.Build;

import java.io.File;
import java.io.IOException;
import java.util.UUID;

import id.mfahmifauzy.formyjob.BuildConfig;
import id.mfahmifauzy.formyjob.domain.model.AndroidRelease;

public final class DownloadUpdateUseCase {
    private final ApkDownloader downloader;
    private final ApkPackageReader packageReader;
    private final File updatesDirectory;
    private final int deviceSdkInt;
    private final UpdateStorageManager storageManager;
    private final InstalledAppVersionProvider installedAppVersionProvider;

    public DownloadUpdateUseCase(
            ApkDownloader downloader,
            ApkPackageReader packageReader,
            File updatesDirectory
    ) {
        this(
                downloader,
                packageReader,
                updatesDirectory,
                Build.VERSION.SDK_INT,
                defaultStorageManager(updatesDirectory),
                defaultInstalledVersionProvider()
        );
    }

    public DownloadUpdateUseCase(
            ApkDownloader downloader,
            ApkPackageReader packageReader,
            File updatesDirectory,
            int deviceSdkInt
    ) {
        this(
                downloader,
                packageReader,
                updatesDirectory,
                deviceSdkInt,
                defaultStorageManager(updatesDirectory),
                defaultInstalledVersionProvider()
        );
    }

    public DownloadUpdateUseCase(
            ApkDownloader downloader,
            ApkPackageReader packageReader,
            File updatesDirectory,
            int deviceSdkInt,
            UpdateStorageManager storageManager
    ) {
        this(
                downloader,
                packageReader,
                updatesDirectory,
                deviceSdkInt,
                storageManager,
                defaultInstalledVersionProvider()
        );
    }

    public DownloadUpdateUseCase(
            ApkDownloader downloader,
            ApkPackageReader packageReader,
            File updatesDirectory,
            int deviceSdkInt,
            UpdateStorageManager storageManager,
            InstalledAppVersionProvider installedAppVersionProvider
    ) {
        this.downloader = downloader;
        this.packageReader = packageReader;
        this.updatesDirectory = updatesDirectory;
        this.deviceSdkInt = deviceSdkInt;
        this.storageManager = storageManager;
        this.installedAppVersionProvider = installedAppVersionProvider;
    }

    private static UpdateStorageManager defaultStorageManager(File updatesDirectory) {
        if (updatesDirectory == null) {
            return null;
        }
        return new UpdateStorageManager(
                new InstallerProtectionRegistry(updatesDirectory)
        );
    }

    private static InstalledAppVersionProvider defaultInstalledVersionProvider() {
        return () -> BuildConfig.VERSION_CODE;
    }

    public void cleanupOnStartup() {
        if (updatesDirectory == null || storageManager == null) {
            return;
        }
        Integer installedVersionCode = null;
        if (installedAppVersionProvider != null) {
            try {
                installedVersionCode =
                        installedAppVersionProvider.getInstalledVersionCode();
            } catch (RuntimeException ignored) {
                installedVersionCode = null;
            }
        }
        if (installedVersionCode != null && installedVersionCode <= 0) {
            installedVersionCode = null;
        }
        synchronized (storageManager.getStorageLock()) {
            storageManager.cleanupOnStartup(updatesDirectory, installedVersionCode);
        }
    }

    public File execute(
            AndroidRelease release,
            int installedVersionCode,
            DownloadProgressListener listener
    ) throws UpdateDownloadException {
        if (release == null) {
            throw new UpdateDownloadException("Informasi pembaruan tidak tersedia.");
        }
        if (downloader == null
                || packageReader == null
                || updatesDirectory == null
                || storageManager == null) {
            throw new UpdateDownloadException("Layanan pembaruan belum tersedia.");
        }
        if (!UpdatePolicy.isSdkCompatible(release.minSdk, deviceSdkInt)) {
            throw new UpdateDownloadException(
                    "Pembaruan ini memerlukan Android API " + release.minSdk
                            + " atau lebih baru, sedangkan perangkat ini menggunakan API "
                            + deviceSdkInt + "."
            );
        }
        synchronized (storageManager.getStorageLock()) {
            return executeLocked(release, installedVersionCode, listener);
        }
    }

    private File executeLocked(
            AndroidRelease release,
            int installedVersionCode,
            DownloadProgressListener listener
    ) throws UpdateDownloadException {
        storageManager.ensureDownloadAllowed();
        if (!updatesDirectory.exists() && !updatesDirectory.mkdirs()) {
            throw new UpdateDownloadException("Penyimpanan pembaruan tidak tersedia.");
        }
        if (!updatesDirectory.isDirectory()) {
            throw new UpdateDownloadException("Penyimpanan pembaruan tidak tersedia.");
        }
        storageManager.cleanupStalePartFiles(updatesDirectory);
        storageManager.ensureSufficientSpace(updatesDirectory, release.fileSize);

        File tempFile = null;
        boolean committed = false;
        try {
            tempFile = File.createTempFile(
                    UpdateConstants.UPDATE_FILE_PREFIX + release.versionCode + "-",
                    ".part",
                    updatesDirectory
            );
            downloader.download(
                    release.downloadUrl,
                    release.filePath,
                    tempFile,
                    release.fileSize,
                    listener
            );
            if (listener != null) {
                listener.onVerifying();
            }
            try {
                FileIntegrityVerifier.verifySizeAndSha256(
                        tempFile,
                        release.fileSize,
                        release.sha256
                );
            } catch (FileIntegrityVerifier.VerificationException exception) {
                throw new UpdateDownloadException(exception.getMessage(), exception);
            }
            try {
                ApkIdentityVerifier.verify(
                        tempFile,
                        packageReader,
                        UpdateConstants.APP_PACKAGE_NAME,
                        release.versionCode,
                        installedVersionCode,
                        deviceSdkInt
                );
            } catch (ApkIdentityVerifier.IdentityException exception) {
                if (exception.getReason()
                        == ApkIdentityVerifier.Reason.MIN_SDK_UNSUPPORTED) {
                    throw new UpdateDownloadException(exception.getMessage(), exception);
                }
                throw new UpdateDownloadException(
                        "File pembaruan tidak valid untuk aplikasi ini.",
                        exception
                );
            }

            File finalFile = new File(
                    updatesDirectory,
                    UpdateConstants.UPDATE_FILE_PREFIX + release.versionCode + "-"
                            + UUID.randomUUID().toString().replace("-", "") + ".apk"
            );
            if (!tempFile.renameTo(finalFile)) {
                throw new UpdateDownloadException("Pembaruan gagal disimpan.");
            }
            committed = true;
            tempFile = null;
            try {
                storageManager.cleanupOldFinalApks(updatesDirectory, finalFile);
            } catch (RuntimeException ignored) {
            }
            return finalFile;
        } catch (UpdateDownloadException exception) {
            deleteQuietly(tempFile);
            throw exception;
        } catch (IOException exception) {
            deleteQuietly(tempFile);
            throw new UpdateDownloadException(
                    "Penyimpanan pembaruan tidak tersedia.",
                    exception
            );
        } catch (RuntimeException exception) {
            deleteQuietly(tempFile);
            throw new UpdateDownloadException(
                    "Terjadi kesalahan saat menyiapkan pembaruan.",
                    exception
            );
        } finally {
            if (!committed) {
                deleteQuietly(tempFile);
            }
        }
    }

    private static void deleteQuietly(File file) {
        if (file != null && file.isFile() && file.exists()) {
            file.delete();
        }
    }
}
