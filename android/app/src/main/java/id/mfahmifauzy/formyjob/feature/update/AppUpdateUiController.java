package id.mfahmifauzy.formyjob.feature.update;

import android.view.LayoutInflater;
import android.view.View;
import android.widget.TextView;

import androidx.appcompat.app.AlertDialog;
import androidx.appcompat.app.AppCompatActivity;

import com.google.android.material.dialog.MaterialAlertDialogBuilder;
import com.google.android.material.progressindicator.LinearProgressIndicator;

import id.mfahmifauzy.formyjob.R;
import id.mfahmifauzy.formyjob.core.update.AndroidUpdateInstaller;
import id.mfahmifauzy.formyjob.core.update.InstallerProtectionRegistry;
import id.mfahmifauzy.formyjob.domain.model.AndroidRelease;

public final class AppUpdateUiController {
    private enum DialogKind {
        NONE,
        UPDATE_PROMPT,
        PROGRESS,
        PERMISSION,
        INSTALLER_RETRY,
        ERROR
    }

    private final AppCompatActivity activity;
    private final AppUpdateCoordinator coordinator;
    private final AndroidUpdateInstaller installer;

    private AlertDialog activeDialog;
    private DialogKind activeDialogKind = DialogKind.NONE;
    private boolean resumed;
    private boolean awaitingPermissionReturn;
    private boolean installerLaunchStarted;
    private boolean awaitingInstallerReturn;
    private boolean disposed;
    private UpdateUiState latestState;

    public AppUpdateUiController(
            AppCompatActivity activity,
            AppUpdateCoordinator coordinator,
            InstallerProtectionRegistry protectionRegistry
    ) {
        this.activity = activity;
        this.coordinator = coordinator;
        this.installer = new AndroidUpdateInstaller(activity, protectionRegistry);
    }

    public void bind() {
        coordinator.checkOnAppOpen();
        coordinator.getState().observe(activity, state -> {
            latestState = state;
            renderIfResumed();
        });
    }

    public void onResume() {
        if (disposed) {
            return;
        }
        resumed = true;
        if (awaitingPermissionReturn) {
            awaitingPermissionReturn = false;
            if (installer.canRequestPackageInstalls()) {
                coordinator.markPermissionGranted();
            }
        }
        if (awaitingInstallerReturn) {
            awaitingInstallerReturn = false;
            installerLaunchStarted = false;
        }
        renderIfResumed();
    }

    public void onPause() {
        resumed = false;
        if (installerLaunchStarted) {
            awaitingInstallerReturn = true;
        }
    }

    public void onDestroy() {
        disposed = true;
        resumed = false;
        dismissActiveDialog();
    }

    private void renderIfResumed() {
        if (!resumed || disposed || activity.isFinishing() || activity.isDestroyed()) {
            return;
        }
        UpdateUiState state = latestState;
        if (state == null) {
            return;
        }
        switch (state.phase) {
            case UPDATE_AVAILABLE:
                renderUpdatePrompt(state);
                break;
            case DOWNLOADING:
            case VERIFYING:
                renderProgress(state);
                break;
            case READY_TO_INSTALL:
                renderReadyToInstall(state);
                break;
            case PERMISSION_REQUIRED:
                renderPermissionRequired();
                break;
            case INSTALLER_OPENED:
                renderInstallerOpened(state);
                break;
            case ERROR:
                renderError(state);
                break;
            case IDLE:
            case CHECK_FAILED:
            case UP_TO_DATE:
            default:
                dismissActiveDialog();
                break;
        }
    }

    private void renderUpdatePrompt(UpdateUiState state) {
        if (activeDialogKind == DialogKind.UPDATE_PROMPT
                && activeDialog != null
                && activeDialog.isShowing()) {
            return;
        }
        if (!coordinator.claimPromptForDisplay() || state.release == null) {
            return;
        }
        showUpdateDialog(state.release);
    }

    private void renderProgress(UpdateUiState state) {
        if (activeDialogKind == DialogKind.PROGRESS
                && activeDialog != null
                && activeDialog.isShowing()) {
            updateProgressDialog(state);
            return;
        }
        showProgressDialog(state);
    }

