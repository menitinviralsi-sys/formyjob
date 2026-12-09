package id.mfahmifauzy.formyjob.feature.profile;

import androidx.lifecycle.LiveData;
import androidx.lifecycle.MutableLiveData;
import androidx.lifecycle.ViewModel;

import java.util.List;

import id.mfahmifauzy.formyjob.core.common.AppContainer;
import id.mfahmifauzy.formyjob.core.common.Resource;
import id.mfahmifauzy.formyjob.data.local.entity.CachedUserEntity;
import id.mfahmifauzy.formyjob.data.local.entity.CachedWorkspaceEntity;
import id.mfahmifauzy.formyjob.domain.usecase.LogoutUseCase;

public class ProfileViewModel extends ViewModel {
    private final AppContainer container;
    private final LiveData<CachedUserEntity> currentUser;
    private final LiveData<List<CachedWorkspaceEntity>> workspaces;
    private final LiveData<Boolean> online;
    private final MutableLiveData<Resource<Object>> logoutState =
            new MutableLiveData<>(Resource.idle());

    public ProfileViewModel(AppContainer container) {
        this.container = container;
        currentUser = container.getDatabase().userDao().observeCurrentUser();
        workspaces = container.getDatabase().workspaceDao().observeAll();
        online = container.getNetworkState();
    }

    public LiveData<CachedUserEntity> getCurrentUser() {
        return currentUser;
    }

    public LiveData<List<CachedWorkspaceEntity>> getWorkspaces() {
        return workspaces;
    }

    public LiveData<Boolean> getOnline() {
        return online;
    }

    public LiveData<Resource<Object>> getLogoutState() {
        return logoutState;
    }

    public void logout() {
        if (container.getSessionRepository() == null) {
            logoutState.setValue(Resource.error("Konfigurasi API belum tersedia."));
            return;
        }
        logoutState.setValue(Resource.loading());
        container.getExecutor().execute(() -> {
            LogoutUseCase useCase =
                    new LogoutUseCase(container.getSessionRepository());
            var result = useCase.execute();
            if (result.serverRevoked) {
                logoutState.postValue(Resource.success(new Object()));
            } else {
                logoutState.postValue(Resource.error(
                        "Keluar lokal berhasil, tetapi pencabutan sesi server belum dapat dikonfirmasi."
                ));
            }
        });
    }
}
