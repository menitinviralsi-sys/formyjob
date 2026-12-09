package id.mfahmifauzy.formyjob.data.repository;

import android.text.TextUtils;

import androidx.lifecycle.LiveData;

import com.google.gson.Gson;

import java.time.Instant;
import java.util.ArrayList;
import java.util.List;
import java.util.UUID;

import id.mfahmifauzy.formyjob.core.common.AppError;
import id.mfahmifauzy.formyjob.core.common.AppPreferences;
import id.mfahmifauzy.formyjob.core.network.ApiErrorMapper;
import id.mfahmifauzy.formyjob.data.local.TuntasDatabase;
import id.mfahmifauzy.formyjob.data.local.entity.CachedFollowUpEntity;
import id.mfahmifauzy.formyjob.data.local.entity.SyncOutboxEntity;
import id.mfahmifauzy.formyjob.data.remote.api.TuntasApi;
import id.mfahmifauzy.formyjob.data.remote.dto.FollowUpCreateRequest;
import id.mfahmifauzy.formyjob.data.remote.dto.FollowUpDto;
import id.mfahmifauzy.formyjob.data.remote.dto.FollowUpUpdateRequest;
import id.mfahmifauzy.formyjob.data.sync.SyncMutationQueue;
import id.mfahmifauzy.formyjob.data.sync.SyncScheduler;
import retrofit2.Response;

public class FollowUpRepository {
    private final TuntasApi api;
    private final TuntasDatabase database;
    private final AppPreferences preferences;
    private final SyncMutationQueue mutationQueue;
    private final Gson gson = new Gson();

    public FollowUpRepository(TuntasApi api, TuntasDatabase database,
                              AppPreferences preferences,
                              SyncScheduler syncScheduler) {
        this.api = api;
        this.database = database;
        this.preferences = preferences;
        this.mutationQueue = new SyncMutationQueue(database, syncScheduler);
    }

    public LiveData<List<CachedFollowUpEntity>> observeMatterFollowUps(
            String workspaceId,
            String matterId
    ) {
        return database.followUpDao().observeByMatter(workspaceId, matterId);
    }

    public LiveData<CachedFollowUpEntity> observeDetail(
            String workspaceId,
            String matterId,
            String followUpId
    ) {
        return database.followUpDao().observeDetail(workspaceId, matterId, followUpId);
    }

    public void refreshList(String workspaceId, String matterId) throws AppError {
        try {
            String clientUserId = mutationQueue.requireCurrentUserId();
            String serverMatterId = resolveServerId(clientUserId, "matter", matterId);
            Response<List<FollowUpDto>> response =
                    api.followUps(
                            serverMatterId,
                            100,
                            0,
                            null,
                            null,
                            null,
                            null,
                            null,
                            null,
                            null,
                            null
                    ).execute();
            if (!response.isSuccessful() || response.body() == null) {
                throw mapHttpResponse(response);
            }
            long now = System.currentTimeMillis();
            List<CachedFollowUpEntity> entities = new ArrayList<>();
            for (FollowUpDto dto : response.body()) {
                SyncOutboxEntity localMapping = database.syncOutboxDao()
                        .getLocalIdMapping(clientUserId, "follow_up", dto.id);
                entities.add(map(
                        dto,
                        workspaceId,
                        now,
                        localMapping == null ? dto.id : localMapping.entityId,
                        matterId,
                        resolveLocalId(clientUserId, "task", dto.task_id)
                ));
            }
            database.runInTransaction(() -> {
                database.followUpDao().clearMatterExceptPending(
                        workspaceId,
                        matterId,
                        clientUserId
                );
                database.followUpDao().upsertAll(entities);
            });
        } catch (AppError appError) {
            throw appError;
        } catch (Exception exception) {
            throw ApiErrorMapper.map(exception);
        }
    }

