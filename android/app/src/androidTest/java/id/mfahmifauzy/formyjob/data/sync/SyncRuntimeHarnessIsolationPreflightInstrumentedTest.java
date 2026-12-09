package id.mfahmifauzy.formyjob.data.sync;

import android.app.Application;
import android.content.Context;
import android.content.pm.PackageInfo;
import android.content.pm.PackageManager;
import android.content.pm.ProviderInfo;
import android.os.Build;
import android.util.Log;

import androidx.test.ext.junit.runners.AndroidJUnit4;
import androidx.test.platform.app.InstrumentationRegistry;

import org.junit.After;
import org.junit.Before;
import org.junit.Test;
import org.junit.runner.RunWith;

import java.io.File;
import java.util.HashMap;
import java.util.Map;

import id.mfahmifauzy.formyjob.BuildConfig;
import id.mfahmifauzy.formyjob.data.local.TuntasDatabase;
import okhttp3.HttpUrl;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertNotSame;
import static org.junit.Assert.assertNotNull;
import static org.junit.Assert.assertNull;
import static org.junit.Assert.assertTrue;

/**
 * Harness-only isolation preflight.
 *
 * <p>This test runs against the {@code syncRuntimeHarness} application ID, whose
 * dedicated application class performs no production initialization. It verifies
 * that only the WorkManager AndroidX Startup initializer is absent, that the
 * unrelated initializers remain, and that WorkManager is created explicitly with
 * the isolated test WorkerFactory and an in-memory database.</p>
 *
 * <p>It deliberately does not query the process-global work-manager singleton,
 * construct the production scheduling boundary, or read the production
 * application's local-cache/session storage.</p>
 */
@RunWith(AndroidJUnit4.class)
public final class SyncRuntimeHarnessIsolationPreflightInstrumentedTest {
    private static final String TAG = "SyncHarnessPreflight";
    private static final String ACCOUNT = "harness-runtime-preflight-account";
    private static final String BASE_APPLICATION_ID = "id.mfahmifauzy.formyjob";
    private static final String HARNESS_APPLICATION_ID =
            BASE_APPLICATION_ID + ".syncruntimeharness";
    private static final String HARNESS_APPLICATION_CLASS =
            "id.mfahmifauzy.formyjob.harness.SyncRuntimeHarnessApplication";
    private static final String WORK_MANAGER_INITIALIZER =
            "androidx.work.WorkManagerInitializer";
    private static final String EMOJI_INITIALIZER =
            "androidx.emoji2.text.EmojiCompatInitializer";
    private static final String LIFECYCLE_INITIALIZER =
            "androidx.lifecycle.ProcessLifecycleInitializer";
    private static final String PROFILE_INSTALLER_INITIALIZER =
            "androidx.profileinstaller.ProfileInstallerInitializer";
    private static final String PRODUCTION_DATABASE_NAME = "tuntas_local_cache";
    private static final String PRODUCTION_WORK_DATABASE_NAME = "androidx.work.workdb";
    private static final String PRODUCTION_SESSION_FILE_NAME = "tuntas_secure_session.xml";

    private Context testContext;
    private Context targetContext;
    private String targetPackageName;
    private SyncRuntimeDatabaseFixture databaseFixture;
    private TuntasDatabase database;
    private SyncRuntimeTestSession session;
    private SyncRuntimeHttpHarness server;
    private SyncRuntimeTestScheduler testScheduler;
    private SyncRuntimeWorkerTestDependencies dependencies;
    private SyncRuntimeWorkManagerFixture workManagerFixture;

