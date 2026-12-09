package id.mfahmifauzy.formyjob.data.local;

import android.content.Context;

import androidx.room.Database;
import androidx.room.Room;
import androidx.room.RoomDatabase;
import androidx.room.migration.Migration;
import androidx.sqlite.db.SupportSQLiteDatabase;

import id.mfahmifauzy.formyjob.data.local.dao.UserDao;
import id.mfahmifauzy.formyjob.data.local.dao.WorkspaceDao;
import id.mfahmifauzy.formyjob.data.local.entity.CachedUserEntity;
import id.mfahmifauzy.formyjob.data.local.entity.CachedWorkspaceEntity;
import id.mfahmifauzy.formyjob.data.local.dao.MatterDao;
import id.mfahmifauzy.formyjob.data.local.entity.CachedMatterEntity;
import id.mfahmifauzy.formyjob.data.local.dao.TaskDao;
import id.mfahmifauzy.formyjob.data.local.dao.FollowUpDao;
import id.mfahmifauzy.formyjob.data.local.entity.CachedTaskEntity;
import id.mfahmifauzy.formyjob.data.local.entity.CachedFollowUpEntity;
import id.mfahmifauzy.formyjob.data.local.dao.SyncOutboxDao;
import id.mfahmifauzy.formyjob.data.local.entity.SyncOutboxEntity;

@Database(
        entities = {
                CachedUserEntity.class,
                CachedWorkspaceEntity.class,
                CachedMatterEntity.class,
                CachedTaskEntity.class,
                CachedFollowUpEntity.class,
                SyncOutboxEntity.class
        },
        version = 7,
        exportSchema = true
)
public abstract class TuntasDatabase extends RoomDatabase {
    private static volatile TuntasDatabase instance;

    public abstract UserDao userDao();

    public abstract WorkspaceDao workspaceDao();

    public abstract MatterDao matterDao();

    public abstract TaskDao taskDao();

    public abstract FollowUpDao followUpDao();

    public abstract SyncOutboxDao syncOutboxDao();

    public static final Migration MIGRATION_1_2 = new Migration(1, 2) {
        @Override
        public void migrate(SupportSQLiteDatabase database) {
            database.execSQL(
                    "CREATE TABLE IF NOT EXISTS `cached_matters` (" +
                            "`id` TEXT NOT NULL, " +
                            "`workspaceId` TEXT NOT NULL, " +
                            "`ownerUserId` TEXT NOT NULL, " +
                            "`creatorUserId` TEXT NOT NULL, " +
                            "`personalWorkspaceId` TEXT, " +
                            "`teamWorkspaceId` TEXT, " +
                            "`category` TEXT NOT NULL, " +
                            "`priority` TEXT NOT NULL, " +
                            "`status` TEXT NOT NULL, " +
                            "`title` TEXT NOT NULL, " +
                            "`description` TEXT, " +
                            "`dueAt` TEXT, " +
                            "`revision` INTEGER NOT NULL, " +
                            "`createdAt` TEXT NOT NULL, " +
                            "`updatedAt` TEXT NOT NULL, " +
                            "`deletedAt` TEXT, " +
                            "`deletedBy` TEXT, " +
                            "`totalTasks` INTEGER NOT NULL, " +
                            "`completedTasks` INTEGER NOT NULL, " +
                            "`pendingTasks` INTEGER NOT NULL, " +
                            "`progressPercentage` INTEGER NOT NULL, " +
                            "`synchronizedAt` INTEGER NOT NULL, " +
                            "PRIMARY KEY(`id`))"
            );
            database.execSQL(
                    "CREATE INDEX IF NOT EXISTS `index_cached_matters_workspaceId` " +
                            "ON `cached_matters` (`workspaceId`)"
            );
            database.execSQL(
                    "CREATE INDEX IF NOT EXISTS `index_cached_matters_workspaceId_status` " +
                            "ON `cached_matters` (`workspaceId`, `status`)"
            );
            database.execSQL(
                    "CREATE INDEX IF NOT EXISTS `index_cached_matters_workspaceId_updatedAt` " +
                            "ON `cached_matters` (`workspaceId`, `updatedAt`)"
            );
        }
    };

