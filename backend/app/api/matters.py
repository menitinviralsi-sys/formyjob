from __future__ import annotations

import re
from datetime import datetime
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import JSONResponse
from sqlalchemy import and_, or_, select
from sqlalchemy.orm import Session

from app.api.dependencies.auth import get_current_user
from app.db import session as database_session
from app.db.models.audit import ActivityLog
from app.db.models.identity import (
    PersonalWorkspace,
    TeamWorkspace,
    User,
    WorkspaceMember,
)
from app.db.models.matters import Matter, MatterCollaborator
from app.db.models.sync import SyncOperation
from app.db.session import get_db
from app.schemas.matters import (
    MatterCreateRequest,
    MatterDeleteRequest,
    MatterRestoreRequest,
    MatterResponse,
    MatterTimelineEntry,
    MatterUpdateRequest,
)
from app.schemas.sync import SyncMutationAcknowledgement, SyncRevisionConflict
from app.services.entity_revision import OperationIdCollision, OperationReplayUnavailable
from app.api.sync_conflict_responses import revision_conflict_response
from app.services.matter_management import (
    MatterNotFound,
    MatterOwnerInvalid,
    MatterStaleRevision,
    MatterUnauthorized,
    MatterWorkspaceClosed,
    can_mutate_matter,
    can_read_matter,
    create_matter,
    delete_matter,
    restore_matter,
    update_matter,
)
from app.services.sync_conflicts import (
    SyncConflictForbidden,
    get_conflict_by_operation,
    record_sync_conflict,
)
from app.services.task_management import derive_matter_progress


router = APIRouter(tags=["matters"])

_SECRET_MARKERS = (
    "password",
    "passwd",
    "token",
    "secret",
    "apikey",
    "privatekey",
    "authorization",
    "credential",
)


def _safe_metadata(value: object) -> object:
    if isinstance(value, dict):
        safe: dict[str, object] = {}
        for key, nested in value.items():
            normalized = re.sub(r"[^a-z0-9]", "", str(key).lower())
            if any(marker in normalized for marker in _SECRET_MARKERS):
                continue
            safe[str(key)] = _safe_metadata(nested)
        return safe
    if isinstance(value, list):
        return [_safe_metadata(item) for item in value]
    return value


def _matter_response(
    matter: Matter,
    progress: dict[str, int] | None = None,
) -> MatterResponse:
    progress = progress or {
        "total_tasks": 0,
        "completed_tasks": 0,
        "pending_tasks": 0,
        "calculated_progress_percentage": 0,
    }
    return MatterResponse(
        id=matter.id,
        owner_user_id=matter.owner_user_id,
        creator_user_id=matter.creator_user_id,
        personal_workspace_id=matter.personal_workspace_id,
        team_workspace_id=matter.team_workspace_id,
        category=matter.category,
        priority=matter.priority,
        status=matter.status,
        title=matter.title,
        description=matter.description,
        due_at=matter.due_at,
        revision=matter.revision,
        created_at=matter.created_at,
        updated_at=matter.updated_at,
        deleted_at=matter.deleted_at,
        deleted_by=matter.deleted_by,
        **progress,
    )


def _get_personal_workspace(db: Session, workspace_id: UUID, user: User):
    if user.global_role == "SUPER_ADMIN":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="SUPER_ADMIN cannot access private Personal Workspace",
        )
    workspace = db.scalar(
        select(PersonalWorkspace).where(
            PersonalWorkspace.id == workspace_id,
            PersonalWorkspace.owner_user_id == user.id,
            PersonalWorkspace.deleted_at.is_(None),
        )
    )
    if workspace is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Personal Workspace not found",
        )
    return workspace


def _get_team_workspace(db: Session, workspace_id: UUID, user: User):
    workspace = db.get(TeamWorkspace, workspace_id)
    if (
        workspace is None
        or workspace.deleted_at is not None
        or workspace.status == "SUSPENDED"
    ):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Team Workspace not found",
        )
    membership = db.scalar(
        select(WorkspaceMember).where(
            WorkspaceMember.workspace_id == workspace_id,
            WorkspaceMember.user_id == user.id,
            WorkspaceMember.status == "ACTIVE",
        )
    )
    if membership is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Active Team Workspace membership is required",
        )
    return workspace


