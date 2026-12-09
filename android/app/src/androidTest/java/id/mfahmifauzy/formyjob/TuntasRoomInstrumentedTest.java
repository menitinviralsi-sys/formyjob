package id.mfahmifauzy.formyjob;

import android.content.Context;

import androidx.room.Room;
import androidx.test.core.app.ApplicationProvider;
import androidx.test.ext.junit.runners.AndroidJUnit4;

import android.database.sqlite.SQLiteConstraintException;

import org.junit.After;
import org.junit.Before;
import org.junit.Test;
import org.junit.runner.RunWith;

import java.util.Arrays;

import id.mfahmifauzy.formyjob.data.local.TuntasDatabase;
import id.mfahmifauzy.formyjob.data.local.entity.CachedUserEntity;
import id.mfahmifauzy.formyjob.data.local.entity.CachedWorkspaceEntity;
import id.mfahmifauzy.formyjob.data.local.entity.SyncOutboxEntity;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.fail;
import static org.junit.Assert.assertNotNull;
import static org.junit.Assert.assertNull;
import static org.junit.Assert.assertTrue;

@RunWith(AndroidJUnit4.class)
public class TuntasRoomInstrumentedTest {
    private TuntasDatabase database;

    @Before
    public void setUp() {
        Context context = ApplicationProvider.getApplicationContext();
        database = Room.inMemoryDatabaseBuilder(context, TuntasDatabase.class)
                .allowMainThreadQueries()
                .build();
    }

    @After
    public void tearDown() {
        database.close();
    }

    @Test
    public void insertAndReplaceWorkspaceCacheTransactionally() {
        CachedWorkspaceEntity personal = new CachedWorkspaceEntity(
                "11111111-1111-1111-1111-111111111111",
                "Personal",
                "PERSONAL",
                "ACTIVE",
                "OWNER",
                true,
                1,
                100L
        );
        CachedWorkspaceEntity team = new CachedWorkspaceEntity(
                "22222222-2222-2222-2222-222222222222",
                "Tim",
                "TEAM",
                "ACTIVE",
                "MEMBER",
                "SPV",
                true,
                1,
                100L
        );
        database.runInTransaction(() -> {
            database.workspaceDao().clear();
            database.workspaceDao().upsertAll(Arrays.asList(personal, team));
        });
        assertEquals(2, database.workspaceDao().getAllNow().size());
        assertNotNull(database.workspaceDao().getByIdNow(personal.id));
        assertEquals(
                "SPV",
                database.workspaceDao().getByIdNow(team.id).organizationPosition
        );
    }

    @Test
    public void clearUserCacheRemovesUser() {
        CachedUserEntity user = new CachedUserEntity(
                "11111111-1111-1111-1111-111111111111",
                "user@example.com",
                "MEMBER",
                "ACTIVE",
                null,
                100L
        );
        database.userDao().upsert(user);
        assertNotNull(database.userDao().getNow());
        database.userDao().clear();
        assertNull(database.userDao().getNow());
    }

    @Test
    public void matterCacheIsIsolatedByWorkspace() {
        String w1 = "11111111-1111-1111-1111-111111111111";
        String w2 = "22222222-2222-2222-2222-222222222222";
        String u1 = "33333333-3333-3333-3333-333333333333";

        id.mfahmifauzy.formyjob.data.local.entity.CachedMatterEntity m1 =
                new id.mfahmifauzy.formyjob.data.local.entity.CachedMatterEntity(
                        "m1", w1, u1, u1, w1, null, "LEGAL", "HIGH", "OPEN", "Matter W1",
                        "Deskripsi", null, 1, "2026-11-30T10:00:00Z", "2026-11-30T10:00:00Z",
                        null, null, 0, 0, 0, 0, 1000L
                );
        id.mfahmifauzy.formyjob.data.local.entity.CachedMatterEntity m2 =
                new id.mfahmifauzy.formyjob.data.local.entity.CachedMatterEntity(
                        "m2", w2, u1, u1, null, w2, "CIVIL", "MEDIUM", "OPEN", "Matter W2",
                        "Deskripsi", null, 1, "2026-11-30T10:00:00Z", "2026-11-30T10:00:00Z",
                        null, null, 0, 0, 0, 0, 1000L
                );

        database.matterDao().upsert(m1);
        database.matterDao().upsert(m2);

        // Verify isolation in queries
        assertEquals(1, database.matterDao().getByWorkspaceNow(w1).size());
        assertEquals("Matter W1", database.matterDao().getByWorkspaceNow(w1).get(0).title);

        assertEquals(1, database.matterDao().getByWorkspaceNow(w2).size());
        assertEquals("Matter W2", database.matterDao().getByWorkspaceNow(w2).get(0).title);

        // Cross workspace detail query returns null
        assertNull(database.matterDao().getByWorkspaceAndIdNow(w1, "m2"));
        assertNotNull(database.matterDao().getByWorkspaceAndIdNow(w1, "m1"));

        // Clear W1 does not affect W2
        database.matterDao().clearWorkspace(w1);
        assertEquals(0, database.matterDao().getByWorkspaceNow(w1).size());
        assertEquals(1, database.matterDao().getByWorkspaceNow(w2).size());
    }

