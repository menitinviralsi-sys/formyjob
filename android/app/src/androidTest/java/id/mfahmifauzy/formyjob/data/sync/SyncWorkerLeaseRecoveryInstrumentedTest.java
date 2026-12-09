package id.mfahmifauzy.formyjob.data.sync;

import android.content.Context;
import android.os.Build;

import androidx.annotation.NonNull;
import androidx.test.ext.junit.runners.AndroidJUnit4;
import androidx.test.platform.app.InstrumentationRegistry;
import androidx.work.Configuration;
import androidx.work.Constraints;
import androidx.work.Data;
import androidx.work.NetworkType;
import androidx.work.OneTimeWorkRequest;
import androidx.work.WorkInfo;
import androidx.work.WorkManager;
import androidx.work.testing.TestDriver;
import androidx.work.testing.WorkManagerTestInitHelper;

import com.google.gson.Gson;

import org.junit.After;
import org.junit.Before;
import org.junit.Test;
import org.junit.runner.RunWith;

import java.util.Arrays;
import java.util.HashSet;
import java.util.List;
import java.util.UUID;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;

import id.mfahmifauzy.formyjob.data.local.TuntasDatabase;
import id.mfahmifauzy.formyjob.data.local.entity.SyncOutboxEntity;
import id.mfahmifauzy.formyjob.data.remote.dto.MatterCreateRequest;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertNotEquals;
import static org.junit.Assert.assertNotNull;
import static org.junit.Assert.assertSame;
import static org.junit.Assert.assertNull;
import static org.junit.Assert.assertTrue;

@RunWith(AndroidJUnit4.class)
public class SyncWorkerLeaseRecoveryInstrumentedTest {
    private static final String WORK_PREFIX = "tuntas-sync-";
    private static final String ACCOUNT_A = "runtime-account-a";
    private static final String ACCOUNT_B = "runtime-account-b";
    private static final String WORKSPACE_A = "runtime-workspace-a";
    private static final long PROCESSING_LEASE_MILLIS = TimeUnit.MINUTES.toMillis(10);
    private static final long TEST_TIMEOUT_SECONDS = 45L;

    private final Gson gson = new Gson();
    private Context testContext;
    private String targetPackageName;
    private SyncRuntimeDatabaseFixture databaseFixture;
    private TuntasDatabase database;
    private SyncRuntimeTestSession session;
    private SyncRuntimeHttpHarness server;
    private SyncRuntimeWorkerTestDependencies dependencies;
    private WorkManager workManager;
    private TestDriver testDriver;
    private ExecutorService workerExecutor;
    private ExecutorService taskExecutor;

    @Before
    public void setUp() throws Exception {
        assertTrue(
                "Runtime acceptance is restricted to the configured managed emulator.",
                Build.FINGERPRINT.startsWith("google/sdk_gphone")
        );
        testContext = InstrumentationRegistry.getInstrumentation().getContext();
        targetPackageName = InstrumentationRegistry.getInstrumentation()
                .getTargetContext().getPackageName();
        assertNotEquals(targetPackageName, testContext.getPackageName());

        databaseFixture = new SyncRuntimeDatabaseFixture(testContext, targetPackageName);
        database = databaseFixture.getDatabase();
        assertEquals(
                SyncRuntimeDatabaseFixture.DATABASE_NAME,
                database.getOpenHelper().getDatabaseName()
        );
        session = new SyncRuntimeTestSession(testContext, targetPackageName);
        session.signInAs(ACCOUNT_A);
        server = new SyncRuntimeHttpHarness(session);
        dependencies = new SyncRuntimeWorkerTestDependencies(
                testContext,
                database,
                session,
                server,
                System.currentTimeMillis(),
                new SyncScheduler(testContext)
        );
        initializeTestWorkManager();
    }

    @After
    public void tearDown() throws Exception {
        if (workManager != null) {
            workManager.cancelAllWork().getResult().get(30, TimeUnit.SECONDS);
        }
        if (workerExecutor != null) {
            workerExecutor.shutdownNow();
        }
        if (taskExecutor != null) {
            taskExecutor.shutdownNow();
        }
        if (dependencies != null) {
            dependencies.releaseAfterClaim();
        }
        if (databaseFixture != null) {
            databaseFixture.closeAndDelete();
        }
        if (session != null) {
            session.clear();
        }
        if (server != null) {
            server.assertRequestsWereLoopbackOnly();
            server.shutdown();
        }
    }

