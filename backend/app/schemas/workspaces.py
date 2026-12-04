from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field, model_validator


class WorkspaceSummary(BaseModel):
    id: UUID
    workspace_type: str
    name: str
    status: str
    workspace_role: str | None = None
    revision: int
    mutations_allowed: bool
    organization_position: str | None = None


class WorkspaceDetail(BaseModel):
    id: UUID
    workspace_type: str
    name: str
    status: str
    workspace_role: str | None = None
    revision: int
    mutations_allowed: bool
    owner_user_id: UUID
    updated_at: datetime
    organization_position: str | None = None


class WorkspaceCreateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str = Field(min_length=1, max_length=200)
    owner_user_id: UUID | None = None
    operation_id: UUID


class WorkspaceCreateResponse(BaseModel):
    id: UUID
    name: str
    status: str
    owner_user_id: UUID
    revision: int


class MembershipCreateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    operation_id: UUID
    workspace_role: str = "MEMBER"
    user_id: UUID | None = None
    email: EmailStr | None = None

    @model_validator(mode="after")
    def validate_target(self) -> MembershipCreateRequest:
        if (self.user_id is None) == (self.email is None):
            raise ValueError("Provide exactly one of user_id or email")
        if self.workspace_role not in {"ADMIN", "MEMBER"}:
            raise ValueError("workspace_role must be ADMIN or MEMBER")
        return self


class MembershipPatchRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    operation_id: UUID
    workspace_role: str | None = None
    status: str | None = None

    @model_validator(mode="after")
    def validate_transition(self) -> MembershipPatchRequest:
        if self.workspace_role is None and self.status is None:
            raise ValueError("Provide workspace_role or status")
        if self.workspace_role not in {None, "ADMIN", "MEMBER", "OWNER"}:
            raise ValueError("workspace_role must be ADMIN, MEMBER, or OWNER")
        if self.status not in {None, "ACTIVE", "SUSPENDED", "REVOKED"}:
            raise ValueError("status must be ACTIVE, SUSPENDED, or REVOKED")
        if self.workspace_role == "OWNER" and self.status is not None:
            raise ValueError("Owner transfer cannot include a membership status transition")
        if self.workspace_role is not None and self.status is not None:
            raise ValueError("Change workspace_role or status in separate operations")
        return self


class MembershipResponse(BaseModel):
    id: UUID
    workspace_id: UUID
    user_id: UUID
    workspace_role: str
    status: str
    revision: int
    status_changed_at: datetime
    revoked_at: datetime | None = None
    organization_position: str | None = None
    reports_to_user_id: UUID | None = None