    public CachedFollowUpEntity refreshDetail(
            String workspaceId,
            String matterId,
            String followUpId
    ) throws AppError {
        try {
            String clientUserId = mutationQueue.requireCurrentUserId();
            String serverFollowUpId =
                    resolveServerId(clientUserId, "follow_up", followUpId);
            Response<FollowUpDto> response =
                    api.followUpDetail(serverFollowUpId).execute();
            if (!response.isSuccessful() || response.body() == null) {
                throw mapHttpResponse(response);
            }
            CachedFollowUpEntity entity =
                    map(response.body(), workspaceId, System.currentTimeMillis(),
                            followUpId, matterId,
                            resolveLocalId(clientUserId, "task", response.body().task_id));
            database.runInTransaction(() ->
                    database.followUpDao().upsert(entity));
            return entity;
        } catch (AppError appError) {
            throw appError;
        } catch (Exception exception) {
            throw ApiErrorMapper.map(exception);
        }
    }

    public CachedFollowUpEntity createFollowUp(
            String workspaceId,
            String matterId,
            String taskId,
            String note,
            String status,
            String dueAt
    ) throws AppError {
        String clientUserId = mutationQueue.requireCurrentUserId();
        String operationId = UUID.randomUUID().toString();
        String followUpId = UUID.randomUUID().toString();
        FollowUpCreateRequest request =
                new FollowUpCreateRequest(operationId, dueAt);
        request.task_id = TextUtils.isEmpty(taskId) ? null : taskId;
        request.note = TextUtils.isEmpty(note) ? null : note;
        request.status = status;
        String dependency = TextUtils.isEmpty(request.task_id)
                ? mutationQueue.dependencyForParent(clientUserId, "matter", matterId)
                : mutationQueue.dependencyForParent(clientUserId, "task", request.task_id);
        long now = System.currentTimeMillis();
        String nowIso = Instant.ofEpochMilli(now).toString();
        CachedFollowUpEntity entity = new CachedFollowUpEntity(
                followUpId,
                workspaceId,
                matterId,
                request.task_id,
                clientUserId,
                request.note,
                request.status == null ? "PENDING" : request.status,
                request.due_at,
                null,
                null,
                0,
                nowIso,
                nowIso,
                null,
                null,
                0L
        );
        SyncOutboxEntity operation = mutationQueue.createOperation(
                operationId,
                clientUserId,
                workspaceId,
                matterId,
                "follow_up",
                followUpId,
                "CREATE",
                gson.toJson(request),
                null,
                dependency,
                now
        );
        database.runInTransaction(() -> {
            database.followUpDao().upsert(entity);
            database.syncOutboxDao().insert(operation);
        });
        mutationQueue.schedule(clientUserId);
        return entity;
    }

    public CachedFollowUpEntity updateFollowUp(
            String workspaceId,
            String matterId,
            String followUpId,
            int baseRevision,
            String taskId,
            String note,
            String status,
            String dueAt
    ) throws AppError {
        FollowUpUpdateRequest request =
                new FollowUpUpdateRequest(
                        UUID.randomUUID().toString(),
                        baseRevision
                );
        request.task_id = TextUtils.isEmpty(taskId) ? null : taskId;
        request.note = TextUtils.isEmpty(note) ? null : note;
        request.status = status;
        request.due_at = dueAt;
        String clientUserId = mutationQueue.requireCurrentUserId();
        CachedFollowUpEntity current = getCachedDetail(workspaceId, matterId, followUpId);
        if (current == null) {
            throw new AppError(AppError.Kind.VALIDATION,
                    "FollowUp belum tersedia di cache untuk perubahan offline.");
        }
        String dependency = mutationQueue.dependencyForEntity(
                clientUserId,
                "follow_up",
                followUpId
        );
        if (dependency != null) {
            request.base_revision = 0;
        }
        long now = System.currentTimeMillis();
        CachedFollowUpEntity updated = new CachedFollowUpEntity(
                current.id,
                current.workspaceId,
                current.matterId,
                request.task_id == null ? current.taskId : request.task_id,
                current.ownerUserId,
                request.note == null ? current.note : request.note,
                request.status == null ? current.status : request.status,
                request.due_at == null ? current.dueAt : request.due_at,
                current.previousDueAt,
                current.completedAt,
                current.revision,
                current.createdAt,
                Instant.ofEpochMilli(now).toString(),
                current.deletedAt,
                current.deletedBy,
                current.synchronizedAt
        );
        SyncOutboxEntity operation = mutationQueue.createOperation(
                request.operation_id,
                clientUserId,
                workspaceId,
                matterId,
                "follow_up",
                followUpId,
                "UPDATE",
                gson.toJson(request),
                dependency == null ? baseRevision : null,
                dependency,
                now
        );
        database.runInTransaction(() -> {
            database.followUpDao().upsert(updated);
            database.syncOutboxDao().insert(operation);
        });
        mutationQueue.schedule(clientUserId);
        return updated;
    }

