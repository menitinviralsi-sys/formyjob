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
import id.mfahmifauzy.formyjob.data.local.entity.CachedMatterEntity;
import id.mfahmifauzy.formyjob.data.local.entity.CachedWorkspaceEntity;
import id.mfahmifauzy.formyjob.data.local.entity.SyncOutboxEntity;
import id.mfahmifauzy.formyjob.data.remote.api.TuntasApi;
import id.mfahmifauzy.formyjob.data.remote.dto.MatterCreateRequest;
import id.mfahmifauzy.formyjob.data.remote.dto.MatterDto;
import id.mfahmifauzy.formyjob.data.remote.dto.MatterRestoreRequest;
import id.mfahmifauzy.formyjob.data.remote.dto.MatterTimelineDto;
import id.mfahmifauzy.formyjob.data.remote.dto.MatterUpdateRequest;
import id.mfahmifauzy.formyjob.data.sync.SyncMutationQueue;
import id.mfahmifauzy.formyjob.data.sync.SyncScheduler;
import retrofit2.Response;

public class MatterRepository {
    private final TuntasApi api;
    private final TuntasDatabase database;
    private final AppPreferences preferences;
    private final SyncMutationQueue mutationQueue;
    private final Gson gson = new Gson();

    public MatterRepository(TuntasApi api, TuntasDatabase database,
                            AppPreferences preferences,
                            SyncScheduler syncScheduler) {
        this.api = api;
        this.database = database;
        this.preferences = preferences;
        this.mutationQueue = new SyncMutationQueue(database, syncScheduler);
    }

    public LiveData<List<CachedMatterEntity>> observeWorkspaceMatters(
            String workspaceId,
            String status,
            String priority,
            String category,
            String search
    ) {
        if (TextUtils.isEmpty(status)
                && TextUtils.isEmpty(priority)
                && TextUtils.isEmpty(category)
                && TextUtils.isEmpty(search)) {
            return database.matterDao().observeByWorkspace(workspaceId);
        }
        return database.matterDao().observeFiltered(
                workspaceId,
                status,
                priority,
                category,
                search
        );
    }

    public LiveData<CachedMatterEntity> observeMatter(String workspaceId, String matterId) {
        if (TextUtils.isEmpty(workspaceId)) {
            workspaceId = preferences.getActiveWorkspaceId();
        }
        return database.matterDao().observeByWorkspaceAndId(workspaceId, matterId);
    }

    public LiveData<CachedMatterEntity> observeMatter(String matterId) {
        return observeMatter(preferences.getActiveWorkspaceId(), matterId);
    }

    public void refreshList(String workspaceId) throws AppError {
        if (TextUtils.isEmpty(workspaceId)) {
            throw new AppError(AppError.Kind.VALIDATION,
                    "Workspace aktif belum dipilih.");
        }
        try {
            Response<List<MatterDto>> response =
                    api.matters(workspaceId, 100, 0, null, null, null, null, null)
                            .execute();
            if (!response.isSuccessful() || response.body() == null) {
                throw mapHttpResponse(response);
            }
            long now = System.currentTimeMillis();
            String clientUserId = mutationQueue.requireCurrentUserId();
            List<CachedMatterEntity> entities = new ArrayList<>();
            for (MatterDto dto : response.body()) {
                SyncOutboxEntity localMapping = database.syncOutboxDao()
                        .getLocalIdMapping(clientUserId, "matter", dto.id);
                entities.add(map(
                        dto,
                        workspaceId,
                        now,
                        localMapping == null ? dto.id : localMapping.entityId
                ));
            }
            database.runInTransaction(() -> {
                database.matterDao().clearWorkspaceExceptPending(
                        workspaceId,
                        clientUserId
                );
                database.matterDao().upsertAll(entities);
            });
        } catch (AppError appError) {
            throw appError;
        } catch (Exception exception) {
            throw ApiErrorMapper.map(exception);
        }
    }

