package id.mfahmifauzy.formyjob.core.update;

import java.io.File;
import java.io.IOException;
import java.util.ArrayList;
import java.util.List;
import java.util.regex.Pattern;

public final class UpdateStorageManager {
    public interface SpaceProvider {
        long getUsableSpace(File directory);
    }

    public interface Clock {
        long currentTimeMillis();
    }

    public static final long MIN_FREE_SPACE_RESERVE_BYTES = 50L * 1024L * 1024L;
    public static final long FINAL_APK_RETENTION_MILLIS = 24L * 60L * 60L * 1000L;
    public static final int MAX_UNPROTECTED_FINAL_APKS = 2;

    private static final Pattern MANAGED_FINAL_APK = Pattern.compile(
            "^formyjob-update-\\d+-[A-Za-z0-9_-]+\\.apk$"
    );
    private static final Pattern MANAGED_PART_FILE = Pattern.compile(
            "^formyjob-update-\\d+-[A-Za-z0-9_-]+\\.part$"
    );

    private final SpaceProvider spaceProvider;
    private final Clock clock;
    private final InstallerProtectionRegistry protectionRegistry;

    public UpdateStorageManager(InstallerProtectionRegistry protectionRegistry) {
        this(File::getUsableSpace, System::currentTimeMillis, protectionRegistry);
    }

    public UpdateStorageManager(
            SpaceProvider spaceProvider,
            Clock clock,
            InstallerProtectionRegistry protectionRegistry
    ) {
        if (spaceProvider == null || clock == null || protectionRegistry == null) {
            throw new IllegalArgumentException("Konfigurasi penyimpanan tidak valid.");
        }
        this.spaceProvider = spaceProvider;
        this.clock = clock;
        this.protectionRegistry = protectionRegistry;
    }

    public Object getStorageLock() {
        return protectionRegistry.getLock();
    }

    public void ensureSufficientSpace(File directory, long expectedSize)
            throws UpdateDownloadException {
        if (directory == null || !directory.isDirectory()) {
            throw new UpdateDownloadException("Penyimpanan pembaruan tidak tersedia.");
        }
        if (expectedSize < 1
                || expectedSize > Long.MAX_VALUE - MIN_FREE_SPACE_RESERVE_BYTES) {
            throw new UpdateDownloadException("Ukuran pembaruan tidak valid.");
        }
        long requiredSpace = expectedSize + MIN_FREE_SPACE_RESERVE_BYTES;
        long usableSpace;
        try {
            usableSpace = spaceProvider.getUsableSpace(directory);
        } catch (RuntimeException exception) {
            throw new UpdateDownloadException(
                    "Ruang penyimpanan pembaruan tidak dapat diperiksa.",
                    exception
            );
        }
        if (usableSpace < requiredSpace) {
            throw new UpdateDownloadException(
                    "Ruang penyimpanan tidak cukup untuk mengunduh pembaruan. "
                            + "Kosongkan ruang penyimpanan lalu coba lagi."
            );
        }
    }

    public void ensureDownloadAllowed() throws UpdateDownloadException {
        try {
            protectionRegistry.ensureCanCreateNewDownload();
        } catch (InstallerProtectionRegistry.RegistryException exception) {
            throw new UpdateDownloadException(exception.getMessage(), exception);
        }
    }

    public void cleanupOnStartup(File directory, Integer installedVersionCode) {
        synchronized (protectionRegistry.getLock()) {
            InstallerProtectionRegistry.StartupResult startupResult =
                    protectionRegistry.reconcileOnStartup(installedVersionCode);
            if (!startupResult.isCleanupAllowed()) {
                return;
            }
            if (directory == null || !directory.isDirectory()) {
                return;
            }
            cleanupStalePartFilesLocked(directory);
            cleanupOldFinalApksLocked(directory, null);
        }
    }

    public void cleanupStalePartFiles(File directory) {
        synchronized (protectionRegistry.getLock()) {
            InstallerProtectionRegistry.ReadResult registryResult =
                    protectionRegistry.read();
            if (!registryResult.isTrusted()) {
                return;
            }
            cleanupStalePartFilesLocked(directory);
        }
    }

