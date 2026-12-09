package id.mfahmifauzy.formyjob.feature.matter;

import android.text.TextUtils;

import androidx.lifecycle.LiveData;
import androidx.lifecycle.MutableLiveData;
import androidx.lifecycle.Transformations;
import androidx.lifecycle.ViewModel;

import java.util.List;

import id.mfahmifauzy.formyjob.core.common.AppContainer;
import id.mfahmifauzy.formyjob.core.common.Resource;
import id.mfahmifauzy.formyjob.data.local.entity.CachedMatterEntity;
import id.mfahmifauzy.formyjob.data.repository.MatterRepository;

public class MatterViewModel extends ViewModel {
    private final AppContainer container;
    private final MatterRepository repository;
    private final MutableLiveData<String> workspaceId =
            new MutableLiveData<>();
    private final LiveData<List<CachedMatterEntity>> matters;
    private final MutableLiveData<Resource<List<CachedMatterEntity>>> refreshState =
            new MutableLiveData<>(Resource.idle());

    private String statusFilter;
    private String priorityFilter;
    private String categoryFilter;
    private String searchFilter;

    public MatterViewModel(AppContainer container) {
        this.container = container;
        this.repository = container.getMatterRepository();

        String activeWorkspaceId = container.getAppPreferences().getActiveWorkspaceId();
        workspaceId.setValue(activeWorkspaceId);
        matters = Transformations.switchMap(workspaceId, id ->
                repository == null
                        ? new MutableLiveData<>()
                        : repository.observeWorkspaceMatters(
                        id,
                        statusFilter,
                        priorityFilter,
                        categoryFilter,
                        searchFilter
                )
        );
    }

    public LiveData<List<CachedMatterEntity>> getMatters() {
        return matters;
    }

    public LiveData<Resource<List<CachedMatterEntity>>> getRefreshState() {
        return refreshState;
    }

    public LiveData<Boolean> getOnline() {
        return container.getNetworkState();
    }

    public void setWorkspace(String workspaceId) {
        workspaceId = workspaceId == null ? null : workspaceId;
        container.getAppPreferences().setActiveWorkspaceId(workspaceId);
        this.workspaceId.setValue(workspaceId);
    }

    public void setFilters(String status, String priority,
                           String category, String search) {
        statusFilter = TextUtils.isEmpty(status) ? null : status;
        priorityFilter = TextUtils.isEmpty(priority) ? null : priority;
        categoryFilter = TextUtils.isEmpty(category) ? null : category;
        searchFilter = TextUtils.isEmpty(search) ? null : search;
        String active = workspaceId.getValue();
        workspaceId.setValue(active);
    }

    public void refresh() {
        String active = workspaceId.getValue();
        if (TextUtils.isEmpty(active)) {
            refreshState.setValue(Resource.error("Workspace aktif belum dipilih."));
            return;
        }
        if (repository == null) {
            refreshState.setValue(Resource.error("Konfigurasi API belum tersedia."));
            return;
        }
        refreshState.setValue(Resource.loading());
        container.getExecutor().execute(() -> {
            try {
                repository.refreshList(active);
                refreshState.postValue(Resource.success(repository.getCachedList(active)));
            } catch (Exception exception) {
                refreshState.postValue(Resource.error(
                        exception.getMessage() == null
                                ? "Gagal memperbarui daftar Pekerjaan."
                                : exception.getMessage()
                ));
            }
        });
    }

    public String getActiveWorkspaceId() {
        return workspaceId.getValue();
    }

    public LiveData<CachedMatterEntity> observeDetail(String matterId) {
        if (repository == null) {
            return new MutableLiveData<>();
        }
        return repository.observeMatter(matterId);
    }
}