    public CachedMatterEntity refreshDetail(String matterId) throws AppError {
        try {
            String clientUserId = mutationQueue.requireCurrentUserId();
            String serverMatterId = resolveServerId(clientUserId, "matter", matterId);
            Response<MatterDto> response = api.matterDetail(serverMatterId).execute();
            if (!response.isSuccessful() || response.body() == null) {
                throw mapHttpResponse(response);
            }
            MatterDto dto = response.body();
            String workspaceId = getWorkspaceId(dto);
            CachedMatterEntity entity =
                    map(dto, workspaceId, System.currentTimeMillis(), matterId);
            database.runInTransaction(() -> database.matterDao().upsert(entity));
            return entity;
        } catch (AppError appError) {
            throw appError;
        } catch (Exception exception) {
            throw ApiErrorMapper.map(exception);
        }
    }

    public CachedMatterEntity createMatter(
            String workspaceId,
            String ownerUserId,
            String category,
            String priority,
            String status,
            String title,
            String description,
            String dueAt
    ) throws AppError {
        String clientUserId = mutationQueue.requireCurrentUserId();
        CachedWorkspaceEntity workspace = database.workspaceDao().getByIdNow(workspaceId);
        if (workspace == null) {
            throw new AppError(AppError.Kind.VALIDATION,
                    "Workspace belum tersedia di cache untuk membuat Matter offline.");
        }
        String operationId = UUID.randomUUID().toString();
        String matterId = UUID.randomUUID().toString();
        long now = System.currentTimeMillis();
        String nowIso = Instant.ofEpochMilli(now).toString();
        MatterCreateRequest request = new MatterCreateRequest(
                operationId,
                ownerUserId,
                category,
                priority,
                status,
                title,
                description,
                dueAt
        );
        CachedMatterEntity entity = new CachedMatterEntity(
                matterId,
                workspaceId,
                ownerUserId,
                clientUserId,
                "PERSONAL".equals(workspace.workspaceType) ? workspaceId : null,
                "TEAM".equals(workspace.workspaceType) ? workspaceId : null,
                category,
                priority,
                status,
                title,
                description,
                dueAt,
                0,
                nowIso,
                nowIso,
                null,
                null,
                0,
                0,
                0,
                0,
                0L
        );
        SyncOutboxEntity operation = mutationQueue.createOperation(
                operationId,
                clientUserId,
                workspaceId,
                null,
                "matter",
                matterId,
                "CREATE",
                gson.toJson(request),
                null,
                null,
                now
        );
        database.runInTransaction(() -> {
            database.matterDao().upsert(entity);
            database.syncOutboxDao().insert(operation);
        });
        mutationQueue.schedule(clientUserId);
        return entity;
    }

    public CachedMatterEntity updateMatter(
            String matterId,
            int baseRevision,
            String category,
            String priority,
            String status,
            String title,
            String description,
            String dueAt
    ) throws AppError {
        String clientUserId = mutationQueue.requireCurrentUserId();
        String workspaceId = preferences.getActiveWorkspaceId();
        CachedMatterEntity current = getCachedDetail(workspaceId, matterId);
        if (current == null) {
            throw new AppError(AppError.Kind.VALIDATION,
                    "Matter belum tersedia di cache untuk perubahan offline.");
        }
        String dependency = mutationQueue.dependencyForEntity(
                clientUserId,
                "matter",
                matterId
        );
        String operationId = UUID.randomUUID().toString();
        long now = System.currentTimeMillis();
        MatterUpdateRequest request = new MatterUpdateRequest(
                operationId,
                dependency == null ? baseRevision : 0
        );
        request.category = category;
        request.priority = priority;
        request.status = status;
        request.title = title;
        request.description = description;
        request.due_at = dueAt;
        CachedMatterEntity updated = new CachedMatterEntity(
                current.id,
                current.workspaceId,
                current.ownerUserId,
                current.creatorUserId,
                current.personalWorkspaceId,
                current.teamWorkspaceId,
                category == null ? current.category : category,
                priority == null ? current.priority : priority,
                status == null ? current.status : status,
                title == null ? current.title : title,
                description == null ? current.description : description,
                dueAt == null ? current.dueAt : dueAt,
                current.revision,
                current.createdAt,
                Instant.ofEpochMilli(now).toString(),
                current.deletedAt,
                current.deletedBy,
                current.totalTasks,
                current.completedTasks,
                current.pendingTasks,
                current.progressPercentage,
                current.synchronizedAt
        );
        SyncOutboxEntity operation = mutationQueue.createOperation(
                operationId,
                clientUserId,
                current.workspaceId,
                null,
                "matter",
                matterId,
                "UPDATE",
                gson.toJson(request),
                dependency == null ? baseRevision : null,
                dependency,
                now
        );
        database.runInTransaction(() -> {
            database.matterDao().upsert(updated);
            database.syncOutboxDao().insert(operation);
        });
        mutationQueue.schedule(clientUserId);
        return updated;
    }

