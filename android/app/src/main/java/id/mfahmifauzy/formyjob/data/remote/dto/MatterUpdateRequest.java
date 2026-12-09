package id.mfahmifauzy.formyjob.data.remote.dto;

import com.google.gson.annotations.SerializedName;

public class MatterUpdateRequest {
    public String operation_id;
    public int base_revision;
    public String category;
    public String priority;
    public String status;
    public String title;
    public String description;
    public String due_at;
    public String owner_user_id;

    public MatterUpdateRequest(String operationId, int baseRevision) {
        this.operation_id = operationId;
        this.base_revision = baseRevision;
    }
}
