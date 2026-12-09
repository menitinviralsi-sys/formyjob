package id.mfahmifauzy.formyjob.data.sync;

/**
 * Scheduling boundary used by {@link SyncWorker}.
 *
 * <p>Production code uses {@link SyncScheduler}, which enqueues work through
 * WorkManager. Test-only code can provide an explicit scheduler that records
 * scheduling intent without touching the production WorkManager singleton.</p>
 */
public interface SyncWorkScheduler {
    void schedule(String clientUserId);

    void schedule(String clientUserId, long initialDelayMillis);
}
