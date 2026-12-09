package id.mfahmifauzy.formyjob.data.local.entity;

import androidx.annotation.NonNull;
import androidx.annotation.Nullable;
import androidx.room.ColumnInfo;
import androidx.room.Entity;
import androidx.room.Ignore;
import androidx.room.Index;
import androidx.room.PrimaryKey;

@Entity(
        tableName = "sync_outbox",
        indices = {
                @Index(value = {"idempotencyKey"}, unique = true),
                @Index(value = {"clientUserId", "workspaceId", "syncStatus", "createdAt"}),
                @Index(value = {"entityType", "entityId", "createdAt"}),
                @Index(value = {"dependsOnOperationId"}),
                @Index(value = {"retryOfOperationId"}),
                @Index(value = {"syncStatus", "nextRetryAt", "createdAt"})
        }
)
public class SyncOutboxEntity {
    @PrimaryKey
    @NonNull
    public String operationId;

    @NonNull
    public String idempotencyKey;

    @NonNull
    public String clientUserId;

    @NonNull
    public String workspaceId;

    @Nullable
    public String matterId;

    @NonNull
    public String entityType;

    @NonNull
    public String entityId;

    @Nullable
    public String serverEntityId;

    @NonNull
    public String operationType;

    @NonNull
    public String payloadJson;

    public int payloadVersion;

    @Nullable
    public Integer baseRevision;

    @Nullable
    public String dependsOnOperationId;

    @Nullable
    public String retryOfOperationId;

    @NonNull
    public String syncStatus;

    public long createdAt;
    public long updatedAt;
    public int retryCount;
    public long nextRetryAt;

    @Nullable
    public String lastErrorCode;

    @Nullable
    public String lastErrorMessage;

    @Nullable
    public Integer resultRevision;

    @Nullable
    public Integer serverRevision;

    @Nullable
    public String serverSnapshotJson;

    @Nullable
    public String serverConflictId;

    @NonNull
    @ColumnInfo(defaultValue = "'NONE'")
    public String resolutionStatus;

    @Nullable
    public String resolutionAction;

    @Nullable
    public String resolutionOperationId;

    @Nullable
    public String resolutionPayloadJson;

    @Ignore
    public SyncOutboxEntity(
            @NonNull String operationId,
            @NonNull String clientUserId,
            @NonNull String workspaceId,
            @Nullable String matterId,
            @NonNull String entityType,
            @NonNull String entityId,
            @Nullable String serverEntityId,
            @NonNull String operationType,
            @NonNull String payloadJson,
            int payloadVersion,
            @Nullable Integer baseRevision,
            @Nullable String dependsOnOperationId,
            @Nullable String retryOfOperationId,
            @NonNull String syncStatus,
            long createdAt,
            long updatedAt,
            int retryCount,
            long nextRetryAt,
            @Nullable String lastErrorCode,
            @Nullable String lastErrorMessage
    ) {
        this(
                operationId,
                clientUserId,
                workspaceId,
                matterId,
                entityType,
                entityId,
                serverEntityId,
                operationType,
                payloadJson,
                payloadVersion,
                baseRevision,
                dependsOnOperationId,
                retryOfOperationId,
                syncStatus,
                createdAt,
                updatedAt,
                retryCount,
                nextRetryAt,
                lastErrorCode,
                lastErrorMessage,
                null,
                null,
                null
        );
    }

    @Ignore
    public SyncOutboxEntity(
            @NonNull String operationId,
            @NonNull String clientUserId,
            @NonNull String workspaceId,
            @Nullable String matterId,
            @NonNull String entityType,
            @NonNull String entityId,
            @Nullable String serverEntityId,
            @NonNull String operationType,
            @NonNull String payloadJson,
            int payloadVersion,
            @Nullable Integer baseRevision,
            @Nullable String dependsOnOperationId,
            @Nullable String retryOfOperationId,
            @NonNull String syncStatus,
            long createdAt,
            long updatedAt,
            int retryCount,
            long nextRetryAt,
            @Nullable String lastErrorCode,
            @Nullable String lastErrorMessage,
            @Nullable Integer resultRevision,
            @Nullable Integer serverRevision,
            @Nullable String serverSnapshotJson
    ) {
        this(
                operationId,
                clientUserId,
                workspaceId,
                matterId,
                entityType,
                entityId,
                serverEntityId,
                operationType,
                payloadJson,
                payloadVersion,
                baseRevision,
                dependsOnOperationId,
                retryOfOperationId,
                syncStatus,
                createdAt,
                updatedAt,
                retryCount,
                nextRetryAt,
                lastErrorCode,
                lastErrorMessage,
                resultRevision,
                serverRevision,
                serverSnapshotJson,
                "NONE",
                null,
                null,
                null,
                null
        );
    }

    public SyncOutboxEntity(
            @NonNull String operationId,
            @NonNull String clientUserId,
            @NonNull String workspaceId,
            @Nullable String matterId,
            @NonNull String entityType,
            @NonNull String entityId,
            @Nullable String serverEntityId,
            @NonNull String operationType,
            @NonNull String payloadJson,
            int payloadVersion,
            @Nullable Integer baseRevision,
            @Nullable String dependsOnOperationId,
            @Nullable String retryOfOperationId,
            @NonNull String syncStatus,
            long createdAt,
            long updatedAt,
            int retryCount,
            long nextRetryAt,
            @Nullable String lastErrorCode,
            @Nullable String lastErrorMessage,
            @Nullable Integer resultRevision,
            @Nullable Integer serverRevision,
            @Nullable String serverSnapshotJson,
            @NonNull String resolutionStatus,
            @Nullable String resolutionAction,
            @Nullable String resolutionOperationId,
            @Nullable String resolutionPayloadJson,
            @Nullable String serverConflictId
    ) {
        if (!SyncOutboxStatus.isValid(syncStatus)) {
            throw new IllegalArgumentException("Invalid sync status");
        }
        if (payloadVersion < 1) {
            throw new IllegalArgumentException("Payload version must be positive");
        }
        this.operationId = operationId;
        this.idempotencyKey = operationId;
        this.clientUserId = clientUserId;
        this.workspaceId = workspaceId;
        this.matterId = matterId;
        this.entityType = entityType;
        this.entityId = entityId;
        this.serverEntityId = serverEntityId;
        this.operationType = operationType;
        this.payloadJson = payloadJson;
        this.payloadVersion = payloadVersion;
        this.baseRevision = baseRevision;
        this.dependsOnOperationId = dependsOnOperationId;
        this.retryOfOperationId = retryOfOperationId;
        this.syncStatus = syncStatus;
        this.createdAt = createdAt;
        this.updatedAt = updatedAt;
        this.retryCount = retryCount;
        this.nextRetryAt = nextRetryAt;
        this.lastErrorCode = lastErrorCode;
        this.lastErrorMessage = lastErrorMessage;
        this.resultRevision = resultRevision;
        this.serverRevision = serverRevision;
        this.serverSnapshotJson = serverSnapshotJson;
        this.resolutionStatus = resolutionStatus;
        this.resolutionAction = resolutionAction;
        this.resolutionOperationId = resolutionOperationId;
        this.resolutionPayloadJson = resolutionPayloadJson;
        this.serverConflictId = serverConflictId;
    }
}
