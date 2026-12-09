package id.mfahmifauzy.formyjob.data.sync;

import android.content.Context;

import androidx.room.Room;

import java.io.File;

import id.mfahmifauzy.formyjob.data.local.TuntasDatabase;

public final class SyncRuntimeDatabaseFixture {
    public static final String DATABASE_NAME = "tuntas_sync_runtime_test";
    private final Context testContext;
    private final TuntasDatabase database;

    public SyncRuntimeDatabaseFixture(Context testContext, String targetPackageName) {
        if (testContext.getPackageName().equals(targetPackageName)) {
            throw new IllegalArgumentException(
                    "Runtime test database must use the instrumentation package."
            );
        }
        if (!(targetPackageName + ".test").equals(testContext.getPackageName())) {
            throw new IllegalArgumentException(
                    "Runtime test database requires the target app's instrumentation context."
            );
        }
        this.testContext = testContext;
        File databaseFile = testContext.getDatabasePath(DATABASE_NAME);
        File databaseDirectory = databaseFile.getParentFile();
        if (databaseDirectory == null) {
            throw new IllegalStateException(
                    "Instrumentation context did not provide a database directory."
            );
        }
        if (!databaseDirectory.exists() && !databaseDirectory.mkdirs()) {
            throw new IllegalStateException(
                    "Could not create isolated instrumentation database directory: "
                            + databaseDirectory.getAbsolutePath()
            );
        }
        if (!databaseDirectory.exists() || !databaseDirectory.isDirectory()) {
            throw new IllegalStateException(
                    "Instrumentation database path is not a directory: "
                            + databaseDirectory.getAbsolutePath()
            );
        }
        database = Room.databaseBuilder(
                testContext,
                TuntasDatabase.class,
                DATABASE_NAME
        ).allowMainThreadQueries().build();
        if (!DATABASE_NAME.equals(database.getOpenHelper().getDatabaseName())) {
            throw new IllegalStateException("Unexpected Room database for runtime test.");
        }
    }

    public TuntasDatabase getDatabase() {
        return database;
    }

    public void closeAndDelete() {
        File databaseFile = testContext.getDatabasePath(DATABASE_NAME);
        database.close();
        if (databaseFile.exists() && !testContext.deleteDatabase(DATABASE_NAME)) {
            throw new IllegalStateException("Could not delete the isolated Room test database.");
        }
    }
}
