package id.mfahmifauzy.formyjob.data.sync;

import android.content.Context;

import androidx.annotation.NonNull;
import androidx.work.Configuration;
import androidx.work.impl.WorkDatabase;
import androidx.work.impl.WorkManagerImpl;
import androidx.work.impl.model.WorkSpecDao;
import androidx.work.testing.SynchronousExecutor;
import androidx.work.testing.TestWorkManagerImplKt;
import androidx.work.testing.WorkManagerTestInitHelper;

import java.io.File;
import java.util.List;

/**
 * Test-only WorkManager observation fixture.
 *
 * <p>This fixture deliberately creates the WorkManager testing implementation
 * directly through {@link TestWorkManagerImplKt} instead of calling
 * {@code WorkManagerTestInitHelper.initializeTestWorkManager}. The helper sets
 * the process-global WorkManager delegate, while instrumentation runs in the
 * target application process. Avoiding that helper prevents this preflight from
 * replacing or querying any production WorkManager state.</p>
 *
 * <p>The testing implementation uses its own in-memory WorkDatabase built from
 * the instrumentation package context. It never opens
 * {@code androidx.work.workdb} from the target application package.</p>
 */
public final class SyncRuntimeWorkManagerFixture implements AutoCloseable {
    private static final String WORK_DATABASE_NAME = "androidx.work.workdb";

    private final Context testContext;
    private final String targetPackageName;
    private final WorkManagerImpl workManager;
    private final WorkDatabase workDatabase;
    private final SyncRuntimeTestWorkerFactory workerFactory;
    private boolean closed;

    public SyncRuntimeWorkManagerFixture(
            @NonNull Context testContext,
            @NonNull String targetPackageName,
            @NonNull SyncRuntimeTestWorkerFactory workerFactory
    ) {
        if (testContext.getPackageName().equals(targetPackageName)) {
            throw new IllegalArgumentException(
                    "WorkManager observation must use the instrumentation package."
            );
        }
        if (!(targetPackageName + ".test").equals(testContext.getPackageName())) {
            throw new IllegalArgumentException(
                    "WorkManager observation requires the target app's instrumentation context."
            );
        }
        this.testContext = testContext;
        this.targetPackageName = targetPackageName;
        this.workerFactory = workerFactory;

        Configuration configuration = new Configuration.Builder()
                .setExecutor(new SynchronousExecutor())
                .setTaskExecutor(new SynchronousExecutor())
                .setWorkerFactory(workerFactory)
                .build();
        workManager = TestWorkManagerImplKt.createTestWorkManagerImpl(
                testContext,
                configuration,
                WorkManagerTestInitHelper.ExecutorsMode
                        .LEGACY_OVERRIDE_WITH_SYNCHRONOUS_EXECUTORS
        );
        workDatabase = workManager.getWorkDatabase();
        verifyIsolatedStorage();
    }

    private void verifyIsolatedStorage() {
        String applicationPackage = workManager.getApplicationContext().getPackageName();
        if (!testContext.getPackageName().equals(applicationPackage)) {
            throw new IllegalStateException(
                    "Test WorkManager is not bound to the instrumentation package."
            );
        }
        if (!targetPackageName.equals(testContext.getPackageName().replaceFirst("\\.test$", ""))) {
            throw new IllegalStateException(
                    "Instrumentation package does not map to the target package."
            );
        }
        String databaseName = workDatabase.getOpenHelper().getDatabaseName();
        if (databaseName != null && !databaseName.isEmpty()) {
            throw new IllegalStateException(
                    "Test WorkManager must use an in-memory database, not "
                            + "a persistent database."
            );
        }
        File persistentWorkDatabase = testContext.getDatabasePath(WORK_DATABASE_NAME);
        String testDataDirectory = testContext.getDataDir().getAbsolutePath() + File.separator;
        if (!persistentWorkDatabase.getAbsolutePath().startsWith(testDataDirectory)) {
            throw new IllegalStateException(
                    "WorkManager path is outside the instrumentation package storage."
            );
        }
        if (workManager.getConfiguration().getWorkerFactory() != workerFactory) {
            throw new IllegalStateException(
                    "Test WorkManager did not accept the isolated WorkerFactory."
            );
        }
    }

    public WorkStateSnapshot snapshot() {
        workDatabase.getOpenHelper().getWritableDatabase();
        WorkSpecDao workSpecDao = workDatabase.workSpecDao();
        List<String> allWorkSpecIds = workSpecDao.getAllWorkSpecIds();
        List<String> unfinishedWork = workSpecDao.getAllUnfinishedWork();
        return new WorkStateSnapshot(
                allWorkSpecIds.size(),
                unfinishedWork.size(),
                workSpecDao.getScheduledWork().size(),
                workSpecDao.getRunningWork().size(),
                workSpecDao.getRecentlyCompletedWork(0L).size(),
                workerFactory.getCreatedWorkerCount()
        );
    }

    public String getStorageIdentity() {
        String databaseName = workDatabase.getOpenHelper().getDatabaseName();
        return "package=" + workManager.getApplicationContext().getPackageName()
                + " databaseName=" + (databaseName == null ? "in-memory" : databaseName);
    }

    @Override
    public void close() {
        if (closed) {
            return;
        }
        closed = true;
        workManager.closeDatabase();
    }

    public static final class WorkStateSnapshot {
        public final int totalWorkSpecs;
        public final int unfinishedWork;
        public final int scheduledWork;
        public final int runningWork;
        public final int recentlyCompletedWork;
        public final int createdWorkers;

        WorkStateSnapshot(
                int totalWorkSpecs,
                int unfinishedWork,
                int scheduledWork,
                int runningWork,
                int recentlyCompletedWork,
                int createdWorkers
        ) {
            this.totalWorkSpecs = totalWorkSpecs;
            this.unfinishedWork = unfinishedWork;
            this.scheduledWork = scheduledWork;
            this.runningWork = runningWork;
            this.recentlyCompletedWork = recentlyCompletedWork;
            this.createdWorkers = createdWorkers;
        }

        public boolean isZero() {
            return totalWorkSpecs == 0
                    && unfinishedWork == 0
                    && scheduledWork == 0
                    && runningWork == 0
                    && recentlyCompletedWork == 0
                    && createdWorkers == 0;
        }

        @Override
        public String toString() {
            return "totalWorkSpecs=" + totalWorkSpecs
                    + " unfinishedWork=" + unfinishedWork
                    + " scheduledWork=" + scheduledWork
                    + " runningWork=" + runningWork
                    + " recentlyCompletedWork=" + recentlyCompletedWork
                    + " createdWorkers=" + createdWorkers;
        }
    }
}
