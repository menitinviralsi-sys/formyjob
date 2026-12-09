package id.mfahmifauzy.formyjob.data.repository;

import androidx.lifecycle.LiveData;

import com.google.gson.Gson;

import java.io.IOException;
import java.util.List;
import java.util.Map;
import java.util.UUID;

import id.mfahmifauzy.formyjob.data.local.TuntasDatabase;
import id.mfahmifauzy.formyjob.data.local.entity.CachedUserEntity;
import id.mfahmifauzy.formyjob.data.local.entity.SyncOutboxEntity;
import id.mfahmifauzy.formyjob.data.remote.api.TuntasApi;
import id.mfahmifauzy.formyjob.data.remote.dto.FollowUpDto;
import id.mfahmifauzy.formyjob.data.remote.dto.MatterDto;
import id.mfahmifauzy.formyjob.data.remote.dto.SyncConflictDto;
import id.mfahmifauzy.formyjob.data.remote.dto.SyncConflictResolutionRequest;
import id.mfahmifauzy.formyjob.data.remote.dto.TaskDto;
import id.mfahmifauzy.formyjob.data.sync.SyncAccountGate;
import retrofit2.Response;

public class SyncConflictRepository {
    public static final String ACCEPT_SERVER = "ACCEPT_SERVER";
    public static final String REAPPLY_LOCAL = "REAPPLY_LOCAL";
    public static final String MANUAL = "MANUAL";

    private final TuntasApi api;
    private final TuntasDatabase database;
    private final MatterRepository matterRepository;
    private final TaskRepository taskRepository;
    private final FollowUpRepository followUpRepository;
    private final Gson gson = new Gson();

    public SyncConflictRepository(
            TuntasApi api,
            TuntasDatabase database,
            MatterRepository matterRepository,
            TaskRepository taskRepository,
            FollowUpRepository followUpRepository
    ) {
        this.api = api;
        this.database = database;
        this.matterRepository = matterRepository;
        this.taskRepository = taskRepository;
        this.followUpRepository = followUpRepository;
    }

    public LiveData<List<SyncOutboxEntity>> observeUnresolvedConflicts(String userId) {
        return database.syncOutboxDao().observeUnresolvedConflicts(userId);
    }

    public List<SyncOutboxEntity> getUnresolvedConflicts(String userId) {
        return database.syncOutboxDao().getUnresolvedConflicts(userId);
    }

    public List<SyncConflictDto> refreshConflicts(String userId) throws IOException {
        SyncAccountGate.lockSyncRequest();
        try {
            requireCurrentAccount(userId);
            Response<List<SyncConflictDto>> response = api.syncConflicts(null).execute();
            requireCurrentAccount(userId);
            if (!response.isSuccessful() || response.body() == null) {
                throw responseError("Could not load server conflicts", response.code());
            }
            for (SyncConflictDto conflict : response.body()) {
                database.syncOutboxDao().storeServerConflictId(
                        conflict.operation_id,
                        userId,
                        conflict.conflict_id,
                        System.currentTimeMillis()
                );
            }
            return response.body();
        } finally {
            SyncAccountGate.unlockSyncRequest();
        }
    }

    public SyncConflictDto getConflictDetail(
            SyncOutboxEntity operation,
            String userId
    ) throws IOException {
        SyncAccountGate.lockSyncRequest();
        try {
            requireCurrentAccount(userId);
            SyncOutboxEntity current = requireLocalConflict(operation, userId);
            String conflictId = findConflictId(current, userId);
            Response<SyncConflictDto> response = api.syncConflict(conflictId).execute();
            requireCurrentAccount(userId);
            if (!response.isSuccessful() || response.body() == null) {
                throw responseError("Could not load conflict details", response.code());
            }
            return response.body();
        } finally {
            SyncAccountGate.unlockSyncRequest();
        }
    }

    public SyncConflictDto resolve(
            SyncOutboxEntity operation,
            String userId,
            String action,
            Map<String, Object> changes
    ) throws IOException {
        SyncAccountGate.lockSyncRequest();
        try {
            return resolveWhileAccountLocked(operation, userId, action, changes);
        } finally {
            SyncAccountGate.unlockSyncRequest();
        }
    }

