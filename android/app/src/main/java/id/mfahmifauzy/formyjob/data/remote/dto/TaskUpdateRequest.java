package id.mfahmifauzy.formyjob.data.remote.dto;

public class TaskUpdateRequest {
    public String operation_id;
    public int base_revision;
    public String title;
    public String description;
    public String assignee_user_id;
    public String status;
    public Integer sequence_number;
    public String due_at;

    public TaskUpdateRequest(String operationId, int baseRevision) {
        operation_id = operationId;
        base_revision = baseRevision;
    }
}
