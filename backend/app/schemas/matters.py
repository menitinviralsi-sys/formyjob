from __future__ import annotations

from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, model_validator


MatterStatus = Literal["DRAFT", "OPEN", "IN_PROGRESS", "COMPLETED", "REOPENED", "CANCELLED"]
MatterPriority = Literal["LOW", "MEDIUM", "HIGH", "CRITICAL"]


class MatterCreateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    operation_id: UUID
    owner_user_id: UUID
    category: str = Field(min_length=1, max_length=64)
    priority: MatterPriority = "MEDIUM"
    status: MatterStatus = "DRAFT"
    title: str = Field(min_length=1, max_length=200)
    description: str | None = None
    due_at: AwareDatetime | None = None


class MatterUpdateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    operation_id: UUID
    base_revision: int = Field(ge=1)
    category: str | None = Field(default=None, min_length=1, max_length=64)
    priority: MatterPriority | None = None
    status: MatterStatus | None = None
    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = None
    due_at: AwareDatetime | None = None
    owner_user_id: UUID | None = None

    @model_validator(mode="after")
    def validate_at_least_one_change(self) -> MatterUpdateRequest:
        if all(
            value is None
            for value in (
                self.category,
                self.priority,
                self.status,
                self.title,
                self.description,
                self.due_at,
                self.owner_user_id,
            )
        ):
            raise ValueError("At least one Matter field must be provided")
        return self


class MatterDeleteRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    operation_id: UUID


class MatterRestoreRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    operation_id: UUID


class MatterResponse(BaseModel):
    id: UUID
    owner_user_id: UUID
    creator_user_id: UUID
    personal_workspace_id: UUID | None
    team_workspace_id: UUID | None
    category: str
    priority: MatterPriority
    status: MatterStatus
    title: str
    description: str | None
    due_at: datetime | None
    revision: int
    created_at: datetime
    updated_at: datetime
    deleted_at: datetime | None
    deleted_by: UUID | None
    total_tasks: int = 0
    completed_tasks: int = 0
    pending_tasks: int = 0
    calculated_progress_percentage: int = 0


class MatterTimelineEntry(BaseModel):
    id: UUID
    action_type: str
    actor_user_id: UUID
    workspace_id: UUID | None
    previous_state: dict[str, object] | None
    resulting_state: dict[str, object] | None
    correlation_id: UUID | None
    occurred_at: datetime
