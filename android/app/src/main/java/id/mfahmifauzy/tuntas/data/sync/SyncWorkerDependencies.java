package id.mfahmifauzy.tuntas.data.sync;

import id.mfahmifauzy.tuntas.data.local.TuntasDatabase;
import id.mfahmifauzy.tuntas.data.remote.api.TuntasApi;

public interface SyncWorkerDependencies {
    TuntasApi getSyncApi();

    TuntasDatabase getDatabase();

    SyncWorkScheduler getSyncScheduler();

    String getCurrentUserId();

    long currentTimeMillis();

    void recordSuccessfulSync(long timestampMillis);

    default void onOperationClaimed(String operationId) throws InterruptedException {
    }
}
