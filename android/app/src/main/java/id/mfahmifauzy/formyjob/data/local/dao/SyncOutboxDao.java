package id.mfahmifauzy.formyjob.data.local.dao;

import androidx.lifecycle.LiveData;
import androidx.room.Dao;
import androidx.room.Insert;
import androidx.room.OnConflictStrategy;
import androidx.room.Query;

import java.util.List;

import id.mfahmifauzy.formyjob.data.local.entity.SyncOutboxEntity;

@Dao
public interface SyncOutboxDao {
    @Insert(onConflict = OnConflictStrategy.ABORT)
    long insert(SyncOutboxEntity operation);

    @Query("SELECT * FROM sync_outbox " +
            "WHERE operationId = :operationId AND clientUserId = :clientUserId LIMIT 1")
    SyncOutboxEntity get(String operationId, String clientUserId);

    @Query("SELECT * FROM sync_outbox " +
            "WHERE clientUserId = :clientUserId " +
            "AND syncStatus != 'SYNCED' " +
            "AND NOT (syncStatus = 'CONFLICT' AND resolutionStatus = 'RESOLVED') " +
            "ORDER BY createdAt ASC, operationId ASC")
    List<SyncOutboxEntity> getOutstanding(String clientUserId);

    @Query("SELECT * FROM sync_outbox WHERE clientUserId = :clientUserId " +
            "AND syncStatus = 'CONFLICT' AND resolutionStatus != 'RESOLVED' " +
            "ORDER BY createdAt DESC, operationId ASC")
    List<SyncOutboxEntity> getUnresolvedConflicts(String clientUserId);

    @Query("SELECT * FROM sync_outbox WHERE clientUserId = :clientUserId " +
            "AND syncStatus = 'CONFLICT' AND resolutionStatus != 'RESOLVED' " +
            "ORDER BY createdAt DESC, operationId ASC")
    LiveData<List<SyncOutboxEntity>> observeUnresolvedConflicts(String clientUserId);

    @Query("SELECT * FROM sync_outbox WHERE clientUserId = :clientUserId " +
            "AND syncStatus = 'FAILED' ORDER BY createdAt ASC, operationId ASC")
    List<SyncOutboxEntity> getFailed(String clientUserId);

    @Query("SELECT * FROM sync_outbox " +
            "WHERE clientUserId = :clientUserId " +
            "AND syncStatus IN ('PENDING', 'RETRY') AND nextRetryAt <= :now " +
            "AND (dependsOnOperationId IS NULL OR EXISTS (" +
            "SELECT 1 FROM sync_outbox dependency " +
            "WHERE dependency.operationId = sync_outbox.dependsOnOperationId " +
            "AND dependency.clientUserId = :clientUserId " +
            "AND dependency.syncStatus = 'SYNCED')) " +
            "ORDER BY createdAt ASC, operationId ASC LIMIT 1")
    SyncOutboxEntity getNextReady(String clientUserId, long now);

    @Query("SELECT * FROM sync_outbox " +
            "WHERE clientUserId = :clientUserId AND workspaceId = :workspaceId " +
            "AND syncStatus != 'SYNCED' " +
            "AND NOT (syncStatus = 'CONFLICT' AND resolutionStatus = 'RESOLVED') " +
            "ORDER BY createdAt ASC, operationId ASC")
    List<SyncOutboxEntity> getOutstandingForAccountAndWorkspace(
            String clientUserId,
            String workspaceId
    );

    @Query("SELECT * FROM sync_outbox " +
            "WHERE clientUserId = :clientUserId AND syncStatus != 'SYNCED' " +
            "AND NOT (syncStatus = 'CONFLICT' AND resolutionStatus = 'RESOLVED') " +
            "ORDER BY createdAt ASC, operationId ASC")
    LiveData<List<SyncOutboxEntity>> observeOutstanding(String clientUserId);

    @Query("SELECT COUNT(*) FROM sync_outbox " +
            "WHERE clientUserId = :clientUserId AND syncStatus != 'SYNCED' " +
            "AND NOT (syncStatus = 'CONFLICT' AND resolutionStatus = 'RESOLVED')")
    LiveData<Integer> observeOutstandingCount(String clientUserId);

    @Query("SELECT * FROM sync_outbox WHERE clientUserId = :clientUserId " +
            "AND entityType = :entityType AND entityId = :entityId " +
            "AND NOT (syncStatus = 'CONFLICT' AND resolutionStatus = 'RESOLVED') " +
            "ORDER BY createdAt DESC, operationId DESC LIMIT 1")
    SyncOutboxEntity getLatestForEntity(
            String clientUserId,
            String entityType,
            String entityId
    );

    @Query("SELECT * FROM sync_outbox WHERE clientUserId = :clientUserId " +
            "AND entityType = :entityType AND entityId = :entityId " +
            "AND syncStatus = 'SYNCED' AND serverEntityId IS NOT NULL " +
            "ORDER BY createdAt DESC, operationId DESC LIMIT 1")
    SyncOutboxEntity getServerIdMapping(
            String clientUserId,
            String entityType,
            String entityId
    );

