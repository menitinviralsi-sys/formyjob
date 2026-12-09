package id.mfahmifauzy.formyjob.data.sync;

import android.content.Context;
import android.util.Log;

import androidx.annotation.NonNull;
import androidx.work.Worker;
import androidx.work.WorkerParameters;

import com.google.gson.Gson;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;

import java.io.IOException;
import java.text.ParseException;
import java.text.SimpleDateFormat;
import java.util.Date;
import java.util.Locale;
import java.util.Objects;
import java.util.concurrent.ThreadLocalRandom;
import java.util.concurrent.TimeUnit;

import id.mfahmifauzy.formyjob.TuntasApplication;
import id.mfahmifauzy.formyjob.data.local.TuntasDatabase;
import id.mfahmifauzy.formyjob.data.local.entity.CachedFollowUpEntity;
import id.mfahmifauzy.formyjob.data.local.entity.CachedMatterEntity;
import id.mfahmifauzy.formyjob.data.local.entity.CachedTaskEntity;
import id.mfahmifauzy.formyjob.data.local.entity.SyncOutboxEntity;
import id.mfahmifauzy.formyjob.data.remote.api.TuntasApi;
import id.mfahmifauzy.formyjob.data.remote.dto.FollowUpCreateRequest;
import id.mfahmifauzy.formyjob.data.remote.dto.FollowUpDto;
import id.mfahmifauzy.formyjob.data.remote.dto.FollowUpUpdateRequest;
import id.mfahmifauzy.formyjob.data.remote.dto.MatterCreateRequest;
import id.mfahmifauzy.formyjob.data.remote.dto.MatterDto;
import id.mfahmifauzy.formyjob.data.remote.dto.MatterRestoreRequest;
import id.mfahmifauzy.formyjob.data.remote.dto.MatterUpdateRequest;
import id.mfahmifauzy.formyjob.data.remote.dto.SyncMutationAcknowledgementDto;
import id.mfahmifauzy.formyjob.data.remote.dto.TaskCreateRequest;
import id.mfahmifauzy.formyjob.data.remote.dto.TaskDto;
import id.mfahmifauzy.formyjob.data.remote.dto.TaskUpdateRequest;
import retrofit2.Response;

public class SyncWorker extends Worker {
    private static final String TAG = "TuntasSyncWorker";
    private static final String ERROR_REVISION_CONFLICT = "REVISION_CONFLICT";
    private static final int MAX_AUTOMATIC_RETRIES = 8;
    private static final int MAX_OPERATIONS_PER_RUN = 50;
    private static final long INITIAL_RETRY_DELAY_MILLIS = 30_000L;
    private static final long MAX_RETRY_DELAY_MILLIS = TimeUnit.HOURS.toMillis(6);
    private static final long PROCESSING_LEASE_MILLIS = TimeUnit.MINUTES.toMillis(10);

    private final Gson gson = new Gson();
    private final SyncWorkerDependencies dependencies;

    public SyncWorker(
            @NonNull Context context,
            @NonNull WorkerParameters workerParams
    ) {
        this(context, workerParams, productionDependencies(context));
    }

    public SyncWorker(
            @NonNull Context context,
            @NonNull WorkerParameters workerParams,
            @NonNull SyncWorkerDependencies dependencies
    ) {
        super(context, workerParams);
        this.dependencies = Objects.requireNonNull(dependencies);
    }

    private static SyncWorkerDependencies productionDependencies(Context context) {
        return ((TuntasApplication) context.getApplicationContext()).getAppContainer();
    }

