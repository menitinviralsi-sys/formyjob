from __future__ import annotations

from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, model_validator


SyncEntityType = Literal["matter", "task", "follow_up"]


class SyncMutationAcknowledgement(BaseModel):
    model_config = ConfigDict(extra="forbid")

    operation_id: UUID
    entity_type: SyncEntityType
    entity_id: UUID
    status: Literal["ACKNOWLEDGED"]
    result_revision: int = Field(ge=1)
    acknowledged_at: AwareDatetime
    deleted_at: AwareDatetime
    deleted_by: UUID


class SyncRevisionConflict(BaseModel):
    model_config = ConfigDict(extra="forbid")

    error_code: Literal["REVISION_CONFLICT"]
    conflict_id: UUID
    operation_id: UUID
    entity_type: SyncEntityType
    entity_id: UUID
    base_revision: int = Field(ge=1)
    server_revision: int = Field(ge=1)
    conflict_type: Literal[
        "CONCURRENT_UPDATE",
        "DELETE_VS_UPDATE",
        "UPDATE_VS_DELETE",
    ]
    resolution_status: Literal["PENDING", "PROCESSING", "RESOLVED", "REJECTED"]
    server_entity: dict[str, object]
    local_payload: dict[str, object]
    server_updated_at: datetime


class SyncConflictSummary(BaseModel):
    model_config = ConfigDict(extra="forbid")

    conflict_id: UUID
    operation_id: UUID
    client_user_id: UUID
    workspace_id: UUID
    matter_id: UUID
    entity_type: SyncEntityType
    entity_id: UUID
    operation_type: Literal["UPDATE", "DELETE"]
    conflict_type: Literal[
        "CONCURRENT_UPDATE",
        "DELETE_VS_UPDATE",
        "UPDATE_VS_DELETE",
    ]
    base_revision: int = Field(ge=1)
    server_revision: int = Field(ge=1)
    resolution_status: Literal["PENDING", "PROCESSING", "RESOLVED", "REJECTED"]
    resolution_action: Literal["ACCEPT_SERVER", "REAPPLY_LOCAL", "MANUAL"] | None
    resolution_operation_id: UUID | None
    resolved_revision: int | None
    local_payload: dict[str, object]
    server_snapshot: dict[str, object]
    current_server_snapshot: dict[str, object] | None = None
    available_actions: list[Literal["ACCEPT_SERVER", "REAPPLY_LOCAL", "MANUAL"]]
    created_at: AwareDatetime
    resolved_at: AwareDatetime | None


class SyncConflictResolutionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    action: Literal["ACCEPT_SERVER", "REAPPLY_LOCAL", "MANUAL"]
    expected_server_revision: int = Field(ge=1)
    resolution_operation_id: UUID | None = None
    changes: dict[str, object] | None = None

    @model_validator(mode="after")
    def validate_resolution_shape(self) -> SyncConflictResolutionRequest:
        if self.action == "ACCEPT_SERVER":
            if self.resolution_operation_id is not None or self.changes is not None:
                raise ValueError("Accept Server does not accept a new operation or changes")
        elif self.resolution_operation_id is None:
            raise ValueError("A new operation UUID is required for mutation resolutions")
        if self.action == "MANUAL" and not self.changes:
            raise ValueError("Manual resolution requires an explicit field patch")
        if self.action == "REAPPLY_LOCAL" and self.changes is not None:
            raise ValueError("Reapply Local does not accept replacement changes")
        return self