    private void renderReadyToInstall(UpdateUiState state) {
        if (installerLaunchStarted) {
            return;
        }
        if (!installer.canRequestPackageInstalls()) {
            dismissActiveDialog();
            coordinator.markPermissionRequired();
            return;
        }
        if (state.release == null) {
            coordinator.reportError(activity.getString(R.string.update_error_generic));
            return;
        }
        if (state.apkFile == null || !state.apkFile.isFile()) {
            coordinator.reportError(activity.getString(R.string.update_error_generic));
            return;
        }
        dismissActiveDialog();
        installerLaunchStarted = true;
        try {
            installer.launchInstaller(
                    activity,
                    state.apkFile,
                    state.release.versionCode
            );
            coordinator.markInstallerLaunched();
        } catch (InstallerProtectionRegistry.RegistryException exception) {
            installerLaunchStarted = false;
            coordinator.reportError(
                    exception.getMessage() == null
                            ? activity.getString(
                                    R.string.update_error_installer_protection
                            )
                            : exception.getMessage()
            );
        } catch (RuntimeException exception) {
            installerLaunchStarted = false;
            coordinator.reportError(activity.getString(R.string.update_error_installer));
        }
    }

    private void renderInstallerOpened(UpdateUiState state) {
        if (installerLaunchStarted) {
            dismissActiveDialog();
            return;
        }
        if (state.apkFile == null || !state.apkFile.isFile()) {
            dismissActiveDialog();
            return;
        }
        if (activeDialogKind == DialogKind.INSTALLER_RETRY
                && activeDialog != null
                && activeDialog.isShowing()) {
            return;
        }
        if (!coordinator.claimInstallerRetryPrompt()) {
            dismissActiveDialog();
            return;
        }
        showInstallerRetryDialog(state);
    }

    private void showInstallerRetryDialog(UpdateUiState state) {
        AlertDialog dialog = new MaterialAlertDialogBuilder(activity)
                .setTitle(R.string.update_retry_title)
                .setMessage(R.string.update_retry_message)
                .setCancelable(true)
                .setNegativeButton(R.string.update_button_later, (d, which) ->
                        dismissActiveDialog())
                .setPositiveButton(R.string.update_retry_launch, (d, which) -> {
                    dismissActiveDialog();
                    renderReadyToInstall(state);
                })
                .setOnCancelListener(d -> dismissActiveDialog())
                .create();
        dialog.setCanceledOnTouchOutside(true);
        setActiveDialog(dialog, DialogKind.INSTALLER_RETRY);
    }

    private void renderPermissionRequired() {
        if (installer.canRequestPackageInstalls()) {
            coordinator.markPermissionGranted();
            return;
        }
        if (activeDialogKind == DialogKind.PERMISSION
                && activeDialog != null
                && activeDialog.isShowing()) {
            return;
        }
        showPermissionDialog();
    }

    private void renderError(UpdateUiState state) {
        if (!coordinator.claimErrorDialog(state.errorNonce)) {
            return;
        }
        dismissActiveDialog();
        showErrorDialog(state);
    }

    private void showUpdateDialog(AndroidRelease release) {
        View content = LayoutInflater.from(activity)
                .inflate(R.layout.dialog_app_update, null, false);
        TextView version = content.findViewById(R.id.update_dialog_version);
        TextView notes = content.findViewById(R.id.update_dialog_notes);
        version.setText(activity.getString(
                R.string.update_version_format,
                release.versionName
        ));
        String releaseNotes = release.releaseNotes == null
                ? ""
                : release.releaseNotes.trim();
        notes.setText(releaseNotes.isEmpty()
                ? activity.getString(R.string.update_notes_empty)
                : releaseNotes);

        AlertDialog dialog = new MaterialAlertDialogBuilder(activity)
                .setView(content)
                .setCancelable(true)
                .create();
        content.findViewById(R.id.update_dialog_later).setOnClickListener(view -> {
            dismissActiveDialog();
        });
        content.findViewById(R.id.update_dialog_update).setOnClickListener(view -> {
            dismissActiveDialog();
            coordinator.startDownload();
        });
        setActiveDialog(dialog, DialogKind.UPDATE_PROMPT);
    }

