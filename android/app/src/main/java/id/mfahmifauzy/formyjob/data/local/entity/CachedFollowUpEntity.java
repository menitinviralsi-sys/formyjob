package id.mfahmifauzy.formyjob.data.local.entity;

import androidx.annotation.NonNull;
import androidx.annotation.Nullable;
import androidx.room.Entity;
import androidx.room.Index;
import androidx.room.PrimaryKey;

@Entity(
        tableName = "cached_follow_ups",
        indices = {
                @Index("workspaceId"),
                @Index({"workspaceId", "matterId"}),
                @Index({"workspaceId", "matterId", "status"}),
                @Index({"workspaceId", "matterId", "dueAt"})
        }
)
public class CachedFollowUpEntity {
    @PrimaryKey
    @NonNull
    public String id;

    @NonNull public String workspaceId;
    @NonNull public String matterId;
    @Nullable public String taskId;
    @NonNull public String ownerUserId;
    @Nullable public String note;
    @NonNull public String status;
    @NonNull public String dueAt;
    @Nullable public String previousDueAt;
    @Nullable public String completedAt;
    public int revision;
    @NonNull public String createdAt;
    @NonNull public String updatedAt;
    @Nullable public String deletedAt;
    @Nullable public String deletedBy;
    public long synchronizedAt;

    public CachedFollowUpEntity(
            @NonNull String id,
            @NonNull String workspaceId,
            @NonNull String matterId,
            @Nullable String taskId,
            @NonNull String ownerUserId,
            @Nullable String note,
            @NonNull String status,
            @NonNull String dueAt,
            @Nullable String previousDueAt,
            @Nullable String completedAt,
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
        this.taskId = taskId;
        this.ownerUserId = ownerUserId;
        this.note = note;
        this.status = status;
        this.dueAt = dueAt;
        this.previousDueAt = previousDueAt;
        this.completedAt = completedAt;
        this.revision = revision;
        this.createdAt = createdAt;
        this.updatedAt = updatedAt;
        this.deletedAt = deletedAt;
        this.deletedBy = deletedBy;
        this.synchronizedAt = synchronizedAt;
    }
}
