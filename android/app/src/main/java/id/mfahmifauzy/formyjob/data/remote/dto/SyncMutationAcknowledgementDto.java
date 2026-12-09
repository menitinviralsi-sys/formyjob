package id.mfahmifauzy.formyjob.data.remote.dto;

import java.util.Objects;

public class SyncMutationAcknowledgementDto {
    public String operation_id;
    public String entity_type;
    public String entity_id;
    public String status;
    public int result_revision;
    public String acknowledged_at;
    public String deleted_at;
    public String deleted_by;

    public boolean acknowledges(
            String expectedOperationId,
            String expectedEntityType,
            String expectedEntityId
    ) {
        return Objects.equals(operation_id, expectedOperationId)
                && Objects.equals(entity_type, expectedEntityType)
                && Objects.equals(entity_id, expectedEntityId)
                && "ACKNOWLEDGED".equals(status)
                && result_revision > 0
                && deleted_at != null
                && deleted_by != null;
    }
}
