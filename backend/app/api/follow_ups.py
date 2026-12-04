from __future__ import annotations

from datetime import datetime, timezone
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import JSONResponse
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.dependencies.auth import get_current_user
from app.db import session as database_session
from app.db.models.identity import User
from app.db.models.matters import FollowUp, Matter, Task
from app.db.models.sync import SyncOperation
from app.db.session import get_db
from app.schemas.follow_ups import (
    FollowUpCreateRequest,
    FollowUpResponse,
    FollowUpUpdateRequest,
)
from app.schemas.sync import SyncMutationAcknowledgement, SyncRevisionConflict
from app.services.entity_revision import OperationIdCollision, OperationReplayUnavailable
from app.api.sync_conflict_responses import revision_conflict_response
from app.services.follow_up_management import (
    FollowUpNotFound,
    FollowUpStaleRevision,
    FollowUpTaskInvalid,
    FollowUpUnauthorized,
    create_follow_up,
    delete_follow_up,
    restore_follow_up,
    update_follow_up,
)
from app.services.matter_management import (
    MatterNotFound,
    MatterUnauthorized,
    MatterWorkspaceClosed,
    can_read_matter,
)
from app.services.sync_conflicts import (
    SyncConflictForbidden,
    get_conflict_by_operation,
    record_sync_conflict,
)


router = APIRouter(tags=["follow-ups"])


def _follow_up_response(follow_up: FollowUp) -> FollowUpResponse:
    return FollowUpResponse(
        id=follow_up.id,
        matter_id=follow_up.matter_id,
        task_id=follow_up.task_id,
        owner_user_id=follow_up.owner_user_id,
        note=follow_up.note,
        status=follow_up.status,
        due_at=follow_up.due_at,
        previous_due_at=follow_up.previous_due_at,
        completed_at=follow_up.completed_at,
        revision=follow_up.revision,
        created_at=follow_up.created_at,
        updated_at=follow_up.updated_at,
        deleted_at=follow_up.deleted_at,
        deleted_by=follow_up.deleted_by,
    )


@router.post(
    "/matters/{matter_id}/follow-ups",
    response_model=FollowUpResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_follow_up_endpoint(
    matter_id: UUID,
    request: FollowUpCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> FollowUpResponse:
    matter = db.get(Matter, matter_id)
    if matter is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Matter not found")
    if matter.deleted_at is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Soft-deleted Matter cannot receive FollowUps",
        )
    if not can_read_matter(db, user=current_user, matter=matter):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="FollowUp creation is not authorized",
        )
    if request.task_id is not None:
        task = db.scalar(
            select(Task).where(
                Task.id == request.task_id,
                Task.matter_id == matter_id,
                Task.deleted_at.is_(None),
            )
        )
        if task is None:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Task must belong to the Matter and must not be soft-deleted",
            )

    try:
        follow_up_id = create_follow_up(
            lambda: database_session.SessionLocal(),
            actor_user=current_user,
            matter_id=matter_id,
            operation_id=request.operation_id,
            task_id=request.task_id,
            note=request.note,
            status=request.status,
            due_at=request.due_at,
        )
    except MatterNotFound as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except (MatterUnauthorized, FollowUpUnauthorized) as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)) from exc
    except MatterWorkspaceClosed as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc
    except FollowUpTaskInvalid as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="FollowUp creation could not be committed",
        ) from exc

    with database_session.SessionLocal() as session:
        follow_up = session.get(FollowUp, follow_up_id)
    if follow_up is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="FollowUp not found")
    return _follow_up_response(follow_up)


