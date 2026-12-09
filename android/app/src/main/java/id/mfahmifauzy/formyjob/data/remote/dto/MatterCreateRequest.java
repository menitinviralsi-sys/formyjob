package id.mfahmifauzy.formyjob.data.remote.dto;

public class MatterCreateRequest {
    public String operation_id;
    public String owner_user_id;
    public String category;
    public String priority;
    public String status;
    public String title;
    public String description;
    public String due_at;

    public MatterCreateRequest(String operationId, String ownerUserId,
                               String category, String priority, String status,
                               String title, String description, String dueAt) {
        this.operation_id = operationId;
        this.owner_user_id = ownerUserId;
        this.category = category;
        this.priority = priority;
        this.status = status;
        this.title = title;
        this.description = description;
        this.due_at = dueAt;
    }
}
