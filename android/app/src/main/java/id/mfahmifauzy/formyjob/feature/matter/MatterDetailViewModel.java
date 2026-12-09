package id.mfahmifauzy.formyjob.feature.matter;

import androidx.lifecycle.LiveData;
import androidx.lifecycle.MutableLiveData;
import androidx.lifecycle.ViewModel;

import java.util.List;
import java.util.UUID;

import id.mfahmifauzy.formyjob.core.common.AppContainer;
import id.mfahmifauzy.formyjob.core.common.Resource;
import id.mfahmifauzy.formyjob.data.local.entity.CachedMatterEntity;
import id.mfahmifauzy.formyjob.data.remote.dto.MatterTimelineDto;

public class MatterDetailViewModel extends ViewModel {
    private final AppContainer container;
    private final MutableLiveData<Resource<CachedMatterEntity>> detailState =
            new MutableLiveData<>(Resource.idle());
    private final MutableLiveData<Resource<List<MatterTimelineDto>>> timelineState =
            new MutableLiveData<>(Resource.idle());
    private String matterId;

    public MatterDetailViewModel(AppContainer container) {
        this.container = container;
    }

    public LiveData<Resource<CachedMatterEntity>> getDetailState() {
        return detailState;
    }

    public LiveData<Resource<List<MatterTimelineDto>>> getTimelineState() {
        return timelineState;
    }

    public LiveData<Boolean> getOnline() {
        return container.getNetworkState();
    }

    public void load(String matterId) {
        this.matterId = matterId;
        String workspaceId = container.getAppPreferences().getActiveWorkspaceId();
        if (container.getMatterRepository() != null) {
            CachedMatterEntity cached =
                    container.getMatterRepository().getCachedDetail(workspaceId, matterId);
            if (cached != null) {
                detailState.setValue(Resource.success(cached));
            }
        }
        refresh();
        refreshTimeline();
    }

    public void refresh() {
        if (matterId == null) {
            return;
        }
        if (container.getMatterRepository() == null) {
            detailState.setValue(Resource.error("Konfigurasi API belum tersedia."));
            return;
        }
        detailState.setValue(Resource.loading());
        container.getExecutor().execute(() -> {
            try {
                CachedMatterEntity detail =
                        container.getMatterRepository().refreshDetail(matterId);
                detailState.postValue(Resource.success(detail));
            } catch (Exception exception) {
                String workspaceId =
                        container.getAppPreferences().getActiveWorkspaceId();
                CachedMatterEntity cached =
                        container.getMatterRepository()
                                .getCachedDetail(workspaceId, matterId);
                if (cached != null) {
                    detailState.postValue(Resource.success(cached));
                } else {
                    detailState.postValue(Resource.error(
                            exception.getMessage() == null
                                    ? "Detail Pekerjaan tidak dapat dimuat."
                                    : exception.getMessage()
                    ));
                }
            }
        });
    }

    public void refreshTimeline() {
        if (matterId == null || container.getMatterRepository() == null) {
            return;
        }
        timelineState.setValue(Resource.loading());
        container.getExecutor().execute(() -> {
            try {
                List<MatterTimelineDto> timeline =
                        container.getMatterRepository().getTimeline(matterId, 100, 0);
                timelineState.postValue(Resource.success(timeline));
            } catch (Exception exception) {
                timelineState.postValue(Resource.error(
                        exception.getMessage() == null
                                ? "Timeline tidak dapat dimuat."
                                : exception.getMessage()
                ));
            }
        });
    }

    public void deleteMatter() {
        if (matterId == null) {
            return;
        }
        if (container.getMatterRepository() == null) {
            detailState.setValue(Resource.error("Konfigurasi API belum tersedia."));
            return;
        }
        detailState.setValue(Resource.loading());
        container.getExecutor().execute(() -> {
            try {
                container.getMatterRepository().deleteMatter(matterId);
                String workspaceId = container.getAppPreferences().getActiveWorkspaceId();
                CachedMatterEntity cached = container.getMatterRepository()
                        .getCachedDetail(workspaceId, matterId);
                if (cached != null) {
                    detailState.postValue(Resource.success(cached));
                } else {
                    refresh();
                }
            } catch (Exception exception) {
                detailState.postValue(Resource.error(
                        exception.getMessage() == null
                                ? "Pekerjaan gagal dihapus."
                                : exception.getMessage()
                ));
            }
        });
    }

    public void restoreMatter() {
        if (matterId == null) {
            return;
        }
        detailState.setValue(Resource.loading());
        container.getExecutor().execute(() -> {
            try {
                CachedMatterEntity restored =
                        container.getMatterRepository().restoreMatter(matterId);
                detailState.postValue(Resource.success(restored));
            } catch (Exception exception) {
                detailState.postValue(Resource.error(
                        exception.getMessage() == null
                                ? "Pekerjaan gagal dipulihkan."
                                : exception.getMessage()
                ));
            }
        });
    }
}