    @Query("SELECT * FROM sync_outbox WHERE clientUserId = :clientUserId " +
            "AND entityType = :entityType AND serverEntityId = :serverEntityId " +
            "AND syncStatus = 'SYNCED' " +
            "ORDER BY createdAt DESC, operationId DESC LIMIT 1")
    SyncOutboxEntity getLocalIdMapping(
            String clientUserId,
            String entityType,
            String serverEntityId
    );

    @Query("SELECT EXISTS(SELECT 1 FROM sync_outbox " +
            "WHERE clientUserId = :clientUserId AND entityType = :entityType " +
            "AND entityId = :entityId AND operationId != :operationId " +
            "AND (createdAt > :createdAt OR " +
            "(createdAt = :createdAt AND operationId > :operationId)) " +
            "AND syncStatus != 'SYNCED' " +
            "AND NOT (syncStatus = 'CONFLICT' AND resolutionStatus = 'RESOLVED'))")
    boolean hasLaterOutstandingForEntity(
            String clientUserId,
            String entityType,
            String entityId,
            String operationId,
            long createdAt
    );

    @Query("UPDATE sync_outbox SET syncStatus = 'PENDING', updatedAt = :updatedAt " +
            "WHERE clientUserId = :clientUserId AND syncStatus = 'PROCESSING' " +
            "AND updatedAt < :staleBefore")
    int recoverProcessing(
            String clientUserId,
            long staleBefore,
            long updatedAt
    );

    @Query("SELECT MIN(updatedAt) FROM sync_outbox " +
            "WHERE clientUserId = :clientUserId AND syncStatus = 'PROCESSING'")
    Long getEarliestProcessingUpdatedAt(String clientUserId);

    @Query("UPDATE sync_outbox SET payloadJson = :payloadJson, baseRevision = :baseRevision, " +
            "updatedAt = :updatedAt WHERE operationId = :operationId " +
            "AND clientUserId = :clientUserId AND syncStatus = 'PROCESSING'")
    int updateResolvedRequest(
            String operationId,
            String clientUserId,
            String payloadJson,
            Integer baseRevision,
            long updatedAt
    );

    @Query("UPDATE sync_outbox SET syncStatus = 'PROCESSING', updatedAt = :updatedAt " +
            "WHERE operationId = :operationId AND clientUserId = :clientUserId " +
            "AND syncStatus IN ('PENDING', 'RETRY')")
    int markProcessing(String operationId, String clientUserId, long updatedAt);

    @Query("UPDATE sync_outbox SET syncStatus = 'CONFLICT', updatedAt = :updatedAt, " +
            "lastErrorCode = :errorCode, lastErrorMessage = :errorMessage, " +
            "serverRevision = :serverRevision, serverSnapshotJson = :serverSnapshotJson, " +
            "serverConflictId = :serverConflictId " +
            "WHERE operationId = :operationId AND clientUserId = :clientUserId " +
            "AND syncStatus IN ('PENDING', 'PROCESSING', 'RETRY')")
    int markConflict(
            String operationId,
            String clientUserId,
            long updatedAt,
            String errorCode,
            String errorMessage,
            String serverConflictId,
            Integer serverRevision,
            String serverSnapshotJson
    );

    @Query("UPDATE sync_outbox SET syncStatus = 'FAILED', updatedAt = :updatedAt, " +
            "lastErrorCode = :errorCode, lastErrorMessage = :errorMessage " +
            "WHERE operationId = :operationId AND clientUserId = :clientUserId " +
            "AND syncStatus IN ('PENDING', 'PROCESSING', 'RETRY')")
    int markFailed(
            String operationId,
            String clientUserId,
            long updatedAt,
            String errorCode,
            String errorMessage
    );

    @Query("UPDATE sync_outbox SET syncStatus = 'PENDING', retryCount = 0, " +
            "nextRetryAt = :updatedAt, updatedAt = :updatedAt, " +
            "lastErrorCode = NULL, lastErrorMessage = NULL, " +
            "dependsOnOperationId = :dependsOnOperationId " +
            "WHERE operationId = :operationId AND clientUserId = :clientUserId " +
            "AND syncStatus = 'FAILED' AND lastErrorCode = 'RETRY_LIMIT'")
    int requeueAmbiguousFailure(
            String operationId,
            String clientUserId,
            long updatedAt,
            String dependsOnOperationId
    );

    @Query("UPDATE sync_outbox SET syncStatus = 'BLOCKED_AUTH', updatedAt = :updatedAt, " +
            "lastErrorCode = :errorCode, lastErrorMessage = :errorMessage " +
            "WHERE clientUserId = :clientUserId AND syncStatus IN ('PENDING', 'PROCESSING', 'RETRY')")
    int blockForAuthentication(
            String clientUserId,
            long updatedAt,
            String errorCode,
            String errorMessage
    );