    @NonNull
    @Override
    public Result doWork() {
        TuntasApi api = dependencies.getSyncApi();
        TuntasDatabase database = dependencies.getDatabase();
        String clientUserId = SyncScheduler.getClientUserId(getInputData());
        if (api == null || clientUserId == null) {
            return Result.failure();
        }

        long now = dependencies.currentTimeMillis();
        database.syncOutboxDao().recoverProcessing(
                clientUserId,
                now - PROCESSING_LEASE_MILLIS,
                now
        );
        if (!clientUserId.equals(dependencies.getCurrentUserId())) {
            scheduleProcessingLeaseRecovery(database, dependencies, clientUserId, now);
            return Result.success();
        }

        for (int processed = 0; processed < MAX_OPERATIONS_PER_RUN; processed++) {
            SyncOutboxEntity operation = database.syncOutboxDao()
                    .getNextReady(clientUserId, dependencies.currentTimeMillis());
            if (operation == null) {
                scheduleProcessingLeaseRecovery(
                        database,
                        dependencies,
                        clientUserId,
                        dependencies.currentTimeMillis()
                );
                return Result.success();
            }
            int claimed = database.syncOutboxDao().markProcessing(
                    operation.operationId,
                    clientUserId,
                    dependencies.currentTimeMillis()
            );
            if (claimed == 0) {
                continue;
            }

            try {
                dependencies.onOperationClaimed(operation.operationId);
                ReplayResult result;
                SyncAccountGate.lockSyncRequest();
                try {
                    if (!clientUserId.equals(dependencies.getCurrentUserId())) {
                        scheduleProcessingLeaseRecovery(
                                database,
                                dependencies,
                                clientUserId,
                                dependencies.currentTimeMillis()
                        );
                        return Result.success();
                    }
                    result = replay(api, database, operation);
                } finally {
                    SyncAccountGate.unlockSyncRequest();
                }
                if (!result.success) {
                    if (result.httpCode == 401) {
                        database.syncOutboxDao().blockForAuthentication(
                                clientUserId,
                                dependencies.currentTimeMillis(),
                                "AUTHENTICATION_REQUIRED",
                                "Sign in again with the same account to resume synchronization."
                        );
                        return Result.success();
                    }
                    if (result.httpCode == 409 && result.conflict != null) {
                        JsonObject conflict = result.conflict;
                        if (!isExpectedConflict(database, operation, conflict)) {
                            database.syncOutboxDao().markFailed(
                                    operation.operationId,
                                    clientUserId,
                                    dependencies.currentTimeMillis(),
                                    "INVALID_CONFLICT_RESPONSE",
                                    "The server returned a conflict that did not match this operation."
                            );
                            continue;
                        }
                        int serverRevision = getInt(conflict, "server_revision", 0);
                        String snapshot = conflict.has("server_entity")
                                ? conflict.get("server_entity").toString()
                                : null;
                        database.syncOutboxDao().markConflict(
                                operation.operationId,
                                clientUserId,
                                dependencies.currentTimeMillis(),
                                ERROR_REVISION_CONFLICT,
                                "Server revision " + serverRevision
                                        + " conflicts with base revision "
                                        + getInt(conflict, "base_revision", 0),
                                conflict.get("conflict_id").getAsString(),
                                serverRevision > 0 ? serverRevision : null,
                                snapshot
                        );
                        continue;
                    }
                    if (isRetryable(result.httpCode)) {
                        return scheduleRetry(database, dependencies, operation, clientUserId,
                                "HTTP_" + result.httpCode,
                                "Temporary server response.",
                                result.retryAfterMillis);
                    }
                    database.syncOutboxDao().markFailed(
                            operation.operationId,
                            clientUserId,
                            dependencies.currentTimeMillis(),
                            "HTTP_" + result.httpCode,
                            "The server rejected this operation."
                    );
                    continue;
                }
                if (!result.acknowledged) {
                    return scheduleRetry(database, dependencies, operation, clientUserId,
                            "INVALID_ACKNOWLEDGEMENT",
                            "Server response was incomplete; the same operation will be replayed.");
                }
                applyAcknowledgement(database, operation, clientUserId, result);
                dependencies.recordSuccessfulSync(
                        dependencies.currentTimeMillis()
                );
            } catch (InterruptedException exception) {
                Thread.currentThread().interrupt();
                return Result.failure();
            } catch (IOException exception) {
                return scheduleRetry(database, dependencies, operation, clientUserId,
                        "NETWORK", "Network request failed; operation is retained.");
            } catch (com.google.gson.JsonParseException
                     | IllegalStateException
                     | IllegalArgumentException exception) {
                database.syncOutboxDao().markFailed(
                        operation.operationId,
                        clientUserId,
                        dependencies.currentTimeMillis(),
                        "INVALID_PAYLOAD",
                        "Stored operation payload is invalid."
                );
            } catch (RuntimeException exception) {
                Log.e(TAG, "Sync processing failed for operation "
                        + operation.operationId, exception);
                return scheduleRetry(
                        database,
                        dependencies,
                        operation,
                        clientUserId,
                        "PROCESSOR_ERROR",
                        "Local sync processing failed; the operation remains queued."
                );
            }
        }
        dependencies.getSyncScheduler().schedule(clientUserId);
        return Result.success();
    }

