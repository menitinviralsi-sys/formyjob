package id.mfahmifauzy.formyjob.data.local.entity;

import androidx.annotation.NonNull;
import androidx.room.Entity;
import androidx.room.Index;
import androidx.room.PrimaryKey;

@Entity(
        tableName = "cached_matters",
        indices = {
                @Index("workspaceId"),
                @Index(value = {"workspaceId", "status"}),
                @Index(value = {"workspaceId", "updatedAt"})
        }
)
public class CachedMatterEntity {
    @PrimaryKey
    @NonNull
    public String id;

    @NonNull
    public String workspaceId;

    @NonNull
    public String ownerUserId;

    @NonNull
    public String creatorUserId;

    public String personalWorkspaceId;
    public String teamWorkspaceId;

    @NonNull
    public String category;

    @NonNull
    public String priority;

    @NonNull
    public String status;

    @NonNull
    public String title;

    public String description;
    public String dueAt;

    public int revision;

    @NonNull
    public String createdAt;

    @NonNull
    public String updatedAt;

    public String deletedAt;
    public String deletedBy;

    public int totalTasks;
    public int completedTasks;
    public int pendingTasks;
    public int progressPercentage;
    public long synchronizedAt;

    public CachedMatterEntity(
            @NonNull String id,
            @NonNull String workspaceId,
            @NonNull String ownerUserId,
            @NonNull String creatorUserId,
            String personalWorkspaceId,
            String teamWorkspaceId,
            @NonNull String category,
            @NonNull String priority,
            @NonNull String status,
            @NonNull String title,
            String description,
            String dueAt,
            int revision,
            @NonNull String createdAt,
            @NonNull String updatedAt,
            String deletedAt,
            String deletedBy,
            int totalTasks,
            int completedTasks,
            int pendingTasks,
            int progressPercentage,
            long synchronizedAt
    ) {
        this.id = id;
        this.workspaceId = workspaceId;
        this.ownerUserId = ownerUserId;
        this.creatorUserId = creatorUserId;
        this.personalWorkspaceId = personalWorkspaceId;
        this.teamWorkspaceId = teamWorkspaceId;
        this.category = category;
        this.priority = priority;
        this.status = status;
        this.title = title;
        this.description = description;
        this.dueAt = dueAt;
        this.revision = revision;
        this.createdAt = createdAt;
        this.updatedAt = updatedAt;
        this.deletedAt = deletedAt;
        this.deletedBy = deletedBy;
        this.totalTasks = totalTasks;
        this.completedTasks = completedTasks;
        this.pendingTasks = pendingTasks;
        this.progressPercentage = progressPercentage;
        this.synchronizedAt = synchronizedAt;
    }
}