    @Test
    public void activeLeaseEarlyRerunRetainsProcessingAndExecutesDelayedWakeup()
            throws Exception {
        long now = dependencies.currentTimeMillis();
        String operationId = UUID.randomUUID().toString();
        enqueueOperation(
                ACCOUNT_A, WORKSPACE_A, operationId, UUID.randomUUID().toString(),
                "PROCESSING", now, now, 0, null
        );

        String workName = workName(ACCOUNT_A);
        WorkInfo immediate = scheduleAndRunImmediate(ACCOUNT_A, workName);
        assertEquals(WorkInfo.State.SUCCEEDED, immediate.getState());
        List<WorkInfo> infos = getWorkInfos(workName);
        WorkInfo delayed = findEnqueuedDelayed(infos);
        assertNotNull(delayed);
        assertTrue(delayed.getNextScheduleTimeMillis()
                >= now + PROCESSING_LEASE_MILLIS - 5_000L);

        testDriver.setAllConstraintsMet(delayed.getId());
        testDriver.setInitialDelayMet(delayed.getId());
        waitForWorkState(workName, delayed.getId(), WorkInfo.State.SUCCEEDED);
        SyncOutboxEntity persisted = getOperation(operationId, ACCOUNT_A);
        assertNotNull(persisted);
        assertEquals("PROCESSING", persisted.syncStatus);
        assertEquals(now, persisted.updatedAt);
        assertEquals(0, server.getRequestCount());
        assertNotNull(findEnqueuedDelayed(getWorkInfos(workName)));
    }

    @Test
    public void expiredLeaseIsRecoveredAndProcessedWithoutUserActivity() throws Exception {
        long now = dependencies.currentTimeMillis();
        String operationId = UUID.randomUUID().toString();
        enqueueOperation(
                ACCOUNT_A, WORKSPACE_A, operationId, UUID.randomUUID().toString(),
                "PROCESSING", now, now, 0, null
        );
        server.enqueueAcknowledgement();

        String workName = workName(ACCOUNT_A);
        WorkInfo immediate = scheduleAndRunImmediate(ACCOUNT_A, workName);
        assertEquals(WorkInfo.State.SUCCEEDED, immediate.getState());
        WorkInfo delayed = findEnqueuedDelayed(getWorkInfos(workName));
        assertNotNull(delayed);
        dependencies.setCurrentTimeMillis(now + PROCESSING_LEASE_MILLIS + 1L);
        testDriver.setAllConstraintsMet(delayed.getId());
        testDriver.setInitialDelayMet(delayed.getId());
        waitForWorkState(workName, delayed.getId(), WorkInfo.State.SUCCEEDED);

        assertEquals("SYNCED", getOperation(operationId, ACCOUNT_A).syncStatus);
        assertEquals(1, server.getRequestCount());
        assertEquals(1, server.getMutationCount());
        assertRequestContext(
                server.getRequests().get(0), operationId, ACCOUNT_A, WORKSPACE_A
        );
        assertEquals(0, server.getDuplicateMutationCount());
    }

    @Test
    public void accountSwitchAfterClaimNeverSendsAsTheNewAccount() throws Exception {
        long now = dependencies.currentTimeMillis();
        String operationId = UUID.randomUUID().toString();
        enqueueOperation(
                ACCOUNT_A, WORKSPACE_A, operationId, UUID.randomUUID().toString(),
                "PENDING", now, now, 0, null
        );
        CountDownLatch claimed = new CountDownLatch(1);
        CountDownLatch resume = new CountDownLatch(1);
        dependencies.blockAfterClaim(claimed, resume);

        String workName = workName(ACCOUNT_A);
        SyncAccountGate.lockSessionChange();
        WorkInfo immediate;
        try {
            immediate = enqueueImmediate(ACCOUNT_A, workName);
            testDriver.setAllConstraintsMet(immediate.getId());
            assertTrue(claimed.await(TEST_TIMEOUT_SECONDS, TimeUnit.SECONDS));
            session.switchTo(ACCOUNT_B);
            resume.countDown();
        } finally {
            SyncAccountGate.unlockSessionChange();
            dependencies.releaseAfterClaim();
        }
        waitForWorkState(workName, immediate.getId(), WorkInfo.State.SUCCEEDED);

        SyncOutboxEntity persisted = getOperation(operationId, ACCOUNT_A);
        assertEquals("PROCESSING", persisted.syncStatus);
        assertEquals(0, database.syncOutboxDao().markProcessing(
                operationId, ACCOUNT_B, dependencies.currentTimeMillis()
        ));
        assertEquals(0, server.getRequestCount());
        assertNotNull(findEnqueuedDelayed(getWorkInfos(workName)));
    }