    private void cleanupStalePartFilesLocked(File directory) {
        if (directory == null || !directory.isDirectory()) {
            return;
        }
        File[] files = directory.listFiles();
        if (files == null) {
            return;
        }
        for (File file : files) {
            if (isManagedPartFile(file)) {
                deleteQuietly(file);
            }
        }
    }

    public void cleanupOldFinalApks(File directory, File protectedApk) {
        synchronized (protectionRegistry.getLock()) {
            InstallerProtectionRegistry.ReadResult registryResult =
                    protectionRegistry.read();
            if (!registryResult.isTrusted()) {
                return;
            }
            cleanupOldFinalApksLocked(directory, protectedApk);
        }
    }

    private void cleanupOldFinalApksLocked(File directory, File protectedApk) {
        if (directory == null || !directory.isDirectory()) {
            return;
        }
        InstallerProtectionRegistry.ReadResult registryResult =
                protectionRegistry.read();
        if (!registryResult.isTrusted()) {
            return;
        }
        List<File> protectedFiles = new ArrayList<>();
        for (InstallerProtectionRegistry.Entry entry : registryResult.getEntries()) {
            protectedFiles.add(protectionRegistry.resolveEntryFile(entry));
        }
        File[] files = directory.listFiles();
        if (files == null) {
            return;
        }
        List<File> finalApks = new ArrayList<>();
        for (File file : files) {
            if (isManagedFinalApk(file)) {
                finalApks.add(file);
            }
        }
        if (finalApks.isEmpty()) {
            return;
        }
        finalApks.sort((first, second) -> {
            int byModified = Long.compare(second.lastModified(), first.lastModified());
            if (byModified != 0) {
                return byModified;
            }
            return second.getName().compareTo(first.getName());
        });
        File newestOverall = finalApks.get(0);
        List<File> unprotectedFinalApks = new ArrayList<>();
        for (File file : finalApks) {
            if (isSameFile(file, protectedApk) || isSameAnyFile(file, protectedFiles)) {
                continue;
            }
            unprotectedFinalApks.add(file);
        }
        if (unprotectedFinalApks.isEmpty()) {
            return;
        }
        long now = clock.currentTimeMillis();
        int keptUnprotected = 0;
        for (File candidate : unprotectedFinalApks) {
            if (isSameFile(candidate, newestOverall)) {
                keptUnprotected++;
                continue;
            }
            if (keptUnprotected < MAX_UNPROTECTED_FINAL_APKS
                    && isWithinRetentionGrace(candidate.lastModified(), now)) {
                keptUnprotected++;
                continue;
            }
            deleteQuietly(candidate);
        }
    }

    private static boolean isManagedFinalApk(File file) {
        if (file == null || !file.isFile()) {
            return false;
        }
        return MANAGED_FINAL_APK.matcher(file.getName()).matches();
    }

    private static boolean isManagedPartFile(File file) {
        if (file == null || !file.isFile()) {
            return false;
        }
        return MANAGED_PART_FILE.matcher(file.getName()).matches();
    }

    private boolean isWithinRetentionGrace(long lastModified, long now) {
        if (lastModified <= 0 || now <= lastModified) {
            return true;
        }
        return now - lastModified < FINAL_APK_RETENTION_MILLIS;
    }

    private static boolean isSameAnyFile(File candidate, List<File> protectedFiles) {
        for (File protectedFile : protectedFiles) {
            if (isSameFile(candidate, protectedFile)) {
                return true;
            }
        }
        return false;
    }

    private static boolean isSameFile(File first, File second) {
        if (first == null || second == null) {
            return false;
        }
        try {
            return first.getCanonicalFile().equals(second.getCanonicalFile());
        } catch (IOException exception) {
            return first.getAbsoluteFile().equals(second.getAbsoluteFile());
        }
    }

    private static void deleteQuietly(File file) {
        if (file != null && file.isFile() && file.exists()) {
            file.delete();
        }
    }
}
