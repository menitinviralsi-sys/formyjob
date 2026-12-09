package id.mfahmifauzy.formyjob.data.sync;

import android.content.Context;
import android.os.Build;
import android.util.Log;

import androidx.test.ext.junit.runners.AndroidJUnit4;
import androidx.test.platform.app.InstrumentationRegistry;

import org.junit.After;
import org.junit.Before;
import org.junit.Test;
import org.junit.runner.RunWith;

import java.io.File;
import java.util.Locale;

import id.mfahmifauzy.formyjob.BuildConfig;
import id.mfahmifauzy.formyjob.data.local.TuntasDatabase;
import okhttp3.HttpUrl;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertNotNull;
import static org.junit.Assert.assertNotSame;
import static org.junit.Assert.assertNull;
import static org.junit.Assert.assertTrue;

@RunWith(AndroidJUnit4.class)
public final class SyncRuntimePhysicalIsolationPreflightInstrumentedTest {
    private static final String TAG = "SyncPhysicalPreflight";
    private static final String ACCOUNT = "physical-runtime-preflight-account";

    private Context testContext;
    private String targetPackageName;
    private SyncRuntimeDatabaseFixture databaseFixture;
    private TuntasDatabase database;
    private SyncRuntimeTestSession session;
    private SyncRuntimeHttpHarness server;
    private SyncRuntimeWorkerTestDependencies dependencies;
    private SyncRuntimeWorkManagerFixture workManagerFixture;

    @Before
    public void verifyPhysicalDeviceBeforeOpeningTestStorage() {
        assertTrue(
                "Physical preflight requires a TECNO device.",
                Build.MANUFACTURER.toUpperCase(Locale.ROOT).contains("TECNO")
        );
        assertTrue(
                "Physical preflight requires the TECNO KM7 model.",
                Build.MODEL.toUpperCase(Locale.ROOT).contains("KM7")
        );
        assertEquals("Physical preflight requires Android API 35.", 35, Build.VERSION.SDK_INT);

        testContext = InstrumentationRegistry.getInstrumentation().getContext();
        Context targetContext = InstrumentationRegistry.getInstrumentation().getTargetContext();
        targetPackageName = targetContext.getPackageName();
        assertNotSame(
                "Instrumentation context must not be the target application context.",
                targetContext,
                testContext
        );
        assertEquals(targetPackageName + ".test", testContext.getPackageName());
        assertFalse(targetPackageName.equals(testContext.getPackageName()));
    }

