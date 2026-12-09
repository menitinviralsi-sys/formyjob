package id.mfahmifauzy.formyjob.data.local.entity;

import androidx.annotation.NonNull;
import androidx.room.Entity;
import androidx.room.PrimaryKey;

@Entity(tableName = "cached_users")
public class CachedUserEntity {
    @PrimaryKey
    @NonNull
    public String id;

    @NonNull
    public String email;

    public String globalRole;
    public String accountStatus;
    public String lastLoginAt;
    public long synchronizedAt;

    public CachedUserEntity(@NonNull String id, @NonNull String email,
                            String globalRole, String accountStatus,
                            String lastLoginAt, long synchronizedAt) {
        this.id = id;
        this.email = email;
        this.globalRole = globalRole;
        this.accountStatus = accountStatus;
        this.lastLoginAt = lastLoginAt;
        this.synchronizedAt = synchronizedAt;
    }
}
