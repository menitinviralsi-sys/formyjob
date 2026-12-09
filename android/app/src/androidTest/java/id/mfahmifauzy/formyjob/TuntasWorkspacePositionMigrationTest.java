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
public class TuntasWorkspacePositionMigrationTest {
    @Test
    public void migrationThreeToFourPreservesWorkspaceAndAddsOrganizationPosition()
            throws Exception {
        String databaseName = "workspace_position_migration_test";
        Context context = ApplicationProvider.getApplicationContext();
        context.deleteDatabase(databaseName);

        SupportSQLiteOpenHelper oldHelper =
                new FrameworkSQLiteOpenHelperFactory().create(
                        SupportSQLiteOpenHelper.Configuration.builder(context)
                                .name(databaseName)
                                .callback(new SupportSQLiteOpenHelper.Callback(3) {
                                    @Override
                                    public void onCreate(SupportSQLiteDatabase db) {
                                        db.execSQL(
                                                "CREATE TABLE cached_workspaces (" +
                                                        "id TEXT NOT NULL PRIMARY KEY, " +
                                                        "name TEXT NOT NULL, " +
                                                        "workspaceType TEXT NOT NULL, " +
                                                        "status TEXT NOT NULL, " +
                                                        "workspaceRole TEXT, " +
                                                        "mutationsAllowed INTEGER NOT NULL, " +
                                                        "revision INTEGER NOT NULL, " +
                                                        "synchronizedAt INTEGER NOT NULL)"
                                        );
                                        db.execSQL(
                                                "INSERT INTO cached_workspaces VALUES " +
                                                        "('w1','Team','TEAM','ACTIVE','ADMIN',1,2,100)"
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
                                .callback(new SupportSQLiteOpenHelper.Callback(4) {
                                    @Override
                                    public void onCreate(SupportSQLiteDatabase db) {
                                    }

                                    @Override
                                    public void onUpgrade(
                                            SupportSQLiteDatabase db,
                                            int oldVersion,
                                            int newVersion
                                    ) {
                                        if (oldVersion == 3 && newVersion == 4) {
                                            TuntasDatabase.MIGRATION_3_4.migrate(db);
                                        }
                                    }
                                })
                                .build()
                );
        SupportSQLiteDatabase migrated = migratedHelper.getWritableDatabase();
        android.database.Cursor cursor = migrated.query(
                "SELECT name, workspaceRole, organizationPosition " +
                        "FROM cached_workspaces WHERE id = 'w1'"
        );
        assertTrue(cursor.moveToFirst());
        assertEquals("Team", cursor.getString(0));
        assertEquals("ADMIN", cursor.getString(1));
        assertTrue(cursor.isNull(2));
        cursor.close();
        migrated.execSQL(
                "UPDATE cached_workspaces SET organizationPosition='MANAGER' " +
                        "WHERE id='w1'"
        );
        android.database.Cursor updated = migrated.query(
                "SELECT organizationPosition FROM cached_workspaces WHERE id='w1'"
        );
        assertTrue(updated.moveToFirst());
        assertEquals("MANAGER", updated.getString(0));
        updated.close();
        migrated.close();
        migratedHelper.close();
        context.deleteDatabase(databaseName);
    }
}