    @Test
    public void interruptedWorkerCanRecoverWithFreshWorkManagerInstance() throws Exception {
        long now = dependencies.currentTimeMillis();
        String operationId = UUID.randomUUID().toString();
        enqueueOperation(
                ACCOUNT_A, WORKSPACE_A, operationId, UUID.randomUUID().toString(),
                "PENDING", now, now, 0, null
        );
        CountDownLatch claimed = new CountDownLatch(1);
        CountDownLatch resume = new CountDownLatch(1);
        dependencies.blockAfterClaim(claimed, resume);
        String workName = workName(ACCOUNT_A);

        WorkInfo immediate = enqueueImmediate(ACCOUNT_A, workName);
        testDriver.setAllConstraintsMet(immediate.getId());
        assertTrue(claimed.await(TEST_TIMEOUT_SECONDS, TimeUnit.SECONDS));
        workManager.cancelWorkById(immediate.getId())
                .getResult().get(30, TimeUnit.SECONDS);
        waitForWorkState(workName, immediate.getId(), WorkInfo.State.CANCELLED);
        dependencies.releaseAfterClaim();
        assertEquals("PROCESSING", getOperation(operationId, ACCOUNT_A).syncStatus);
        assertEquals(0, server.getRequestCount());

        resetTestWorkManager();
        dependencies.setCurrentTimeMillis(now + PROCESSING_LEASE_MILLIS + 1L);
        server.enqueueAcknowledgement();
        WorkInfo restarted = enqueueImmediate(ACCOUNT_A, workName);
        testDriver.setAllConstraintsMet(restarted.getId());
        waitForWorkState(workName, restarted.getId(), WorkInfo.State.SUCCEEDED);

        assertEquals("SYNCED", getOperation(operationId, ACCOUNT_A).syncStatus);
        assertEquals(1, server.getRequestCount());
        assertEquals(1, server.getMutationCount());
        assertEquals(0, server.getDuplicateMutationCount());
        assertRequestContext(
                server.getRequests().get(0), operationId, ACCOUNT_A, WORKSPACE_A
        );
    }

