package id.mfahmifauzy.formyjob.data.local.dao;

import androidx.lifecycle.LiveData;
import androidx.room.Dao;
import androidx.room.Insert;
import androidx.room.OnConflictStrategy;
import androidx.room.Query;

import java.util.List;

import id.mfahmifauzy.formyjob.data.local.entity.CachedMatterEntity;

@Dao
public interface MatterDao {
    @Query("SELECT * FROM cached_matters " +
            "WHERE workspaceId = :workspaceId AND deletedAt IS NULL " +
            "ORDER BY updatedAt DESC")
    LiveData<List<CachedMatterEntity>> observeByWorkspace(String workspaceId);

    @Query("SELECT * FROM cached_matters " +
            "WHERE workspaceId = :workspaceId AND deletedAt IS NULL " +
            "AND (:status IS NULL OR status = :status) " +
            "AND (:priority IS NULL OR priority = :priority) " +
            "AND (:category IS NULL OR category = :category) " +
            "AND (:search IS NULL OR title LIKE '%' || :search || '%') " +
            "ORDER BY updatedAt DESC")
    LiveData<List<CachedMatterEntity>> observeFiltered(
            String workspaceId,
            String status,
            String priority,
            String category,
            String search
    );

    @Query("SELECT * FROM cached_matters " +
            "WHERE workspaceId = :workspaceId AND id = :matterId LIMIT 1")
    LiveData<CachedMatterEntity> observeByWorkspaceAndId(String workspaceId, String matterId);

    @Query("SELECT * FROM cached_matters " +
            "WHERE workspaceId = :workspaceId AND id = :matterId LIMIT 1")
    CachedMatterEntity getByWorkspaceAndIdNow(String workspaceId, String matterId);

    @Query("SELECT * FROM cached_matters WHERE workspaceId = :workspaceId " +
            "AND deletedAt IS NULL ORDER BY updatedAt DESC")
    List<CachedMatterEntity> getByWorkspaceNow(String workspaceId);

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    void upsertAll(List<CachedMatterEntity> matters);

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    void upsert(CachedMatterEntity matter);

    @Query("DELETE FROM cached_matters WHERE workspaceId = :workspaceId")
    void clearWorkspace(String workspaceId);

    @Query("DELETE FROM cached_matters WHERE workspaceId = :workspaceId " +
            "AND NOT EXISTS (SELECT 1 FROM sync_outbox operation " +
            "WHERE operation.clientUserId = :clientUserId " +
            "AND operation.workspaceId = :workspaceId " +
            "AND operation.entityType = 'matter' " +
            "AND operation.syncStatus != 'SYNCED' " +
            "AND (operation.entityId = cached_matters.id " +
            "OR operation.serverEntityId = cached_matters.id))")
    void clearWorkspaceExceptPending(String workspaceId, String clientUserId);

    @Query("DELETE FROM cached_matters")
    void clear();
}