    @Before
    public void setUp() throws Exception {
        testContext = InstrumentationRegistry.getInstrumentation().getContext();
        targetContext = InstrumentationRegistry.getInstrumentation().getTargetContext();
        targetPackageName = targetContext.getPackageName();
        assertNotSame(
                "Instrumentation context must not be the target application context.",
                targetContext,
                testContext
        );
        assertEquals(HARNESS_APPLICATION_ID, targetPackageName);
        assertEquals(targetPackageName + ".test", testContext.getPackageName());
        assertEquals(BuildConfig.APPLICATION_ID, targetPackageName);
        assertFalse(BASE_APPLICATION_ID.equals(targetPackageName));

        Application application = (Application) targetContext.getApplicationContext();
        assertEquals(HARNESS_APPLICATION_CLASS, application.getClass().getName());

        Map<String, String> startupMetadata = readStartupMetadata();
        assertFalse(
                "The harness manifest must not retain the WorkManager initializer.",
                startupMetadata.containsKey(WORK_MANAGER_INITIALIZER)
        );
        assertTrue(
                "The EmojiCompat initializer must remain in the harness manifest.",
                startupMetadata.containsKey(EMOJI_INITIALIZER)
        );
        assertTrue(
                "The ProcessLifecycle initializer must remain in the harness manifest.",
                startupMetadata.containsKey(LIFECYCLE_INITIALIZER)
        );
        assertTrue(
                "The ProfileInstaller initializer must remain in the harness manifest.",
                startupMetadata.containsKey(PROFILE_INSTALLER_INITIALIZER)
        );

        databaseFixture = new SyncRuntimeDatabaseFixture(testContext, targetPackageName);
        database = databaseFixture.getDatabase();
        database.getOpenHelper().getWritableDatabase();
        assertEquals(
                SyncRuntimeDatabaseFixture.DATABASE_NAME,
                database.getOpenHelper().getDatabaseName()
        );
        assertEquals(0, getOutboxRowCount());

        session = new SyncRuntimeTestSession(testContext, targetPackageName);
        session.signInAs(ACCOUNT);
        assertEquals(testContext.getPackageName(), session.getStoragePackageName());
        assertEquals(ACCOUNT, session.getCurrentUserId());
        assertTrue(session.getAccessToken().startsWith("tuntas-test-access:"));
        assertTrue(session.getRefreshToken().startsWith("tuntas-test-refresh:"));

        server = new SyncRuntimeHttpHarness(session);
        testScheduler = new SyncRuntimeTestScheduler();
        dependencies = new SyncRuntimeWorkerTestDependencies(
                testContext,
                database,
                session,
                server,
                System.currentTimeMillis(),
                testScheduler
        );

        SyncRuntimeTestWorkerFactory workerFactory =
                new SyncRuntimeTestWorkerFactory(dependencies);
        workerFactory.validateDatabase(database);
        workManagerFixture = new SyncRuntimeWorkManagerFixture(
                testContext,
                targetPackageName,
                workerFactory
        );
        SyncRuntimeWorkManagerFixture.WorkStateSnapshot beforePreflight =
                workManagerFixture.snapshot();
        assertZeroWorkState("beforePreflight", beforePreflight);
    }

