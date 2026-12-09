package id.mfahmifauzy.formyjob.data.remote.dto;

public class FollowUpUpdateRequest {
    public String operation_id;
    public int base_revision;
    public String task_id;
    public String owner_user_id;
    public String note;
    public String status;
    public String due_at;

    public FollowUpUpdateRequest(String operationId, int baseRevision) {
        operation_id = operationId;
        base_revision = baseRevision;
    }
}
