package id.mfahmifauzy.formyjob.feature.task;

import androidx.lifecycle.LiveData;
import androidx.lifecycle.MutableLiveData;
import androidx.lifecycle.ViewModel;

import java.util.List;

import id.mfahmifauzy.formyjob.core.common.AppContainer;
import id.mfahmifauzy.formyjob.core.common.Resource;
import id.mfahmifauzy.formyjob.data.local.entity.CachedTaskEntity;

public class TaskListViewModel extends ViewModel {
    private final AppContainer container;
    private final MutableLiveData<Resource<List<CachedTaskEntity>>> state =
            new MutableLiveData<>(Resource.idle());
    private String workspaceId;
    private String matterId;

    public TaskListViewModel(AppContainer container) {
        this.container = container;
    }

    public MutableLiveData<Resource<List<CachedTaskEntity>>> getState() {
        return state;
    }

    public LiveData<Boolean> getOnline() {
        return container.getNetworkState();
    }

    public LiveData<List<CachedTaskEntity>> observe(
            String workspaceId,
            String matterId
    ) {
        this.workspaceId = workspaceId;
        this.matterId = matterId;
        return container.getTaskRepository()
                .observeMatterTasks(workspaceId, matterId);
    }

    public void refresh() {
        if (workspaceId == null || matterId == null
                || container.getTaskRepository() == null) {
            return;
        }
        state.setValue(Resource.loading());
        container.getExecutor().execute(() -> {
            try {
                container.getTaskRepository().refreshList(workspaceId, matterId);
                state.postValue(Resource.success(
                        container.getTaskRepository()
                                .getCachedList(workspaceId, matterId)
                ));
            } catch (Exception exception) {
                List<CachedTaskEntity> cached =
                        container.getTaskRepository()
                                .getCachedList(workspaceId, matterId);
                state.postValue(cached.isEmpty()
                        ? Resource.error(exception.getMessage() == null
                        ? "Tugas tidak dapat dimuat."
                        : exception.getMessage())
                        : Resource.success(cached));
            }
        });
    }
}
