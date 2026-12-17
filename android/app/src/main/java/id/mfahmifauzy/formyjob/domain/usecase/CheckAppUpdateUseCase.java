package id.mfahmifauzy.formyjob.domain.usecase;

import id.mfahmifauzy.formyjob.core.common.AppError;
import id.mfahmifauzy.formyjob.core.update.UpdatePolicy;
import id.mfahmifauzy.formyjob.data.repository.AppUpdateRepository;
import id.mfahmifauzy.formyjob.domain.model.AndroidRelease;

public class CheckAppUpdateUseCase {
    private final AppUpdateRepository repository;

    public CheckAppUpdateUseCase(AppUpdateRepository repository) {
        this.repository = repository;
    }

    public AndroidRelease execute() throws AppError {
        return repository.fetchLatestAndroidRelease();
    }

    public boolean isUpdateAvailable(int installedVersionCode, AndroidRelease release) {
        return release != null
                && UpdatePolicy.isUpdateAvailable(installedVersionCode, release.versionCode);
    }
}
