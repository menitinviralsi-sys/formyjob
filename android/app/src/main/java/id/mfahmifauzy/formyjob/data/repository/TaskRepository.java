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
import id.mfahmifauzy.formyjob.data.local.entity.CachedTaskEntity;
import id.mfahmifauzy.formyjob.data.local.entity.SyncOutboxEntity;
import id.mfahmifauzy.formyjob.data.remote.api.TuntasApi;
import id.mfahmifauzy.formyjob.data.remote.dto.MembershipDto;
import id.mfahmifauzy.formyjob.data.remote.dto.TaskCreateRequest;
import id.mfahmifauzy.formyjob.data.remote.dto.TaskDto;
import id.mfahmifauzy.formyjob.data.remote.dto.TaskUpdateRequest;
import id.mfahmifauzy.formyjob.data.sync.SyncMutationQueue;
import id.mfahmifauzy.formyjob.data.sync.SyncScheduler;
import retrofit2.Response;

public class TaskRepository {
    private final TuntasApi api;
    private final TuntasDatabase database;
    private final AppPreferences preferences;
    private final SyncMutationQueue mutationQueue;
    private final Gson gson = new Gson();

    public TaskRepository(TuntasApi api, TuntasDatabase database,
                          AppPreferences preferences,
                          SyncScheduler syncScheduler) {
        this.api = api;
        this.database = database;
        this.preferences = preferences;
        this.mutationQueue = new SyncMutationQueue(database, syncScheduler);
    }

    public LiveData<List<CachedTaskEntity>> observeMatterTasks(
            String workspaceId,
            String matterId
    ) {
        return database.taskDao().observeByMatter(workspaceId, matterId);
    }

    public LiveData<CachedTaskEntity> observeDetail(
            String workspaceId,
            String matterId,
            String taskId
    ) {
        return database.taskDao().observeDetail(workspaceId, matterId, taskId);
    }

    public void refreshList(String workspaceId, String matterId) throws AppError {
        try {
            String clientUserId = mutationQueue.requireCurrentUserId();
            String serverMatterId = resolveServerId(clientUserId, "matter", matterId);
            Response<List<TaskDto>> response =
                    api.tasks(serverMatterId, 100, 0, null, null, null, null, null)
                            .execute();
            if (!response.isSuccessful() || response.body() == null) {
                throw mapHttpResponse(response);
            }
            long now = System.currentTimeMillis();
            List<CachedTaskEntity> entities = new ArrayList<>();
            for (TaskDto dto : response.body()) {
                SyncOutboxEntity localMapping = database.syncOutboxDao()
                        .getLocalIdMapping(clientUserId, "task", dto.id);
                entities.add(map(
                        dto,
                        workspaceId,
                        now,
                        localMapping == null ? dto.id : localMapping.entityId,
                        matterId
                ));
            }
            database.runInTransaction(() -> {
                database.taskDao().clearMatterExceptPending(
                        workspaceId,
                        matterId,
                        clientUserId
                );
                database.taskDao().upsertAll(entities);
            });
        } catch (AppError appError) {
            throw appError;
        } catch (Exception exception) {
            throw ApiErrorMapper.map(exception);
        }
    }

    public CachedTaskEntity refreshDetail(
            String workspaceId,
            String matterId,
            String taskId
    ) throws AppError {
        try {
            String clientUserId = mutationQueue.requireCurrentUserId();
            String serverTaskId = resolveServerId(clientUserId, "task", taskId);
            Response<TaskDto> response = api.taskDetail(serverTaskId).execute();
            if (!response.isSuccessful() || response.body() == null) {
                throw mapHttpResponse(response);
            }
            CachedTaskEntity entity =
                    map(response.body(), workspaceId, System.currentTimeMillis(),
                            taskId, matterId);
            database.runInTransaction(() -> database.taskDao().upsert(entity));
            return entity;
        } catch (AppError appError) {
            throw appError;
        } catch (Exception exception) {
            throw ApiErrorMapper.map(exception);
        }
    }

    public List<MembershipDto> getActiveWorkspaceMembers(
            String workspaceId
    ) throws AppError {
        try {
            Response<List<MembershipDto>> response =
                    api.workspaceMembers(workspaceId, 500, 0).execute();
            if (!response.isSuccessful() || response.body() == null) {
                throw mapHttpResponse(response);
            }
            List<MembershipDto> active = new ArrayList<>();
            for (MembershipDto membership : response.body()) {
                if ("ACTIVE".equals(membership.status)) {
                    active.add(membership);
                }
            }
            return active;
        } catch (AppError appError) {
            throw appError;
        } catch (Exception exception) {
            throw ApiErrorMapper.map(exception);
        }
    }

