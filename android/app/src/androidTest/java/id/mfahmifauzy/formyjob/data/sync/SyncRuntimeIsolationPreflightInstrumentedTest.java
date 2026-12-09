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
public final class SyncRuntimeIsolationPreflightInstrumentedTest {
    private static final String TAG = "SyncRuntimePreflight";
    private static final String ACCOUNT = "runtime-preflight-account";

    private Context testContext;
    private String targetPackageName;
    private SyncRuntimeDatabaseFixture databaseFixture;
    private TuntasDatabase database;
    private SyncRuntimeTestSession session;
    private SyncRuntimeHttpHarness server;
    private SyncRuntimeWorkerTestDependencies dependencies;

    @Before
    public void setUp() throws Exception {
        assertTrue(
                "Isolation preflight must run on the configured Google managed emulator.",
                Build.FINGERPRINT.startsWith("google/sdk_gphone")
        );
        assertEquals("Isolation preflight expects API 37.", 37, Build.VERSION.SDK_INT);
        testContext = InstrumentationRegistry.getInstrumentation().getContext();
        targetPackageName = InstrumentationRegistry.getInstrumentation()
                .getTargetContext().getPackageName();
        assertNotSame(
                "Instrumentation context must not be the target application context.",
                InstrumentationRegistry.getInstrumentation().getTargetContext(),
                testContext
        );
        assertFalse(targetPackageName.equals(testContext.getPackageName()));

        databaseFixture = new SyncRuntimeDatabaseFixture(testContext, targetPackageName);
        File databaseDirectory = testContext.getDatabasePath(
                SyncRuntimeDatabaseFixture.DATABASE_NAME
        ).getParentFile();
        assertNotNull("Instrumentation context must provide a database directory.",
                databaseDirectory);
        assertTrue("Instrumentation database directory was not created.",
                databaseDirectory.exists());
        assertTrue("Instrumentation database path is not a directory.",
                databaseDirectory.isDirectory());
        Log.i(TAG, "databaseDirectoryExists=" + databaseDirectory.exists()
                + " databaseDirectoryIsDirectory=" + databaseDirectory.isDirectory());
        database = databaseFixture.getDatabase();
        database.getOpenHelper().getWritableDatabase();
        assertEquals(
                SyncRuntimeDatabaseFixture.DATABASE_NAME,
                database.getOpenHelper().getDatabaseName()
        );
        File testDatabaseFile = testContext.getDatabasePath(
                SyncRuntimeDatabaseFixture.DATABASE_NAME
        );
        assertTrue("The isolated Room database was not created.", testDatabaseFile.exists());

        session = new SyncRuntimeTestSession(testContext, targetPackageName);
        session.signInAs(ACCOUNT);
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
    }

    @After
    public void tearDown() throws Exception {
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
    public void verifiesIsolationBoundariesWithoutRunningWork() throws Exception {
        assertEquals(testContext.getPackageName(), session.getStoragePackageName());
        assertFalse(targetPackageName.equals(session.getStoragePackageName()));
        assertEquals(ACCOUNT, dependencies.getCurrentUserId());
        assertTrue(session.getAccessToken().startsWith("tuntas-test-access:"));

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

        String baseUrl = dependencies.getSyncApiBaseUrl();
        HttpUrl parsedBaseUrl = HttpUrl.parse(baseUrl);
        assertNotNull(parsedBaseUrl);
        assertEquals("127.0.0.1", server.getBindHost());
        assertEquals("127.0.0.1", parsedBaseUrl.host());
        assertTrue(server.getPort() > 0);
        assertEquals(server.getPort(), parsedBaseUrl.port());
        boolean productionBaseUrlUsed = baseUrl.equals(BuildConfig.API_BASE_URL);
        assertFalse(productionBaseUrlUsed);

        assertEquals(0, server.getRequestCount());
        assertEquals(0, database.syncOutboxDao().getOutstanding(ACCOUNT).size());
        server.assertRequestsWereLoopbackOnly();

        Log.i(TAG, "managedApi=" + Build.VERSION.SDK_INT
                + " fingerprint=" + Build.FINGERPRINT);
        Log.i(TAG, "instrumentationPackage=" + testContext.getPackageName()
                + " targetPackage=" + targetPackageName);
        Log.i(TAG, "roomDatabase=" + database.getOpenHelper().getDatabaseName()
                + " testDatabaseExists=" + new File(testContext.getDatabasePath(
                SyncRuntimeDatabaseFixture.DATABASE_NAME
        ).getAbsolutePath()).exists());
        Log.i(TAG, "sessionProviderPackage=" + session.getStoragePackageName()
                + " accountFixture=" + session.getCurrentUserId()
                + " syntheticToken=true");
        Log.i(TAG, "httpHost=" + server.getBindHost()
                + " httpPort=" + server.getPort()
                + " requestCount=" + server.getRequestCount()
                + " productionBaseUrlUsed=" + productionBaseUrlUsed);

        session.clear();
        assertNull(session.getCurrentUserId());
        databaseFixture.closeAndDelete();
        assertFalse(testContext.getDatabasePath(
                SyncRuntimeDatabaseFixture.DATABASE_NAME
        ).exists());
        databaseFixture = null;
    }
}
