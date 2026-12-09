package id.mfahmifauzy.formyjob.feature.sync;

import android.app.Application;

import androidx.annotation.NonNull;
import androidx.lifecycle.AndroidViewModel;
import androidx.lifecycle.LiveData;
import androidx.lifecycle.MutableLiveData;
import androidx.lifecycle.Transformations;

import com.google.gson.Gson;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ExecutorService;

import id.mfahmifauzy.formyjob.TuntasApplication;
import id.mfahmifauzy.formyjob.core.common.AppContainer;
import id.mfahmifauzy.formyjob.data.local.TuntasDatabase;
import id.mfahmifauzy.formyjob.data.local.entity.SyncOutboxEntity;
import id.mfahmifauzy.formyjob.data.remote.dto.SyncConflictDto;
import id.mfahmifauzy.formyjob.data.repository.SyncConflictRepository;

public class SyncConflictViewModel extends AndroidViewModel {
    private final SyncConflictRepository repository;
    private final TuntasDatabase database;
    private final ExecutorService executor;
    private final MutableLiveData<String> userId = new MutableLiveData<>();
    private final LiveData<List<SyncOutboxEntity>> conflicts;
    private final MutableLiveData<SyncConflictDto> selectedConflict = new MutableLiveData<>();
    private final MutableLiveData<SyncOutboxEntity> selectedOperation = new MutableLiveData<>();
    private final MutableLiveData<Boolean> loading = new MutableLiveData<>(false);
    private final MutableLiveData<String> message = new MutableLiveData<>();
    private final MutableLiveData<Boolean> resolved = new MutableLiveData<>(false);
    private final Gson gson = new Gson();

    public SyncConflictViewModel(@NonNull Application application) {
        super(application);
        AppContainer container =
                ((TuntasApplication) application).getAppContainer();
        repository = container.getSyncConflictRepository();
        database = container.getDatabase();
        executor = container.getExecutor();
        conflicts = Transformations.switchMap(
                userId,
                id -> id == null
                        ? new MutableLiveData<>()
                        : repository == null
                        ? database.syncOutboxDao().observeUnresolvedConflicts(id)
                        : repository.observeUnresolvedConflicts(id)
        );
    }

    public LiveData<List<SyncOutboxEntity>> getConflicts() {
        return conflicts;
    }

    public LiveData<SyncConflictDto> getSelectedConflict() {
        return selectedConflict;
    }

    public LiveData<SyncOutboxEntity> getSelectedOperation() {
        return selectedOperation;
    }

    public LiveData<Boolean> getLoading() {
        return loading;
    }

    public LiveData<String> getMessage() {
        return message;
    }

    public LiveData<Boolean> getResolved() {
        return resolved;
    }

    public void start(String accountId) {
        userId.setValue(accountId);
        if (repository == null) {
            message.setValue("Conflict resolution API is not configured.");
            return;
        }
        executor.execute(() -> {
            try {
                repository.refreshConflicts(accountId);
                message.postValue(null);
            } catch (Exception exception) {
                message.postValue("Server conflict list unavailable. Showing saved conflicts: "
                        + safeMessage(exception));
            }
        });
    }

    public void open(SyncOutboxEntity operation) {
        String accountId = userId.getValue();
        if (accountId == null) {
            message.setValue("Sign in to view conflicts.");
            return;
        }
        selectedOperation.setValue(operation);
        selectedConflict.setValue(localDetails(operation));
        if (repository == null) {
            message.setValue("Server conflict details are unavailable in this configuration.");
            return;
        }
        loading.setValue(true);
        executor.execute(() -> {
            try {
                SyncConflictDto details =
                        repository.getConflictDetail(operation, accountId);
                selectedConflict.postValue(details);
                message.postValue(null);
            } catch (Exception exception) {
                message.postValue("Server details unavailable; local and saved server versions "
                        + "are shown. " + safeMessage(exception));
            } finally {
                loading.postValue(false);
            }
        });
    }

    public void resolve(String action, Map<String, Object> changes) {
        String accountId = userId.getValue();
        SyncOutboxEntity operation = selectedOperation.getValue();
        if (accountId == null || operation == null) {
            message.setValue("Select a conflict before resolving it.");
            return;
        }
        if (repository == null) {
            message.setValue("Conflict resolution API is not configured.");
            return;
        }
        loading.setValue(true);
        resolved.setValue(false);
        message.setValue("Sending resolution to the server...");
        executor.execute(() -> {
            try {
                SyncConflictDto result =
                        repository.resolve(operation, accountId, action, changes);
                selectedConflict.postValue(result);
                resolved.postValue(true);
                message.postValue("Conflict resolved and local cache updated.");
            } catch (Exception exception) {
                message.postValue("Resolution was not confirmed: " + safeMessage(exception));
            } finally {
                loading.postValue(false);
            }
        });
    }

    public void clearResolvedMessage() {
        resolved.setValue(false);
    }

    private SyncConflictDto localDetails(SyncOutboxEntity operation) {
        SyncConflictDto details = new SyncConflictDto();
        details.conflict_id = operation.serverConflictId;
        details.operation_id = operation.operationId;
        details.entity_type = operation.entityType;
        details.entity_id = operation.entityId;
        details.operation_type = operation.operationType;
        details.conflict_type = operation.lastErrorCode;
        details.base_revision = operation.baseRevision == null ? 0 : operation.baseRevision;
        details.server_revision =
                operation.serverRevision == null ? 0 : operation.serverRevision;
        details.resolution_status = operation.resolutionStatus;
        details.local_payload = parseObject(operation.payloadJson);
        details.server_snapshot = parseObject(operation.serverSnapshotJson);
        details.current_server_snapshot = details.server_snapshot;
        details.available_actions = new ArrayList<>();
        return details;
    }

    private Map<String, Object> parseObject(String json) {
        if (json == null) {
            return null;
        }
        try {
            return gson.fromJson(
                    json,
                    new com.google.gson.reflect.TypeToken<Map<String, Object>>() { }.getType()
            );
        } catch (RuntimeException exception) {
            return null;
        }
    }

    private String safeMessage(Exception exception) {
        String details = exception.getMessage();
        return details == null || details.trim().isEmpty()
                ? "Please retry when online."
                : details;
    }
}
