package id.mfahmifauzy.formyjob.data.remote.dto;

import java.util.Map;

public class MatterTimelineDto {
    public String id;
    public String action_type;
    public String actor_user_id;
    public String workspace_id;
    public Map<String, Object> previous_state;
    public Map<String, Object> resulting_state;
    public String correlation_id;
    public String occurred_at;
}