    private void showProgressDialog(UpdateUiState state) {
        View content = LayoutInflater.from(activity)
                .inflate(R.layout.dialog_app_update_progress, null, false);
        AlertDialog dialog = new MaterialAlertDialogBuilder(activity)
                .setView(content)
                .setCancelable(false)
                .create();
        setActiveDialog(dialog, DialogKind.PROGRESS);
        updateProgressDialog(state);
    }

    private void updateProgressDialog(UpdateUiState state) {
        if (activeDialog == null) {
            return;
        }
        TextView title = activeDialog.findViewById(R.id.update_progress_title);
        TextView message = activeDialog.findViewById(R.id.update_progress_message);
        LinearProgressIndicator progress =
                activeDialog.findViewById(R.id.update_progress_bar);
        if (title == null || message == null || progress == null) {
            return;
        }
        if (state.phase == UpdateUiState.Phase.VERIFYING) {
            title.setText(R.string.update_verifying_title);
            message.setText(R.string.update_verifying_message);
            progress.setIndeterminate(true);
        } else {
            title.setText(R.string.update_download_title);
            message.setText(activity.getString(
                    R.string.update_download_progress_format,
                    state.progressPercent
            ));
            progress.setIndeterminate(false);
            progress.setProgressCompat(state.progressPercent, true);
        }
    }

    private void showPermissionDialog() {
        AlertDialog dialog = new MaterialAlertDialogBuilder(activity)
                .setTitle(R.string.update_permission_title)
                .setMessage(R.string.update_permission_message)
                .setCancelable(true)
                .setNegativeButton(R.string.update_button_later, (d, which) -> {
                    dismissActiveDialog();
                    coordinator.deferPermission();
                })
                .setPositiveButton(R.string.update_permission_open, (d, which) -> {
                    dismissActiveDialog();
                    requestInstallPermission();
                })
                .setOnCancelListener(d -> {
                    dismissActiveDialog();
                    coordinator.deferPermission();
                })
                .create();
        dialog.setCanceledOnTouchOutside(true);
        setActiveDialog(dialog, DialogKind.PERMISSION);
    }

    private void requestInstallPermission() {
        awaitingPermissionReturn = true;
        try {
            installer.openInstallPermissionSettings(activity);
        } catch (RuntimeException exception) {
            awaitingPermissionReturn = false;
            coordinator.reportError(
                    activity.getString(R.string.update_error_permission_settings)
            );
        }
    }

    private void showErrorDialog(UpdateUiState state) {
        String message = state.message == null || state.message.trim().isEmpty()
                ? activity.getString(R.string.update_error_generic)
                : state.message;
        MaterialAlertDialogBuilder builder = new MaterialAlertDialogBuilder(activity)
                .setTitle(R.string.update_error_title)
                .setMessage(message)
                .setCancelable(true)
                .setNegativeButton(R.string.update_error_close, null);
        if (state.release != null) {
            builder.setPositiveButton(R.string.update_error_retry, (d, which) -> {
                dismissActiveDialog();
                coordinator.startDownload();
            });
        }
        setActiveDialog(builder.create(), DialogKind.ERROR);
    }

    private void setActiveDialog(AlertDialog dialog, DialogKind kind) {
        dismissActiveDialog();
        activeDialog = dialog;
        activeDialogKind = kind;
        dialog.setOnDismissListener(d -> {
            if (activeDialog == dialog) {
                activeDialog = null;
                activeDialogKind = DialogKind.NONE;
            }
        });
        dialog.show();
    }

    private void dismissActiveDialog() {
        AlertDialog dialog = activeDialog;
        activeDialog = null;
        activeDialogKind = DialogKind.NONE;
        if (dialog != null) {
            dialog.setOnDismissListener(null);
            if (dialog.isShowing()) {
                dialog.dismiss();
            }
        }
    }
}