    private void scheduleProcessingLeaseRecovery(
            TuntasDatabase database,
            SyncWorkerDependencies dependencies,
            String clientUserId,
            long now
    ) {
        Long earliestProcessingUpdatedAt = database.syncOutboxDao()
                .getEarliestProcessingUpdatedAt(clientUserId);
        if (earliestProcessingUpdatedAt == null) {
            return;
        }

        long leaseExpiry = earliestProcessingUpdatedAt
                > Long.MAX_VALUE - PROCESSING_LEASE_MILLIS
                ? Long.MAX_VALUE
                : earliestProcessingUpdatedAt + PROCESSING_LEASE_MILLIS;
        long delayMillis = leaseExpiry <= now ? 1L : leaseExpiry - now;
        dependencies.getSyncScheduler().schedule(clientUserId, delayMillis);
    }

    private ReplayResult replay(
            TuntasApi api,
            TuntasDatabase database,
            SyncOutboxEntity operation
    ) throws IOException {
        String operationId = operation.operationId;
        if ("matter".equals(operation.entityType)) {
            String matterId = resolveServerId(database, operation, "matter",
                    operation.entityId);
            if ("CREATE".equals(operation.operationType)) {
                return matterResult(
                        api.createMatter(operation.workspaceId,
                                gson.fromJson(operation.payloadJson, MatterCreateRequest.class))
                                .execute(),
                        operation
                );
            }
            if ("UPDATE".equals(operation.operationType)) {
                MatterUpdateRequest request =
                        gson.fromJson(operation.payloadJson, MatterUpdateRequest.class);
                request.operation_id = operationId;
                request.base_revision = resolveBaseRevision(
                        database,
                        operation,
                        "matter",
                        operation.entityId
                );
                persistResolvedRequest(database, operation, request, request.base_revision);
                return matterResult(api.updateMatter(matterId, request).execute(), operation);
            }
            if ("DELETE".equals(operation.operationType)) {
                int baseRevision = resolveBaseRevision(
                        database,
                        operation,
                        "matter",
                        operation.entityId
                );
                persistResolvedPayload(database, operation, baseRevision);
                return deleteResult(
                        api.deleteMatter(matterId, operationId, baseRevision).execute(),
                        operation,
                        "matter",
                        matterId
                );
            }
            if ("RESTORE".equals(operation.operationType)) {
                MatterRestoreRequest request =
                        gson.fromJson(operation.payloadJson, MatterRestoreRequest.class);
                request.operation_id = operationId;
                return matterResult(api.restoreMatter(matterId, request).execute(), operation);
            }
        }

        if ("task".equals(operation.entityType)) {
            String taskId = resolveServerId(database, operation, "task", operation.entityId);
            String matterId = resolveServerId(database, operation, "matter", operation.matterId);
            if ("CREATE".equals(operation.operationType)) {
                TaskCreateRequest request =
                        gson.fromJson(operation.payloadJson, TaskCreateRequest.class);
                request.operation_id = operationId;
                return taskResult(
                        database,
                        api.createTask(matterId, request).execute(),
                        operation
                );
            }
            if ("UPDATE".equals(operation.operationType)) {
                TaskUpdateRequest request =
                        gson.fromJson(operation.payloadJson, TaskUpdateRequest.class);
                request.operation_id = operationId;
                request.base_revision = resolveBaseRevision(
                        database,
                        operation,
                        "task",
                        operation.entityId
                );
                persistResolvedRequest(database, operation, request, request.base_revision);
                return taskResult(
                        database,
                        api.updateTask(taskId, request).execute(),
                        operation
                );
            }
            if ("DELETE".equals(operation.operationType)) {
                int baseRevision = resolveBaseRevision(
                        database,
                        operation,
                        "task",
                        operation.entityId
                );
                persistResolvedPayload(database, operation, baseRevision);
                return deleteResult(
                        api.deleteTask(taskId, operationId, baseRevision).execute(),
                        operation,
                        "task",
                        taskId
                );
            }
            if ("RESTORE".equals(operation.operationType)) {
                return taskResult(
                        database,
                        api.restoreTask(taskId, operationId).execute(),
                        operation
                );
            }
        }

        if ("follow_up".equals(operation.entityType)) {
            String followUpId =
                    resolveServerId(database, operation, "follow_up", operation.entityId);
            String matterId = resolveServerId(database, operation, "matter", operation.matterId);
            if ("CREATE".equals(operation.operationType)) {
                FollowUpCreateRequest request =
                        gson.fromJson(operation.payloadJson, FollowUpCreateRequest.class);
                request.operation_id = operationId;
                request.task_id = resolveServerId(database, operation, "task", request.task_id);
                return followUpResult(
                        database,
                        api.createFollowUp(matterId, request).execute(),
                        operation
                );
            }
            if ("UPDATE".equals(operation.operationType)) {
                FollowUpUpdateRequest request =
                        gson.fromJson(operation.payloadJson, FollowUpUpdateRequest.class);
                request.operation_id = operationId;
                request.base_revision = resolveBaseRevision(
                        database,
                        operation,
                        "follow_up",
                        operation.entityId
                );
                request.task_id =
                        resolveServerId(database, operation, "task", request.task_id);
                persistResolvedRequest(database, operation, request, request.base_revision);
                return followUpResult(
                        database,
                        api.updateFollowUp(followUpId, request).execute(),
                        operation
                );
            }
            if ("DELETE".equals(operation.operationType)) {
                int baseRevision = resolveBaseRevision(
                        database,
                        operation,
                        "follow_up",
                        operation.entityId
                );
                persistResolvedPayload(database, operation, baseRevision);
                return deleteResult(
                        api.deleteFollowUp(followUpId, operationId, baseRevision).execute(),
                        operation,
                        "follow_up",
                        followUpId
                );
            }
            if ("RESTORE".equals(operation.operationType)) {
                return followUpResult(
                        database,
                        api.restoreFollowUp(followUpId, operationId).execute(),
                        operation
                );
            }
        }
        return ReplayResult.invalidPayload();
    }

