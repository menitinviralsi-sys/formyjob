from datetime import datetime

from app.db.models.sync import SyncConflict
from app.schemas.sync import SyncRevisionConflict


def revision_conflict_response(conflict: SyncConflict) -> SyncRevisionConflict:
    updated_at = conflict.server_snapshot.get("updated_at")
    if not isinstance(updated_at, str):
        raise ValueError("Stored server conflict snapshot has no update timestamp")
    return SyncRevisionConflict(
        error_code="REVISION_CONFLICT",
        conflict_id=conflict.id,
        operation_id=conflict.operation_id,
        entity_type=conflict.entity_type,
        entity_id=conflict.entity_id,
        base_revision=conflict.base_revision,
        server_revision=conflict.server_revision,
        conflict_type=conflict.conflict_type,
        resolution_status=conflict.resolution_status,
        server_entity=conflict.server_snapshot,
        local_payload=conflict.update_payload or conflict.deletion_tombstone or {},
        server_updated_at=datetime.fromisoformat(updated_at.replace("Z", "+00:00")),
    )
