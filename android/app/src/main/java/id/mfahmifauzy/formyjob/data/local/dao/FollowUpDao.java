package id.mfahmifauzy.formyjob.data.local.dao;

import androidx.lifecycle.LiveData;
import androidx.room.Dao;
import androidx.room.Insert;
import androidx.room.OnConflictStrategy;
import androidx.room.Query;

import java.util.List;

import id.mfahmifauzy.formyjob.data.local.entity.CachedFollowUpEntity;

@Dao
public interface FollowUpDao {
    @Query("SELECT * FROM cached_follow_ups WHERE workspaceId = :workspaceId AND matterId = :matterId AND deletedAt IS NULL ORDER BY dueAt ASC, createdAt ASC")
    LiveData<List<CachedFollowUpEntity>> observeByMatter(String workspaceId, String matterId);

    @Query("SELECT * FROM cached_follow_ups WHERE workspaceId = :workspaceId AND matterId = :matterId AND id = :followUpId LIMIT 1")
    LiveData<CachedFollowUpEntity> observeDetail(String workspaceId, String matterId, String followUpId);

    @Query("SELECT * FROM cached_follow_ups WHERE workspaceId = :workspaceId AND matterId = :matterId AND id = :followUpId LIMIT 1")
    CachedFollowUpEntity getDetailNow(String workspaceId, String matterId, String followUpId);

    @Query("SELECT * FROM cached_follow_ups WHERE workspaceId = :workspaceId AND matterId = :matterId AND deletedAt IS NULL ORDER BY dueAt ASC, createdAt ASC")
    List<CachedFollowUpEntity> getByMatterNow(String workspaceId, String matterId);

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    void upsertAll(List<CachedFollowUpEntity> followUps);

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    void upsert(CachedFollowUpEntity followUp);

    @Query("DELETE FROM cached_follow_ups WHERE workspaceId = :workspaceId AND matterId = :matterId")
    void clearMatter(String workspaceId, String matterId);

    @Query("DELETE FROM cached_follow_ups WHERE workspaceId = :workspaceId " +
            "AND matterId = :matterId AND NOT EXISTS (SELECT 1 FROM sync_outbox operation " +
            "WHERE operation.clientUserId = :clientUserId " +
            "AND operation.workspaceId = :workspaceId " +
            "AND operation.entityType = 'follow_up' " +
            "AND operation.syncStatus != 'SYNCED' " +
            "AND (operation.entityId = cached_follow_ups.id " +
            "OR operation.serverEntityId = cached_follow_ups.id))")
    void clearMatterExceptPending(
            String workspaceId,
            String matterId,
            String clientUserId
    );

    @Query("DELETE FROM cached_follow_ups WHERE workspaceId = :workspaceId")
    void clearWorkspace(String workspaceId);

    @Query("DELETE FROM cached_follow_ups")
    void clear();
}