    @After
    public void tearDown() throws Exception {
        if (workManagerFixture != null) {
            workManagerFixture.close();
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
    public void verifiesHarnessIsolationAndExplicitWorkManagerOnly() throws Exception {
        assertNoProductionStorageWasCreated();

        HttpUrl parsedBaseUrl = HttpUrl.parse(dependencies.getSyncApiBaseUrl());
        assertNotNull(parsedBaseUrl);
        assertEquals("127.0.0.1", server.getBindHost());
        assertEquals("127.0.0.1", parsedBaseUrl.host());
        assertTrue(server.getPort() > 0);
        assertEquals(server.getPort(), parsedBaseUrl.port());
        assertFalse(dependencies.getSyncApiBaseUrl().equals(BuildConfig.API_BASE_URL));

        assertEquals(0, server.getRequestCount());
        assertEquals(0, server.getMutationCount());
        assertEquals(0, server.getDuplicateRequestCount());
        assertEquals(0, server.getDuplicateMutationCount());
        assertEquals(0, getOutboxRowCount());
        assertEquals(0, testScheduler.getScheduleCount());
        assertTrue(testScheduler.getScheduledUserIds().isEmpty());
        assertTrue(testScheduler.getInitialDelaysMillis().isEmpty());
        server.assertRequestsWereLoopbackOnly();

        SyncRuntimeWorkManagerFixture.WorkStateSnapshot afterPreflight =
                workManagerFixture.snapshot();
        assertZeroWorkState("afterPreflight", afterPreflight);
        assertEquals(
                "No test Worker may be created during the harness preflight.",
                0,
                workManagerFixture.snapshot().createdWorkers
        );
        assertTrue(
                "The explicit test WorkManager must use in-memory test-package storage: "
                        + workManagerFixture.getStorageIdentity(),
                workManagerFixture.getStorageIdentity().contains(
                        "package=" + testContext.getPackageName()
                )
        );
        assertTrue(
                "The explicit test WorkManager must not use a persistent database: "
                        + workManagerFixture.getStorageIdentity(),
                workManagerFixture.getStorageIdentity().contains("databaseName=in-memory")
        );

        Log.i(TAG, "harnessApplication=" + HARNESS_APPLICATION_CLASS);
        Log.i(TAG, "instrumentationPackage=" + testContext.getPackageName()
                + " targetPackage=" + targetPackageName);
        Log.i(TAG, "startupInitializers=" + readStartupMetadata().keySet());
        Log.i(TAG, "roomDatabase=" + database.getOpenHelper().getDatabaseName()
                + " outboxRows=" + getOutboxRowCount());
        Log.i(TAG, "sessionProviderPackage=" + session.getStoragePackageName()
                + " syntheticAccount=true syntheticTokens=true");
        Log.i(TAG, "httpHost=" + server.getBindHost()
                + " httpPort=" + server.getPort()
                + " requestCount=" + server.getRequestCount()
                + " mutationCount=" + server.getMutationCount());
        Log.i(TAG, "workManagerStorage=" + workManagerFixture.getStorageIdentity()
                + " scheduleCount=" + testScheduler.getScheduleCount()
                + " workState=" + afterPreflight);

        session.clear();
        assertNull(session.getCurrentUserId());
        databaseFixture.closeAndDelete();
        assertFalse(testContext.getDatabasePath(
                SyncRuntimeDatabaseFixture.DATABASE_NAME
        ).exists());
        databaseFixture = null;
        workManagerFixture.close();
        workManagerFixture = null;
    }

    private Map<String, String> readStartupMetadata() {
        try {
            PackageInfo packageInfo = targetContext.getPackageManager().getPackageInfo(
                    targetPackageName,
                    PackageManager.GET_PROVIDERS | PackageManager.GET_META_DATA
            );
            ProviderInfo startupProvider = null;
            ProviderInfo[] providers = packageInfo.providers;
            if (providers != null) {
                for (ProviderInfo provider : providers) {
                    if ("androidx.startup.InitializationProvider".equals(provider.name)) {
                        startupProvider = provider;
                        break;
                    }
                }
            }
            assertNotNull(
                    "The AndroidX Startup InitializationProvider must remain.",
                    startupProvider
            );
            Map<String, String> metadata = new HashMap<>();
            if (startupProvider.metaData != null) {
                for (String key : startupProvider.metaData.keySet()) {
                    metadata.put(key, String.valueOf(startupProvider.metaData.get(key)));
                }
            }
            return metadata;
        } catch (PackageManager.NameNotFoundException exception) {
            throw new AssertionError("The target package could not be inspected.", exception);
        }
    }

    private void assertNoProductionStorageWasCreated() {
        File productionDatabase = targetContext.getDatabasePath(PRODUCTION_DATABASE_NAME);
        assertFalse(
                "The harness must not create the production Room database: "
                        + productionDatabase,
                productionDatabase.exists()
        );
        File productionWorkDatabase =
                targetContext.getDatabasePath(PRODUCTION_WORK_DATABASE_NAME);
        assertFalse(
                "The harness must not create the production WorkManager database: "
                        + productionWorkDatabase,
                productionWorkDatabase.exists()
        );
        File productionSession = new File(
                new File(targetContext.getDataDir(), "shared_prefs"),
                PRODUCTION_SESSION_FILE_NAME
        );
        assertFalse(
                "The harness must not create production session storage: "
                        + productionSession,
                productionSession.exists()
        );
    }

    private static void assertZeroWorkState(
            String phase,
            SyncRuntimeWorkManagerFixture.WorkStateSnapshot snapshot
    ) {
        assertTrue(
                "Test WorkManager must stay idle at " + phase + ": " + snapshot,
                snapshot.isZero()
        );
    }

    private int getOutboxRowCount() {
        try (android.database.Cursor cursor = database.getOpenHelper()
                .getReadableDatabase()
                .query("SELECT COUNT(*) FROM sync_outbox")) {
            if (!cursor.moveToFirst()) {
                throw new IllegalStateException("Could not read the isolated outbox row count.");
            }
            return cursor.getInt(0);
        }
    }
}