    @Test
    public void concurrentWorkersClaimDistinctOperationsWithoutDuplicateClaims()
            throws Exception {
        long now = dependencies.currentTimeMillis();
        String firstOperationId = UUID.randomUUID().toString();
        String secondOperationId = UUID.randomUUID().toString();
        enqueueOperation(
                ACCOUNT_A, WORKSPACE_A, firstOperationId, UUID.randomUUID().toString(),
                "PENDING", now, now, 0, null
        );
        enqueueOperation(
                ACCOUNT_A, WORKSPACE_A, secondOperationId, UUID.randomUUID().toString(),
                "PENDING", now + 1L, now, 0, null
        );
        server.enqueueAcknowledgement();
        server.enqueueAcknowledgement();
        CountDownLatch firstClaimed = new CountDownLatch(1);
        CountDownLatch releaseFirst = new CountDownLatch(1);
        dependencies.blockAfterClaim(firstClaimed, releaseFirst);

        OneTimeWorkRequest first = workerRequest(ACCOUNT_A);
        OneTimeWorkRequest second = workerRequest(ACCOUNT_A);
        workManager.enqueue(Arrays.asList(first, second)).getResult().get(30, TimeUnit.SECONDS);
        testDriver.setAllConstraintsMet(first.getId());
        testDriver.setAllConstraintsMet(second.getId());
        assertTrue(firstClaimed.await(TEST_TIMEOUT_SECONDS, TimeUnit.SECONDS));
        waitForClaimCount(2);
        releaseFirst.countDown();
        waitForWorkState(null, first.getId(), WorkInfo.State.SUCCEEDED);
        waitForWorkState(null, second.getId(), WorkInfo.State.SUCCEEDED);

        List<String> claims = dependencies.getClaimedOperationIds();
        assertEquals(2, claims.size());
        assertEquals(new HashSet<>(Arrays.asList(firstOperationId, secondOperationId)),
                new HashSet<>(claims));
        assertEquals("SYNCED", getOperation(firstOperationId, ACCOUNT_A).syncStatus);
        assertEquals("SYNCED", getOperation(secondOperationId, ACCOUNT_A).syncStatus);
        assertEquals(2, server.getRequestCount());
        assertEquals(2, server.getMutationCount());
        assertEquals(0, server.getDuplicateMutationCount());
        for (SyncRuntimeHttpHarness.RequestRecord request : server.getRequests()) {
            assertTrue(firstOperationId.equals(request.operationId)
                    || secondOperationId.equals(request.operationId));
            assertEquals(ACCOUNT_A, request.clientUserId);
            assertEquals(WORKSPACE_A, request.workspaceId);
            assertNotNull(request.entityId);
            assertEquals(200, request.httpStatus);
            assertTrue(request.loopbackHost);
        }
        server.assertRequestsWereLoopbackOnly();
    }

    @Test
    public void repeatedOperationUuidProducesOnlyOneServerMutation() throws Exception {
        long now = dependencies.currentTimeMillis();
        String operationId = UUID.randomUUID().toString();
        enqueueOperation(
                ACCOUNT_A, WORKSPACE_A, operationId, UUID.randomUUID().toString(),
                "PENDING", now, now, 0, null
        );
        server.enqueueRetryable(503, true);
        server.enqueueAcknowledgement();

        String workName = workName(ACCOUNT_A);
        WorkInfo first = scheduleAndRunImmediate(ACCOUNT_A, workName);
        assertEquals(WorkInfo.State.SUCCEEDED, first.getState());
        SyncOutboxEntity retry = waitForStatus(operationId, ACCOUNT_A, "RETRY");
        assertEquals(1, server.getMutationCount());
        assertEquals(0, server.getDuplicateMutationCount());
        WorkInfo delayed = findEnqueuedDelayed(getWorkInfos(workName));
        assertNotNull(delayed);

        dependencies.setCurrentTimeMillis(retry.nextRetryAt + 1L);
        testDriver.setAllConstraintsMet(delayed.getId());
        testDriver.setInitialDelayMet(delayed.getId());
        waitForWorkState(workName, delayed.getId(), WorkInfo.State.SUCCEEDED);

        assertEquals("SYNCED", getOperation(operationId, ACCOUNT_A).syncStatus);
        assertEquals(2, server.getRequestCount());
        assertEquals(1, server.getMutationCount());
        assertEquals(1, server.getDuplicateRequestCount());
        assertEquals(1, server.getDuplicateMutationCount());
        List<SyncRuntimeHttpHarness.RequestRecord> requests = server.getRequests();
        assertEquals(operationId, requests.get(0).operationId);
        assertEquals(operationId, requests.get(1).operationId);
        assertEquals(503, requests.get(0).httpStatus);
        assertEquals(200, requests.get(1).httpStatus);
        for (SyncRuntimeHttpHarness.RequestRecord request : requests) {
            assertRequestContext(request, operationId, ACCOUNT_A, WORKSPACE_A);
        }
    }