    private ReplayResult matterResult(
            Response<MatterDto> response,
            SyncOutboxEntity operation
    ) throws IOException {
        if (!response.isSuccessful()) {
            return responseFailure(response);
        }
        MatterDto dto = response.body();
        if (dto == null
                || dto.revision < 1
                || dto.id == null
                || (!operation.workspaceId.equals(dto.personal_workspace_id)
                && !operation.workspaceId.equals(dto.team_workspace_id))) {
            return ReplayResult.invalidAcknowledgement();
        }
        return ReplayResult.matter(dto);
    }

    private ReplayResult taskResult(
            TuntasDatabase database,
            Response<TaskDto> response,
            SyncOutboxEntity operation
    ) throws IOException {
        if (!response.isSuccessful()) {
            return responseFailure(response);
        }
        TaskDto dto = response.body();
        String expectedMatterId = resolveServerId(
                database,
                operation,
                "matter",
                operation.matterId
        );
        if (dto == null
                || dto.revision < 1
                || dto.id == null
                || !expectedMatterId.equals(dto.matter_id)) {
            return ReplayResult.invalidAcknowledgement();
        }
        return ReplayResult.task(dto);
    }

    private ReplayResult followUpResult(
            TuntasDatabase database,
            Response<FollowUpDto> response,
            SyncOutboxEntity operation
    ) throws IOException {
        if (!response.isSuccessful()) {
            return responseFailure(response);
        }
        FollowUpDto dto = response.body();
        String expectedMatterId = resolveServerId(
                database,
                operation,
                "matter",
                operation.matterId
        );
        if (dto == null
                || dto.revision < 1
                || dto.id == null
                || !expectedMatterId.equals(dto.matter_id)) {
            return ReplayResult.invalidAcknowledgement();
        }
        return ReplayResult.followUp(dto);
    }

    private ReplayResult deleteResult(
            Response<SyncMutationAcknowledgementDto> response,
            SyncOutboxEntity operation,
            String entityType,
            String expectedEntityId
    ) throws IOException {
        if (!response.isSuccessful()) {
            return responseFailure(response);
        }
        SyncMutationAcknowledgementDto dto = response.body();
        if (dto == null
                || !dto.acknowledges(operation.operationId, entityType, expectedEntityId)) {
            return ReplayResult.invalidAcknowledgement();
        }
        return ReplayResult.deleted(dto);
    }

    private ReplayResult responseFailure(Response<?> response) throws IOException {
        int code = response.code();
        JsonObject conflict = null;
        if (code == 409 && response.errorBody() != null) {
            try {
                JsonObject body = JsonParser.parseString(response.errorBody().string())
                        .getAsJsonObject();
                if (body.has("error_code")
                        && ERROR_REVISION_CONFLICT.equals(
                                body.get("error_code").getAsString())) {
                    conflict = body;
                }
            } catch (com.google.gson.JsonParseException
                     | IllegalStateException exception) {
                conflict = null;
            }
        }
        return ReplayResult.httpFailure(
                code,
                conflict,
                parseRetryAfter(response.raw().header("Retry-After"))
        );
    }

