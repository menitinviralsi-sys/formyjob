package id.mfahmifauzy.formyjob.data.sync;

import id.mfahmifauzy.formyjob.core.common.AppError;
import id.mfahmifauzy.formyjob.data.local.TuntasDatabase;
import id.mfahmifauzy.formyjob.data.local.entity.CachedUserEntity;
import id.mfahmifauzy.formyjob.data.local.entity.SyncOutboxEntity;
import id.mfahmifauzy.formyjob.data.local.entity.SyncOutboxStatus;

public final class SyncMutationQueue {
    public static final int PAYLOAD_VERSION = 1;

    private final TuntasDatabase database;
    private final SyncScheduler scheduler;

    public SyncMutationQueue(TuntasDatabase database, SyncScheduler scheduler) {
        this.database = database;
        this.scheduler = scheduler;
    }

    public String requireCurrentUserId() throws AppError {
        CachedUserEntity user = database.userDao().getNow();
        if (user == null || user.id == null || user.id.trim().isEmpty()) {
            throw new AppError(
                    AppError.Kind.UNAUTHORIZED,
                    "Masuk kembali sebelum menyimpan perubahan untuk sinkronisasi."
            );
        }
        return user.id;
    }

    public SyncOutboxEntity createOperation(
            String operationId,
            String clientUserId,
            String workspaceId,
            String matterId,
            String entityType,
            String entityId,
            String operationType,
            String payloadJson,
            Integer baseRevision,
            String dependsOnOperationId,
            long now
    ) {
        return new SyncOutboxEntity(
                operationId,
                clientUserId,
                workspaceId,
                matterId,
                entityType,
                entityId,
                null,
                operationType,
                payloadJson,
                PAYLOAD_VERSION,
                baseRevision,
                dependsOnOperationId,
                null,
                SyncOutboxStatus.PENDING,
                now,
                now,
                0,
                now,
                null,
                null
        );
    }

    public String dependencyForEntity(
            String clientUserId,
            String entityType,
            String entityId
    ) throws AppError {
        SyncOutboxEntity latest = database.syncOutboxDao()
                .getLatestForEntity(clientUserId, entityType, entityId);
        return dependencyOrReject(latest);
    }

    public String dependencyForParent(
            String clientUserId,
            String entityType,
            String localEntityId
    ) throws AppError {
        SyncOutboxEntity latest = database.syncOutboxDao()
                .getLatestForEntity(clientUserId, entityType, localEntityId);
        return dependencyOrReject(latest);
    }

    public void schedule(String clientUserId) {
        scheduler.schedule(clientUserId);
    }

    private String dependencyOrReject(SyncOutboxEntity latest) throws AppError {
        if (latest == null || SyncOutboxStatus.SYNCED.equals(latest.syncStatus)) {
            return null;
        }
        if (SyncOutboxStatus.FAILED.equals(latest.syncStatus)
                || SyncOutboxStatus.CONFLICT.equals(latest.syncStatus)
                || SyncOutboxStatus.BLOCKED_AUTH.equals(latest.syncStatus)) {
            throw new AppError(
                    SyncOutboxStatus.CONFLICT.equals(latest.syncStatus)
                            ? AppError.Kind.CONFLICT
                            : AppError.Kind.SERVER,
                    "Perubahan sebelumnya untuk data ini perlu diselesaikan sebelum perubahan baru."
            );
        }
        return latest.operationId;
    }
}
