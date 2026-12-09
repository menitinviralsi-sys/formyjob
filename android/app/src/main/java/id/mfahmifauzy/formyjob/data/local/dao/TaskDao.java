package id.mfahmifauzy.formyjob.data.local.dao;

import androidx.lifecycle.LiveData;
import androidx.room.Dao;
import androidx.room.Insert;
import androidx.room.OnConflictStrategy;
import androidx.room.Query;

import java.util.List;

import id.mfahmifauzy.formyjob.data.local.entity.CachedTaskEntity;

@Dao
public interface TaskDao {
    @Query("SELECT * FROM cached_tasks WHERE workspaceId = :workspaceId AND matterId = :matterId AND deletedAt IS NULL ORDER BY sequenceNumber ASC, createdAt ASC")
    LiveData<List<CachedTaskEntity>> observeByMatter(String workspaceId, String matterId);

    @Query("SELECT * FROM cached_tasks WHERE workspaceId = :workspaceId AND matterId = :matterId AND id = :taskId LIMIT 1")
    LiveData<CachedTaskEntity> observeDetail(String workspaceId, String matterId, String taskId);

    @Query("SELECT * FROM cached_tasks WHERE workspaceId = :workspaceId AND matterId = :matterId AND id = :taskId LIMIT 1")
    CachedTaskEntity getDetailNow(String workspaceId, String matterId, String taskId);

    @Query("SELECT * FROM cached_tasks WHERE workspaceId = :workspaceId AND matterId = :matterId AND deletedAt IS NULL ORDER BY sequenceNumber ASC, createdAt ASC")
    List<CachedTaskEntity> getByMatterNow(String workspaceId, String matterId);

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    void upsertAll(List<CachedTaskEntity> tasks);

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    void upsert(CachedTaskEntity task);

    @Query("DELETE FROM cached_tasks WHERE workspaceId = :workspaceId AND matterId = :matterId")
    void clearMatter(String workspaceId, String matterId);

    @Query("DELETE FROM cached_tasks WHERE workspaceId = :workspaceId " +
            "AND matterId = :matterId AND NOT EXISTS (SELECT 1 FROM sync_outbox operation " +
            "WHERE operation.clientUserId = :clientUserId " +
            "AND operation.workspaceId = :workspaceId AND operation.entityType = 'task' " +
            "AND operation.syncStatus != 'SYNCED' " +
            "AND (operation.entityId = cached_tasks.id " +
            "OR operation.serverEntityId = cached_tasks.id))")
    void clearMatterExceptPending(
            String workspaceId,
            String matterId,
            String clientUserId
    );

    @Query("DELETE FROM cached_tasks WHERE workspaceId = :workspaceId")
    void clearWorkspace(String workspaceId);

    @Query("DELETE FROM cached_tasks")
    void clear();
}
