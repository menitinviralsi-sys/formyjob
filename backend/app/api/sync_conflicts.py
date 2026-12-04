from __future__ import annotations

from typing import Literal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.dependencies.auth import get_current_user
from app.db import session as database_session
from app.db.models.identity import User
from app.db.models.matters import FollowUp, Matter, Task
from app.db.models.sync import SyncOperation
from app.db.session import get_db
from app.schemas.follow_ups import FollowUpUpdateRequest
from app.schemas.matters import MatterUpdateRequest
from app.schemas.sync import (
    SyncConflictResolutionRequest,
    SyncConflictSummary,
)
from app.schemas.tasks import TaskUpdateRequest
from app.services.entity_revision import OperationIdCollision
from app.services.follow_up_management import (
    FollowUpStaleRevision,
    FollowUpTaskInvalid,
    FollowUpUnauthorized,
    delete_follow_up,
    update_follow_up,
)
from app.services.matter_management import (
    MatterOwnerInvalid,
    MatterStaleRevision,
    MatterUnauthorized,
    MatterWorkspaceClosed,
    delete_matter,
    update_matter,
)
from app.services.task_management import (
    TaskAssigneeInvalid,
    TaskStaleRevision,
    TaskUnauthorized,
    delete_task,
    update_task,
)
from app.services.sync_conflicts import (
    SyncConflictForbidden,
    SyncConflictNotFound,
    SyncConflictStateError,
    begin_conflict_resolution,
    finish_conflict_resolution,
    get_conflict,
    list_conflicts,
    reset_conflict_resolution,
)
from app.api.matters import _matter_response
from app.api.tasks import _task_response
from app.api.follow_ups import _follow_up_response
from app.services.task_management import derive_matter_progress


router = APIRouter(prefix="/sync/conflicts", tags=["synchronization conflicts"])


def _entity_snapshot(
    db: Session,
    *,
    entity: Matter | Task | FollowUp,
) -> dict[str, object]:
    if isinstance(entity, Matter):
        return _matter_response(
            entity,
            derive_matter_progress(db, entity.id),
        ).model_dump(mode="json")
    if isinstance(entity, Task):
        return _task_response(entity).model_dump(mode="json")
    return _follow_up_response(entity).model_dump(mode="json")


def _summary(
    db: Session,
    *,
    conflict,
    operation: SyncOperation,
    entity: Matter | Task | FollowUp,
    available_actions: list[str],
    include_current: bool,
) -> SyncConflictSummary:
    local_payload = conflict.update_payload or conflict.deletion_tombstone or {}
    return SyncConflictSummary(
        conflict_id=conflict.id,
        operation_id=conflict.operation_id,
        client_user_id=conflict.client_user_id,
        workspace_id=conflict.workspace_id,
        matter_id=conflict.matter_id,
        entity_type=conflict.entity_type,
        entity_id=conflict.entity_id,
        operation_type=operation.operation_type,
        conflict_type=conflict.conflict_type,
        base_revision=conflict.base_revision,
        server_revision=conflict.server_revision,
        resolution_status=conflict.resolution_status,
        resolution_action=conflict.resolution_action,
        resolution_operation_id=conflict.resolution_operation_id,
        resolved_revision=conflict.resolved_revision,
        local_payload=local_payload,
        server_snapshot=conflict.server_snapshot,
        current_server_snapshot=(
            _entity_snapshot(db, entity=entity) if include_current else None
        ),
        available_actions=available_actions,
        created_at=conflict.created_at,
        resolved_at=conflict.resolved_at,
    )


def _mutation_fields(
    request_model,
    *,
    operation_id: UUID,
    base_revision: int,
    payload: dict[str, object],
) -> tuple[object, dict[str, object]]:
    request = request_model.model_validate(
        {
            "operation_id": operation_id,
            "base_revision": base_revision,
            **payload,
        }
    )
    changes = {
        field: getattr(request, field)
        for field in request.model_fields_set
        if field not in {"operation_id", "base_revision"}
    }
    return request, changes


def _result_revision(operation_id: UUID) -> int:
    with database_session.SessionLocal() as session:
        operation = session.get(SyncOperation, operation_id)
        if operation is None or operation.result_revision is None:
            raise SyncConflictStateError("Resolution acknowledgement is unavailable")
        return int(operation.result_revision)


