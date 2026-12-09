package id.mfahmifauzy.formyjob.data.remote.dto;

public class TaskCreateRequest {
    public String operation_id;
    public String title;
    public String description;
    public String assignee_user_id;
    public String status;
    public Integer sequence_number;
    public String due_at;

    public TaskCreateRequest(String operationId, String title) {
        operation_id = operationId;
        this.title = title;
    }
}
