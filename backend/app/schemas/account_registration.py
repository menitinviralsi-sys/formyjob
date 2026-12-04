from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field, model_validator


class RegistrationOtpRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    email: EmailStr


class RegistrationOtpVerifyRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    email: EmailStr
    otp: str = Field(min_length=6, max_length=10)


class RegistrationRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    email: EmailStr
    otp: str = Field(min_length=6, max_length=10)
    password: str = Field(min_length=12, max_length=1024)
    confirm_password: str = Field(min_length=12, max_length=1024)

    @model_validator(mode="after")
    def validate_password_confirmation(self) -> "RegistrationRequest":
        if self.password != self.confirm_password:
            raise ValueError("Passwords do not match")
        return self


class RegistrationResponse(BaseModel):
    id: UUID
    email: str
    global_role: str


class InvitationCreateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    email: EmailStr
    team_workspace_ids: list[UUID] = Field(min_length=1)


class InvitationResponse(BaseModel):
    id: UUID
    email_normalized: str
    invitation_type: str
    global_role: str
    workspace_role: str
    team_workspace_id: UUID
    status: str
    expires_at: datetime
    resend_count: int
    last_sent_at: datetime
    accepted_at: datetime | None
    revoked_at: datetime | None
    inviter_organization_position: str | None = None
    target_organization_position: str | None = None
    supervisor_user_id: UUID | None = None


class InvitationAcceptRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    email: EmailStr
    password: str | None = Field(default=None, min_length=12, max_length=1024)
    confirm_password: str | None = Field(
        default=None,
        min_length=12,
        max_length=1024,
    )
    grant_id: UUID | None = None

    @model_validator(mode="after")
    def validate_optional_password(
        self,
    ) -> "InvitationAcceptRequest":
        if self.password is not None:
            if self.confirm_password != self.password:
                raise ValueError("Passwords do not match")
        return self
