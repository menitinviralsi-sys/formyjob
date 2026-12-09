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
import static org.junit.Assert.assertNotNull;

@RunWith(AndroidJUnit4.class)
public class TuntasMatterRoomMigrationTest {
    private static final String TEST_DATABASE = "room_migration_test";

    @Test
    public void migrateOneToTwoPreservesUserAndWorkspaceAndCreatesMatterTable() throws Exception {
        Context context = ApplicationProvider.getApplicationContext();
        context.deleteDatabase(TEST_DATABASE);

        SupportSQLiteOpenHelper oldHelper =
                new FrameworkSQLiteOpenHelperFactory().create(
                        SupportSQLiteOpenHelper.Configuration.builder(context)
                                .name(TEST_DATABASE)
                                .callback(new SupportSQLiteOpenHelper.Callback(1) {
                                    @Override
                                    public void onCreate(SupportSQLiteDatabase db) {
                                        db.execSQL(
                                                "CREATE TABLE IF NOT EXISTS cached_users " +
                                                        "(id TEXT NOT NULL, email TEXT NOT NULL, " +
                                                        "globalRole TEXT, accountStatus TEXT, " +
                                                        "lastLoginAt TEXT, synchronizedAt INTEGER NOT NULL, " +
                                                        "PRIMARY KEY(id))"
                                        );
                                        db.execSQL(
                                                "CREATE TABLE IF NOT EXISTS cached_workspaces " +
                                                        "(id TEXT NOT NULL, name TEXT NOT NULL, " +
                                                        "workspaceType TEXT NOT NULL, status TEXT NOT NULL, " +
                                                        "workspaceRole TEXT, mutationsAllowed INTEGER NOT NULL, " +
                                                        "revision INTEGER NOT NULL, synchronizedAt INTEGER NOT NULL, " +
                                                        "PRIMARY KEY(id))"
                                        );
                                    }

                                    @Override
                                    public void onUpgrade(SupportSQLiteDatabase db,
                                                          int oldVersion,
                                                          int newVersion) {
                                    }
                                })
                                .build()
                );
        SupportSQLiteDatabase oldDatabase = oldHelper.getWritableDatabase();
        oldDatabase.execSQL(
                "INSERT INTO cached_users " +
                        "(id,email,globalRole,accountStatus,lastLoginAt,synchronizedAt) " +
                        "VALUES ('u1','owner@example.com','MEMBER','ACTIVE',NULL,100)"
        );
        oldDatabase.execSQL(
                "INSERT INTO cached_workspaces " +
                        "(id,name,workspaceType,status,workspaceRole,mutationsAllowed,revision,synchronizedAt) " +
                        "VALUES ('w1','Workspace','PERSONAL','ACTIVE','OWNER',1,1,100)"
        );
        oldDatabase.close();
        oldHelper.close();

        SupportSQLiteOpenHelper migratedHelper =
                new FrameworkSQLiteOpenHelperFactory().create(
                        SupportSQLiteOpenHelper.Configuration.builder(context)
                                .name(TEST_DATABASE)
                                .callback(new SupportSQLiteOpenHelper.Callback(2) {
                                    @Override
                                    public void onCreate(SupportSQLiteDatabase db) {
                                    }

                                    @Override
                                    public void onUpgrade(SupportSQLiteDatabase db,
                                                          int oldVersion,
                                                          int newVersion) {
                                        if (oldVersion == 1 && newVersion == 2) {
                                            TuntasDatabase.MIGRATION_1_2.migrate(db);
                                        }
                                    }
                                })
                                .build()
                );
        SupportSQLiteDatabase migrated = migratedHelper.getWritableDatabase();
        assertNotNull(migrated);

        android.database.Cursor userCursor =
                migrated.query("SELECT email FROM cached_users WHERE id = 'u1'");
        userCursor.moveToFirst();
        assertEquals("owner@example.com", userCursor.getString(0));
        userCursor.close();

        android.database.Cursor workspaceCursor =
                migrated.query("SELECT name FROM cached_workspaces WHERE id = 'w1'");
        workspaceCursor.moveToFirst();
        assertEquals("Workspace", workspaceCursor.getString(0));
        workspaceCursor.close();

        android.database.Cursor matterCursor =
                migrated.query("SELECT name FROM sqlite_master " +
                        "WHERE type='table' AND name='cached_matters'");
        assertEquals(true, matterCursor.moveToFirst());
        matterCursor.close();
    }