    public CachedFollowUpEntity deleteFollowUp(
            String workspaceId,
            String matterId,
            String followUpId
    ) throws AppError {
        String clientUserId = mutationQueue.requireCurrentUserId();
        CachedFollowUpEntity current =
                getCachedDetail(workspaceId, matterId, followUpId);
        if (current == null || current.deletedAt != null) {
            throw new AppError(AppError.Kind.VALIDATION,
                    "FollowUp aktif belum tersedia di cache untuk dihapus.");
        }
        String dependency = mutationQueue.dependencyForEntity(
                clientUserId,
                "follow_up",
                followUpId
        );
        String operationId = UUID.randomUUID().toString();
        long now = System.currentTimeMillis();
        String nowIso = Instant.ofEpochMilli(now).toString();
        CachedFollowUpEntity deleted = new CachedFollowUpEntity(
                current.id, current.workspaceId, current.matterId, current.taskId,
                current.ownerUserId, current.note, current.status, current.dueAt,
                current.previousDueAt, current.completedAt, current.revision,
                current.createdAt, nowIso, nowIso, clientUserId, current.synchronizedAt
        );
        SyncOutboxEntity operation = mutationQueue.createOperation(
                operationId,
                clientUserId,
                workspaceId,
                matterId,
                "follow_up",
                followUpId,
                "DELETE",
                "{}",
                dependency == null ? current.revision : null,
                dependency,
                now
        );
        database.runInTransaction(() -> {
            database.followUpDao().upsert(deleted);
            database.syncOutboxDao().insert(operation);
        });
        mutationQueue.schedule(clientUserId);
        return deleted;
    }

    public CachedFollowUpEntity restoreFollowUp(
            String workspaceId,
            String matterId,
            String followUpId
    ) throws AppError {
        String clientUserId = mutationQueue.requireCurrentUserId();
        CachedFollowUpEntity current =
                getCachedDetail(workspaceId, matterId, followUpId);
        if (current == null || current.deletedAt == null) {
            throw new AppError(AppError.Kind.VALIDATION,
                    "FollowUp tombstone belum tersedia di cache untuk dipulihkan.");
        }
        String dependency = mutationQueue.dependencyForEntity(
                clientUserId,
                "follow_up",
                followUpId
        );
        String operationId = UUID.randomUUID().toString();
        long now = System.currentTimeMillis();
        CachedFollowUpEntity restored = new CachedFollowUpEntity(
                current.id, current.workspaceId, current.matterId, current.taskId,
                current.ownerUserId, current.note, current.status, current.dueAt,
                current.previousDueAt, current.completedAt, current.revision,
                current.createdAt, Instant.ofEpochMilli(now).toString(), null, null,
                current.synchronizedAt
        );
        SyncOutboxEntity operation = mutationQueue.createOperation(
                operationId, clientUserId, workspaceId, matterId,
                "follow_up", followUpId, "RESTORE",
                "{\"operation_id\":\"" + operationId + "\"}",
                null, dependency, now
        );
        database.runInTransaction(() -> {
            database.followUpDao().upsert(restored);
            database.syncOutboxDao().insert(operation);
        });
        mutationQueue.schedule(clientUserId);
        return restored;
    }