    public CachedTaskEntity createTask(
            String workspaceId,
            String matterId,
            String title,
            String description,
            String assigneeUserId,
            String status,
            Integer sequenceNumber,
            String dueAt
    ) throws AppError {
        String clientUserId = mutationQueue.requireCurrentUserId();
        String operationId = UUID.randomUUID().toString();
        String taskId = UUID.randomUUID().toString();
        TaskCreateRequest request = new TaskCreateRequest(operationId, title);
        request.description = TextUtils.isEmpty(description) ? null : description;
        request.assignee_user_id = TextUtils.isEmpty(assigneeUserId)
                ? null
                : assigneeUserId;
        request.status = status;
        request.sequence_number = sequenceNumber;
        request.due_at = TextUtils.isEmpty(dueAt) ? null : dueAt;
        String dependency = mutationQueue.dependencyForParent(
                clientUserId,
                "matter",
                matterId
        );
        long now = System.currentTimeMillis();
        String nowIso = Instant.ofEpochMilli(now).toString();
        CachedTaskEntity entity = new CachedTaskEntity(
                taskId,
                workspaceId,
                matterId,
                request.assignee_user_id,
                title,
                request.description,
                request.status == null ? "OPEN" : request.status,
                request.sequence_number,
                request.due_at,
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
                "task",
                taskId,
                "CREATE",
                gson.toJson(request),
                null,
                dependency,
                now
        );
        database.runInTransaction(() -> {
            database.taskDao().upsert(entity);
            database.syncOutboxDao().insert(operation);
        });
        mutationQueue.schedule(clientUserId);
        return entity;
    }

    public CachedTaskEntity updateTask(
            String workspaceId,
            String matterId,
            String taskId,
            int baseRevision,
            String title,
            String description,
            String assigneeUserId,
            String status,
            Integer sequenceNumber,
            String dueAt
    ) throws AppError {
        TaskUpdateRequest request =
                new TaskUpdateRequest(UUID.randomUUID().toString(), baseRevision);
        request.title = title;
        request.description = description;
        request.assignee_user_id = assigneeUserId;
        request.status = status;
        request.sequence_number = sequenceNumber;
        request.due_at = dueAt;
        String clientUserId = mutationQueue.requireCurrentUserId();
        CachedTaskEntity current = getCachedDetail(workspaceId, matterId, taskId);
        if (current == null) {
            throw new AppError(AppError.Kind.VALIDATION,
                    "Task belum tersedia di cache untuk perubahan offline.");
        }
        String dependency = mutationQueue.dependencyForEntity(
                clientUserId,
                "task",
                taskId
        );
        if (dependency != null) {
            request.base_revision = 0;
        }
        long now = System.currentTimeMillis();
        CachedTaskEntity updated = new CachedTaskEntity(
                current.id,
                current.workspaceId,
                current.matterId,
                assigneeUserId == null ? current.assigneeUserId : assigneeUserId,
                title == null ? current.title : title,
                description == null ? current.description : description,
                status == null ? current.status : status,
                sequenceNumber == null ? current.sequenceNumber : sequenceNumber,
                dueAt == null ? current.dueAt : dueAt,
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
                "task",
                taskId,
                "UPDATE",
                gson.toJson(request),
                dependency == null ? baseRevision : null,
                dependency,
                now
        );
        database.runInTransaction(() -> {
            database.taskDao().upsert(updated);
            database.syncOutboxDao().insert(operation);
        });
        mutationQueue.schedule(clientUserId);
        return updated;
    }

    public CachedTaskEntity deleteTask(
            String workspaceId,
            String matterId,
            String taskId
    ) throws AppError {
        String clientUserId = mutationQueue.requireCurrentUserId();
        CachedTaskEntity current = getCachedDetail(workspaceId, matterId, taskId);
        if (current == null || current.deletedAt != null) {
            throw new AppError(AppError.Kind.VALIDATION,
                    "Task aktif belum tersedia di cache untuk dihapus.");
        }
        String dependency = mutationQueue.dependencyForEntity(
                clientUserId,
                "task",
                taskId
        );
        String operationId = UUID.randomUUID().toString();
        long now = System.currentTimeMillis();
        String nowIso = Instant.ofEpochMilli(now).toString();
        CachedTaskEntity deleted = new CachedTaskEntity(
                current.id, current.workspaceId, current.matterId,
                current.assigneeUserId, current.title, current.description,
                current.status, current.sequenceNumber, current.dueAt,
                current.revision, current.createdAt, nowIso, nowIso, clientUserId,
                current.synchronizedAt
        );
        SyncOutboxEntity operation = mutationQueue.createOperation(
                operationId, clientUserId, workspaceId, matterId,
                "task", taskId, "DELETE", "{}",
                dependency == null ? current.revision : null,
                dependency, now
        );
        database.runInTransaction(() -> {
            database.taskDao().upsert(deleted);
            database.syncOutboxDao().insert(operation);
        });
        mutationQueue.schedule(clientUserId);
        return deleted;
    }

