package id.mfahmifauzy.formyjob.feature.update;

import java.io.File;

import id.mfahmifauzy.formyjob.domain.model.AndroidRelease;

public final class UpdateUiState {
    public enum Phase {
        IDLE,
        CHECK_FAILED,
        UP_TO_DATE,
        UPDATE_AVAILABLE,
        DOWNLOADING,
        VERIFYING,
        READY_TO_INSTALL,
        PERMISSION_REQUIRED,
        INSTALLER_OPENED,
        ERROR
    }

    public final Phase phase;
    public final AndroidRelease release;
    public final int progressPercent;
    public final long bytesDownloaded;
    public final long totalBytes;
    public final File apkFile;
    public final String message;
    public final int errorNonce;

    private UpdateUiState(
            Phase phase,
            AndroidRelease release,
            int progressPercent,
            long bytesDownloaded,
            long totalBytes,
            File apkFile,
            String message,
            int errorNonce
    ) {
        this.phase = phase;
        this.release = release;
        this.progressPercent = progressPercent;
        this.bytesDownloaded = bytesDownloaded;
        this.totalBytes = totalBytes;
        this.apkFile = apkFile;
        this.message = message;
        this.errorNonce = errorNonce;
    }

    static UpdateUiState idle() {
        return new UpdateUiState(Phase.IDLE, null, 0, 0, 0, null, null, 0);
    }

    static UpdateUiState checkFailed() {
        return new UpdateUiState(Phase.CHECK_FAILED, null, 0, 0, 0, null, null, 0);
    }

    static UpdateUiState upToDate() {
        return new UpdateUiState(Phase.UP_TO_DATE, null, 0, 0, 0, null, null, 0);
    }

    static UpdateUiState updateAvailable(AndroidRelease release) {
        return new UpdateUiState(
                Phase.UPDATE_AVAILABLE,
                release,
                0,
                0,
                release == null ? 0 : release.fileSize,
                null,
                null,
                0
        );
    }

    static UpdateUiState downloading(
            AndroidRelease release,
            long bytesDownloaded,
            long totalBytes
    ) {
        int percent = totalBytes > 0
                ? (int) Math.min(100L, Math.max(0L, (bytesDownloaded * 100L) / totalBytes))
                : 0;
        return new UpdateUiState(
                Phase.DOWNLOADING,
                release,
                percent,
                bytesDownloaded,
                totalBytes,
                null,
                null,
                0
        );
    }

    static UpdateUiState verifying(AndroidRelease release) {
        long total = release == null ? 0 : release.fileSize;
        return new UpdateUiState(
                Phase.VERIFYING,
                release,
                100,
                total,
                total,
                null,
                null,
                0
        );
    }

    static UpdateUiState readyToInstall(AndroidRelease release, File apkFile) {
        long total = release == null ? 0 : release.fileSize;
        return new UpdateUiState(
                Phase.READY_TO_INSTALL,
                release,
                100,
                total,
                total,
                apkFile,
                null,
                0
        );
    }

    static UpdateUiState permissionRequired(AndroidRelease release, File apkFile) {
        long total = release == null ? 0 : release.fileSize;
        return new UpdateUiState(
                Phase.PERMISSION_REQUIRED,
                release,
                100,
                total,
                total,
                apkFile,
                null,
                0
        );
    }

    static UpdateUiState installerOpened(AndroidRelease release, File apkFile) {
        return new UpdateUiState(
                Phase.INSTALLER_OPENED,
                release,
                100,
                release == null ? 0 : release.fileSize,
                release == null ? 0 : release.fileSize,
                apkFile,
                null,
                0
        );
    }

    static UpdateUiState error(AndroidRelease release, String message, int errorNonce) {
        return new UpdateUiState(
                Phase.ERROR,
                release,
                0,
                0,
                0,
                null,
                message,
                errorNonce
        );
    }
}