    private long parseRetryAfter(String value) {
        if (value == null || value.trim().isEmpty()) {
            return 0L;
        }
        String header = value.trim();
        try {
            long seconds = Long.parseLong(header);
            if (seconds <= 0L) {
                return 0L;
            }
            return Math.min(
                    TimeUnit.SECONDS.toMillis(seconds),
                    MAX_RETRY_DELAY_MILLIS
            );
        } catch (NumberFormatException ignored) {
            SimpleDateFormat format =
                    new SimpleDateFormat("EEE, dd MMM yyyy HH:mm:ss zzz", Locale.US);
            format.setLenient(false);
            try {
                Date retryAt = format.parse(header);
                if (retryAt == null) {
                    return 0L;
                }
                return Math.max(
                        0L,
                        Math.min(retryAt.getTime() - dependencies.currentTimeMillis(),
                                MAX_RETRY_DELAY_MILLIS)
                );
            } catch (ParseException ignoredDate) {
                return 0L;
            }
        }
    }

    private void applyAcknowledgement(
            TuntasDatabase database,
            SyncOutboxEntity operation,
            String clientUserId,
            ReplayResult result
    ) {
        long now = dependencies.currentTimeMillis();
        String serverEntityId = result.entityId();
        int resultRevision = result.revision();
        database.runInTransaction(() -> {
            boolean hasLater = database.syncOutboxDao()
                    .hasLaterOutstandingForEntity(
                            clientUserId,
                            operation.entityType,
                            operation.entityId,
                            operation.operationId,
                            operation.createdAt
                    );
            if (result.matter != null) {
                CachedMatterEntity current = database.matterDao()
                        .getByWorkspaceAndIdNow(operation.workspaceId, operation.entityId);
                if (current != null && current.revision <= resultRevision) {
                    database.matterDao().upsert(mapMatter(
                            result.matter,
                            current,
                            resultRevision,
                            now,
                            hasLater
                    ));
                }
            } else if (result.task != null) {
                CachedTaskEntity current = database.taskDao().getDetailNow(
                        operation.workspaceId,
                        operation.matterId,
                        operation.entityId
                );
                if (current != null && current.revision <= resultRevision) {
                    database.taskDao().upsert(mapTask(
                            result.task,
                            current,
                            resultRevision,
                            now,
                            hasLater
                    ));
                }
            } else if (result.followUp != null) {
                CachedFollowUpEntity current = database.followUpDao().getDetailNow(
                        operation.workspaceId,
                        operation.matterId,
                        operation.entityId
                );
                if (current != null && current.revision <= resultRevision) {
                    database.followUpDao().upsert(mapFollowUp(
                            result.followUp,
                            current,
                            resultRevision,
                            now,
                            hasLater
                    ));
                }
            } else if (result.deletion != null) {
                applyDeleteAcknowledgement(database, operation, result.deletion, now, hasLater);
            }
            database.syncOutboxDao().acknowledge(
                    operation.operationId,
                    clientUserId,
                    serverEntityId,
                    resultRevision,
                    now
            );
        });
    }

    private CachedMatterEntity mapMatter(
            MatterDto dto,
            CachedMatterEntity current,
            int revision,
            long now,
            boolean preserveOptimisticFields
    ) {
        return new CachedMatterEntity(
                current.id,
                current.workspaceId,
                preserveOptimisticFields ? current.ownerUserId : dto.owner_user_id,
                preserveOptimisticFields ? current.creatorUserId : dto.creator_user_id,
                dto.personal_workspace_id,
                dto.team_workspace_id,
                preserveOptimisticFields ? current.category : dto.category,
                preserveOptimisticFields ? current.priority : dto.priority,
                preserveOptimisticFields ? current.status : dto.status,
                preserveOptimisticFields ? current.title : dto.title,
                preserveOptimisticFields ? current.description : dto.description,
                preserveOptimisticFields ? current.dueAt : dto.due_at,
                revision,
                current.createdAt,
                dto.updated_at,
                current.deletedAt,
                current.deletedBy,
                preserveOptimisticFields ? current.totalTasks : dto.total_tasks,
                preserveOptimisticFields ? current.completedTasks : dto.completed_tasks,
                preserveOptimisticFields ? current.pendingTasks : dto.pending_tasks,
                preserveOptimisticFields
                        ? current.progressPercentage
                        : dto.calculated_progress_percentage,
                now
        );
    }

