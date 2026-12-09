package id.mfahmifauzy.formyjob.data.sync;

import android.content.Context;

import androidx.annotation.NonNull;
import androidx.work.ListenableWorker;
import androidx.work.WorkerFactory;
import androidx.work.WorkerParameters;

import java.util.concurrent.atomic.AtomicInteger;

import id.mfahmifauzy.formyjob.data.local.TuntasDatabase;

public final class SyncRuntimeTestWorkerFactory extends WorkerFactory {
    private final SyncRuntimeWorkerTestDependencies dependencies;
    private final AtomicInteger createdWorkerCount = new AtomicInteger();

    public SyncRuntimeTestWorkerFactory(
            SyncRuntimeWorkerTestDependencies dependencies
    ) {
        this.dependencies = dependencies;
    }

    public int getCreatedWorkerCount() {
        return createdWorkerCount.get();
    }

    @Override
    public ListenableWorker createWorker(
            @NonNull Context appContext,
            @NonNull String workerClassName,
            @NonNull WorkerParameters workerParameters
    ) {
        if (!SyncWorker.class.getName().equals(workerClassName)) {
            return null;
        }
        createdWorkerCount.incrementAndGet();
        validateDatabase(dependencies.getDatabase());
        return new SyncWorker(appContext, workerParameters, dependencies);
    }

    void validateDatabase(TuntasDatabase database) {
        validateDatabaseName(database.getOpenHelper().getDatabaseName());
    }

    static void validateDatabaseName(String databaseName) {
        if (!SyncRuntimeDatabaseFixture.DATABASE_NAME.equals(databaseName)) {
            throw new IllegalStateException(
                    "SyncWorkerFactory refused a non-test database."
            );
        }
    }
}