    @Test
    public void outboxQueriesAreIsolatedByAccountAndWorkspace() {
        database.syncOutboxDao().insert(outbox(
                "op-1", "user-1", "workspace-1", "matter-1", 100L
        ));
        database.syncOutboxDao().insert(outbox(
                "op-2", "user-1", "workspace-2", "matter-2", 101L
        ));
        database.syncOutboxDao().insert(outbox(
                "op-3", "user-2", "workspace-1", "matter-3", 102L
        ));

        assertEquals(
                1,
                database.syncOutboxDao()
                        .getOutstandingForAccountAndWorkspace("user-1", "workspace-1")
                        .size()
        );
        assertEquals(2, database.syncOutboxDao().getOutstanding("user-1").size());
        assertEquals(1, database.syncOutboxDao().getOutstanding("user-2").size());
    }

    @Test
    public void outboxRejectsDuplicateOperationAndIdempotencyKeys() {
        database.syncOutboxDao().insert(outbox(
                "op-1", "user-1", "workspace-1", "matter-1", 100L
        ));
        try {
            database.syncOutboxDao().insert(new SyncOutboxEntity(
                    "op-1",
                    "user-1",
                    "workspace-1",
                    "matter-1",
                    "matter",
                    "matter-1",
                    null,
                    "UPDATE",
                    "{}",
                    1,
                    1,
                    null,
                    null,
                    "PENDING",
                    101L,
                    101L,
                    0,
                    0L,
                    null,
                    null
            ));
            fail("Duplicate idempotency key must be rejected");
        } catch (SQLiteConstraintException expected) {
            assertEquals(1, database.syncOutboxDao().getOutstanding("user-1").size());
        }
    }

    @Test
    public void outboxInsertRollsBackWithLocalTransaction() {
        try {
            database.runInTransaction(() -> {
                database.syncOutboxDao().insert(outbox(
                        "op-rollback", "user-1", "workspace-1", "matter-1", 100L
                ));
                throw new IllegalStateException("rollback");
            });
            fail("Transaction should have failed");
        } catch (IllegalStateException expected) {
            assertEquals(0, database.syncOutboxDao().getOutstanding("user-1").size());
        }
    }

    @Test
    public void outboxDependencyMustBeAcknowledgedBeforeOperationIsReady() {
        SyncOutboxEntity parent = outbox(
                "op-parent", "user-1", "workspace-1", "matter-1", 100L
        );
        SyncOutboxEntity child = new SyncOutboxEntity(
                "op-child",
                "user-1",
                "workspace-1",
                "matter-1",
                "task",
                "task-1",
                null,
                "CREATE",
                "{\"title\":\"offline task\"}",
                1,
                null,
                parent.operationId,
                null,
                "PENDING",
                101L,
                101L,
                0,
                0L,
                null,
                null
        );
        database.syncOutboxDao().insert(parent);
        database.syncOutboxDao().insert(child);

        assertEquals(
                parent.operationId,
                database.syncOutboxDao().getNextReady("user-1", 200L).operationId
        );
        database.syncOutboxDao().markProcessing(parent.operationId, "user-1", 201L);
        database.syncOutboxDao().acknowledge(
                parent.operationId,
                "user-1",
                "server-matter-1",
                1,
                202L
        );
        assertEquals(
                child.operationId,
                database.syncOutboxDao().getNextReady("user-1", 300L).operationId
        );
    }

