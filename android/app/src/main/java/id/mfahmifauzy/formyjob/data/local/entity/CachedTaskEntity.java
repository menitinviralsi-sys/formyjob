package id.mfahmifauzy.formyjob.data.local.entity;

import androidx.annotation.NonNull;
import androidx.annotation.Nullable;
import androidx.room.Entity;
import androidx.room.Index;
import androidx.room.PrimaryKey;

@Entity(
        tableName = "cached_tasks",
        indices = {
                @Index("workspaceId"),
                @Index({"workspaceId", "matterId"}),
                @Index({"workspaceId", "matterId", "status"})
        }
)
public class CachedTaskEntity {
    @PrimaryKey
    @NonNull
    public String id;

    @NonNull public String workspaceId;
    @NonNull public String matterId;
    @Nullable public String assigneeUserId;
    @NonNull public String title;
    @Nullable public String description;
    @NonNull public String status;
    @Nullable public Integer sequenceNumber;
    @Nullable public String dueAt;
    public int revision;
    @NonNull public String createdAt;
    @NonNull public String updatedAt;
    @Nullable public String deletedAt;
    @Nullable public String deletedBy;
    public long synchronizedAt;

    public CachedTaskEntity(
            @NonNull String id,
            @NonNull String workspaceId,
            @NonNull String matterId,
            @Nullable String assigneeUserId,
            @NonNull String title,
            @Nullable String description,
            @NonNull String status,
            @Nullable Integer sequenceNumber,
            @Nullable String dueAt,
            int revision,
            @NonNull String createdAt,
            @NonNull String updatedAt,
            @Nullable String deletedAt,
            @Nullable String deletedBy,
            long synchronizedAt
    ) {
        this.id = id;
        this.workspaceId = workspaceId;
        this.matterId = matterId;
        this.assigneeUserId = assigneeUserId;
        this.title = title;
        this.description = description;
        this.status = status;
        this.sequenceNumber = sequenceNumber;
        this.dueAt = dueAt;
        this.revision = revision;
        this.createdAt = createdAt;
        this.updatedAt = updatedAt;
        this.deletedAt = deletedAt;
        this.deletedBy = deletedBy;
        this.synchronizedAt = synchronizedAt;
    }
}
