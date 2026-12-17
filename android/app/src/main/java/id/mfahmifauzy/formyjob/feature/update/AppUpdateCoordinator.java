package id.mfahmifauzy.formyjob.feature.update;

import androidx.lifecycle.LiveData;
import androidx.lifecycle.MutableLiveData;

import java.io.File;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.atomic.AtomicBoolean;

import id.mfahmifauzy.formyjob.BuildConfig;
import id.mfahmifauzy.formyjob.core.update.DownloadProgressListener;
import id.mfahmifauzy.formyjob.core.update.DownloadUpdateUseCase;
import id.mfahmifauzy.formyjob.core.update.UpdateDownloadException;
import id.mfahmifauzy.formyjob.domain.model.AndroidRelease;
import id.mfahmifauzy.formyjob.domain.usecase.CheckAppUpdateUseCase;

public class AppUpdateCoordinator {
    private final CheckAppUpdateUseCase checkUseCase;
    private final DownloadUpdateUseCase downloadUseCase;
    private final ExecutorService executor;
    private final MutableLiveData<UpdateUiState> state =
            new MutableLiveData<>(UpdateUiState.idle());
    private final AtomicBoolean checkStarted = new AtomicBoolean(false);
    private final AtomicBoolean promptConsumed = new AtomicBoolean(false);
    private final AtomicBoolean downloadInProgress = new AtomicBoolean(false);
    private final AtomicBoolean installerRetryConsumed = new AtomicBoolean(false);

    private volatile UpdateUiState currentState = UpdateUiState.idle();
    private volatile AndroidRelease currentRelease;
    private int nextErrorNonce = 0;
    private int claimedErrorNonce = 0;

    public AppUpdateCoordinator(
            CheckAppUpdateUseCase checkUseCase,
            DownloadUpdateUseCase downloadUseCase,
            ExecutorService executor
    ) {
        this.checkUseCase = checkUseCase;
        this.downloadUseCase = downloadUseCase;
        this.executor = executor;
        scheduleStartupCleanup();
    }

    private void scheduleStartupCleanup() {
        if (downloadUseCase == null || executor == null) {
            return;
        }
        try {
            executor.execute(() -> {
                try {
                    downloadUseCase.cleanupOnStartup();
                } catch (RuntimeException ignored) {
                }
            });
        } catch (RuntimeException ignored) {
        }
    }

    public LiveData<UpdateUiState> getState() {
        return state;
    }

    public void checkOnAppOpen() {
        if (!checkStarted.compareAndSet(false, true)) {
            return;
        }
        if (checkUseCase == null || executor == null) {
            publish(UpdateUiState.checkFailed());
            return;
        }
        executor.execute(() -> {
            try {
                AndroidRelease release = checkUseCase.execute();
                if (checkUseCase.isUpdateAvailable(BuildConfig.VERSION_CODE, release)) {
                    currentRelease = release;
                    publish(UpdateUiState.updateAvailable(release));
                } else {
                    publish(UpdateUiState.upToDate());
                }
            } catch (Exception exception) {
                publish(UpdateUiState.checkFailed());
            }
        });
    }

    public boolean claimPromptForDisplay() {
        return promptConsumed.compareAndSet(false, true);
    }

    public void startDownload() {
        AndroidRelease release = currentRelease;
        if (release == null || executor == null || downloadUseCase == null) {
            reportError("Layanan pembaruan belum tersedia.");
            return;
        }
        if (!downloadInProgress.compareAndSet(false, true)) {
            return;
        }
        publish(UpdateUiState.downloading(release, 0L, release.fileSize));
        executor.execute(() -> {
            UpdateUiState finalState;
            try {
                File apkFile = downloadUseCase.execute(
                        release,
                        BuildConfig.VERSION_CODE,
                        new DownloadProgressListener() {
                            @Override
                            public void onProgress(long bytesDownloaded, long totalBytes) {
                                publish(UpdateUiState.downloading(
                                        release,
                                        bytesDownloaded,
                                        totalBytes
                                ));
                            }

                            @Override
                            public void onVerifying() {
                                publish(UpdateUiState.verifying(release));
                            }
                        }
                );
                finalState = UpdateUiState.readyToInstall(release, apkFile);
            } catch (UpdateDownloadException exception) {
                finalState = createErrorState(release, exception.getMessage());
            } catch (Exception exception) {
                finalState = createErrorState(
                        release,
                        "Pembaruan gagal diproses. Silakan coba lagi."
                );
            }
            downloadInProgress.set(false);
            publish(finalState);
        });
    }

    public void markPermissionRequired() {
        UpdateUiState current = currentState;
        if (current.phase != UpdateUiState.Phase.READY_TO_INSTALL) {
            return;
        }
        publish(UpdateUiState.permissionRequired(current.release, current.apkFile));
    }

    public void markPermissionGranted() {
        UpdateUiState current = currentState;
        if (current.phase != UpdateUiState.Phase.PERMISSION_REQUIRED) {
            return;
        }
        publish(UpdateUiState.readyToInstall(current.release, current.apkFile));
    }

    public void markInstallerLaunched() {
        UpdateUiState current = currentState;
        installerRetryConsumed.set(false);
        publish(UpdateUiState.installerOpened(current.release, current.apkFile));
    }

    public boolean claimInstallerRetryPrompt() {
        return installerRetryConsumed.compareAndSet(false, true);
    }

    public void deferPermission() {
        publish(UpdateUiState.idle());
    }

    public void reportError(String message) {
        publish(createErrorState(
                currentRelease,
                message == null || message.trim().isEmpty()
                        ? "Pembaruan gagal diproses. Silakan coba lagi."
                        : message
        ));
    }

    private void publish(UpdateUiState newState) {
        currentState = newState;
        state.postValue(newState);
    }

    public synchronized boolean claimErrorDialog(int errorNonce) {
        if (errorNonce <= 0 || errorNonce <= claimedErrorNonce) {
            return false;
        }
        claimedErrorNonce = errorNonce;
        return true;
    }

    private synchronized UpdateUiState createErrorState(
            AndroidRelease release,
            String message
    ) {
        nextErrorNonce++;
        return UpdateUiState.error(release, message, nextErrorNonce);
    }
}