    @Test
    public void retryIncrementsCounterAndDeletionRequiresAcknowledgement() {
        SyncOutboxEntity operation = outbox(
                "op-retry", "user-1", "workspace-1", "matter-1", 100L
        );
        database.syncOutboxDao().insert(operation);
        assertEquals(
                0,
                database.syncOutboxDao().deleteAcknowledged(
                        operation.operationId,
                        operation.clientUserId
                )
        );
        database.syncOutboxDao().scheduleRetry(
                operation.operationId,
                operation.clientUserId,
                500L,
                200L,
                "NETWORK",
                "Koneksi tidak tersedia."
        );
        SyncOutboxEntity retried = database.syncOutboxDao()
                .get(operation.operationId, operation.clientUserId);
        assertEquals(1, retried.retryCount);
        assertEquals("RETRY", retried.syncStatus);
        database.syncOutboxDao().acknowledge(
                operation.operationId,
                operation.clientUserId,
                "server-matter-1",
                1,
                600L
        );
        assertEquals(
                1,
                database.syncOutboxDao().deleteAcknowledged(
                        operation.operationId,
                        operation.clientUserId
                )
        );
    }

    @Test
    public void concurrentClaimAllowsOnlyOneWorkerToProcessOperation() {
        SyncOutboxEntity operation = outbox(
                "op-concurrent", "user-1", "workspace-1", "matter-1", 100L
        );
        database.syncOutboxDao().insert(operation);

        assertEquals(
                1,
                database.syncOutboxDao().markProcessing(
                        operation.operationId, operation.clientUserId, 200L
                )
        );
        assertEquals(
                0,
                database.syncOutboxDao().markProcessing(
                        operation.operationId, operation.clientUserId, 201L
                )
        );
    }

    @Test
    public void processingRecoveryOnlyRequeuesExpiredLeases() {
        SyncOutboxEntity active = outbox(
                "op-active", "user-1", "workspace-1", "matter-1", 100L
        );
        SyncOutboxEntity stale = outbox(
                "op-stale", "user-1", "workspace-1", "matter-1", 101L
        );
        database.syncOutboxDao().insert(active);
        database.syncOutboxDao().insert(stale);
        database.syncOutboxDao().markProcessing(
                active.operationId, active.clientUserId, 900L
        );
        database.syncOutboxDao().markProcessing(
                stale.operationId, stale.clientUserId, 100L
        );

        assertEquals(
                1,
                database.syncOutboxDao().recoverProcessing(
                        "user-1",
                        500L,
                        1000L
                )
        );
        assertEquals(
                "PROCESSING",
                database.syncOutboxDao().get(active.operationId, "user-1").syncStatus
        );
        assertEquals(
                "PENDING",
                database.syncOutboxDao().get(stale.operationId, "user-1").syncStatus
        );
    }

    @Test
    public void authenticationRecoveryOnlyUnblocksTheMatchingAccount() {
        database.syncOutboxDao().insert(outbox(
                "op-user-1", "user-1", "workspace-1", "matter-1", 100L
        ));
        database.syncOutboxDao().insert(outbox(
                "op-user-2", "user-2", "workspace-2", "matter-2", 101L
        ));

        database.syncOutboxDao().blockForAuthentication(
                "user-1", 200L, "AUTHENTICATION_REQUIRED", "Sign in again."
        );
        assertEquals(
                "BLOCKED_AUTH",
                database.syncOutboxDao().get("op-user-1", "user-1").syncStatus
        );
        assertEquals(
                "PENDING",
                database.syncOutboxDao().get("op-user-2", "user-2").syncStatus
        );

        database.syncOutboxDao().unblockAfterAuthentication("user-2", 300L);
        assertEquals(
                "BLOCKED_AUTH",
                database.syncOutboxDao().get("op-user-1", "user-1").syncStatus
        );
        database.syncOutboxDao().unblockAfterAuthentication("user-1", 400L);
        assertEquals(
                "PENDING",
                database.syncOutboxDao().get("op-user-1", "user-1").syncStatus
        );
    }