    private CachedTaskEntity mapTask(
            TaskDto dto,
            CachedTaskEntity current,
            int revision,
            long now,
            boolean preserveOptimisticFields
    ) {
        return new CachedTaskEntity(
                current.id,
                current.workspaceId,
                current.matterId,
                preserveOptimisticFields ? current.assigneeUserId : dto.assignee_user_id,
                preserveOptimisticFields ? current.title : dto.title,
                preserveOptimisticFields ? current.description : dto.description,
                preserveOptimisticFields ? current.status : dto.status,
                preserveOptimisticFields ? current.sequenceNumber : dto.sequence_number,
                preserveOptimisticFields ? current.dueAt : dto.due_at,
                revision,
                current.createdAt,
                dto.updated_at,
                current.deletedAt,
                current.deletedBy,
                now
        );
    }

    private CachedFollowUpEntity mapFollowUp(
            FollowUpDto dto,
            CachedFollowUpEntity current,
            int revision,
            long now,
            boolean preserveOptimisticFields
    ) {
        return new CachedFollowUpEntity(
                current.id,
                current.workspaceId,
                current.matterId,
                current.taskId,
                current.ownerUserId,
                preserveOptimisticFields ? current.note : dto.note,
                preserveOptimisticFields ? current.status : dto.status,
                preserveOptimisticFields ? current.dueAt : dto.due_at,
                preserveOptimisticFields ? current.previousDueAt : dto.previous_due_at,
                preserveOptimisticFields ? current.completedAt : dto.completed_at,
                revision,
                current.createdAt,
                dto.updated_at,
                current.deletedAt,
                current.deletedBy,
                now
        );
    }

    private void applyDeleteAcknowledgement(
            TuntasDatabase database,
            SyncOutboxEntity operation,
            SyncMutationAcknowledgementDto acknowledgement,
            long now,
            boolean preserveOptimisticFields
    ) {
        if ("matter".equals(operation.entityType)) {
            CachedMatterEntity current = database.matterDao()
                    .getByWorkspaceAndIdNow(operation.workspaceId, operation.entityId);
            if (current != null
                    && current.revision <= acknowledgement.result_revision) {
                database.matterDao().upsert(new CachedMatterEntity(
                        current.id, current.workspaceId, current.ownerUserId,
                        current.creatorUserId, current.personalWorkspaceId,
                        current.teamWorkspaceId, current.category, current.priority,
                        current.status, current.title, current.description, current.dueAt,
                        acknowledgement.result_revision, current.createdAt,
                        acknowledgement.acknowledged_at,
                        preserveOptimisticFields ? current.deletedAt : acknowledgement.deleted_at,
                        preserveOptimisticFields ? current.deletedBy : acknowledgement.deleted_by,
                        current.totalTasks, current.completedTasks, current.pendingTasks,
                        current.progressPercentage, now
                ));
            }
        } else if ("task".equals(operation.entityType)) {
            CachedTaskEntity current = database.taskDao().getDetailNow(
                    operation.workspaceId, operation.matterId, operation.entityId);
            if (current != null
                    && current.revision <= acknowledgement.result_revision) {
                database.taskDao().upsert(new CachedTaskEntity(
                        current.id, current.workspaceId, current.matterId,
                        current.assigneeUserId, current.title, current.description,
                        current.status, current.sequenceNumber, current.dueAt,
                        acknowledgement.result_revision, current.createdAt,
                        acknowledgement.acknowledged_at,
                        preserveOptimisticFields ? current.deletedAt : acknowledgement.deleted_at,
                        preserveOptimisticFields ? current.deletedBy : acknowledgement.deleted_by,
                        now
                ));
            }
        } else {
            CachedFollowUpEntity current = database.followUpDao().getDetailNow(
                    operation.workspaceId, operation.matterId, operation.entityId);
            if (current != null
                    && current.revision <= acknowledgement.result_revision) {
                database.followUpDao().upsert(new CachedFollowUpEntity(
                        current.id, current.workspaceId, current.matterId, current.taskId,
                        current.ownerUserId, current.note, current.status, current.dueAt,
                        current.previousDueAt, current.completedAt,
                        acknowledgement.result_revision, current.createdAt,
                        acknowledgement.acknowledged_at,
                        preserveOptimisticFields ? current.deletedAt : acknowledgement.deleted_at,
                        preserveOptimisticFields ? current.deletedBy : acknowledgement.deleted_by,
                        now
                ));
            }
        }
    }

