package id.mfahmifauzy.formyjob.data.remote.dto;

public class FollowUpCreateRequest {
    public String operation_id;
    public String task_id;
    public String note;
    public String status;
    public String due_at;

    public FollowUpCreateRequest(String operationId, String dueAt) {
        operation_id = operationId;
        due_at = dueAt;
    }
}
