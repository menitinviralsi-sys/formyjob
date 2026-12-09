package id.mfahmifauzy.formyjob.feature.followup;

import androidx.lifecycle.LiveData;
import androidx.lifecycle.MutableLiveData;
import androidx.lifecycle.ViewModel;

import java.util.List;

import id.mfahmifauzy.formyjob.core.common.AppContainer;
import id.mfahmifauzy.formyjob.core.common.Resource;
import id.mfahmifauzy.formyjob.data.local.entity.CachedFollowUpEntity;

public class FollowUpListViewModel extends ViewModel {
    private final AppContainer container;
    private final String followUpLabel;
    private final String loadFailedMessage;
    private final MutableLiveData<Resource<List<CachedFollowUpEntity>>> state =
            new MutableLiveData<>(Resource.idle());
    private String workspaceId;
    private String matterId;

    public FollowUpListViewModel(
            AppContainer container,
            String followUpLabel,
            String loadFailedMessage
    ) {
        this.container = container;
        this.followUpLabel = followUpLabel;
        this.loadFailedMessage = loadFailedMessage;
    }

    public MutableLiveData<Resource<List<CachedFollowUpEntity>>> getState() {
        return state;
    }

    public LiveData<Boolean> getOnline() {
        return container.getNetworkState();
    }

    public LiveData<List<CachedFollowUpEntity>> observe(
            String workspaceId,
            String matterId
    ) {
        this.workspaceId = workspaceId;
        this.matterId = matterId;
        return container.getFollowUpRepository()
                .observeMatterFollowUps(workspaceId, matterId);
    }

    public void refresh() {
        if (workspaceId == null || matterId == null
                || container.getFollowUpRepository() == null) {
            return;
        }
        state.setValue(Resource.loading());
        container.getExecutor().execute(() -> {
            try {
                container.getFollowUpRepository()
                        .refreshList(workspaceId, matterId);
                state.postValue(Resource.success(
                        container.getFollowUpRepository()
                                .getCachedList(workspaceId, matterId)
                ));
            } catch (Exception exception) {
                List<CachedFollowUpEntity> cached =
                        container.getFollowUpRepository()
                                .getCachedList(workspaceId, matterId);
                String errorMessage = exception.getMessage();
                if (errorMessage == null) {
                    errorMessage = loadFailedMessage;
                } else {
                    errorMessage = FollowUpUiText.localizeTechnicalName(
                            errorMessage,
                            followUpLabel
                    );
                }
                state.postValue(cached.isEmpty()
                        ? Resource.error(errorMessage)
                        : Resource.success(cached));
            }
        });
    }
}