    public CachedTaskEntity restoreTask(
            String workspaceId,
            String matterId,
            String taskId
    ) throws AppError {
        String clientUserId = mutationQueue.requireCurrentUserId();
        CachedTaskEntity current = getCachedDetail(workspaceId, matterId, taskId);
        if (current == null || current.deletedAt == null) {
            throw new AppError(AppError.Kind.VALIDATION,
                    "Task tombstone belum tersedia di cache untuk dipulihkan.");
        }
        String dependency = mutationQueue.dependencyForEntity(
                clientUserId,
                "task",
                taskId
        );
        String operationId = UUID.randomUUID().toString();
        long now = System.currentTimeMillis();
        CachedTaskEntity restored = new CachedTaskEntity(
                current.id, current.workspaceId, current.matterId,
                current.assigneeUserId, current.title, current.description,
                current.status, current.sequenceNumber, current.dueAt,
                current.revision, current.createdAt,
                Instant.ofEpochMilli(now).toString(), null, null,
                current.synchronizedAt
        );
        SyncOutboxEntity operation = mutationQueue.createOperation(
                operationId, clientUserId, workspaceId, matterId,
                "task", taskId, "RESTORE",
                "{\"operation_id\":\"" + operationId + "\"}",
                null, dependency, now
        );
        database.runInTransaction(() -> {
            database.taskDao().upsert(restored);
            database.syncOutboxDao().insert(operation);
        });
        mutationQueue.schedule(clientUserId);
        return restored;
    }

    public CachedTaskEntity getCachedDetail(
            String workspaceId,
            String matterId,
            String taskId
    ) {
        return database.taskDao().getDetailNow(workspaceId, matterId, taskId);
    }

    public List<CachedTaskEntity> getCachedList(
            String workspaceId,
            String matterId
    ) {
        return database.taskDao().getByMatterNow(workspaceId, matterId);
    }

    public void applyConflictSnapshot(
            TaskDto dto,
            String workspaceId,
            String localMatterId,
            String localTaskId
    ) {
        database.taskDao().upsert(map(
                dto,
                workspaceId,
                System.currentTimeMillis(),
                localTaskId,
                localMatterId
        ));
    }

    private CachedTaskEntity map(TaskDto dto, String workspaceId, long now) {
        return map(dto, workspaceId, now, dto.id, dto.matter_id);
    }

    private CachedTaskEntity map(
            TaskDto dto,
            String workspaceId,
            long now,
            String localTaskId,
            String localMatterId
    ) {
        return new CachedTaskEntity(
                localTaskId,
                workspaceId,
                localMatterId,
                dto.assignee_user_id,
                dto.title,
                dto.description,
                dto.status,
                dto.sequence_number,
                dto.due_at,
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

    private AppError mapHttpResponse(Response<?> response) {
        int code = response.code();
        if (code == 401) {
            return new AppError(AppError.Kind.UNAUTHORIZED, "Sesi login tidak valid.");
        }
        if (code == 403) {
            return new AppError(AppError.Kind.UNAUTHORIZED, "Akses Task ditolak.");
        }
        if (code == 404) {
            return new AppError(AppError.Kind.UNKNOWN, "Task tidak ditemukan atau tidak dapat diakses.");
        }
        if (code == 409) {
            String conflictMessage = ApiErrorMapper.revisionConflictMessage(response);
            if (conflictMessage != null) {
                return new AppError(AppError.Kind.CONFLICT, conflictMessage);
            }
            return new AppError(AppError.Kind.SERVER, "Data Task telah berubah di server. Muat ulang data.");
        }
        if (code == 422) {
            return new AppError(AppError.Kind.VALIDATION, "Data Task tidak valid.");
        }
        if (code >= 500) {
            return new AppError(AppError.Kind.SERVER, "Server FormyJob sedang tidak tersedia.");
        }
        return new AppError(AppError.Kind.UNKNOWN, "Permintaan Task tidak dapat diproses.");
    }
}
