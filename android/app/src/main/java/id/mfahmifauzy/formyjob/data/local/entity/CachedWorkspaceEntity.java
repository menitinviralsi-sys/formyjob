package id.mfahmifauzy.formyjob.data.local.entity;

import androidx.annotation.NonNull;
import androidx.room.Entity;
import androidx.room.Ignore;
import androidx.room.PrimaryKey;

@Entity(tableName = "cached_workspaces")
public class CachedWorkspaceEntity {
    @PrimaryKey
    @NonNull
    public String id;

    @NonNull
    public String name;

    @NonNull
    public String workspaceType;

    @NonNull
    public String status;

    public String workspaceRole;
    public String organizationPosition;
    public boolean mutationsAllowed;
    public int revision;
    public long synchronizedAt;

    @Ignore
    public CachedWorkspaceEntity(@NonNull String id, @NonNull String name,
                                 @NonNull String workspaceType, @NonNull String status,
                                 String workspaceRole, boolean mutationsAllowed,
                                 int revision, long synchronizedAt) {
        this(
                id,
                name,
                workspaceType,
                status,
                workspaceRole,
                null,
                mutationsAllowed,
                revision,
                synchronizedAt
        );
    }

    public CachedWorkspaceEntity(@NonNull String id, @NonNull String name,
                                 @NonNull String workspaceType, @NonNull String status,
                                 String workspaceRole, String organizationPosition,
                                 boolean mutationsAllowed, int revision,
                                 long synchronizedAt) {
        this.id = id;
        this.name = name;
        this.workspaceType = workspaceType;
        this.status = status;
        this.workspaceRole = workspaceRole;
        this.organizationPosition = organizationPosition;
        this.mutationsAllowed = mutationsAllowed;
        this.revision = revision;
        this.synchronizedAt = synchronizedAt;
    }
}
