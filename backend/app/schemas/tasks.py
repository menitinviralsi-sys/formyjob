from __future__ import annotations

from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field


TaskStatus = Literal["OPEN", "IN_PROGRESS", "COMPLETED", "CANCELLED"]


class TaskCreateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    operation_id: UUID
    title: str = Field(min_length=1, max_length=200)
    description: str | None = None
    assignee_user_id: UUID | None = None
    status: TaskStatus = "OPEN"
    sequence_number: int | None = Field(default=None, ge=0)
    due_at: AwareDatetime | None = None


class TaskUpdateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    operation_id: UUID
    base_revision: int = Field(ge=1)
    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = None
    assignee_user_id: UUID | None = None
    status: TaskStatus | None = None
    sequence_number: int | None = Field(default=None, ge=0)
    due_at: AwareDatetime | None = None



class TaskResponse(BaseModel):
    id: UUID
    matter_id: UUID
    assignee_user_id: UUID | None
    title: str
    description: str | None
    status: TaskStatus
    sequence_number: int | None
    due_at: datetime | None
    revision: int
    created_at: datetime
    updated_at: datetime
    deleted_at: datetime | None
    deleted_by: UUID | None
