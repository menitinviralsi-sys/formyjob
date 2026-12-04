from __future__ import annotations

from datetime import datetime
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import JSONResponse
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.dependencies.auth import get_current_user
from app.db import session as database_session
from app.db.models.identity import User
from app.db.models.matters import Matter, Task
from app.db.models.sync import SyncOperation
from app.db.session import get_db
from app.schemas.tasks import TaskCreateRequest, TaskResponse, TaskUpdateRequest
from app.schemas.tasks import TaskStatus
from app.schemas.sync import SyncMutationAcknowledgement, SyncRevisionConflict
from app.services.entity_revision import OperationIdCollision, OperationReplayUnavailable
from app.api.sync_conflict_responses import revision_conflict_response
from app.services.matter_management import (
    MatterNotFound,
    MatterUnauthorized,
    MatterWorkspaceClosed,
    can_read_matter,
)
from app.services.task_management import (
    TaskAssigneeInvalid,
    TaskNotFound,
    TaskStaleRevision,
    TaskUnauthorized,
    create_task,
    delete_task,
    restore_task,
    update_task,
)
from app.services.sync_conflicts import (
    SyncConflictForbidden,
    get_conflict_by_operation,
    record_sync_conflict,
)


router = APIRouter(tags=["tasks"])


def _task_response(task: Task) -> TaskResponse:
    return TaskResponse(
        id=task.id,
        matter_id=task.matter_id,
        assignee_user_id=task.assignee_user_id,
        title=task.title,
        description=task.description,
        status=task.status,
        sequence_number=task.sequence_number,
        due_at=task.due_at,
        revision=task.revision,
        created_at=task.created_at,
        updated_at=task.updated_at,
        deleted_at=task.deleted_at,
        deleted_by=task.deleted_by,
    )


@router.post(
    "/matters/{matter_id}/tasks",
    response_model=TaskResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_task_endpoint(
    matter_id: UUID,
    request: TaskCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> TaskResponse:
    matter = db.get(Matter, matter_id)
    if matter is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Matter not found")
    if matter.deleted_at is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Soft-deleted Matter cannot receive Tasks",
        )
    if not can_read_matter(db, user=current_user, matter=matter):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Task creation is not authorized")

    try:
        task_id = create_task(
            lambda: database_session.SessionLocal(),
            actor_user=current_user,
            matter_id=matter_id,
            operation_id=request.operation_id,
            title=request.title,
            description=request.description,
            assignee_user_id=request.assignee_user_id,
            status=request.status,
            sequence_number=request.sequence_number,
            due_at=request.due_at,
        )
    except MatterNotFound as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except (MatterUnauthorized, TaskUnauthorized) as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)) from exc
    except MatterWorkspaceClosed as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc
    except TaskAssigneeInvalid as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Task creation could not be committed",
        ) from exc

    with database_session.SessionLocal() as session:
        task = session.get(Task, task_id)
    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    return _task_response(task)


@router.get("/matters/{matter_id}/tasks", response_model=list[TaskResponse])
def list_tasks(
    matter_id: UUID,
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    status_filter: TaskStatus | None = Query(default=None, alias="status"),
    assignee_user_id: UUID | None = Query(default=None),
    due_before: datetime | None = Query(default=None),
    due_after: datetime | None = Query(default=None),
    search: str | None = Query(default=None, max_length=200),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[TaskResponse]:
    matter = db.get(Matter, matter_id)
    if matter is None or matter.deleted_at is not None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Matter not found")
    if not can_read_matter(db, user=current_user, matter=matter):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Matter not found")

    query = select(Task).where(
        Task.matter_id == matter_id,
        Task.deleted_at.is_(None),
    )
    if status_filter is not None:
        query = query.where(Task.status == status_filter)
    if assignee_user_id is not None:
        query = query.where(Task.assignee_user_id == assignee_user_id)
    if due_before is not None:
        query = query.where(Task.due_at.is_not(None), Task.due_at <= due_before)
    if due_after is not None:
        query = query.where(Task.due_at.is_not(None), Task.due_at >= due_after)
    if search:
        query = query.where(Task.title.ilike(f"%{search}%"))

    query = (
        query.order_by(
            Task.sequence_number.asc().nulls_last(),
            Task.created_at.asc(),
            Task.id,
        )
        .offset(offset)
        .limit(limit)
    )
    tasks = db.scalars(query).all()
    return [_task_response(task) for task in tasks]


@router.get("/tasks/{task_id}", response_model=TaskResponse)
def get_task(
    task_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> TaskResponse:
    task = db.get(Task, task_id)
    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    matter = db.get(Matter, task.matter_id)
    if matter is None or not can_read_matter(db, user=current_user, matter=matter):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    return _task_response(task)


@router.patch(
    "/tasks/{task_id}",
    response_model=TaskResponse,
    responses={409: {"model": SyncRevisionConflict}},
)
def update_task_endpoint(
    task_id: UUID,
    request: TaskUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> TaskResponse | JSONResponse:
    changes: dict[str, object] = {}
    for field_name in (
        "title",
        "description",
        "assignee_user_id",
        "status",
        "sequence_number",
        "due_at",
    ):
        if field_name in request.model_fields_set:
            changes[field_name] = getattr(request, field_name)
    if not changes:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="At least one Task field must be provided",
        )
    try:
        task = update_task(
            lambda: database_session.SessionLocal(),
            actor_user=current_user,
            task_id=task_id,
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
    except TaskNotFound as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except (TaskUnauthorized, MatterUnauthorized) as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)) from exc
    except TaskStaleRevision as exc:
        task = db.get(Task, task_id)
        if task is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found") from exc
        server_entity = _task_response(task).model_dump(mode="json")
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
                entity_type="task",
                entity_id=task.id,
                operation_type="UPDATE",
                base_revision=exc.base_revision,
                server_revision=task.revision,
                conflict_type=(
                    "UPDATE_VS_DELETE"
                    if task.deleted_at is not None
                    else "CONCURRENT_UPDATE"
                ),
                local_payload=local_payload,
                server_snapshot=server_entity,
            )
        except SyncConflictForbidden as conflict_exc:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Task conflict is no longer authorized",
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
            entity_type="task",
            entity_id=task.id,
            base_revision=exc.base_revision,
            server_revision=task.revision,
            conflict_type=stored_conflict.conflict_type,
            resolution_status=stored_conflict.resolution_status,
            server_entity=server_entity,
            local_payload=local_payload,
            server_updated_at=task.updated_at,
        )
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content=conflict.model_dump(mode="json"),
        )
    except TaskAssigneeInvalid as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc
    except MatterWorkspaceClosed as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Task update could not be committed",
        ) from exc
    return _task_response(task)


