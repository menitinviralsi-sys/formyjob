from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, field_validator, model_validator
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.orm import Session

from app.db.models.sync import EntityRevision, IdempotencyRecord, SyncOperation

_SECRET_KEY_MARKERS = (
    "password",
    "passwd",
    "token",
    "secret",
    "apikey",
    "privatekey",
    "authorization",
    "credential",
)
_FULL_SNAPSHOT_ACTIONS = {
    "TEAM_WORKSPACE_CREATED",
    "TEAM_WORKSPACE_OWNER_TRANSFERRED",
    "WORKSPACE_MEMBER_CREATED",
    "WORKSPACE_MEMBER_ROLE_CHANGED",
    "WORKSPACE_MEMBER_STATUS_CHANGED",
    "MATTER_DELETED",
    "MATTER_RESTORED",
    "TASK_SOFT_DELETED",
    "TASK_RESTORED",
    "FOLLOW_UP_SOFT_DELETED",
    "FOLLOW_UP_RESTORED",
}


class OperationIdCollision(ValueError):
    pass


class OperationReplayUnavailable(RuntimeError):
    pass


class TeamWorkspaceSnapshotState(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: UUID
    name: str = Field(min_length=1, max_length=200)
    owner_user_id: UUID
    status: Literal["ACTIVE", "SUSPENDED", "CLOSED"]
    revision: int = Field(ge=1)
    deleted_at: AwareDatetime | None
    deleted_by: UUID | None
    created_at: AwareDatetime
    updated_at: AwareDatetime


class WorkspaceMemberSnapshotState(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: UUID
    workspace_id: UUID
    user_id: UUID
    workspace_role: Literal["OWNER", "ADMIN", "MEMBER"]
    organization_position: Literal["OWNER", "MANAGER", "SPV", "STAFF"] | None = None
    reports_to_user_id: UUID | None = None
    status: Literal["ACTIVE", "SUSPENDED", "REVOKED"]
    provisioned_at: AwareDatetime
    status_changed_at: AwareDatetime
    status_changed_by: UUID
    revoked_at: AwareDatetime | None
    revoked_by: UUID | None
    revision: int = Field(ge=1)
    created_at: AwareDatetime
    updated_at: AwareDatetime

    @model_validator(mode="after")
    def validate_revocation_state(self) -> WorkspaceMemberSnapshotState:
        if self.status == "REVOKED":
            if self.revoked_at is None or self.revoked_by is None:
                raise ValueError("Revoked membership snapshots require revocation actor and time")
        elif self.revoked_at is not None or self.revoked_by is not None:
            raise ValueError("Non-revoked membership snapshots cannot have revocation metadata")
        return self


class MatterSnapshotState(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: UUID
    owner_user_id: UUID
    creator_user_id: UUID
    personal_workspace_id: UUID | None
    team_workspace_id: UUID | None
    category: str = Field(min_length=1, max_length=64)
    priority: Literal["LOW", "MEDIUM", "HIGH", "CRITICAL"]
    status: Literal["DRAFT", "OPEN", "IN_PROGRESS", "COMPLETED", "REOPENED", "CANCELLED"]
    title: str = Field(min_length=1, max_length=200)
    description: str | None
    due_at: AwareDatetime | None
    revision: int = Field(ge=1)
    created_at: AwareDatetime
    updated_at: AwareDatetime
    deleted_at: AwareDatetime | None
    deleted_by: UUID | None

    @model_validator(mode="after")
    def validate_tombstone_xor(self) -> MatterSnapshotState:
        if (self.personal_workspace_id is None) == (self.team_workspace_id is None):
            raise ValueError("Matter must belong to exactly one workspace")
        if (self.deleted_at is None) != (self.deleted_by is None):
            raise ValueError("Matter tombstone requires deleted_at and deleted_by together")
        return self


class MatterPartialSnapshotState(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: UUID
    owner_user_id: UUID | None = None
    personal_workspace_id: UUID | None = None
    team_workspace_id: UUID | None = None
    category: str | None = Field(default=None, min_length=1, max_length=64)
    priority: Literal["LOW", "MEDIUM", "HIGH", "CRITICAL"] | None = None
    status: Literal["DRAFT", "OPEN", "IN_PROGRESS", "COMPLETED", "REOPENED", "CANCELLED"] | None = None
    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = None
    due_at: AwareDatetime | None = None


class TaskSnapshotState(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: UUID
    matter_id: UUID
    assignee_user_id: UUID | None
    title: str = Field(min_length=1, max_length=200)
    description: str | None
    status: Literal["OPEN", "IN_PROGRESS", "COMPLETED", "CANCELLED"]
    sequence_number: int | None = Field(default=None, ge=0)
    due_at: AwareDatetime | None
    revision: int = Field(ge=1)
    created_at: AwareDatetime
    updated_at: AwareDatetime
    deleted_at: AwareDatetime | None
    deleted_by: UUID | None


class TaskPartialSnapshotState(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: UUID
    assignee_user_id: UUID | None = None
    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = None
    status: Literal["OPEN", "IN_PROGRESS", "COMPLETED", "CANCELLED"] | None = None
    sequence_number: int | None = Field(default=None, ge=0)
    due_at: AwareDatetime | None = None


class FollowUpSnapshotState(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: UUID
    matter_id: UUID
    task_id: UUID | None
    owner_user_id: UUID
    note: str | None
    status: Literal["PENDING", "COMPLETED", "POSTPONED", "CANCELLED"]
    due_at: AwareDatetime
    previous_due_at: AwareDatetime | None
    completed_at: AwareDatetime | None
    revision: int = Field(ge=1)
    created_at: AwareDatetime
    updated_at: AwareDatetime
    deleted_at: AwareDatetime | None
    deleted_by: UUID | None


class FollowUpPartialSnapshotState(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: UUID
    task_id: UUID | None = None
    owner_user_id: UUID | None = None
    note: str | None = None
    status: Literal["PENDING", "COMPLETED", "POSTPONED", "CANCELLED"] | None = None
    due_at: AwareDatetime | None = None
    previous_due_at: AwareDatetime | None = None
    completed_at: AwareDatetime | None = None


class VersionedEntitySnapshot(BaseModel):
    model_config = ConfigDict(extra="forbid")

    schema_version: Literal[1]
    snapshot_type: Literal["FULL", "PARTIAL"]
    entity_type: Literal["team_workspace", "workspace_member", "matter", "task", "follow_up"]
    entity_id: UUID
    state: dict[str, object]

    @field_validator("entity_id", mode="before")
    @classmethod
    def parse_snapshot_entity_id(cls, value: object) -> object:
        if isinstance(value, str):
            return UUID(value)
        return value

    @model_validator(mode="after")
    def validate_snapshot_contents(self) -> VersionedEntitySnapshot:
        if not self.state:
            raise ValueError("Snapshot state must not be empty")
        _reject_secret_keys(self.state)
        if self.entity_type == "team_workspace":
            state_model = TeamWorkspaceSnapshotState.model_validate(self.state)
        elif self.entity_type == "workspace_member":
            state_model = WorkspaceMemberSnapshotState.model_validate(self.state)
        elif self.entity_type == "matter":
            if self.snapshot_type == "FULL":
                allowed = set(MatterSnapshotState.model_fields)
                if set(self.state) != allowed:
                    missing = allowed - set(self.state)
                    unknown = set(self.state) - allowed
                    raise ValueError(
                        f"Matter full snapshot fields mismatch; missing={sorted(missing)} "
                        f"unknown={sorted(unknown)}"
                    )
            else:
                unknown = set(self.state) - set(MatterSnapshotState.model_fields)
                if unknown:
                    raise ValueError(f"Unsupported Matter snapshot fields: {sorted(unknown)}")
                if not set(self.state).intersection(
                    {"title", "description", "category", "priority", "status", "owner_user_id", "due_at"}
                ):
                    raise ValueError("Matter partial snapshot must contain a changed field")
            if self.snapshot_type == "FULL":
                state_model = MatterSnapshotState.model_validate(
                    {
                        "id": self.state.get("id", str(self.entity_id)),
                        "owner_user_id": self.state.get("owner_user_id"),
                        "creator_user_id": self.state.get("creator_user_id"),
                        "personal_workspace_id": self.state.get("personal_workspace_id"),
                        "team_workspace_id": self.state.get("team_workspace_id"),
                        "category": self.state.get("category"),
                        "priority": self.state.get("priority"),
                        "status": self.state.get("status"),
                        "title": self.state.get("title"),
                        "description": self.state.get("description"),
                        "due_at": self.state.get("due_at"),
                        "revision": self.state.get("revision"),
                        "created_at": self.state.get("created_at"),
                        "updated_at": self.state.get("updated_at"),
                        "deleted_at": self.state.get("deleted_at"),
                        "deleted_by": self.state.get("deleted_by"),
                    }
                )
            else:
                state_model = MatterPartialSnapshotState.model_validate(self.state)
        elif self.entity_type == "task":
            if self.snapshot_type == "FULL":
                allowed = set(TaskSnapshotState.model_fields)
                if set(self.state) != allowed:
                    missing = allowed - set(self.state)
                    unknown = set(self.state) - allowed
                    raise ValueError(
                        f"Task full snapshot fields mismatch; missing={sorted(missing)} "
                        f"unknown={sorted(unknown)}"
                    )
                state_model = TaskSnapshotState.model_validate(self.state)
            else:
                unknown = set(self.state) - set(TaskPartialSnapshotState.model_fields)
                if unknown:
                    raise ValueError(f"Unsupported Task snapshot fields: {sorted(unknown)}")
                state_model = TaskPartialSnapshotState.model_validate(self.state)
        else:
            if self.snapshot_type == "FULL":
                allowed = set(FollowUpSnapshotState.model_fields)
                if set(self.state) != allowed:
                    missing = allowed - set(self.state)
                    unknown = set(self.state) - allowed
                    raise ValueError(
                        f"FollowUp full snapshot fields mismatch; missing={sorted(missing)} "
                        f"unknown={sorted(unknown)}"
                    )
                state_model = FollowUpSnapshotState.model_validate(self.state)
            else:
                allowed = set(FollowUpPartialSnapshotState.model_fields)
                unknown = set(self.state) - allowed
                if unknown:
                    raise ValueError(f"Unsupported FollowUp snapshot fields: {sorted(unknown)}")
                state_model = FollowUpPartialSnapshotState.model_validate(self.state)
        if state_model.id != self.entity_id:
            raise ValueError("Snapshot entity ID does not match its state")
        json.dumps(state_model.model_dump(mode="json"), allow_nan=False, sort_keys=True)
        return self


def _reject_secret_keys(value: object) -> None:
    if isinstance(value, dict):
        for key, nested_value in value.items():
            normalized_key = re.sub(r"[^a-z0-9]", "", str(key).lower())
            if any(marker in normalized_key for marker in _SECRET_KEY_MARKERS):
                raise ValueError("Revision snapshots must not contain secret fields")
            _reject_secret_keys(nested_value)
    elif isinstance(value, list):
        for nested_value in value:
            _reject_secret_keys(nested_value)


def validate_revision_snapshot(snapshot: dict[str, object]) -> dict[str, object]:
    validated = VersionedEntitySnapshot.model_validate(snapshot)
    return validated.model_dump(mode="json")


def request_payload_hash(payload: dict[str, str | None]) -> str:
    canonical_payload = json.dumps(payload, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical_payload.encode("utf-8")).hexdigest()


def reserve_mutation_operation(
    session: Session,
    *,
    operation_id: UUID,
    actor_user_id: UUID,
    workspace_id: UUID,
    entity_type: str,
    entity_id: UUID,
    operation_type: Literal["CREATE", "UPDATE", "DELETE", "RESTORE"],
    request_payload: dict[str, str | None],
    base_revision: int | None = None,
    retry_of_operation_id: UUID | None = None,
) -> UUID | None:
    request_hash = request_payload_hash(request_payload)
    inserted_operation_id = session.scalar(
        pg_insert(SyncOperation)
        .values(
            operation_id=operation_id,
            client_user_id=actor_user_id,
            workspace_id=workspace_id,
            entity_type=entity_type,
            entity_id=entity_id,
            operation_type=operation_type,
            base_revision=base_revision,
            retry_of_operation_id=retry_of_operation_id,
            request_hash=request_hash,
        )
        .on_conflict_do_nothing(index_elements=[SyncOperation.operation_id])
        .returning(SyncOperation.operation_id)
    )
    if inserted_operation_id is not None:
        return None

    existing_operation = session.get(SyncOperation, operation_id)
    if (
        existing_operation is None
        or existing_operation.client_user_id != actor_user_id
        or (
            existing_operation.workspace_id != workspace_id
            and not (
                operation_type == "CREATE"
                and entity_type == "team_workspace"
            )
        )
        or existing_operation.entity_type != entity_type
        or existing_operation.operation_type != operation_type
        or existing_operation.base_revision != base_revision
        or (
            operation_type != "CREATE"
            and existing_operation.entity_id != entity_id
        )
        or existing_operation.request_hash != request_hash
    ):
        raise OperationIdCollision("Operation ID was already used for a different request")

    idempotency_record = session.get(IdempotencyRecord, operation_id)
    if (
        existing_operation.status != "ACKNOWLEDGED"
        or idempotency_record is None
        or idempotency_record.request_hash != request_hash
        or idempotency_record.client_user_id != actor_user_id
        or idempotency_record.result_status != "ACKNOWLEDGED"
    ):
        raise OperationReplayUnavailable("The existing operation has no replayable result")
    return idempotency_record.target_entity_id


def complete_mutation_operation(
    session: Session,
    *,
    operation_id: UUID,
    actor_user_id: UUID,
    entity_type: str,
    entity_id: UUID,
    result_revision: int,
    acknowledged_at: datetime,
) -> None:
    operation = session.get(SyncOperation, operation_id)
    if operation is None or operation.request_hash is None:
        raise OperationReplayUnavailable("Mutation operation reservation is missing")

    operation.entity_type = entity_type
    operation.entity_id = entity_id
    operation.status = "ACKNOWLEDGED"
    operation.result_revision = result_revision
    operation.acknowledged_at = acknowledged_at
    session.add(
        IdempotencyRecord(
            operation_id=operation_id,
            client_user_id=actor_user_id,
            target_entity_id=entity_id,
            request_hash=operation.request_hash,
            result_status="ACKNOWLEDGED",
        )
    )
    session.flush()


def append_entity_revision(
    session: Session,
    *,
    entity_type: str,
    entity_id: UUID,
    revision: int,
    operation_id: UUID,
    actor_user_id: UUID,
    action_type: str,
    payload_snapshot: dict[str, object] | None,
) -> None:
    if action_type in _FULL_SNAPSHOT_ACTIONS and payload_snapshot is None:
        raise ValueError(f"{action_type} requires a full entity snapshot")
    if payload_snapshot is not None:
        payload_snapshot = validate_revision_snapshot(payload_snapshot)
        if payload_snapshot["entity_type"] != entity_type:
            raise ValueError("Snapshot entity type does not match the revision")
        if payload_snapshot["entity_id"] != str(entity_id):
            raise ValueError("Snapshot entity ID does not match the revision")
        if action_type in _FULL_SNAPSHOT_ACTIONS and payload_snapshot["snapshot_type"] != "FULL":
            raise ValueError(f"{action_type} requires a full entity snapshot")

    session.add(
        EntityRevision(
            entity_type=entity_type,
            entity_id=entity_id,
            revision=revision,
            operation_id=operation_id,
            actor_user_id=actor_user_id,
            action_type=action_type,
            payload_snapshot=payload_snapshot,
        )
    )