def _run_resolution_mutation(
    *,
    conflict,
    operation: SyncOperation,
    actor_user: User,
    request: SyncConflictResolutionRequest,
) -> int:
    resolution_operation_id = request.resolution_operation_id
    if resolution_operation_id is None:
        raise SyncConflictStateError("Resolution operation UUID is required")
    payload = (
        request.changes
        if request.action == "MANUAL"
        else conflict.update_payload or {}
    )
    if operation.operation_type == "UPDATE":
        if conflict.entity_type == "matter":
            _, changes = _mutation_fields(
                MatterUpdateRequest,
                operation_id=resolution_operation_id,
                base_revision=request.expected_server_revision,
                payload=payload,
            )
            update_matter(
                lambda: database_session.SessionLocal(),
                actor_user=actor_user,
                matter_id=conflict.entity_id,
                operation_id=resolution_operation_id,
                base_revision=request.expected_server_revision,
                changes=changes,
                retry_of_operation_id=conflict.operation_id,
            )
            return _result_revision(resolution_operation_id)
        if conflict.entity_type == "task":
            _, changes = _mutation_fields(
                TaskUpdateRequest,
                operation_id=resolution_operation_id,
                base_revision=request.expected_server_revision,
                payload=payload,
            )
            update_task(
                lambda: database_session.SessionLocal(),
                actor_user=actor_user,
                task_id=conflict.entity_id,
                operation_id=resolution_operation_id,
                base_revision=request.expected_server_revision,
                changes=changes,
                retry_of_operation_id=conflict.operation_id,
            )
            return _result_revision(resolution_operation_id)
        _, changes = _mutation_fields(
            FollowUpUpdateRequest,
            operation_id=resolution_operation_id,
            base_revision=request.expected_server_revision,
            payload=payload,
        )
        update_follow_up(
            lambda: database_session.SessionLocal(),
            actor_user=actor_user,
            follow_up_id=conflict.entity_id,
            operation_id=resolution_operation_id,
            base_revision=request.expected_server_revision,
            changes=changes,
            retry_of_operation_id=conflict.operation_id,
        )
        return _result_revision(resolution_operation_id)

    if operation.operation_type != "DELETE":
        raise SyncConflictStateError("Unsupported conflict operation")
    if conflict.entity_type == "matter":
        delete_matter(
            lambda: database_session.SessionLocal(),
            actor_user=actor_user,
            matter_id=conflict.entity_id,
            operation_id=resolution_operation_id,
            base_revision=request.expected_server_revision,
            retry_of_operation_id=conflict.operation_id,
        )
    elif conflict.entity_type == "task":
        delete_task(
            lambda: database_session.SessionLocal(),
            actor_user=actor_user,
            task_id=conflict.entity_id,
            operation_id=resolution_operation_id,
            base_revision=request.expected_server_revision,
            retry_of_operation_id=conflict.operation_id,
        )
    else:
        delete_follow_up(
            lambda: database_session.SessionLocal(),
            actor_user=actor_user,
            follow_up_id=conflict.entity_id,
            operation_id=resolution_operation_id,
            base_revision=request.expected_server_revision,
            retry_of_operation_id=conflict.operation_id,
        )

    return _result_revision(resolution_operation_id)


def _reset_after_error(conflict_id: UUID, user: User, request: SyncConflictResolutionRequest) -> None:
    reset_conflict_resolution(
        lambda: database_session.SessionLocal(),
        conflict_id=conflict_id,
        user=user,
        resolution_operation_id=request.resolution_operation_id,
    )


@router.get("", response_model=list[SyncConflictSummary])
def list_sync_conflicts(
    resolution_status: Literal["PENDING", "PROCESSING", "RESOLVED", "REJECTED"] | None = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[SyncConflictSummary]:
    records = list_conflicts(
        db,
        user=current_user,
        resolution_status=resolution_status,
    )
    return [
        _summary(
            db,
            conflict=conflict,
            operation=operation,
            entity=entity,
            available_actions=actions,
            include_current=False,
        )
        for conflict, operation, _, entity, actions in records
    ]


@router.get("/{conflict_id}", response_model=SyncConflictSummary)
def get_sync_conflict(
    conflict_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> SyncConflictSummary:
    try:
        conflict, operation, _, entity, actions = get_conflict(
            db,
            conflict_id=conflict_id,
            user=current_user,
        )
    except SyncConflictNotFound as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conflict not found") from exc
    return _summary(
        db,
        conflict=conflict,
        operation=operation,
        entity=entity,
        available_actions=actions,
        include_current=True,
    )


@router.post("/{conflict_id}/resolve", response_model=SyncConflictSummary)
def resolve_sync_conflict(
    conflict_id: UUID,
    request: SyncConflictResolutionRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> SyncConflictSummary:
    try:
        conflict, operation, entity, already_resolved = begin_conflict_resolution(
            lambda: database_session.SessionLocal(),
            conflict_id=conflict_id,
            user=current_user,
            request=request,
        )
    except SyncConflictNotFound as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conflict not found") from exc
    except SyncConflictForbidden as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="This resolution action is not available for the current conflict.",
        ) from exc
    except SyncConflictStateError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc

    if not already_resolved:
        try:
            if request.action == "ACCEPT_SERVER":
                result_revision = entity.revision
            else:
                result_revision = _run_resolution_mutation(
                    conflict=conflict,
                    operation=operation,
                    actor_user=current_user,
                    request=request,
                )
            finish_conflict_resolution(
                lambda: database_session.SessionLocal(),
                conflict_id=conflict_id,
                user=current_user,
                resolution_action=request.action,
                resolution_operation_id=request.resolution_operation_id,
                resolution_revision=result_revision,
            )
        except (
            MatterStaleRevision,
            TaskStaleRevision,
            FollowUpStaleRevision,
            SyncConflictStateError,
        ) as exc:
            _reset_after_error(conflict_id, current_user, request)
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Server state changed; refresh the conflict and retry.",
            ) from exc
        except (
            MatterUnauthorized,
            TaskUnauthorized,
            FollowUpUnauthorized,
            SyncConflictForbidden,
        ) as exc:
            _reset_after_error(conflict_id, current_user, request)
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Conflict resolution is no longer authorized.",
            ) from exc
        except (MatterOwnerInvalid, TaskAssigneeInvalid, FollowUpTaskInvalid, ValueError) as exc:
            _reset_after_error(conflict_id, current_user, request)
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="The requested changes fail current validation rules.",
            ) from exc
        except MatterWorkspaceClosed as exc:
            _reset_after_error(conflict_id, current_user, request)
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="The workspace is unavailable for this resolution.",
            ) from exc
        except OperationIdCollision as exc:
            _reset_after_error(conflict_id, current_user, request)
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Resolution operation UUID was already used.",
            ) from exc

    db.expire_all()
    try:
        conflict, operation, _, entity, actions = get_conflict(
            db,
            conflict_id=conflict_id,
            user=current_user,
        )
    except SyncConflictNotFound as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conflict not found") from exc
    return _summary(
        db,
        conflict=conflict,
        operation=operation,
        entity=entity,
        available_actions=actions,
        include_current=True,
    )
