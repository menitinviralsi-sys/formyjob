package id.mfahmifauzy.formyjob.data.remote.dto;

import java.util.List;
import java.util.Map;

public class SyncConflictDto {
    public String conflict_id;
    public String operation_id;
    public String client_user_id;
    public String workspace_id;
    public String matter_id;
    public String entity_type;
    public String entity_id;
    public String operation_type;
    public String conflict_type;
    public int base_revision;
    public int server_revision;
    public String resolution_status;
    public String resolution_action;
    public String resolution_operation_id;
    public Integer resolved_revision;
    public Map<String, Object> local_payload;
    public Map<String, Object> server_snapshot;
    public Map<String, Object> current_server_snapshot;
    public List<String> available_actions;
    public String created_at;
    public String resolved_at;
}