    public void deleteMatter(String matterId) throws AppError {
        String clientUserId = mutationQueue.requireCurrentUserId();
        String workspaceId = preferences.getActiveWorkspaceId();
        CachedMatterEntity current = getCachedDetail(workspaceId, matterId);
        if (current == null || current.deletedAt != null) {
            throw new AppError(AppError.Kind.VALIDATION,
                    "Matter aktif belum tersedia di cache untuk dihapus.");
        }
        String dependency = mutationQueue.dependencyForEntity(
                clientUserId,
                "matter",
                matterId
        );
        String operationId = UUID.randomUUID().toString();
        long now = System.currentTimeMillis();
        CachedMatterEntity deleted = copyMatterTombstone(
                current,
                Instant.ofEpochMilli(now).toString(),
                clientUserId,
                current.revision,
                now
        );
        SyncOutboxEntity operation = mutationQueue.createOperation(
                operationId,
                clientUserId,
                current.workspaceId,
                null,
                "matter",
                matterId,
                "DELETE",
                "{}",
                dependency == null ? current.revision : null,
                dependency,
                now
        );
        database.runInTransaction(() -> {
            database.matterDao().upsert(deleted);
            database.syncOutboxDao().insert(operation);
        });
        mutationQueue.schedule(clientUserId);
    }

    public CachedMatterEntity restoreMatter(String matterId) throws AppError {
        String clientUserId = mutationQueue.requireCurrentUserId();
        String workspaceId = preferences.getActiveWorkspaceId();
        CachedMatterEntity current = getCachedDetail(workspaceId, matterId);
        if (current == null || current.deletedAt == null) {
            throw new AppError(AppError.Kind.VALIDATION,
                    "Matter tombstone belum tersedia di cache untuk dipulihkan.");
        }
        String dependency = mutationQueue.dependencyForEntity(
                clientUserId,
                "matter",
                matterId
        );
        String operationId = UUID.randomUUID().toString();
        long now = System.currentTimeMillis();
        MatterRestoreRequest request = new MatterRestoreRequest(operationId);
        CachedMatterEntity restored = copyMatterTombstone(current, null, null,
                current.revision, now);
        SyncOutboxEntity operation = mutationQueue.createOperation(
                operationId,
                clientUserId,
                current.workspaceId,
                null,
                "matter",
                matterId,
                "RESTORE",
                gson.toJson(request),
                null,
                dependency,
                now
        );
        database.runInTransaction(() -> {
            database.matterDao().upsert(restored);
            database.syncOutboxDao().insert(operation);
        });
        mutationQueue.schedule(clientUserId);
        return restored;
    }

    public List<MatterTimelineDto> getTimeline(String matterId, int limit, int offset)
            throws AppError {
        try {
            String clientUserId = mutationQueue.requireCurrentUserId();
            String serverMatterId = resolveServerId(clientUserId, "matter", matterId);
            Response<List<MatterTimelineDto>> response =
                    api.matterTimeline(serverMatterId, limit, offset).execute();
            if (!response.isSuccessful() || response.body() == null) {
                throw mapHttpResponse(response);
            }
            return response.body();
        } catch (AppError appError) {
            throw appError;
        } catch (Exception exception) {
            throw ApiErrorMapper.map(exception);
        }
    }