    private SyncConflictDto resolveWhileAccountLocked(
            SyncOutboxEntity operation,
            String userId,
            String action,
            Map<String, Object> changes
    ) throws IOException {
        requireCurrentAccount(userId);
        SyncOutboxEntity current = requireLocalConflict(operation, userId);
        String conflictId = findConflictId(current, userId);
        SyncConflictDto details = executeDetail(conflictId);
        if (details.available_actions == null || !details.available_actions.contains(action)) {
            throw new IOException("This resolution action is not available for the conflict.");
        }

        SyncConflictResolutionRequest request;
        String resolutionOperationId = current.resolutionOperationId;
        if ((current.resolutionStatus.equals("PROCESSING")
                || current.resolutionStatus.equals("PENDING"))
                && action.equals(current.resolutionAction)
                && current.resolutionPayloadJson != null) {
            request = gson.fromJson(
                    current.resolutionPayloadJson,
                    SyncConflictResolutionRequest.class
            );
        } else {
            int currentRevision = readCurrentRevision(details);
            if (ACCEPT_SERVER.equals(action)) {
                resolutionOperationId = null;
            } else if (resolutionOperationId == null
                    || !action.equals(current.resolutionAction)) {
                resolutionOperationId = UUID.randomUUID().toString();
            }
            request = new SyncConflictResolutionRequest(
                    action,
                    currentRevision,
                    resolutionOperationId,
                    MANUAL.equals(action) ? changes : null
            );
        }

        String requestJson = gson.toJson(request);
        int reserved = database.syncOutboxDao().prepareConflictResolution(
                current.operationId,
                userId,
                action,
                request.resolution_operation_id,
                requestJson,
                System.currentTimeMillis()
        );
        if (reserved != 1) {
            throw new IOException("Another resolution request is already in progress.");
        }

        Response<SyncConflictDto> response =
                api.resolveSyncConflict(conflictId, request).execute();
        requireCurrentAccount(userId);
        if (!response.isSuccessful() || response.body() == null) {
            if (response.code() >= 400 && response.code() < 500) {
                database.syncOutboxDao().resetConflictResolution(
                        current.operationId,
                        userId,
                        request.resolution_operation_id,
                        System.currentTimeMillis()
                );
            }
            throw responseError("Conflict resolution failed", response.code());
        }

        SyncConflictDto resolved = response.body();
        int[] updated = {0};
        database.runInTransaction(() -> {
            applyServerSnapshot(current, resolved.current_server_snapshot);
            updated[0] = database.syncOutboxDao().resolveConflict(
                    current.operationId,
                    userId,
                    request.resolution_operation_id,
                    resolved.resolved_revision,
                    gson.toJson(resolved.current_server_snapshot),
                    System.currentTimeMillis()
            );
        });
        if (updated[0] != 1) {
            throw new IOException(
                    "The server resolved this conflict, but the local receipt could not be saved."
            );
        }
        return resolved;
    }

    private SyncConflictDto executeDetail(String conflictId) throws IOException {
        Response<SyncConflictDto> response = api.syncConflict(conflictId).execute();
        if (!response.isSuccessful() || response.body() == null) {
            throw responseError("Could not refresh conflict details", response.code());
        }
        return response.body();
    }

    private String findConflictId(SyncOutboxEntity operation, String userId)
            throws IOException {
        if (operation.serverConflictId != null && !operation.serverConflictId.trim().isEmpty()) {
            return operation.serverConflictId;
        }
        for (SyncConflictDto conflict : refreshConflicts(userId)) {
            if (operation.operationId.equals(conflict.operation_id)) {
                return conflict.conflict_id;
            }
        }
        throw new IOException("This conflict is not available on the server.");
    }

    private void applyServerSnapshot(
            SyncOutboxEntity operation,
            Map<String, Object> snapshot
    ) {
        if (snapshot == null) {
            throw new IllegalStateException(
                    "The server did not return the resolved entity snapshot."
            );
        }
        String json = gson.toJson(snapshot);
        switch (operation.entityType) {
            case "matter":
                matterRepository.applyConflictSnapshot(
                        gson.fromJson(json, MatterDto.class),
                        operation.entityId
                );
                break;
            case "task":
                taskRepository.applyConflictSnapshot(
                        gson.fromJson(json, TaskDto.class),
                        operation.workspaceId,
                        operation.matterId,
                        operation.entityId
                );
                break;
            case "follow_up":
                followUpRepository.applyConflictSnapshot(
                        gson.fromJson(json, FollowUpDto.class),
                        operation.workspaceId,
                        operation.matterId,
                        operation.entityId
                );
                break;
            default:
                throw new IllegalStateException("Unsupported conflict entity type.");
        }
    }

    private int readCurrentRevision(SyncConflictDto details) throws IOException {
        if (details.current_server_snapshot != null) {
            Object revision = details.current_server_snapshot.get("revision");
            if (revision instanceof Number && ((Number) revision).intValue() > 0) {
                return ((Number) revision).intValue();
            }
        }
        if (details.server_revision > 0) {
            return details.server_revision;
        }
        throw new IOException("Current server revision is unavailable.");
    }

    private SyncOutboxEntity requireLocalConflict(
            SyncOutboxEntity operation,
            String userId
    ) throws IOException {
        SyncOutboxEntity current = database.syncOutboxDao()
                .get(operation.operationId, userId);
        if (current == null || !"CONFLICT".equals(current.syncStatus)) {
            throw new IOException("The local conflict is no longer available.");
        }
        return current;
    }

    private void requireCurrentAccount(String userId) throws IOException {
        CachedUserEntity currentUser = database.userDao().getNow();
        if (userId == null || currentUser == null || !userId.equals(currentUser.id)) {
            throw new IOException("Sign in with the account that owns this conflict.");
        }
    }

    private IOException responseError(String action, int code) {
        return new IOException(action + " (HTTP " + code + ").");
    }
}
