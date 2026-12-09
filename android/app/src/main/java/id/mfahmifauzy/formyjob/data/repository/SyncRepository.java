package id.mfahmifauzy.formyjob.data.repository;

import androidx.lifecycle.LiveData;

import com.google.gson.JsonObject;
import com.google.gson.JsonParser;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;

import id.mfahmifauzy.formyjob.data.local.TuntasDatabase;
import id.mfahmifauzy.formyjob.data.local.entity.CachedUserEntity;
import id.mfahmifauzy.formyjob.data.local.entity.SyncOutboxEntity;
import id.mfahmifauzy.formyjob.data.local.entity.SyncOutboxStatus;
import id.mfahmifauzy.formyjob.data.sync.SyncAccountGate;
import id.mfahmifauzy.formyjob.data.sync.SyncScheduler;

public class SyncRepository {
    private final TuntasDatabase database;
    private final SyncScheduler scheduler;

    public SyncRepository(TuntasDatabase database, SyncScheduler scheduler) {
        this.database = database;
        this.scheduler = scheduler;
    }

    public LiveData<List<SyncOutboxEntity>> observeOutstanding(String clientUserId) {
        return database.syncOutboxDao().observeOutstanding(clientUserId);
    }

    public int retryFailedOperations(String clientUserId) {
        SyncAccountGate.lockSyncRequest();
        try {
            CachedUserEntity currentUser = database.userDao().getNow();
            if (clientUserId == null || currentUser == null
                    || !clientUserId.equals(currentUser.id)) {
                throw new IllegalStateException(
                        "Only the currently authenticated account can retry its operations."
                );
            }
            List<SyncOutboxEntity> failed = database.syncOutboxDao()
                    .getFailed(clientUserId);
            if (failed.isEmpty()) {
                return 0;
            }
            Map<String, String> replacementIds = createReplacementIds(failed);
            List<SyncOutboxEntity> ambiguous = new ArrayList<>();
            List<SyncOutboxEntity> safeToReissue = new ArrayList<>();
            for (SyncOutboxEntity operation : failed) {
                if ("RETRY_LIMIT".equals(operation.lastErrorCode)) {
                    ambiguous.add(operation);
                } else {
                    safeToReissue.add(operation);
                }
            }
            List<SyncOutboxEntity> retries = createRetryOperations(
                    safeToReissue,
                    clientUserId,
                    System.currentTimeMillis(),
                    replacementIds
            );
            database.runInTransaction(() -> {
                long now = System.currentTimeMillis();
                for (SyncOutboxEntity operation : ambiguous) {
                    database.syncOutboxDao().requeueAmbiguousFailure(
                            operation.operationId,
                            clientUserId,
                            now,
                            operation.dependsOnOperationId == null
                                    ? null
                                    : replacementIds.getOrDefault(
                                            operation.dependsOnOperationId,
                                            operation.dependsOnOperationId
                                    )
                    );
                }
                for (SyncOutboxEntity retry : retries) {
                    database.syncOutboxDao().insert(retry);
                }
            });
            scheduler.schedule(clientUserId);
            return ambiguous.size() + retries.size();
        } finally {
            SyncAccountGate.unlockSyncRequest();
        }
    }

    static List<SyncOutboxEntity> createRetryOperations(
            List<SyncOutboxEntity> failed,
            String clientUserId,
            long now
    ) {
        return createRetryOperations(
                failed,
                clientUserId,
                now,
                createReplacementIds(failed)
        );
    }

    static Map<String, String> createReplacementIds(
            List<SyncOutboxEntity> failed
    ) {
        Map<String, String> replacementIds = new HashMap<>();
        for (SyncOutboxEntity operation : failed) {
            replacementIds.put(
                    operation.operationId,
                    "RETRY_LIMIT".equals(operation.lastErrorCode)
                            ? operation.operationId
                            : UUID.randomUUID().toString()
            );
        }
        return replacementIds;
    }

    static List<SyncOutboxEntity> createRetryOperations(
            List<SyncOutboxEntity> failed,
            String clientUserId,
            long now,
            Map<String, String> replacementIds
    ) {
        List<SyncOutboxEntity> retries = new ArrayList<>();
        for (SyncOutboxEntity operation : failed) {
            String operationId = replacementIds.get(operation.operationId);
            if (operationId.equals(operation.operationId)) {
                continue;
            }
            String dependencyId = operation.dependsOnOperationId == null
                    ? null
                    : replacementIds.getOrDefault(
                            operation.dependsOnOperationId,
                            operation.dependsOnOperationId
                    );
            retries.add(new SyncOutboxEntity(
                    operationId,
                    clientUserId,
                    operation.workspaceId,
                    operation.matterId,
                    operation.entityType,
                    operation.entityId,
                    operation.serverEntityId,
                    operation.operationType,
                    withOperationId(operation.payloadJson, operationId),
                    operation.payloadVersion,
                    operation.baseRevision,
                    dependencyId,
                    operation.operationId,
                    SyncOutboxStatus.PENDING,
                    now,
                    now,
                    0,
                    now,
                    null,
                    null
            ));
        }
        return retries;
    }

    private static String withOperationId(String payloadJson, String operationId) {
        try {
            JsonObject payload = JsonParser.parseString(payloadJson).getAsJsonObject();
            if (payload.has("operation_id")) {
                payload.addProperty("operation_id", operationId);
            }
            return payload.toString();
        } catch (IllegalStateException | com.google.gson.JsonParseException exception) {
            throw new IllegalStateException(
                    "Failed operation contains an invalid persisted payload.",
                    exception
            );
        }
    }
}