    public CachedMatterEntity getCachedDetail(String workspaceId, String matterId) {
        return database.matterDao().getByWorkspaceAndIdNow(workspaceId, matterId);
    }

    public List<CachedMatterEntity> getCachedList(String workspaceId) {
        return database.matterDao().getByWorkspaceNow(workspaceId);
    }

    public void applyConflictSnapshot(MatterDto dto, String localMatterId) {
        CachedMatterEntity entity = map(
                dto,
                getWorkspaceId(dto),
                System.currentTimeMillis(),
                localMatterId
        );
        database.matterDao().upsert(entity);
    }

    private String getWorkspaceId(MatterDto dto) {
        if (!TextUtils.isEmpty(dto.personal_workspace_id)) {
            return dto.personal_workspace_id;
        }
        if (!TextUtils.isEmpty(dto.team_workspace_id)) {
            return dto.team_workspace_id;
        }
        return preferences.getActiveWorkspaceId();
    }

    private CachedMatterEntity map(MatterDto dto, String workspaceId, long now) {
        return map(dto, workspaceId, now, dto.id);
    }

    private CachedMatterEntity map(
            MatterDto dto,
            String workspaceId,
            long now,
            String localMatterId
    ) {
        return new CachedMatterEntity(
                localMatterId,
                workspaceId,
                dto.owner_user_id,
                dto.creator_user_id,
                dto.personal_workspace_id,
                dto.team_workspace_id,
                dto.category,
                dto.priority,
                dto.status,
                dto.title,
                dto.description,
                dto.due_at,
                dto.revision,
                dto.created_at,
                dto.updated_at,
                dto.deleted_at,
                dto.deleted_by,
                dto.total_tasks,
                dto.completed_tasks,
                dto.pending_tasks,
                dto.calculated_progress_percentage,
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

    private CachedMatterEntity copyMatterTombstone(
            CachedMatterEntity current,
            String deletedAt,
            String deletedBy,
            int revision,
            long now
    ) {
        return new CachedMatterEntity(
                current.id,
                current.workspaceId,
                current.ownerUserId,
                current.creatorUserId,
                current.personalWorkspaceId,
                current.teamWorkspaceId,
                current.category,
                current.priority,
                current.status,
                current.title,
                current.description,
                current.dueAt,
                revision,
                current.createdAt,
                Instant.ofEpochMilli(now).toString(),
                deletedAt,
                deletedBy,
                current.totalTasks,
                current.completedTasks,
                current.pendingTasks,
                current.progressPercentage,
                current.synchronizedAt
        );
    }

    private AppError mapHttpResponse(Response<?> response) {
        int code = response.code();
        if (code == 401) {
            return new AppError(AppError.Kind.UNAUTHORIZED,
                    "Sesi login tidak valid.");
        }
        if (code == 403) {
            return new AppError(AppError.Kind.UNAUTHORIZED,
                    "Akses Matter ditolak.");
        }
        if (code == 404) {
            return new AppError(AppError.Kind.UNKNOWN,
                    "Matter tidak ditemukan atau tidak dapat diakses.");
        }
        if (code == 409) {
            String conflictMessage = ApiErrorMapper.revisionConflictMessage(response);
            if (conflictMessage != null) {
                return new AppError(AppError.Kind.CONFLICT, conflictMessage);
            }
            return new AppError(AppError.Kind.SERVER,
                    "Data Matter telah berubah di server. Muat ulang data sebelum mencoba lagi.");
        }
        if (code == 422) {
            return new AppError(AppError.Kind.VALIDATION,
                    "Data Matter tidak valid.");
        }
        if (code >= 500) {
            return new AppError(AppError.Kind.SERVER,
                    "Server FormyJob sedang tidak tersedia.");
        }
        return new AppError(AppError.Kind.UNKNOWN,
                "Permintaan Matter tidak dapat diproses.");
    }
}