    private String resolveServerId(
            TuntasDatabase database,
            SyncOutboxEntity operation,
            String entityType,
            String localId
    ) {
        if (localId == null) {
            return null;
        }
        SyncOutboxEntity mapping = database.syncOutboxDao().getServerIdMapping(
                operation.clientUserId,
                entityType,
                localId
        );
        return mapping == null || mapping.serverEntityId == null
                ? localId
                : mapping.serverEntityId;
    }

    private int resolveBaseRevision(
            TuntasDatabase database,
            SyncOutboxEntity operation,
            String entityType,
            String localId
    ) {
        if (operation.baseRevision != null && operation.baseRevision > 0) {
            return operation.baseRevision;
        }
        int revision = 0;
        if ("matter".equals(entityType)) {
            CachedMatterEntity entity = database.matterDao()
                    .getByWorkspaceAndIdNow(operation.workspaceId, localId);
            revision = entity == null ? 0 : entity.revision;
        } else if ("task".equals(entityType)) {
            CachedTaskEntity entity = database.taskDao().getDetailNow(
                    operation.workspaceId, operation.matterId, localId);
            revision = entity == null ? 0 : entity.revision;
        } else if ("follow_up".equals(entityType)) {
            CachedFollowUpEntity entity = database.followUpDao().getDetailNow(
                    operation.workspaceId, operation.matterId, localId);
            revision = entity == null ? 0 : entity.revision;
        }
        if (revision < 1 && operation.dependsOnOperationId != null) {
            SyncOutboxEntity dependency = database.syncOutboxDao().get(
                    operation.dependsOnOperationId,
                    operation.clientUserId
            );
            if (dependency != null && dependency.resultRevision != null) {
                revision = dependency.resultRevision;
            }
        }
        return revision;
    }

    private void persistResolvedRequest(
            TuntasDatabase database,
            SyncOutboxEntity operation,
            Object request,
            int baseRevision
    ) {
        database.syncOutboxDao().updateResolvedRequest(
                operation.operationId,
                operation.clientUserId,
                gson.toJson(request),
                baseRevision,
                dependencies.currentTimeMillis()
        );
    }

    private void persistResolvedPayload(
            TuntasDatabase database,
            SyncOutboxEntity operation,
            int baseRevision
    ) {
        database.syncOutboxDao().updateResolvedRequest(
                operation.operationId,
                operation.clientUserId,
                operation.payloadJson,
                baseRevision,
                dependencies.currentTimeMillis()
        );
    }

    private boolean isExpectedConflict(
            TuntasDatabase database,
            SyncOutboxEntity operation,
            JsonObject conflict
    ) {
        SyncOutboxEntity resolved = database.syncOutboxDao().get(
                operation.operationId,
                operation.clientUserId
        );
        int baseRevision = resolved == null || resolved.baseRevision == null
                ? 0
                : resolved.baseRevision;
        String expectedEntityId = resolveServerId(
                database,
                operation,
                operation.entityType,
                operation.entityId
        );
        return hasStringValue(conflict, "operation_id", operation.operationId)
                && hasNonEmptyString(conflict, "conflict_id")
                && hasStringValue(conflict, "entity_type", operation.entityType)
                && hasStringValue(conflict, "entity_id", expectedEntityId)
                && baseRevision > 0
                && getInt(conflict, "base_revision", 0) == baseRevision
                && getInt(conflict, "server_revision", 0) > 0
                && conflict.has("server_entity")
                && conflict.get("server_entity").isJsonObject();
    }

    private boolean hasStringValue(JsonObject object, String key, String expected) {
        return object.has(key)
                && object.get(key).isJsonPrimitive()
                && expected.equals(object.get(key).getAsString());
    }

    private boolean hasNonEmptyString(JsonObject object, String key) {
        return object.has(key)
                && object.get(key).isJsonPrimitive()
                && !object.get(key).getAsString().trim().isEmpty();
    }

    private Result scheduleRetry(
            TuntasDatabase database,
            SyncWorkerDependencies dependencies,
            SyncOutboxEntity operation,
            String clientUserId,
            String errorCode,
            String errorMessage
    ) {
        return scheduleRetry(
                database,
                dependencies,
                operation,
                clientUserId,
                errorCode,
                errorMessage,
                0L
        );
    }