@router.post(
    "/workspaces/{workspace_id}/matters",
    response_model=MatterResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_matter_endpoint(
    workspace_id: UUID,
    request: MatterCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> MatterResponse:
    personal_workspace = db.scalar(
        select(PersonalWorkspace).where(
            PersonalWorkspace.id == workspace_id,
            PersonalWorkspace.deleted_at.is_(None),
        )
    )
    team_workspace = db.scalar(
        select(TeamWorkspace).where(
            TeamWorkspace.id == workspace_id,
            TeamWorkspace.deleted_at.is_(None),
        )
    )
    if personal_workspace is not None:
        _get_personal_workspace(db, workspace_id, current_user)
        workspace_type = "PERSONAL"
    elif team_workspace is not None:
        _get_team_workspace(db, workspace_id, current_user)
        workspace_type = "TEAM"
    else:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workspace not found",
        )

    try:
        matter_id = create_matter(
            lambda: database_session.SessionLocal(),
            actor_user=current_user,
            workspace_id=workspace_id,
            workspace_type=workspace_type,
            owner_user_id=request.owner_user_id,
            operation_id=request.operation_id,
            category=request.category,
            priority=request.priority,
            status=request.status,
            title=request.title,
            description=request.description,
            due_at=request.due_at,
        )
    except MatterUnauthorized as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)) from exc
    except MatterWorkspaceClosed as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc
    except MatterOwnerInvalid as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Matter creation could not be committed",
        ) from exc

    with database_session.SessionLocal() as session:
        matter = session.get(Matter, matter_id)
    if matter is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Matter not found",
        )
    with database_session.SessionLocal() as session:
        progress = derive_matter_progress(session, matter.id)
    return _matter_response(matter, progress)


@router.get("/workspaces/{workspace_id}/matters", response_model=list[MatterResponse])
def list_matters(
    workspace_id: UUID,
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    status_filter: str | None = Query(default=None, alias="status"),
    priority: str | None = Query(default=None),
    category: str | None = Query(default=None),
    owner_user_id: UUID | None = Query(default=None),
    due_before: datetime | None = Query(default=None),
    due_after: datetime | None = Query(default=None),
    search: str | None = Query(default=None, max_length=200),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[MatterResponse]:
    personal_workspace = db.scalar(
        select(PersonalWorkspace).where(
            PersonalWorkspace.id == workspace_id,
            PersonalWorkspace.deleted_at.is_(None),
        )
    )
    team_workspace = db.scalar(
        select(TeamWorkspace).where(
            TeamWorkspace.id == workspace_id,
            TeamWorkspace.deleted_at.is_(None),
        )
    )
    if personal_workspace is not None:
        _get_personal_workspace(db, workspace_id, current_user)
        scope_filter = Matter.personal_workspace_id == workspace_id
    elif team_workspace is not None:
        _get_team_workspace(db, workspace_id, current_user)
        if team_workspace.status == "SUSPENDED":
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Team Workspace not found",
            )
        scope_filter = Matter.team_workspace_id == workspace_id
    else:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workspace not found",
        )

    query = select(Matter).where(
        scope_filter,
        Matter.deleted_at.is_(None),
    )
    if status_filter is not None:
        query = query.where(Matter.status == status_filter)
    if priority is not None:
        query = query.where(Matter.priority == priority)
    if category is not None:
        query = query.where(Matter.category == category)
    if owner_user_id is not None:
        query = query.where(Matter.owner_user_id == owner_user_id)
    if due_before is not None:
        query = query.where(Matter.due_at.is_not(None), Matter.due_at <= due_before)
    if due_after is not None:
        query = query.where(Matter.due_at.is_not(None), Matter.due_at >= due_after)
    if search:
        query = query.where(Matter.title.ilike(f"%{search}%"))

    if team_workspace is not None:
        if current_user.global_role != "SUPER_ADMIN":
            query = query.where(
                or_(
                    Matter.owner_user_id == current_user.id,
                    Matter.id.in_(
                        select(MatterCollaborator.matter_id).where(
                            MatterCollaborator.user_id == current_user.id,
                            MatterCollaborator.status == "ACTIVE",
                        )
                    ),
                )
            )
        else:
            query = query.where(
                or_(
                    Matter.owner_user_id == current_user.id,
                    Matter.id.in_(
                        select(MatterCollaborator.matter_id).where(
                            MatterCollaborator.user_id == current_user.id,
                            MatterCollaborator.status == "ACTIVE",
                        )
                    ),
                )
            )

    query = query.order_by(Matter.created_at.desc(), Matter.id).offset(offset).limit(limit)
    matters = db.scalars(query).all()
    return [
        _matter_response(matter, derive_matter_progress(db, matter.id))
        for matter in matters
    ]