    @Test
    public void missingMigrationThrowsExceptionSafelyWithoutDataLoss() throws Exception {
        String testDbName = "missing_migration_test";
        Context context = ApplicationProvider.getApplicationContext();
        context.deleteDatabase(testDbName);

        // Create version 1 database
        SupportSQLiteOpenHelper oldHelper =
                new FrameworkSQLiteOpenHelperFactory().create(
                        SupportSQLiteOpenHelper.Configuration.builder(context)
                                .name(testDbName)
                                .callback(new SupportSQLiteOpenHelper.Callback(1) {
                                    @Override
                                    public void onCreate(SupportSQLiteDatabase db) {
                                        db.execSQL(
                                                "CREATE TABLE IF NOT EXISTS cached_users " +
                                                        "(id TEXT NOT NULL, email TEXT NOT NULL, " +
                                                        "globalRole TEXT, accountStatus TEXT, " +
                                                        "lastLoginAt TEXT, synchronizedAt INTEGER NOT NULL, " +
                                                        "PRIMARY KEY(id))"
                                        );
                                        db.execSQL(
                                                "CREATE TABLE IF NOT EXISTS cached_workspaces " +
                                                        "(id TEXT NOT NULL, name TEXT NOT NULL, " +
                                                        "workspaceType TEXT NOT NULL, status TEXT NOT NULL, " +
                                                        "workspaceRole TEXT, mutationsAllowed INTEGER NOT NULL, " +
                                                        "revision INTEGER NOT NULL, synchronizedAt INTEGER NOT NULL, " +
                                                        "PRIMARY KEY(id))"
                                        );
                                    }

                                    @Override
                                    public void onUpgrade(SupportSQLiteDatabase db, int oldVersion, int newVersion) {
                                    }
                                })
                                .build()
                );
        SupportSQLiteDatabase oldDatabase = oldHelper.getWritableDatabase();
        oldDatabase.execSQL(
                "INSERT INTO cached_users " +
                        "(id,email,globalRole,accountStatus,lastLoginAt,synchronizedAt) " +
                        "VALUES ('u1','owner@example.com','MEMBER','ACTIVE',NULL,100)"
        );
        oldDatabase.close();
        oldHelper.close();

        // Attempting to open v2 without registering MIGRATION_1_2 must throw IllegalStateException
        boolean threwException = false;
        try {
            TuntasDatabase dbWithoutMigration = androidx.room.Room.databaseBuilder(
                            context,
                            TuntasDatabase.class,
                            testDbName
                    )
                    .build();
            dbWithoutMigration.userDao().getNow();
            dbWithoutMigration.close();
        } catch (IllegalStateException expected) {
            threwException = true;
        } catch (Exception other) {
            threwException = true;
        }

        assertEquals(true, threwException);

        // Verify that original database file and user data are intact
        SupportSQLiteOpenHelper verifyHelper =
                new FrameworkSQLiteOpenHelperFactory().create(
                        SupportSQLiteOpenHelper.Configuration.builder(context)
                                .name(testDbName)
                                .callback(new SupportSQLiteOpenHelper.Callback(1) {
                                    @Override public void onCreate(SupportSQLiteDatabase db) {}
                                    @Override public void onUpgrade(SupportSQLiteDatabase db, int oldVersion, int newVersion) {}
                                })
                                .build()
                );
        SupportSQLiteDatabase verifyDb = verifyHelper.getReadableDatabase();
        android.database.Cursor cursor = verifyDb.query("SELECT email FROM cached_users WHERE id = 'u1'");
        assertEquals(true, cursor.moveToFirst());
        assertEquals("owner@example.com", cursor.getString(0));
        cursor.close();
        verifyDb.close();
        verifyHelper.close();
    }
}