@router.delete(
    "/tasks/{task_id}",
    response_model=SyncMutationAcknowledgement,
    responses={409: {"model": SyncRevisionConflict}},
)
def delete_task_endpoint(
    task_id: UUID,
    operation_id: UUID = Query(...),
    base_revision: int = Query(..., ge=1),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> SyncMutationAcknowledgement | JSONResponse:
    try:
        delete_task(
            lambda: database_session.SessionLocal(),
            actor_user=current_user,
            task_id=task_id,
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
    except TaskNotFound as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except (TaskUnauthorized, MatterUnauthorized) as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)) from exc
    except TaskStaleRevision as exc:
        task = db.get(Task, task_id)
        if task is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found") from exc
        server_entity = _task_response(task).model_dump(mode="json")
        local_payload = {"action": "TASK_SOFT_DELETED"}
        try:
            stored_conflict = record_sync_conflict(
                lambda: database_session.SessionLocal(),
                actor_user=current_user,
                operation_id=operation_id,
                entity_type="task",
                entity_id=task.id,
                operation_type="DELETE",
                base_revision=exc.base_revision,
                server_revision=task.revision,
                conflict_type="DELETE_VS_UPDATE",
                local_payload=local_payload,
                server_snapshot=server_entity,
            )
        except SyncConflictForbidden as conflict_exc:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Task conflict is no longer authorized",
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
            entity_type="task",
            entity_id=task.id,
            base_revision=exc.base_revision,
            server_revision=task.revision,
            conflict_type=stored_conflict.conflict_type,
            resolution_status=stored_conflict.resolution_status,
            server_entity=server_entity,
            local_payload=local_payload,
            server_updated_at=task.updated_at,
        )
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content=conflict.model_dump(mode="json"),
        )
    operation = db.get(SyncOperation, operation_id)
    task = db.get(Task, task_id)
    if (
        operation is None
        or operation.client_user_id != current_user.id
        or operation.entity_id != task_id
        or operation.status != "ACKNOWLEDGED"
        or operation.result_revision is None
        or operation.acknowledged_at is None
        or task is None
        or task.deleted_at is None
        or task.deleted_by is None
    ):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Task deletion acknowledgement is unavailable",
        )
    return SyncMutationAcknowledgement(
        operation_id=operation.operation_id,
        entity_type="task",
        entity_id=task.id,
        status="ACKNOWLEDGED",
        result_revision=operation.result_revision,
        acknowledged_at=operation.acknowledged_at,
        deleted_at=task.deleted_at,
        deleted_by=task.deleted_by,
    )


@router.post("/tasks/{task_id}/restore", response_model=TaskResponse)
def restore_task_endpoint(
    task_id: UUID,
    operation_id: UUID = Query(...),
    current_user: User = Depends(get_current_user),
) -> TaskResponse:
    try:
        restored_id = restore_task(
            lambda: database_session.SessionLocal(),
            actor_user=current_user,
            task_id=task_id,
            operation_id=operation_id,
        )
    except TaskNotFound as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except (TaskUnauthorized, MatterUnauthorized) as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)) from exc
    except MatterWorkspaceClosed as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc
    with database_session.SessionLocal() as session:
        task = session.get(Task, restored_id)
    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    return _task_response(task)
