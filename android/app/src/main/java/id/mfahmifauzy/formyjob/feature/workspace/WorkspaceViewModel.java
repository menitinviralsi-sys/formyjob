package id.mfahmifauzy.formyjob.feature.workspace;

import androidx.lifecycle.LiveData;
import androidx.lifecycle.MutableLiveData;
import androidx.lifecycle.ViewModel;

import java.util.List;

import id.mfahmifauzy.formyjob.core.common.AppContainer;
import id.mfahmifauzy.formyjob.core.common.Resource;
import id.mfahmifauzy.formyjob.data.local.entity.CachedWorkspaceEntity;

public class WorkspaceViewModel extends ViewModel {
    private final AppContainer container;
    private final LiveData<List<CachedWorkspaceEntity>> workspaces;
    private final MutableLiveData<Resource<Object>> refreshState =
            new MutableLiveData<>(Resource.idle());

    public WorkspaceViewModel(AppContainer container) {
        this.container = container;
        workspaces = container.getDatabase().workspaceDao().observeAll();
    }

    public LiveData<List<CachedWorkspaceEntity>> getWorkspaces() {
        return workspaces;
    }

    public LiveData<Resource<Object>> getRefreshState() {
        return refreshState;
    }

    public void refresh() {
        if (container.getWorkspaceRepository() == null) {
            refreshState.setValue(Resource.error("Konfigurasi API belum tersedia."));
            return;
        }
        refreshState.setValue(Resource.loading());
        container.getExecutor().execute(() -> {
            try {
                container.getWorkspaceRepository().refresh();
                refreshState.postValue(Resource.success(new Object()));
            } catch (Exception exception) {
                refreshState.postValue(Resource.error(
                        exception.getMessage() == null
                                ? "Gagal memperbarui workspace."
                                : exception.getMessage()
                ));
            }
        });
    }

    public void selectWorkspace(CachedWorkspaceEntity workspace) {
        if (container.getWorkspaceRepository() != null) {
            container.getWorkspaceRepository().selectWorkspace(workspace.id);
            container.getExecutor().execute(() -> {
                try {
                    container.getWorkspaceRepository().refreshDetail(workspace.id);
                    refreshState.postValue(Resource.success(new Object()));
                } catch (Exception exception) {
                    refreshState.postValue(Resource.error(
                            exception.getMessage() == null
                                    ? "Context workspace belum dapat diverifikasi."
                                    : exception.getMessage()
                    ));
                }
            });
        }
    }
}