    private Result scheduleRetry(
            TuntasDatabase database,
            SyncWorkerDependencies dependencies,
            SyncOutboxEntity operation,
            String clientUserId,
            String errorCode,
            String errorMessage,
            long retryAfterMillis
    ) {
        if (operation.retryCount >= MAX_AUTOMATIC_RETRIES) {
            database.syncOutboxDao().markFailed(
                    operation.operationId,
                    clientUserId,
                    dependencies.currentTimeMillis(),
                    "RETRY_LIMIT",
                    "Automatic retry limit reached."
            );
            return Result.success();
        }
        long exponentialDelay = Math.min(
                INITIAL_RETRY_DELAY_MILLIS
                        * (1L << Math.min(operation.retryCount, 10)),
                MAX_RETRY_DELAY_MILLIS
        );
        long jitteredDelay = Math.min(
                (long) (exponentialDelay
                        * (0.8d + ThreadLocalRandom.current().nextDouble() * 0.4d)),
                MAX_RETRY_DELAY_MILLIS
        );
        long delay = Math.max(
                jitteredDelay,
                Math.min(Math.max(0L, retryAfterMillis), MAX_RETRY_DELAY_MILLIS)
        );
        long now = dependencies.currentTimeMillis();
        database.syncOutboxDao().scheduleRetry(
                operation.operationId,
                clientUserId,
                now + delay,
                now,
                errorCode,
                errorMessage
        );
        dependencies.getSyncScheduler().schedule(clientUserId, delay);
        return Result.success();
    }

    private boolean isRetryable(int httpCode) {
        return httpCode == 408 || httpCode == 429 || httpCode >= 500;
    }

    private int getInt(JsonObject json, String key, int fallback) {
        if (json == null || !json.has(key) || !json.get(key).isJsonPrimitive()) {
            return fallback;
        }
        try {
            return json.get(key).getAsInt();
        } catch (NumberFormatException exception) {
            return fallback;
        }
    }

    private static final class ReplayResult {
        private final boolean success;
        private final boolean acknowledged;
        private final int httpCode;
        private final JsonObject conflict;
        private final MatterDto matter;
        private final TaskDto task;
        private final FollowUpDto followUp;
        private final SyncMutationAcknowledgementDto deletion;
        private final long retryAfterMillis;

        private ReplayResult(
                boolean success,
                boolean acknowledged,
                int httpCode,
                JsonObject conflict,
                MatterDto matter,
                TaskDto task,
                FollowUpDto followUp,
                SyncMutationAcknowledgementDto deletion,
                long retryAfterMillis
        ) {
            this.success = success;
            this.acknowledged = acknowledged;
            this.httpCode = httpCode;
            this.conflict = conflict;
            this.matter = matter;
            this.task = task;
            this.followUp = followUp;
            this.deletion = deletion;
            this.retryAfterMillis = retryAfterMillis;
        }

        private static ReplayResult matter(MatterDto dto) {
            return new ReplayResult(true, true, 200, null, dto, null, null, null, 0L);
        }

        private static ReplayResult task(TaskDto dto) {
            return new ReplayResult(true, true, 200, null, null, dto, null, null, 0L);
        }

        private static ReplayResult followUp(FollowUpDto dto) {
            return new ReplayResult(true, true, 200, null, null, null, dto, null, 0L);
        }

        private static ReplayResult deleted(SyncMutationAcknowledgementDto dto) {
            return new ReplayResult(true, true, 200, null, null, null, null, dto, 0L);
        }

        private static ReplayResult httpFailure(
                int code,
                JsonObject conflict,
                long retryAfterMillis
        ) {
            return new ReplayResult(false, false, code, conflict,
                    null, null, null, null, retryAfterMillis);
        }

        private static ReplayResult invalidPayload() {
            return new ReplayResult(false, false, 422, null,
                    null, null, null, null, 0L);
        }

        private static ReplayResult invalidAcknowledgement() {
            return new ReplayResult(true, false, 200, null,
                    null, null, null, null, 0L);
        }

        private String entityId() {
            if (matter != null) {
                return matter.id;
            }
            if (task != null) {
                return task.id;
            }
            if (followUp != null) {
                return followUp.id;
            }
            return deletion == null ? null : deletion.entity_id;
        }

        private int revision() {
            if (matter != null) {
                return matter.revision;
            }
            if (task != null) {
                return task.revision;
            }
            if (followUp != null) {
                return followUp.revision;
            }
            return deletion == null ? 0 : deletion.result_revision;
        }
    }
}
