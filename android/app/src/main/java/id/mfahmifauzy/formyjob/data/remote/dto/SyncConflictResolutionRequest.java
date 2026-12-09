package id.mfahmifauzy.formyjob.data.remote.dto;

import java.util.Map;

public class SyncConflictResolutionRequest {
    public String action;
    public int expected_server_revision;
    public String resolution_operation_id;
    public Map<String, Object> changes;

    public SyncConflictResolutionRequest(
            String action,
            int expectedServerRevision,
            String resolutionOperationId,
            Map<String, Object> changes
    ) {
        this.action = action;
        this.expected_server_revision = expectedServerRevision;
        this.resolution_operation_id = resolutionOperationId;
        this.changes = changes;
    }
}