@router.get("/matters/{matter_id}", response_model=MatterResponse)
def get_matter(
    matter_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> MatterResponse:
    with database_session.SessionLocal() as session:
        matter = session.get(Matter, matter_id)
        if matter is None or not can_read_matter(session, user=current_user, matter=matter):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Matter not found",
            )
    progress = derive_matter_progress(db, matter.id)
    return _matter_response(matter, progress)


@router.patch(
    "/matters/{matter_id}",
    response_model=MatterResponse,
    responses={409: {"model": SyncRevisionConflict}},
)
def update_matter_endpoint(
    matter_id: UUID,
    request: MatterUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> MatterResponse | JSONResponse:
    changes: dict[str, object] = {}
    for field_name in (
        "category",
        "priority",
        "status",
        "title",
        "description",
        "due_at",
        "owner_user_id",
    ):
        if field_name in request.model_fields_set:
            changes[field_name] = getattr(request, field_name)
    try:
        matter = update_matter(
            lambda: database_session.SessionLocal(),
            actor_user=current_user,
            matter_id=matter_id,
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
    except MatterNotFound as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except MatterUnauthorized as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)) from exc
    except MatterWorkspaceClosed as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc
    except MatterOwnerInvalid as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc
    except MatterStaleRevision as exc:
        matter = db.get(Matter, matter_id)
        if matter is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Matter not found") from exc
        progress = derive_matter_progress(db, matter.id)
        server_entity = _matter_response(matter, progress).model_dump(mode="json")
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
                entity_type="matter",
                entity_id=matter.id,
                operation_type="UPDATE",
                base_revision=exc.base_revision,
                server_revision=matter.revision,
                conflict_type=(
                    "UPDATE_VS_DELETE"
                    if matter.deleted_at is not None
                    else "CONCURRENT_UPDATE"
                ),
                local_payload=local_payload,
                server_snapshot=server_entity,
            )
        except SyncConflictForbidden as conflict_exc:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Matter conflict is no longer authorized",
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
            entity_type="matter",
            entity_id=matter.id,
            base_revision=exc.base_revision,
            server_revision=matter.revision,
            conflict_type=stored_conflict.conflict_type,
            resolution_status=stored_conflict.resolution_status,
            server_entity=server_entity,
            local_payload=local_payload,
            server_updated_at=matter.updated_at,
        )
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content=conflict.model_dump(mode="json"),
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Matter update could not be committed",
        ) from exc
    with database_session.SessionLocal() as session:
        progress = derive_matter_progress(session, matter.id)
    return _matter_response(matter, progress)


