package id.mfahmifauzy.formyjob.data.remote.dto;

public class WorkspaceCreateRequest {
    public String name;
    public String operation_id;

    public WorkspaceCreateRequest(String name, String operationId) {
        this.name = name;
        this.operation_id = operationId;
    }
}
