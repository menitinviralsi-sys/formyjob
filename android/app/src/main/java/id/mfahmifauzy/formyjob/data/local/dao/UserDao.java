package id.mfahmifauzy.formyjob.data.local.dao;

import androidx.lifecycle.LiveData;
import androidx.room.Dao;
import androidx.room.Insert;
import androidx.room.OnConflictStrategy;
import androidx.room.Query;

import id.mfahmifauzy.formyjob.data.local.entity.CachedUserEntity;

@Dao
public interface UserDao {
    @Query("SELECT * FROM cached_users LIMIT 1")
    LiveData<CachedUserEntity> observeCurrentUser();

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    void upsert(CachedUserEntity user);

    @Query("DELETE FROM cached_users")
    void clear();

    @Query("SELECT * FROM cached_users LIMIT 1")
    CachedUserEntity getNow();
}