@router.get("/matters/{matter_id}/follow-ups", response_model=list[FollowUpResponse])
def list_follow_ups(
    matter_id: UUID,
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    status_filter: str | None = Query(default=None, alias="status"),
    owner_user_id: UUID | None = Query(default=None),
    task_id: UUID | None = Query(default=None),
    due_before: datetime | None = Query(default=None),
    due_after: datetime | None = Query(default=None),
    overdue: bool | None = Query(default=None),
    upcoming: bool | None = Query(default=None),
    search: str | None = Query(default=None, max_length=500),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[FollowUpResponse]:
    matter = db.get(Matter, matter_id)
    if matter is None or matter.deleted_at is not None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Matter not found")
    if not can_read_matter(db, user=current_user, matter=matter):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Matter not found")

    query = select(FollowUp).where(
        FollowUp.matter_id == matter_id,
        FollowUp.deleted_at.is_(None),
    )
    if status_filter is not None:
        query = query.where(FollowUp.status == status_filter)
    if owner_user_id is not None:
        query = query.where(FollowUp.owner_user_id == owner_user_id)
    if task_id is not None:
        query = query.where(FollowUp.task_id == task_id)
    if due_before is not None:
        query = query.where(FollowUp.due_at <= due_before)
    if due_after is not None:
        query = query.where(FollowUp.due_at >= due_after)
    if search:
        query = query.where(FollowUp.note.ilike(f"%{search}%"))

    now = datetime.now(timezone.utc)
    if overdue is True:
        query = query.where(
            FollowUp.due_at < now,
            FollowUp.status.in_(["PENDING", "POSTPONED"]),
        )
    if upcoming is True:
        query = query.where(
            FollowUp.due_at > now,
            FollowUp.status.in_(["PENDING", "POSTPONED"]),
        )

    query = (
        query.order_by(FollowUp.due_at.asc(), FollowUp.created_at.asc(), FollowUp.id)
        .offset(offset)
        .limit(limit)
    )
    follow_ups = db.scalars(query).all()
    return [_follow_up_response(follow_up) for follow_up in follow_ups]


@router.get("/follow-ups/{follow_up_id}", response_model=FollowUpResponse)
def get_follow_up(
    follow_up_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> FollowUpResponse:
    follow_up = db.get(FollowUp, follow_up_id)
    if follow_up is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="FollowUp not found")
    matter = db.get(Matter, follow_up.matter_id)
    if matter is None or not can_read_matter(db, user=current_user, matter=matter):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="FollowUp not found")
    if follow_up.deleted_at is not None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="FollowUp not found")
    return _follow_up_response(follow_up)


@router.patch(
    "/follow-ups/{follow_up_id}",
    response_model=FollowUpResponse,
    responses={409: {"model": SyncRevisionConflict}},
)
def update_follow_up_endpoint(
    follow_up_id: UUID,
    request: FollowUpUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> FollowUpResponse | JSONResponse:
    changes: dict[str, object] = {}
    for field_name in (
        "task_id",
        "owner_user_id",
        "note",
        "status",
        "due_at",
    ):
        if field_name in request.model_fields_set:
            changes[field_name] = getattr(request, field_name)
    if not changes:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="At least one FollowUp field must be provided",
        )
    try:
        follow_up = update_follow_up(
            lambda: database_session.SessionLocal(),
            actor_user=current_user,
            follow_up_id=follow_up_id,
            operation_id=request.operation_id,
            base_revision=request.base_revision,
            changes=changes,
        )
    except OperationReplayUnavailable as exc:
        stored = get_conflict_by_operation(
            db,
            operation_id=request.operation_id,
            user=current_user,
        )
        if stored is None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Operation result is unavailable",
            ) from exc
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content=revision_conflict_response(stored[0]).model_dump(mode="json"),
        )
    except FollowUpNotFound as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except (FollowUpUnauthorized, MatterUnauthorized) as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)) from exc
    except FollowUpStaleRevision as exc:
        follow_up = db.get(FollowUp, follow_up_id)
        if follow_up is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="FollowUp not found") from exc
        server_entity = _follow_up_response(follow_up).model_dump(mode="json")
        local_payload = request.model_dump(
            mode="json",
            exclude_unset=True,
            exclude={"operation_id", "base_revision"},
        )
        try:
            stored_conflict = record_sync_conflict(
                lambda: database_session.SessionLocal(),
                actor_user=current_user,
                operation_id=request.operation_id,
                entity_type="follow_up",
                entity_id=follow_up.id,
                operation_type="UPDATE",
                base_revision=exc.base_revision,
                server_revision=follow_up.revision,
                conflict_type=(
                    "UPDATE_VS_DELETE"
                    if follow_up.deleted_at is not None
                    else "CONCURRENT_UPDATE"
                ),
                local_payload=local_payload,
                server_snapshot=server_entity,
            )
        except SyncConflictForbidden as conflict_exc:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="FollowUp conflict is no longer authorized",
            ) from conflict_exc
        except OperationIdCollision as conflict_exc:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Operation ID was already used for a different request",
            ) from conflict_exc
        conflict = SyncRevisionConflict(
            error_code="REVISION_CONFLICT",
            conflict_id=stored_conflict.id,
            operation_id=request.operation_id,
            entity_type="follow_up",
            entity_id=follow_up.id,
            base_revision=exc.base_revision,
            server_revision=follow_up.revision,
            conflict_type=stored_conflict.conflict_type,
            resolution_status=stored_conflict.resolution_status,
            server_entity=server_entity,
            local_payload=local_payload,
            server_updated_at=follow_up.updated_at,
        )
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content=conflict.model_dump(mode="json"),
        )
    except FollowUpTaskInvalid as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc
    except MatterWorkspaceClosed as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="FollowUp update could not be committed",
        ) from exc
    return _follow_up_response(follow_up)