@router.delete(
    "/matters/{matter_id}",
    response_model=SyncMutationAcknowledgement,
    responses={409: {"model": SyncRevisionConflict}},
)
def delete_matter_endpoint(
    matter_id: UUID,
    operation_id: UUID = Query(...),
    base_revision: int = Query(..., ge=1),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> SyncMutationAcknowledgement | JSONResponse:
    try:
        delete_matter(
            lambda: database_session.SessionLocal(),
            actor_user=current_user,
            matter_id=matter_id,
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
    except MatterNotFound as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except MatterUnauthorized as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)) from exc
    except MatterStaleRevision as exc:
        matter = db.get(Matter, matter_id)
        if matter is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Matter not found") from exc
        server_entity = _matter_response(
            matter,
            derive_matter_progress(db, matter.id),
        ).model_dump(mode="json")
        local_payload = {"action": "MATTER_DELETED"}
        try:
            stored_conflict = record_sync_conflict(
                lambda: database_session.SessionLocal(),
                actor_user=current_user,
                operation_id=operation_id,
                entity_type="matter",
                entity_id=matter.id,
                operation_type="DELETE",
                base_revision=exc.base_revision,
                server_revision=matter.revision,
                conflict_type="DELETE_VS_UPDATE",
                local_payload=local_payload,
                server_snapshot=server_entity,
            )
        except SyncConflictForbidden as conflict_exc:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Matter conflict is no longer authorized",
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
            entity_type="matter",
            entity_id=matter.id,
            base_revision=exc.base_revision,
            server_revision=matter.revision,
            conflict_type=stored_conflict.conflict_type,
            resolution_status=stored_conflict.resolution_status,
            server_entity=server_entity,
            local_payload=local_payload,
            server_updated_at=matter.updated_at,
        )
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content=conflict.model_dump(mode="json"),
        )
    operation = db.get(SyncOperation, operation_id)
    matter = db.get(Matter, matter_id)
    if (
        operation is None
        or operation.client_user_id != current_user.id
        or operation.entity_id != matter_id
        or operation.status != "ACKNOWLEDGED"
        or operation.result_revision is None
        or operation.acknowledged_at is None
        or matter is None
        or matter.deleted_at is None
        or matter.deleted_by is None
    ):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Matter deletion acknowledgement is unavailable",
        )
    return SyncMutationAcknowledgement(
        operation_id=operation.operation_id,
        entity_type="matter",
        entity_id=matter.id,
        status="ACKNOWLEDGED",
        result_revision=operation.result_revision,
        acknowledged_at=operation.acknowledged_at,
        deleted_at=matter.deleted_at,
        deleted_by=matter.deleted_by,
    )


@router.post("/matters/{matter_id}/restore", response_model=MatterResponse)
def restore_matter_endpoint(
    matter_id: UUID,
    request: MatterRestoreRequest,
    current_user: User = Depends(get_current_user),
) -> MatterResponse:
    try:
        restored_id = restore_matter(
            lambda: database_session.SessionLocal(),
            actor_user=current_user,
            matter_id=matter_id,
            operation_id=request.operation_id,
        )
    except MatterNotFound as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except MatterUnauthorized as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)) from exc
    except MatterWorkspaceClosed as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc
    with database_session.SessionLocal() as session:
        matter = session.get(Matter, restored_id)
    if matter is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Matter not found",
        )
    with database_session.SessionLocal() as session:
        progress = derive_matter_progress(session, matter.id)
    return _matter_response(matter, progress)


@router.get("/matters/{matter_id}/timeline", response_model=list[MatterTimelineEntry])
def matter_timeline(
    matter_id: UUID,
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[MatterTimelineEntry]:
    matter = db.get(Matter, matter_id)
    if matter is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Matter not found")
    if not can_read_matter(
        db,
        user=current_user,
        matter=matter,
        include_deleted=True,
    ):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Matter not found")

    events = db.scalars(
        select(ActivityLog)
        .where(
            ActivityLog.target_entity_type == "matter",
            ActivityLog.target_entity_id == matter_id,
        )
        .order_by(ActivityLog.occurred_at.desc(), ActivityLog.id)
        .offset(offset)
        .limit(limit)
    ).all()
    return [
        MatterTimelineEntry(
            id=event.id,
            action_type=event.action_type,
            actor_user_id=event.actor_user_id,
            workspace_id=event.workspace_id,
            previous_state=_safe_metadata(event.previous_state),
            resulting_state=_safe_metadata(event.resulting_state),
            correlation_id=event.correlation_id,
            occurred_at=event.occurred_at,
        )
        for event in events
    ]