    @Test
    public void retryableHttpFailureCanRetryAndComplete() throws Exception {
        long now = dependencies.currentTimeMillis();
        String operationId = UUID.randomUUID().toString();
        enqueueOperation(
                ACCOUNT_A, WORKSPACE_A, operationId, UUID.randomUUID().toString(),
                "PENDING", now, now, 0, null
        );
        server.enqueueRetryable(503, false);
        server.enqueueAcknowledgement();

        String workName = workName(ACCOUNT_A);
        WorkInfo first = scheduleAndRunImmediate(ACCOUNT_A, workName);
        assertEquals(WorkInfo.State.SUCCEEDED, first.getState());
        SyncOutboxEntity retry = waitForStatus(operationId, ACCOUNT_A, "RETRY");
        WorkInfo delayed = findEnqueuedDelayed(getWorkInfos(workName));
        assertNotNull(delayed);

        dependencies.setCurrentTimeMillis(retry.nextRetryAt + 1L);
        testDriver.setAllConstraintsMet(delayed.getId());
        testDriver.setInitialDelayMet(delayed.getId());
        waitForWorkState(workName, delayed.getId(), WorkInfo.State.SUCCEEDED);

        assertEquals("SYNCED", getOperation(operationId, ACCOUNT_A).syncStatus);
        assertEquals(2, server.getRequestCount());
        assertEquals(1, server.getMutationCount());
        assertEquals(0, server.getDuplicateMutationCount());
        for (SyncRuntimeHttpHarness.RequestRecord request : server.getRequests()) {
            assertRequestContext(request, operationId, ACCOUNT_A, WORKSPACE_A);
        }
    }

    @Test
    public void unauthorizedOperationIsBlockedAndOnlyOriginalAccountCanResume()
            throws Exception {
        long now = dependencies.currentTimeMillis();
        String operationId = UUID.randomUUID().toString();
        enqueueOperation(
                ACCOUNT_A, WORKSPACE_A, operationId, UUID.randomUUID().toString(),
                "PENDING", now, now, 0, null
        );
        server.enqueueUnauthorized();

        String workNameA = workName(ACCOUNT_A);
        WorkInfo unauthorized = scheduleAndRunImmediate(ACCOUNT_A, workNameA);
        assertEquals(WorkInfo.State.SUCCEEDED, unauthorized.getState());
        assertEquals("BLOCKED_AUTH", getOperation(operationId, ACCOUNT_A).syncStatus);
        assertEquals(1, server.getRequestCount());

        session.switchTo(ACCOUNT_B);
        assertEquals(0, database.syncOutboxDao().unblockAfterAuthentication(
                ACCOUNT_B, dependencies.currentTimeMillis()
        ));
        WorkInfo accountBWork = scheduleAndRunImmediate(ACCOUNT_B, workName(ACCOUNT_B));
        assertEquals(WorkInfo.State.SUCCEEDED, accountBWork.getState());
        assertEquals("BLOCKED_AUTH", getOperation(operationId, ACCOUNT_A).syncStatus);
        assertEquals(1, server.getRequestCount());

        session.switchTo(ACCOUNT_A);
        assertEquals(1, database.syncOutboxDao().unblockAfterAuthentication(
                ACCOUNT_A, dependencies.currentTimeMillis()
        ));
        server.enqueueAcknowledgement();
        WorkInfo resumed = scheduleAndRunImmediate(ACCOUNT_A, workNameA);
        assertEquals(WorkInfo.State.SUCCEEDED, resumed.getState());
        assertEquals("SYNCED", getOperation(operationId, ACCOUNT_A).syncStatus);
        assertEquals(2, server.getRequestCount());
        assertEquals(1, server.getMutationCount());
        assertRequestContext(
                server.getRequests().get(1), operationId, ACCOUNT_A, WORKSPACE_A
        );
    }

    @Test
    public void revisionConflictRetainsSnapshotAndDoesNotAutoRetry() throws Exception {
        long now = dependencies.currentTimeMillis();
        String operationId = UUID.randomUUID().toString();
        String entityId = UUID.randomUUID().toString();
        enqueueOperation(
                ACCOUNT_A, WORKSPACE_A, operationId, entityId,
                "PENDING", now, now, 1, null
        );
        server.enqueueRevisionConflict();

        WorkInfo work = scheduleAndRunImmediate(ACCOUNT_A, workName(ACCOUNT_A));
        assertEquals(WorkInfo.State.SUCCEEDED, work.getState());
        SyncOutboxEntity conflict = getOperation(operationId, ACCOUNT_A);
        assertEquals("CONFLICT", conflict.syncStatus);
        assertEquals("REVISION_CONFLICT", conflict.lastErrorCode);
        assertEquals("NONE", conflict.resolutionStatus);
        assertNull(conflict.resolutionOperationId);
        assertNotNull(conflict.serverConflictId);
        assertNotNull(conflict.serverSnapshotJson);
        assertTrue(conflict.serverSnapshotJson.contains(entityId));
        assertNull(findEnqueuedDelayed(getWorkInfos(workName(ACCOUNT_A))));
        assertEquals(1, server.getRequestCount());
        assertEquals(0, server.getMutationCount());
        assertEquals(0, server.getDuplicateMutationCount());
        assertRequestContext(
                server.getRequests().get(0), operationId, ACCOUNT_A, WORKSPACE_A
        );
    }