    @Query("UPDATE sync_outbox SET syncStatus = 'PENDING', updatedAt = :updatedAt, " +
            "nextRetryAt = :updatedAt, lastErrorCode = NULL, lastErrorMessage = NULL " +
            "WHERE clientUserId = :clientUserId AND syncStatus = 'BLOCKED_AUTH'")
    int unblockAfterAuthentication(String clientUserId, long updatedAt);

    @Query("UPDATE sync_outbox SET syncStatus = 'RETRY', retryCount = retryCount + 1, " +
            "nextRetryAt = :nextRetryAt, updatedAt = :updatedAt, " +
            "lastErrorCode = :errorCode, lastErrorMessage = :errorMessage " +
            "WHERE operationId = :operationId AND clientUserId = :clientUserId")
    int scheduleRetry(
            String operationId,
            String clientUserId,
            long nextRetryAt,
            long updatedAt,
            String errorCode,
            String errorMessage
    );

    @Query("DELETE FROM sync_outbox WHERE operationId = :operationId " +
            "AND clientUserId = :clientUserId AND syncStatus = 'SYNCED' " +
            "AND NOT EXISTS (SELECT 1 FROM sync_outbox dependent " +
            "WHERE dependent.dependsOnOperationId = :operationId)")
    int deleteAcknowledged(String operationId, String clientUserId);

    @Query("UPDATE sync_outbox SET syncStatus = 'SYNCED', serverEntityId = :serverEntityId, " +
            "resultRevision = :resultRevision, updatedAt = :updatedAt, " +
            "lastErrorCode = NULL, lastErrorMessage = NULL " +
            "WHERE operationId = :operationId AND clientUserId = :clientUserId")
    int acknowledge(
            String operationId,
            String clientUserId,
            String serverEntityId,
            int resultRevision,
            long updatedAt
    );

    @Query("UPDATE sync_outbox SET resolutionStatus = 'PROCESSING', " +
            "resolutionAction = :action, resolutionOperationId = :resolutionOperationId, " +
            "resolutionPayloadJson = :payloadJson, updatedAt = :updatedAt " +
            "WHERE operationId = :operationId AND clientUserId = :clientUserId " +
            "AND syncStatus = 'CONFLICT' " +
            "AND (resolutionStatus IN ('NONE', 'PENDING') OR " +
            "(resolutionStatus = 'PROCESSING' AND resolutionAction = :action " +
            "AND resolutionOperationId IS :resolutionOperationId " +
            "AND resolutionPayloadJson = :payloadJson))")
    int prepareConflictResolution(
            String operationId,
            String clientUserId,
            String action,
            String resolutionOperationId,
            String payloadJson,
            long updatedAt
    );

    @Query("UPDATE sync_outbox SET resolutionStatus = 'PENDING', updatedAt = :updatedAt " +
            "WHERE operationId = :operationId AND clientUserId = :clientUserId " +
            "AND resolutionStatus = 'PROCESSING' " +
            "AND resolutionOperationId IS :resolutionOperationId")
    int retryConflictResolution(
            String operationId,
            String clientUserId,
            String resolutionOperationId,
            long updatedAt
    );

    @Query("UPDATE sync_outbox SET resolutionStatus = 'RESOLVED', " +
            "serverRevision = :serverRevision, serverSnapshotJson = :serverSnapshotJson, " +
            "updatedAt = :updatedAt " +
            "WHERE operationId = :operationId AND clientUserId = :clientUserId " +
            "AND syncStatus = 'CONFLICT' AND resolutionStatus = 'PROCESSING' " +
            "AND resolutionOperationId IS :resolutionOperationId")
    int resolveConflict(
            String operationId,
            String clientUserId,
            String resolutionOperationId,
            Integer serverRevision,
            String serverSnapshotJson,
            long updatedAt
    );

    @Query("UPDATE sync_outbox SET resolutionStatus = 'NONE', resolutionAction = NULL, " +
            "resolutionOperationId = NULL, resolutionPayloadJson = NULL, updatedAt = :updatedAt " +
            "WHERE operationId = :operationId AND clientUserId = :clientUserId " +
            "AND resolutionStatus = 'PROCESSING' " +
            "AND resolutionOperationId IS :resolutionOperationId")
    int resetConflictResolution(
            String operationId,
            String clientUserId,
            String resolutionOperationId,
            long updatedAt
    );

    @Query("UPDATE sync_outbox SET serverConflictId = :conflictId, updatedAt = :updatedAt " +
            "WHERE operationId = :operationId AND clientUserId = :clientUserId " +
            "AND syncStatus = 'CONFLICT'")
    int storeServerConflictId(
            String operationId,
            String clientUserId,
            String conflictId,
            long updatedAt
    );
}