    @Test
    public void conflictRetainsLocalPayloadAndServerSnapshot() {
        SyncOutboxEntity operation = outbox(
                "op-conflict", "user-1", "workspace-1", "matter-1", 100L
        );
        database.syncOutboxDao().insert(operation);
        database.syncOutboxDao().markProcessing(
                operation.operationId, operation.clientUserId, 200L
        );

        database.syncOutboxDao().markConflict(
                operation.operationId,
                operation.clientUserId,
                300L,
                "REVISION_CONFLICT",
                "Server revision 3 conflicts with base revision 1.",
                "conflict-1",
                3,
                "{\"revision\":3,\"title\":\"server value\"}"
        );

        SyncOutboxEntity retained = database.syncOutboxDao()
                .get(operation.operationId, operation.clientUserId);
        assertEquals("CONFLICT", retained.syncStatus);
        assertEquals(operation.payloadJson, retained.payloadJson);
        assertEquals(Integer.valueOf(3), retained.serverRevision);
        assertEquals(
                "{\"revision\":3,\"title\":\"server value\"}",
                retained.serverSnapshotJson
        );
    }

    @Test
    public void conflictResolutionIntentSurvivesAndRemainsAccountScoped() {
        SyncOutboxEntity ownerConflict = outbox(
                "owner-conflict", "user-1", "workspace-1", "matter-1", 100L
        );
        SyncOutboxEntity otherAccount = outbox(
                "other-account", "user-2", "workspace-2", "matter-2", 101L
        );
        database.syncOutboxDao().insert(ownerConflict);
        database.syncOutboxDao().insert(otherAccount);
        database.syncOutboxDao().markConflict(
                ownerConflict.operationId, ownerConflict.clientUserId, 200L,
                "REVISION_CONFLICT", "Conflict", "conflict-1", 3,
                "{\"revision\":3}"
        );
        database.syncOutboxDao().markConflict(
                otherAccount.operationId, otherAccount.clientUserId, 200L,
                "REVISION_CONFLICT", "Conflict", "conflict-2", 4,
                "{\"revision\":4}"
        );

        String resolutionId = "new-resolution-operation";
        String payload = "{\"action\":\"REAPPLY_LOCAL\","
                + "\"expected_server_revision\":3,"
                + "\"resolution_operation_id\":\"" + resolutionId + "\"}";
        assertEquals(1, database.syncOutboxDao().prepareConflictResolution(
                ownerConflict.operationId,
                ownerConflict.clientUserId,
                "REAPPLY_LOCAL",
                resolutionId,
                payload,
                300L
        ));
        SyncOutboxEntity pending = database.syncOutboxDao()
                .get(ownerConflict.operationId, ownerConflict.clientUserId);
        assertEquals("PROCESSING", pending.resolutionStatus);
        assertEquals(resolutionId, pending.resolutionOperationId);
        assertEquals(payload, pending.resolutionPayloadJson);
        assertEquals(1, database.syncOutboxDao().prepareConflictResolution(
                ownerConflict.operationId,
                ownerConflict.clientUserId,
                "REAPPLY_LOCAL",
                resolutionId,
                payload,
                350L
        ));
        assertEquals(0, database.syncOutboxDao().prepareConflictResolution(
                ownerConflict.operationId,
                ownerConflict.clientUserId,
                "MANUAL",
                resolutionId,
                "{\"action\":\"MANUAL\"}",
                360L
        ));

        assertEquals(1, database.syncOutboxDao().resolveConflict(
                ownerConflict.operationId,
                ownerConflict.clientUserId,
                resolutionId,
                4,
                "{\"revision\":4}",
                400L
        ));
        assertTrue(database.syncOutboxDao().getUnresolvedConflicts("user-1").isEmpty());
        assertTrue(database.syncOutboxDao().getOutstanding("user-1").isEmpty());
        assertEquals(1, database.syncOutboxDao().getOutstanding("user-2").size());
        assertNull(database.syncOutboxDao().getLatestForEntity(
                "user-1", "matter", "matter-1"
        ));
    }

    private SyncOutboxEntity outbox(
            String operationId,
            String clientUserId,
            String workspaceId,
            String matterId,
            long createdAt
    ) {
        return new SyncOutboxEntity(
                operationId,
                clientUserId,
                workspaceId,
                matterId,
                "matter",
                matterId,
                null,
                "CREATE",
                "{\"title\":\"offline matter\"}",
                1,
                null,
                null,
                null,
                "PENDING",
                createdAt,
                createdAt,
                0,
                0L,
                null,
                null
        );
    }
}