    public CachedFollowUpEntity getCachedDetail(
            String workspaceId,
            String matterId,
            String followUpId
    ) {
        return database.followUpDao()
                .getDetailNow(workspaceId, matterId, followUpId);
    }

    public List<CachedFollowUpEntity> getCachedList(
            String workspaceId,
            String matterId
    ) {
        return database.followUpDao()
                .getByMatterNow(workspaceId, matterId);
    }

    public void applyConflictSnapshot(
            FollowUpDto dto,
            String workspaceId,
            String localMatterId,
            String localFollowUpId
    ) {
        database.followUpDao().upsert(map(
                dto,
                workspaceId,
                System.currentTimeMillis(),
                localFollowUpId,
                localMatterId,
                resolveLocalId(
                        database.userDao().getNow().id,
                        "task",
                        dto.task_id
                )
        ));
    }

    private CachedFollowUpEntity map(
            FollowUpDto dto,
            String workspaceId,
            long now
    ) {
        return map(dto, workspaceId, now, dto.id, dto.matter_id, dto.task_id);
    }

    private CachedFollowUpEntity map(
            FollowUpDto dto,
            String workspaceId,
            long now,
            String localFollowUpId,
            String localMatterId,
            String localTaskId
    ) {
        return new CachedFollowUpEntity(
                localFollowUpId,
                workspaceId,
                localMatterId,
                localTaskId,
                dto.owner_user_id,
                dto.note,
                dto.status,
                dto.due_at,
                dto.previous_due_at,
                dto.completed_at,
                dto.revision,
                dto.created_at,
                dto.updated_at,
                dto.deleted_at,
                dto.deleted_by,
                now
        );
    }

    private String resolveServerId(
            String clientUserId,
            String entityType,
            String localEntityId
    ) {
        if (TextUtils.isEmpty(localEntityId)) {
            return localEntityId;
        }
        SyncOutboxEntity mapping = database.syncOutboxDao().getServerIdMapping(
                clientUserId,
                entityType,
                localEntityId
        );
        return mapping == null || TextUtils.isEmpty(mapping.serverEntityId)
                ? localEntityId
                : mapping.serverEntityId;
    }

    private String resolveLocalId(
            String clientUserId,
            String entityType,
            String serverEntityId
    ) {
        if (TextUtils.isEmpty(serverEntityId)) {
            return serverEntityId;
        }
        SyncOutboxEntity mapping = database.syncOutboxDao().getLocalIdMapping(
                clientUserId,
                entityType,
                serverEntityId
        );
        return mapping == null ? serverEntityId : mapping.entityId;
    }

    private AppError mapHttpResponse(Response<?> response) {
        int code = response.code();
        if (code == 401) {
            return new AppError(
                    AppError.Kind.UNAUTHORIZED,
                    "Sesi login tidak valid."
            );
        }
        if (code == 403) {
            return new AppError(
                    AppError.Kind.UNAUTHORIZED,
                    "Akses FollowUp ditolak."
            );
        }
        if (code == 404) {
            return new AppError(
                    AppError.Kind.UNKNOWN,
                    "FollowUp tidak ditemukan atau tidak dapat diakses."
            );
        }
        if (code == 409) {
            String conflictMessage = ApiErrorMapper.revisionConflictMessage(response);
            if (conflictMessage != null) {
                return new AppError(AppError.Kind.CONFLICT, conflictMessage);
            }
            return new AppError(
                    AppError.Kind.SERVER,
                    "Data FollowUp telah berubah di server. Muat ulang data."
            );
        }
        if (code == 422) {
            return new AppError(
                    AppError.Kind.VALIDATION,
                    "Data FollowUp tidak valid."
            );
        }
        if (code >= 500) {
            return new AppError(
                    AppError.Kind.SERVER,
                    "Server FormyJob sedang tidak tersedia."
            );
        }
        return new AppError(
                AppError.Kind.UNKNOWN,
                "Permintaan FollowUp tidak dapat diproses."
        );
    }
}
