package id.mfahmifauzy.formyjob.data.sync;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/**
 * Test-only scheduler that records scheduling intent.
 *
 * <p>It never references the work-manager runtime, the production application
 * container, or production local-cache/session storage. Harness tests use it to
 * prove that no production scheduling boundary was invoked.</p>
 */
public final class SyncRuntimeTestScheduler implements SyncWorkScheduler {
    private final List<String> scheduledUserIds = Collections.synchronizedList(
            new ArrayList<>()
    );
    private final List<Long> initialDelaysMillis = Collections.synchronizedList(
            new ArrayList<>()
    );

    @Override
    public void schedule(String clientUserId) {
        schedule(clientUserId, 0L);
    }

    @Override
    public void schedule(String clientUserId, long initialDelayMillis) {
        if (clientUserId == null || clientUserId.trim().isEmpty()) {
            throw new IllegalArgumentException(
                    "Client user ID is required for test sync scheduling"
            );
        }
        scheduledUserIds.add(clientUserId);
        initialDelaysMillis.add(Math.max(0L, initialDelayMillis));
    }

    public int getScheduleCount() {
        return scheduledUserIds.size();
    }

    public List<String> getScheduledUserIds() {
        synchronized (scheduledUserIds) {
            return new ArrayList<>(scheduledUserIds);
        }
    }

    public List<Long> getInitialDelaysMillis() {
        synchronized (initialDelaysMillis) {
            return new ArrayList<>(initialDelaysMillis);
        }
    }
}
