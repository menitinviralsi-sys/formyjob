from __future__ import annotations

from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, model_validator


FollowUpStatus = Literal["PENDING", "COMPLETED", "POSTPONED", "CANCELLED"]


class FollowUpCreateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    operation_id: UUID
    task_id: UUID | None = None
    note: str | None = None
    status: FollowUpStatus = "PENDING"
    due_at: AwareDatetime


class FollowUpUpdateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    operation_id: UUID
    base_revision: int = Field(ge=1)
    task_id: UUID | None = None
    owner_user_id: UUID | None = None
    note: str | None = None
    status: FollowUpStatus | None = None
    due_at: AwareDatetime | None = None

    @model_validator(mode="after")
    def validate_change(self) -> FollowUpUpdateRequest:
        if all(
            value is None
            for value in (
                self.task_id,
                self.owner_user_id,
                self.note,
                self.status,
                self.due_at,
            )
        ):
            raise ValueError("At least one FollowUp field must be provided")
        return self


class FollowUpResponse(BaseModel):
    id: UUID
    matter_id: UUID
    task_id: UUID | None
    owner_user_id: UUID
    note: str | None
    status: FollowUpStatus
    due_at: datetime
    previous_due_at: datetime | None
    completed_at: datetime | None
    revision: int
    created_at: datetime
    updated_at: datetime
    deleted_at: datetime | None
    deleted_by: UUID | None