    @After
    public void cleanOnlyNamedTestResources() throws Exception {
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
    public void verifiesPhysicalIsolationWithoutSchedulingWork() throws Exception {
        databaseFixture = new SyncRuntimeDatabaseFixture(testContext, targetPackageName);
        File databaseFile = testContext.getDatabasePath(
                SyncRuntimeDatabaseFixture.DATABASE_NAME
        );
        assertTrue("The instrumentation database directory must exist.",
                databaseFile.getParentFile().isDirectory());
        assertTrue(databaseFile.getCanonicalPath().startsWith(
                testContext.getDataDir().getCanonicalPath() + File.separator
        ));

        database = databaseFixture.getDatabase();
        database.getOpenHelper().getWritableDatabase();
        assertEquals(
                SyncRuntimeDatabaseFixture.DATABASE_NAME,
                database.getOpenHelper().getDatabaseName()
        );
        assertEquals(0, getOutboxRowCount());

        session = new SyncRuntimeTestSession(testContext, targetPackageName);
        session.signInAs(ACCOUNT);
        File sessionPreferencesFile = new File(
                new File(testContext.getDataDir(), "shared_prefs"),
                SyncRuntimeTestSession.PREFERENCES_NAME + ".xml"
        );
        assertEquals(
                SyncRuntimeTestSession.PREFERENCES_NAME + ".xml",
                sessionPreferencesFile.getName()
        );
        assertTrue(sessionPreferencesFile.isFile());
        assertEquals(testContext.getPackageName(), session.getStoragePackageName());
        assertEquals(ACCOUNT, session.getCurrentUserId());
        assertTrue(session.getAccessToken().startsWith("tuntas-test-access:"));
        assertTrue(session.getRefreshToken().startsWith("tuntas-test-refresh:"));

        server = new SyncRuntimeHttpHarness(session);
        dependencies = new SyncRuntimeWorkerTestDependencies(
                testContext,
                database,
                session,
                server,
                System.currentTimeMillis(),
                new SyncRuntimeTestScheduler()
        );

        SyncRuntimeTestWorkerFactory workerFactory =
                new SyncRuntimeTestWorkerFactory(dependencies);
        workerFactory.validateDatabase(database);
        boolean productionDatabaseRejected = false;
        try {
            SyncRuntimeTestWorkerFactory.validateDatabaseName("tuntas_local_cache");
        } catch (IllegalStateException expected) {
            productionDatabaseRejected = true;
        }
        assertTrue(
                "WorkerFactory must reject the production database name without opening it.",
                productionDatabaseRejected
        );

        workManagerFixture = new SyncRuntimeWorkManagerFixture(
                testContext,
                targetPackageName,
                workerFactory
        );
        SyncRuntimeWorkManagerFixture.WorkStateSnapshot beforePreflight =
                workManagerFixture.snapshot();
        assertZeroWorkState("beforePreflight", beforePreflight);
        Log.i(TAG, "workManagerStorage=" + workManagerFixture.getStorageIdentity());
        Log.i(TAG, "workStateBefore=" + beforePreflight);

        String baseUrl = dependencies.getSyncApiBaseUrl();
        HttpUrl parsedBaseUrl = HttpUrl.parse(baseUrl);
        assertNotNull(parsedBaseUrl);
        assertEquals("127.0.0.1", server.getBindHost());
        assertEquals("127.0.0.1", parsedBaseUrl.host());
        assertTrue(server.getPort() > 0);
        assertEquals(server.getPort(), parsedBaseUrl.port());
        assertFalse(baseUrl.equals(BuildConfig.API_BASE_URL));

        assertEquals(0, server.getRequestCount());
        assertEquals(0, server.getMutationCount());
        assertEquals(0, server.getDuplicateRequestCount());
        assertEquals(0, server.getDuplicateMutationCount());
        assertEquals(0, getOutboxRowCount());
        server.assertRequestsWereLoopbackOnly();

        Log.i(TAG, "apiLevel=" + Build.VERSION.SDK_INT
                + " manufacturer=" + Build.MANUFACTURER
                + " model=" + Build.MODEL);
        Log.i(TAG, "instrumentationPackage=" + testContext.getPackageName()
                + " targetPackage=" + targetPackageName);
        Log.i(TAG, "roomDatabase=" + database.getOpenHelper().getDatabaseName()
                + " outboxRows=" + getOutboxRowCount());
        Log.i(TAG, "sessionProviderPackage=" + session.getStoragePackageName()
                + " syntheticAccount=true syntheticTokens=true");
        Log.i(TAG, "httpHost=" + server.getBindHost()
                + " httpPort=" + server.getPort()
                + " requestCount=" + server.getRequestCount()
                + " mutationCount=" + server.getMutationCount());

        SyncRuntimeWorkManagerFixture.WorkStateSnapshot afterPreflight =
                workManagerFixture.snapshot();
        assertZeroWorkState("afterPreflight", afterPreflight);
        assertSameWorkState("preflight", beforePreflight, afterPreflight);
        assertEquals(
                "No test Worker may be created during the preflight.",
                0,
                workerFactory.getCreatedWorkerCount()
        );
        Log.i(TAG, "workStateAfter=" + afterPreflight
                + " createdWorkers=" + workerFactory.getCreatedWorkerCount());
        workManagerFixture.close();
        workManagerFixture = null;

        session.clear();
        assertNull(session.getCurrentUserId());
        databaseFixture.closeAndDelete();
        assertFalse(databaseFile.exists());
        databaseFixture = null;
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

    private static void assertSameWorkState(
            String phase,
            SyncRuntimeWorkManagerFixture.WorkStateSnapshot before,
            SyncRuntimeWorkManagerFixture.WorkStateSnapshot after
    ) {
        assertEquals(
                "totalWorkSpecs changed during " + phase,
                before.totalWorkSpecs,
                after.totalWorkSpecs
        );
        assertEquals(
                "unfinishedWork changed during " + phase,
                before.unfinishedWork,
                after.unfinishedWork
        );
        assertEquals(
                "scheduledWork changed during " + phase,
                before.scheduledWork,
                after.scheduledWork
        );
        assertEquals(
                "runningWork changed during " + phase,
                before.runningWork,
                after.runningWork
        );
        assertEquals(
                "recentlyCompletedWork changed during " + phase,
                before.recentlyCompletedWork,
                after.recentlyCompletedWork
        );
        assertEquals(
                "createdWorkers changed during " + phase,
                before.createdWorkers,
                after.createdWorkers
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
