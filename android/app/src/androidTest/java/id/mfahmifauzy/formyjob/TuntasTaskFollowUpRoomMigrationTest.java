package id.mfahmifauzy.formyjob;

import android.content.Context;

import androidx.room.Room;
import androidx.sqlite.db.SupportSQLiteDatabase;
import androidx.sqlite.db.SupportSQLiteOpenHelper;
import androidx.sqlite.db.framework.FrameworkSQLiteOpenHelperFactory;
import androidx.test.core.app.ApplicationProvider;
import androidx.test.ext.junit.runners.AndroidJUnit4;

import org.junit.Test;
import org.junit.runner.RunWith;

import id.mfahmifauzy.formyjob.data.local.TuntasDatabase;
import id.mfahmifauzy.formyjob.data.local.entity.CachedTaskEntity;
import id.mfahmifauzy.formyjob.data.local.entity.CachedFollowUpEntity;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertNotNull;
import static org.junit.Assert.assertTrue;

@RunWith(AndroidJUnit4.class)
public class TuntasTaskFollowUpRoomMigrationTest {
    private static final String TEST_DATABASE = "room_task_follow_up_migration_test";

    @Test
    public void migrateTwoToThreePreservesMatterAndCreatesTaskFollowUpTables()
            throws Exception {
        Context context = ApplicationProvider.getApplicationContext();
        context.deleteDatabase(TEST_DATABASE);

        SupportSQLiteOpenHelper oldHelper =
                new FrameworkSQLiteOpenHelperFactory().create(
                        SupportSQLiteOpenHelper.Configuration.builder(context)
                                .name(TEST_DATABASE)
                                .callback(new SupportSQLiteOpenHelper.Callback(2) {
                                    @Override
                                    public void onCreate(SupportSQLiteDatabase db) {
                                        createV2Tables(db);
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
        SupportSQLiteDatabase oldDatabase =
                oldHelper.getWritableDatabase();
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
        oldDatabase.execSQL(
                "INSERT INTO cached_matters " +
                        "(id,workspaceId,ownerUserId,creatorUserId,personalWorkspaceId,teamWorkspaceId," +
                        "category,priority,status,title,description,dueAt,revision,createdAt,updatedAt," +
                        "deletedAt,deletedBy,totalTasks,completedTasks,pendingTasks,progressPercentage,synchronizedAt) " +
                        "VALUES ('m1','w1','u1','u1','w1',NULL,'LEGAL','MEDIUM','OPEN','Matter',NULL,NULL," +
                        "1,'2026-11-30T10:00:00Z','2026-11-30T10:00:00Z',NULL,NULL,0,0,0,0,100)"
        );
        oldDatabase.close();
        oldHelper.close();

        SupportSQLiteOpenHelper migratedHelper =
                new FrameworkSQLiteOpenHelperFactory().create(
                        SupportSQLiteOpenHelper.Configuration.builder(context)
                                .name(TEST_DATABASE)
                                .callback(new SupportSQLiteOpenHelper.Callback(3) {
                                    @Override
                                    public void onCreate(SupportSQLiteDatabase db) {
                                    }

                                    @Override
                                    public void onUpgrade(
                                            SupportSQLiteDatabase db,
                                            int oldVersion,
                                            int newVersion
                                    ) {
                                        if (oldVersion == 2 && newVersion == 3) {
                                            TuntasDatabase.MIGRATION_2_3.migrate(db);
                                        }
                                    }
                                })
                                .build()
                );
        SupportSQLiteDatabase migrated =
                migratedHelper.getWritableDatabase();
        assertNotNull(migrated);

        android.database.Cursor user =
                migrated.query(
                        "SELECT email FROM cached_users WHERE id = 'u1'"
                );
        assertTrue(user.moveToFirst());
        assertEquals("owner@example.com", user.getString(0));
        user.close();

        android.database.Cursor workspace =
                migrated.query(
                        "SELECT name FROM cached_workspaces WHERE id = 'w1'"
                );
        assertTrue(workspace.moveToFirst());
        assertEquals("Workspace", workspace.getString(0));
        workspace.close();

        android.database.Cursor matter =
                migrated.query(
                        "SELECT title FROM cached_matters WHERE id = 'm1'"
                );
        assertTrue(matter.moveToFirst());
        assertEquals("Matter", matter.getString(0));
        matter.close();

        android.database.Cursor taskTable =
                migrated.query(
                        "SELECT name FROM sqlite_master " +
                                "WHERE type='table' AND name='cached_tasks'"
                );
        assertTrue(taskTable.moveToFirst());
        taskTable.close();

        android.database.Cursor followUpTable =
                migrated.query(
                        "SELECT name FROM sqlite_master " +
                                "WHERE type='table' AND name='cached_follow_ups'"
                );
        assertTrue(followUpTable.moveToFirst());
        followUpTable.close();

        migratedHelper.close();
    }

    @Test
    public void missingMigrationTwoToThreeThrowsWithoutDataLoss()
            throws Exception {
        Context context = ApplicationProvider.getApplicationContext();
        String databaseName = "missing_migration_two_to_three";
        context.deleteDatabase(databaseName);

        SupportSQLiteOpenHelper oldHelper =
                new FrameworkSQLiteOpenHelperFactory().create(
                        SupportSQLiteOpenHelper.Configuration.builder(context)
                                .name(databaseName)
                                .callback(new SupportSQLiteOpenHelper.Callback(2) {
                                    @Override
                                    public void onCreate(SupportSQLiteDatabase db) {
                                        createV2Tables(db);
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
        SupportSQLiteDatabase oldDatabase =
                oldHelper.getWritableDatabase();
        oldDatabase.execSQL(
                "INSERT INTO cached_users " +
                        "(id,email,globalRole,accountStatus,lastLoginAt,synchronizedAt) " +
                        "VALUES ('u1','owner@example.com','MEMBER','ACTIVE',NULL,100)"
        );
        oldDatabase.close();
        oldHelper.close();

        boolean threwException = false;
        try {
            TuntasDatabase database =
                    Room.databaseBuilder(
                                    context,
                                    TuntasDatabase.class,
                                    databaseName
                            )
                            .addMigrations(TuntasDatabase.MIGRATION_1_2)
                            .build();
            database.userDao().getNow();
            database.close();
        } catch (Exception expected) {
            threwException = true;
        }
        assertTrue(threwException);

        SupportSQLiteOpenHelper verifyHelper =
                new FrameworkSQLiteOpenHelperFactory().create(
                        SupportSQLiteOpenHelper.Configuration.builder(context)
                                .name(databaseName)
                                .callback(new SupportSQLiteOpenHelper.Callback(2) {
                                    @Override
                                    public void onCreate(SupportSQLiteDatabase db) {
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
        SupportSQLiteDatabase verify =
                verifyHelper.getReadableDatabase();
        android.database.Cursor cursor =
                verify.query(
                        "SELECT email FROM cached_users WHERE id = 'u1'"
                );
        assertTrue(cursor.moveToFirst());
        assertEquals("owner@example.com", cursor.getString(0));
        cursor.close();
        verify.close();
        verifyHelper.close();
    }

    private static void createV2Tables(SupportSQLiteDatabase db) {
        db.execSQL(
                "CREATE TABLE IF NOT EXISTS cached_users " +
                        "(id TEXT NOT NULL, email TEXT NOT NULL, " +
                        "globalRole TEXT, accountStatus TEXT, lastLoginAt TEXT, " +
                        "synchronizedAt INTEGER NOT NULL, PRIMARY KEY(id))"
        );
        db.execSQL(
                "CREATE TABLE IF NOT EXISTS cached_workspaces " +
                        "(id TEXT NOT NULL, name TEXT NOT NULL, " +
                        "workspaceType TEXT NOT NULL, status TEXT NOT NULL, " +
                        "workspaceRole TEXT, mutationsAllowed INTEGER NOT NULL, " +
                        "revision INTEGER NOT NULL, synchronizedAt INTEGER NOT NULL, " +
                        "PRIMARY KEY(id))"
        );
        db.execSQL(
                "CREATE TABLE IF NOT EXISTS cached_matters " +
                        "(id TEXT NOT NULL, workspaceId TEXT NOT NULL, " +
                        "ownerUserId TEXT NOT NULL, creatorUserId TEXT NOT NULL, " +
                        "personalWorkspaceId TEXT, teamWorkspaceId TEXT, " +
                        "category TEXT NOT NULL, priority TEXT NOT NULL, " +
                        "status TEXT NOT NULL, title TEXT NOT NULL, " +
                        "description TEXT, dueAt TEXT, revision INTEGER NOT NULL, " +
                        "createdAt TEXT NOT NULL, updatedAt TEXT NOT NULL, " +
                        "deletedAt TEXT, deletedBy TEXT, totalTasks INTEGER NOT NULL, " +
                        "completedTasks INTEGER NOT NULL, pendingTasks INTEGER NOT NULL, " +
                        "progressPercentage INTEGER NOT NULL, synchronizedAt INTEGER NOT NULL, " +
                        "PRIMARY KEY(id))"
        );
    }
}