@router.delete(
    "/follow-ups/{follow_up_id}",
    response_model=SyncMutationAcknowledgement,
    responses={409: {"model": SyncRevisionConflict}},
)
def delete_follow_up_endpoint(
    follow_up_id: UUID,
    operation_id: UUID = Query(...),
    base_revision: int = Query(..., ge=1),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> SyncMutationAcknowledgement | JSONResponse:
    try:
        delete_follow_up(
            lambda: database_session.SessionLocal(),
            actor_user=current_user,
            follow_up_id=follow_up_id,
            operation_id=operation_id,
            base_revision=base_revision,
        )
    except OperationReplayUnavailable as exc:
        stored = get_conflict_by_operation(
            db,
            operation_id=operation_id,
            user=current_user,
        )
        if stored is None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Operation result is unavailable",
            ) from exc
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content=revision_conflict_response(stored[0]).model_dump(mode="json"),
        )
    except FollowUpNotFound as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except (FollowUpUnauthorized, MatterUnauthorized) as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)) from exc
    except FollowUpStaleRevision as exc:
        follow_up = db.get(FollowUp, follow_up_id)
        if follow_up is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="FollowUp not found") from exc
        server_entity = _follow_up_response(follow_up).model_dump(mode="json")
        local_payload = {"action": "FOLLOW_UP_SOFT_DELETED"}
        try:
            stored_conflict = record_sync_conflict(
                lambda: database_session.SessionLocal(),
                actor_user=current_user,
                operation_id=operation_id,
                entity_type="follow_up",
                entity_id=follow_up.id,
                operation_type="DELETE",
                base_revision=exc.base_revision,
                server_revision=follow_up.revision,
                conflict_type="DELETE_VS_UPDATE",
                local_payload=local_payload,
                server_snapshot=server_entity,
            )
        except SyncConflictForbidden as conflict_exc:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="FollowUp conflict is no longer authorized",
            ) from conflict_exc
        except OperationIdCollision as conflict_exc:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Operation ID was already used for a different request",
            ) from conflict_exc
        conflict = SyncRevisionConflict(
            error_code="REVISION_CONFLICT",
            conflict_id=stored_conflict.id,
            operation_id=operation_id,
            entity_type="follow_up",
            entity_id=follow_up.id,
            base_revision=exc.base_revision,
            server_revision=follow_up.revision,
            conflict_type=stored_conflict.conflict_type,
            resolution_status=stored_conflict.resolution_status,
            server_entity=server_entity,
            local_payload=local_payload,
            server_updated_at=follow_up.updated_at,
        )
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content=conflict.model_dump(mode="json"),
        )
    operation = db.get(SyncOperation, operation_id)
    follow_up = db.get(FollowUp, follow_up_id)
    if (
        operation is None
        or operation.client_user_id != current_user.id
        or operation.entity_id != follow_up_id
        or operation.status != "ACKNOWLEDGED"
        or operation.result_revision is None
        or operation.acknowledged_at is None
        or follow_up is None
        or follow_up.deleted_at is None
        or follow_up.deleted_by is None
    ):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="FollowUp deletion acknowledgement is unavailable",
        )
    return SyncMutationAcknowledgement(
        operation_id=operation.operation_id,
        entity_type="follow_up",
        entity_id=follow_up.id,
        status="ACKNOWLEDGED",
        result_revision=operation.result_revision,
        acknowledged_at=operation.acknowledged_at,
        deleted_at=follow_up.deleted_at,
        deleted_by=follow_up.deleted_by,
    )


@router.post("/follow-ups/{follow_up_id}/restore", response_model=FollowUpResponse)
def restore_follow_up_endpoint(
    follow_up_id: UUID,
    operation_id: UUID = Query(...),
    current_user: User = Depends(get_current_user),
) -> FollowUpResponse:
    try:
        restored_id = restore_follow_up(
            lambda: database_session.SessionLocal(),
            actor_user=current_user,
            follow_up_id=follow_up_id,
            operation_id=operation_id,
        )
    except FollowUpNotFound as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except (FollowUpUnauthorized, MatterUnauthorized) as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)) from exc
    except MatterWorkspaceClosed as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc
    with database_session.SessionLocal() as session:
        follow_up = session.get(FollowUp, restored_id)
    if follow_up is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="FollowUp not found")
    return _follow_up_response(follow_up)