    public static final Migration MIGRATION_2_3 = new Migration(2, 3) {
        @Override
        public void migrate(SupportSQLiteDatabase database) {
            database.execSQL(
                    "CREATE TABLE IF NOT EXISTS `cached_tasks` (" +
                            "`id` TEXT NOT NULL, " +
                            "`workspaceId` TEXT NOT NULL, " +
                            "`matterId` TEXT NOT NULL, " +
                            "`assigneeUserId` TEXT, " +
                            "`title` TEXT NOT NULL, " +
                            "`description` TEXT, " +
                            "`status` TEXT NOT NULL, " +
                            "`sequenceNumber` INTEGER, " +
                            "`dueAt` TEXT, " +
                            "`revision` INTEGER NOT NULL, " +
                            "`createdAt` TEXT NOT NULL, " +
                            "`updatedAt` TEXT NOT NULL, " +
                            "`deletedAt` TEXT, " +
                            "`deletedBy` TEXT, " +
                            "`synchronizedAt` INTEGER NOT NULL, " +
                            "PRIMARY KEY(`id`))"
            );
            database.execSQL(
                    "CREATE INDEX IF NOT EXISTS `index_cached_tasks_workspaceId` " +
                            "ON `cached_tasks` (`workspaceId`)"
            );
            database.execSQL(
                    "CREATE INDEX IF NOT EXISTS `index_cached_tasks_workspaceId_matterId` " +
                            "ON `cached_tasks` (`workspaceId`, `matterId`)"
            );
            database.execSQL(
                    "CREATE INDEX IF NOT EXISTS `index_cached_tasks_workspaceId_matterId_status` " +
                            "ON `cached_tasks` (`workspaceId`, `matterId`, `status`)"
            );

            database.execSQL(
                    "CREATE TABLE IF NOT EXISTS `cached_follow_ups` (" +
                            "`id` TEXT NOT NULL, " +
                            "`workspaceId` TEXT NOT NULL, " +
                            "`matterId` TEXT NOT NULL, " +
                            "`taskId` TEXT, " +
                            "`ownerUserId` TEXT NOT NULL, " +
                            "`note` TEXT, " +
                            "`status` TEXT NOT NULL, " +
                            "`dueAt` TEXT NOT NULL, " +
                            "`previousDueAt` TEXT, " +
                            "`completedAt` TEXT, " +
                            "`revision` INTEGER NOT NULL, " +
                            "`createdAt` TEXT NOT NULL, " +
                            "`updatedAt` TEXT NOT NULL, " +
                            "`deletedAt` TEXT, " +
                            "`deletedBy` TEXT, " +
                            "`synchronizedAt` INTEGER NOT NULL, " +
                            "PRIMARY KEY(`id`))"
            );
            database.execSQL(
                    "CREATE INDEX IF NOT EXISTS `index_cached_follow_ups_workspaceId` " +
                            "ON `cached_follow_ups` (`workspaceId`)"
            );
            database.execSQL(
                    "CREATE INDEX IF NOT EXISTS `index_cached_follow_ups_workspaceId_matterId` " +
                            "ON `cached_follow_ups` (`workspaceId`, `matterId`)"
            );
            database.execSQL(
                    "CREATE INDEX IF NOT EXISTS `index_cached_follow_ups_workspaceId_matterId_status` " +
                            "ON `cached_follow_ups` (`workspaceId`, `matterId`, `status`)"
            );
            database.execSQL(
                    "CREATE INDEX IF NOT EXISTS `index_cached_follow_ups_workspaceId_matterId_dueAt` " +
                            "ON `cached_follow_ups` (`workspaceId`, `matterId`, `dueAt`)"
            );
        }
    };

    public static final Migration MIGRATION_3_4 = new Migration(3, 4) {
        @Override
        public void migrate(SupportSQLiteDatabase database) {
            database.execSQL(
                    "ALTER TABLE `cached_workspaces` " +
                            "ADD COLUMN `organizationPosition` TEXT"
            );
        }
    };

