package id.mfahmifauzy.formyjob.data.local.dao;

import androidx.lifecycle.LiveData;
import androidx.room.Dao;
import androidx.room.Insert;
import androidx.room.OnConflictStrategy;
import androidx.room.Query;

import java.util.List;

import id.mfahmifauzy.formyjob.data.local.entity.CachedWorkspaceEntity;

@Dao
public interface WorkspaceDao {
    @Query("SELECT * FROM cached_workspaces ORDER BY workspaceType DESC, name ASC")
    LiveData<List<CachedWorkspaceEntity>> observeAll();

    @Query("SELECT * FROM cached_workspaces WHERE id = :workspaceId LIMIT 1")
    LiveData<CachedWorkspaceEntity> observeById(String workspaceId);

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    void upsertAll(List<CachedWorkspaceEntity> workspaces);

    @Query("DELETE FROM cached_workspaces")
    void clear();

    @Query("SELECT * FROM cached_workspaces ORDER BY workspaceType DESC, name ASC")
    List<CachedWorkspaceEntity> getAllNow();

    @Query("SELECT * FROM cached_workspaces WHERE id = :workspaceId LIMIT 1")
    CachedWorkspaceEntity getByIdNow(String workspaceId);
}