    @Test
    public void sessionFixtureSupportsTokenRotationSwitchingAndLogout() {
        String originalToken = session.getAccessToken();
        session.rotateAccessToken();
        assertTrue(!originalToken.equals(session.getAccessToken()));
        assertEquals(ACCOUNT_A, session.userIdForAuthorization(
                "Bearer " + session.getAccessToken()
        ));
        session.switchTo(ACCOUNT_B);
        assertEquals(ACCOUNT_B, session.getCurrentUserId());
        assertEquals(ACCOUNT_B, session.userIdForAuthorization(
                "Bearer " + session.getAccessToken()
        ));
        session.signOut();
        assertNull(session.getCurrentUserId());
        assertNull(session.getAccessToken());
        assertNull(session.getRefreshToken());
    }

    private void initializeTestWorkManager() {
        workerExecutor = Executors.newFixedThreadPool(2);
        taskExecutor = Executors.newSingleThreadExecutor();
        Configuration configuration = new Configuration.Builder()
                .setExecutor(workerExecutor)
                .setTaskExecutor(taskExecutor)
                .setWorkerFactory(new SyncRuntimeTestWorkerFactory(dependencies))
                .build();
        WorkManagerTestInitHelper.initializeTestWorkManager(testContext, configuration);
        workManager = WorkManager.getInstance(testContext);
        testDriver = WorkManagerTestInitHelper.getTestDriver(testContext);
        assertNotNull(testDriver);
    }

    private void resetTestWorkManager() {
        workerExecutor.shutdownNow();
        taskExecutor.shutdownNow();
        initializeTestWorkManager();
    }

    private WorkInfo scheduleAndRunImmediate(String accountId, String workName)
            throws Exception {
        WorkInfo work = enqueueImmediate(accountId, workName);
        testDriver.setAllConstraintsMet(work.getId());
        waitForWorkState(workName, work.getId(), WorkInfo.State.SUCCEEDED);
        return findWorkInfo(workName, work.getId());
    }

    private WorkInfo enqueueImmediate(String accountId, String workName) throws Exception {
        new SyncScheduler(testContext).schedule(accountId);
        return waitForEnqueuedImmediateWork(workName);
    }

    private WorkInfo waitForEnqueuedImmediateWork(String workName) throws Exception {
        long deadline = System.currentTimeMillis() + TimeUnit.SECONDS.toMillis(30);
        do {
            for (WorkInfo info : getWorkInfos(workName)) {
                if (info.getState() == WorkInfo.State.ENQUEUED
                        && info.getInitialDelayMillis() == 0L) {
                    return info;
                }
            }
            Thread.sleep(25L);
        } while (System.currentTimeMillis() < deadline);
        throw new AssertionError("Immediate sync work was not enqueued.");
    }

    private WorkInfo findEnqueuedDelayed(List<WorkInfo> infos) {
        for (WorkInfo info : infos) {
            if (info.getState() == WorkInfo.State.ENQUEUED
                    && info.getInitialDelayMillis() > 0L) {
                return info;
            }
        }
        return null;
    }

    private List<WorkInfo> getWorkInfos(String workName) throws Exception {
        return workManager.getWorkInfosForUniqueWork(workName)
                .get(5, TimeUnit.SECONDS);
    }

    private WorkInfo findWorkInfo(String workName, UUID workId) throws Exception {
        for (WorkInfo info : getWorkInfos(workName)) {
            if (workId.equals(info.getId())) {
                return info;
            }
        }
        throw new AssertionError("WorkInfo not found: " + workId);
    }