    public static final Migration MIGRATION_4_5 = new Migration(4, 5) {
        @Override
        public void migrate(SupportSQLiteDatabase database) {
            database.execSQL(
                    "CREATE TABLE IF NOT EXISTS `sync_outbox` (" +
                            "`operationId` TEXT NOT NULL, " +
                            "`idempotencyKey` TEXT NOT NULL, " +
                            "`clientUserId` TEXT NOT NULL, " +
                            "`workspaceId` TEXT NOT NULL, " +
                            "`matterId` TEXT, " +
                            "`entityType` TEXT NOT NULL, " +
                            "`entityId` TEXT NOT NULL, " +
                            "`serverEntityId` TEXT, " +
                            "`operationType` TEXT NOT NULL, " +
                            "`payloadJson` TEXT NOT NULL, " +
                            "`payloadVersion` INTEGER NOT NULL, " +
                            "`baseRevision` INTEGER, " +
                            "`dependsOnOperationId` TEXT, " +
                            "`retryOfOperationId` TEXT, " +
                            "`syncStatus` TEXT NOT NULL, " +
                            "`createdAt` INTEGER NOT NULL, " +
                            "`updatedAt` INTEGER NOT NULL, " +
                            "`retryCount` INTEGER NOT NULL, " +
                            "`nextRetryAt` INTEGER NOT NULL, " +
                            "`lastErrorCode` TEXT, " +
                            "`lastErrorMessage` TEXT, " +
                            "PRIMARY KEY(`operationId`))"
            );
            database.execSQL(
                    "CREATE UNIQUE INDEX IF NOT EXISTS " +
                            "`index_sync_outbox_idempotencyKey` " +
                            "ON `sync_outbox` (`idempotencyKey`)"
            );
            database.execSQL(
                    "CREATE INDEX IF NOT EXISTS " +
                            "`index_sync_outbox_clientUserId_workspaceId_syncStatus_createdAt` " +
                            "ON `sync_outbox` " +
                            "(`clientUserId`, `workspaceId`, `syncStatus`, `createdAt`)"
            );
            database.execSQL(
                    "CREATE INDEX IF NOT EXISTS " +
                            "`index_sync_outbox_entityType_entityId_createdAt` " +
                            "ON `sync_outbox` (`entityType`, `entityId`, `createdAt`)"
            );
            database.execSQL(
                    "CREATE INDEX IF NOT EXISTS " +
                            "`index_sync_outbox_dependsOnOperationId` " +
                            "ON `sync_outbox` (`dependsOnOperationId`)"
            );
            database.execSQL(
                    "CREATE INDEX IF NOT EXISTS " +
                            "`index_sync_outbox_retryOfOperationId` " +
                            "ON `sync_outbox` (`retryOfOperationId`)"
            );
            database.execSQL(
                    "CREATE INDEX IF NOT EXISTS " +
                            "`index_sync_outbox_syncStatus_nextRetryAt_createdAt` " +
                            "ON `sync_outbox` (`syncStatus`, `nextRetryAt`, `createdAt`)"
            );
        }
    };

    public static final Migration MIGRATION_5_6 = new Migration(5, 6) {
        @Override
        public void migrate(SupportSQLiteDatabase database) {
            database.execSQL(
                    "ALTER TABLE `sync_outbox` ADD COLUMN `resultRevision` INTEGER"
            );
            database.execSQL(
                    "ALTER TABLE `sync_outbox` ADD COLUMN `serverRevision` INTEGER"
            );
            database.execSQL(
                    "ALTER TABLE `sync_outbox` ADD COLUMN `serverSnapshotJson` TEXT"
            );
        }
    };

    public static final Migration MIGRATION_6_7 = new Migration(6, 7) {
        @Override
        public void migrate(SupportSQLiteDatabase database) {
            database.execSQL(
                    "ALTER TABLE `sync_outbox` ADD COLUMN `resolutionStatus` " +
                            "TEXT NOT NULL DEFAULT 'NONE'"
            );
            database.execSQL(
                    "ALTER TABLE `sync_outbox` ADD COLUMN `resolutionAction` TEXT"
            );
            database.execSQL(
                    "ALTER TABLE `sync_outbox` ADD COLUMN `resolutionOperationId` TEXT"
            );
            database.execSQL(
                    "ALTER TABLE `sync_outbox` ADD COLUMN `resolutionPayloadJson` TEXT"
            );
            database.execSQL(
                    "ALTER TABLE `sync_outbox` ADD COLUMN `serverConflictId` TEXT"
            );
        }
    };

    public static TuntasDatabase getInstance(Context context) {
        if (instance == null) {
            synchronized (TuntasDatabase.class) {
                if (instance == null) {
                    // Production database must NEVER use destructive fallback migrations
                    // to prevent user data loss when a migration route is missing.
                    instance = Room.databaseBuilder(
                                    context.getApplicationContext(),
                                    TuntasDatabase.class,
                                    "tuntas_local_cache"
                            )
                            .addMigrations(
                                    MIGRATION_1_2,
                                    MIGRATION_2_3,
                                    MIGRATION_3_4,
                                    MIGRATION_4_5,
                                    MIGRATION_5_6,
                                    MIGRATION_6_7
                            )
                            .build();
                }
            }
        }
        return instance;
    }
}
