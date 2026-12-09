package id.mfahmifauzy.formyjob.harness;

import android.app.Application;

/**
 * Dedicated no-op application for the isolated sync runtime harness variant.
 *
 * <p>This class deliberately does not create the production dependency graph,
 * authentication/session storage, local cache, work-manager singleton, or sync
 * scheduling. Instrumentation creates its own explicit test fixtures and
 * WorkerFactory.</p>
 */
public final class SyncRuntimeHarnessApplication extends Application {
    @Override
    public void onCreate() {
        super.onCreate();
        // Intentionally empty: the harness owns no production initialization.
    }
}
