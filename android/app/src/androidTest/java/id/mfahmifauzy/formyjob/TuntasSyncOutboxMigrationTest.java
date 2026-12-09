package id.mfahmifauzy.formyjob;

import android.content.Context;

import androidx.sqlite.db.SupportSQLiteDatabase;
import androidx.sqlite.db.SupportSQLiteOpenHelper;
import androidx.sqlite.db.framework.FrameworkSQLiteOpenHelperFactory;
import androidx.test.core.app.ApplicationProvider;
import androidx.test.ext.junit.runners.AndroidJUnit4;

import org.junit.Test;
import org.junit.runner.RunWith;

import id.mfahmifauzy.formyjob.data.local.TuntasDatabase;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertTrue;

@RunWith(AndroidJUnit4.class)
public class TuntasSyncOutboxMigrationTest {
    @Test
    public void migrationFourToSevenPreservesWorkspaceAndCreatesResolutionMetadata()
            throws Exception {
        String databaseName = "sync_outbox_migration_test";
        Context context = ApplicationProvider.getApplicationContext();
        context.deleteDatabase(databaseName);

        SupportSQLiteOpenHelper oldHelper =
                new FrameworkSQLiteOpenHelperFactory().create(
                        SupportSQLiteOpenHelper.Configuration.builder(context)
                                .name(databaseName)
                                .callback(new SupportSQLiteOpenHelper.Callback(4) {
                                    @Override
                                    public void onCreate(SupportSQLiteDatabase db) {
                                        db.execSQL(
                                                "CREATE TABLE cached_workspaces (" +
                                                        "id TEXT NOT NULL PRIMARY KEY, " +
                                                        "name TEXT NOT NULL, " +
                                                        "workspaceType TEXT NOT NULL, " +
                                                        "status TEXT NOT NULL, " +
                                                        "workspaceRole TEXT, " +
                                                        "organizationPosition TEXT, " +
                                                        "mutationsAllowed INTEGER NOT NULL, " +
                                                        "revision INTEGER NOT NULL, " +
                                                        "synchronizedAt INTEGER NOT NULL)"
                                        );
                                        db.execSQL(
                                                "INSERT INTO cached_workspaces VALUES " +
                                                        "('w1','Team','TEAM','ACTIVE','MEMBER'," +
                                                        "'SPV',1,2,100)"
                                        );
                                    }

                                    @Override
                                    public void onUpgrade(
                                            SupportSQLiteDatabase db,
                                            int oldVersion,
                                            int newVersion
                                    ) {
                                    }
                                })
                                .build()
                );
        SupportSQLiteDatabase oldDatabase = oldHelper.getWritableDatabase();
        oldDatabase.close();
        oldHelper.close();

        SupportSQLiteOpenHelper migratedHelper =
                new FrameworkSQLiteOpenHelperFactory().create(
                        SupportSQLiteOpenHelper.Configuration.builder(context)
                                .name(databaseName)
                                .callback(new SupportSQLiteOpenHelper.Callback(7) {
                                    @Override
                                    public void onCreate(SupportSQLiteDatabase db) {
                                    }

                                    @Override
                                    public void onUpgrade(
                                            SupportSQLiteDatabase db,
                                            int oldVersion,
                                            int newVersion
                                    ) {
                                        if (oldVersion == 4 && newVersion == 7) {
                                            TuntasDatabase.MIGRATION_4_5.migrate(db);
                                            TuntasDatabase.MIGRATION_5_6.migrate(db);
                                            TuntasDatabase.MIGRATION_6_7.migrate(db);
                                        }
                                    }
                                })
                                .build()
                );
        SupportSQLiteDatabase migrated = migratedHelper.getWritableDatabase();
        android.database.Cursor workspace = migrated.query(
                "SELECT name, organizationPosition FROM cached_workspaces WHERE id = 'w1'"
        );
        assertTrue(workspace.moveToFirst());
        assertEquals("Team", workspace.getString(0));
        assertEquals("SPV", workspace.getString(1));
        workspace.close();

        android.database.Cursor outbox = migrated.query(
                "SELECT COUNT(*) FROM sqlite_master " +
                        "WHERE type='table' AND name='sync_outbox'"
        );
        assertTrue(outbox.moveToFirst());
        assertEquals(1, outbox.getInt(0));
        outbox.close();
        android.database.Cursor outboxMetadata = migrated.query(
                "SELECT resultRevision, serverRevision, serverSnapshotJson, " +
                        "resolutionStatus, resolutionAction, resolutionOperationId, " +
                        "resolutionPayloadJson, serverConflictId " +
                        "FROM sync_outbox LIMIT 0"
        );
        assertEquals(8, outboxMetadata.getColumnCount());
        outboxMetadata.close();
        migrated.close();
        migratedHelper.close();
        context.deleteDatabase(databaseName);
    }
}
