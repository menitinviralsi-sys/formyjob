package id.mfahmifauzy.formyjob.feature.dashboard;

import androidx.lifecycle.LiveData;
import androidx.lifecycle.ViewModel;

import java.util.List;

import id.mfahmifauzy.formyjob.core.common.AppContainer;
import id.mfahmifauzy.formyjob.data.local.entity.CachedUserEntity;
import id.mfahmifauzy.formyjob.data.local.entity.CachedWorkspaceEntity;

public class DashboardViewModel extends ViewModel {
    private final LiveData<CachedUserEntity> currentUser;
    private final LiveData<CachedWorkspaceEntity> activeWorkspace;
    private final LiveData<List<CachedWorkspaceEntity>> workspaces;
    private final LiveData<Boolean> online;

    public DashboardViewModel(AppContainer container) {
        currentUser = container.getDatabase().userDao().observeCurrentUser();
        activeWorkspace = container.getSessionRepository() == null
                ? new androidx.lifecycle.MutableLiveData<>()
                : container.getSessionRepository().observeActiveWorkspace();
        workspaces = container.getDatabase().workspaceDao().observeAll();
        online = container.getNetworkState();
    }

    public LiveData<CachedUserEntity> getCurrentUser() {
        return currentUser;
    }

    public LiveData<CachedWorkspaceEntity> getActiveWorkspace() {
        return activeWorkspace;
    }

    public LiveData<List<CachedWorkspaceEntity>> getWorkspaces() {
        return workspaces;
    }

    public LiveData<Boolean> getOnline() {
        return online;
    }
}