    private void waitForWorkState(
            String workName,
            UUID workId,
            WorkInfo.State expectedState
    ) throws Exception {
        long deadline = System.currentTimeMillis()
                + TimeUnit.SECONDS.toMillis(TEST_TIMEOUT_SECONDS);
        do {
            WorkInfo info = workManager.getWorkInfoById(workId)
                    .get(5, TimeUnit.SECONDS);
            if (info != null && info.getState() == expectedState) {
                return;
            }
            Thread.sleep(100L);
        } while (System.currentTimeMillis() < deadline);
        throw new AssertionError(
                "Work " + workId + " in " + workName + " did not reach " + expectedState + "."
        );
    }

    private SyncOutboxEntity enqueueOperation(
            String clientUserId,
            String workspaceId,
            String operationId,
            String entityId,
            String status,
            long createdAt,
            long updatedAt,
            int baseRevision,
            String retryOfOperationId
    ) {
        MatterCreateRequest request = new MatterCreateRequest(
                operationId,
                clientUserId,
                "OTHER",
                "MEDIUM",
                "OPEN",
                "Runtime test operation",
                null,
                null
        );
        SyncOutboxEntity operation = new SyncOutboxEntity(
                operationId,
                clientUserId,
                workspaceId,
                null,
                "matter",
                entityId,
                null,
                "CREATE",
                gson.toJson(request),
                1,
                baseRevision == 0 ? null : baseRevision,
                null,
                retryOfOperationId,
                status,
                createdAt,
                updatedAt,
                0,
                updatedAt,
                null,
                null
        );
        database.syncOutboxDao().insert(operation);
        server.registerOperation(
                operationId,
                clientUserId,
                workspaceId,
                entityId,
                operation.entityType,
                baseRevision
        );
        return operation;
    }

    private SyncOutboxEntity getOperation(String operationId, String clientUserId) {
        return database.syncOutboxDao().get(operationId, clientUserId);
    }

    private SyncOutboxEntity waitForStatus(
            String operationId,
            String clientUserId,
            String expectedStatus
    ) throws Exception {
        long deadline = System.currentTimeMillis()
                + TimeUnit.SECONDS.toMillis(TEST_TIMEOUT_SECONDS);
        do {
            SyncOutboxEntity operation = getOperation(operationId, clientUserId);
            if (operation != null && expectedStatus.equals(operation.syncStatus)) {
                return operation;
            }
            Thread.sleep(50L);
        } while (System.currentTimeMillis() < deadline);
        throw new AssertionError("Operation did not reach " + expectedStatus + ".");
    }

    private void waitForClaimCount(int expectedCount) throws Exception {
        long deadline = System.currentTimeMillis()
                + TimeUnit.SECONDS.toMillis(TEST_TIMEOUT_SECONDS);
        do {
            if (dependencies.getClaimedOperationIds().size() >= expectedCount) {
                return;
            }
            Thread.sleep(25L);
        } while (System.currentTimeMillis() < deadline);
        throw new AssertionError("Expected workers did not claim distinct operations.");
    }

    private OneTimeWorkRequest workerRequest(String accountId) {
        Constraints constraints = new Constraints.Builder()
                .setRequiredNetworkType(NetworkType.CONNECTED)
                .build();
        Data input = new Data.Builder()
                .putString("client_user_id", accountId)
                .build();
        return new OneTimeWorkRequest.Builder(SyncWorker.class)
                .setInputData(input)
                .setConstraints(constraints)
                .build();
    }

    private void assertRequestContext(
            SyncRuntimeHttpHarness.RequestRecord request,
            String operationId,
            String clientUserId,
            String workspaceId
    ) {
        assertEquals(operationId, request.operationId);
        assertEquals(clientUserId, request.clientUserId);
        assertEquals(workspaceId, request.workspaceId);
        assertNotNull(request.entityId);
        assertTrue(request.loopbackHost);
        server.assertRequestsWereLoopbackOnly();
    }

    private String workName(String accountId) {
        return WORK_PREFIX + accountId;
    }

}
