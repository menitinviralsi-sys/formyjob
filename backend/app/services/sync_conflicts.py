from __future__ import annotations

from datetime import datetime, timezone
from typing import Literal
from uuid import UUID, uuid4

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.orm import Session

from app.db.models.audit import ActivityLog
from app.db.models.identity import User
from app.db.models.matters import FollowUp, Matter, Task
from app.db.models.sync import IdempotencyRecord, SyncConflict, SyncOperation
from app.services.entity_revision import OperationIdCollision, request_payload_hash
from app.services.matter_management import can_read_matter
from app.schemas.sync import SyncConflictResolutionRequest


ConflictType = Literal[
    "CONCURRENT_UPDATE",
    "DELETE_VS_UPDATE",
    "UPDATE_VS_DELETE",
]


class SyncConflictNotFound(Exception):
    pass


class SyncConflictForbidden(Exception):
    pass


class SyncConflictStateError(Exception):
    pass


def _target(
    session: Session,
    *,
    entity_type: str,
    entity_id: UUID,
) -> tuple[Matter | Task | FollowUp | None, Matter | None]:
    if entity_type == "matter":
        matter = session.get(Matter, entity_id)
        return matter, matter
    if entity_type == "task":
        entity = session.get(Task, entity_id)
        return entity, session.get(Matter, entity.matter_id) if entity else None
    if entity_type == "follow_up":
        entity = session.get(FollowUp, entity_id)
        return entity, session.get(Matter, entity.matter_id) if entity else None
    return None, None


def _operation_request_hash(
    *,
    entity_type: str,
    entity_id: UUID,
    operation_type: str,
    base_revision: int,
    local_payload: dict[str, object],
) -> str:
    if operation_type == "UPDATE":
        values = {**local_payload, "base_revision": base_revision}
    else:
        action = {
            "matter": "MATTER_DELETED",
            "task": "TASK_SOFT_DELETED",
            "follow_up": "FOLLOW_UP_SOFT_DELETED",
        }[entity_type]
        id_field = {
            "matter": "matter_id",
            "task": "task_id",
            "follow_up": "follow_up_id",
        }[entity_type]
        values = {
            "action": action,
            id_field: str(entity_id),
            "base_revision": base_revision,
        }
    normalized = {
        key: None if value is None else str(value)
        for key, value in values.items()
    }
    return request_payload_hash(normalized)


def _ensure_conflict_access(
    session: Session,
    *,
    conflict: SyncConflict,
    user: User,
) -> tuple[SyncOperation, Matter, Matter | Task | FollowUp]:
    operation = session.get(SyncOperation, conflict.operation_id)
    if (
        operation is None
        or conflict.client_user_id != user.id
        or operation.client_user_id != user.id
    ):
        raise SyncConflictNotFound
    entity, matter = _target(
        session,
        entity_type=conflict.entity_type,
        entity_id=conflict.entity_id,
    )
    if (
        entity is None
        or matter is None
        or not can_read_matter(session, user=user, matter=matter, include_deleted=True)
        or (matter.team_workspace_id or matter.personal_workspace_id)
        != conflict.workspace_id
        or matter.id != conflict.matter_id
    ):
        raise SyncConflictNotFound
    return operation, matter, entity


def _available_actions(
    *,
    operation: SyncOperation,
    matter: Matter,
    entity: Matter | Task | FollowUp,
    user: User,
    session: Session,
) -> list[str]:
    actions = ["ACCEPT_SERVER"]
    if not getattr(entity, "deleted_at", None) and matter.deleted_at is None:
        from app.services.matter_management import can_mutate_matter

        if can_mutate_matter(session, user=user, matter=matter):
            if operation.operation_type in {"UPDATE", "DELETE"}:
                actions.append("REAPPLY_LOCAL")
            if operation.operation_type == "UPDATE":
                actions.append("MANUAL")
    return actions


def record_sync_conflict(
    session_factory,
    *,
    actor_user: User,
    operation_id: UUID,
    entity_type: Literal["matter", "task", "follow_up"],
    entity_id: UUID,
    operation_type: Literal["UPDATE", "DELETE"],
    base_revision: int,
    server_revision: int,
    conflict_type: ConflictType,
    local_payload: dict[str, object],
    server_snapshot: dict[str, object],
) -> SyncConflict:
    with session_factory() as session:
        with session.begin():
            entity, matter = _target(
                session,
                entity_type=entity_type,
                entity_id=entity_id,
            )
            if (
                entity is None
                or matter is None
                or not can_read_matter(
                    session,
                    user=actor_user,
                    matter=matter,
                    include_deleted=True,
                )
            ):
                raise SyncConflictForbidden

            workspace_id = matter.team_workspace_id or matter.personal_workspace_id
            if workspace_id is None:
                raise SyncConflictStateError("Conflict entity is missing workspace context")
            request_hash = _operation_request_hash(
                entity_type=entity_type,
                entity_id=entity_id,
                operation_type=operation_type,
                base_revision=base_revision,
                local_payload=local_payload,
            )
            inserted_id = session.scalar(
                pg_insert(SyncOperation)
                .values(
                    operation_id=operation_id,
                    client_user_id=actor_user.id,
                    workspace_id=workspace_id,
                    entity_type=entity_type,
                    entity_id=entity_id,
                    operation_type=operation_type,
                    status="CONFLICTED",
                    base_revision=base_revision,
                    request_hash=request_hash,
                    error_code="REVISION_CONFLICT",
                    attempt_count=1,
                )
                .on_conflict_do_nothing(index_elements=[SyncOperation.operation_id])
                .returning(SyncOperation.operation_id)
            )
            if inserted_id is None:
                existing = session.get(SyncOperation, operation_id)
                existing_conflict = session.scalar(
                    select(SyncConflict)
                    .where(SyncConflict.operation_id == operation_id)
                    .with_for_update()
                )
                if (
                    existing is None
                    or existing_conflict is None
                    or existing.client_user_id != actor_user.id
                    or existing.request_hash != request_hash
                ):
                    raise OperationIdCollision(
                        "Operation ID was already used for a different request"
                    )
                return existing_conflict

            conflict = SyncConflict(
                id=uuid4(),
                operation_id=operation_id,
                client_user_id=actor_user.id,
                workspace_id=workspace_id,
                matter_id=matter.id,
                entity_type=entity_type,
                entity_id=entity_id,
                conflict_type=conflict_type,
                base_revision=base_revision,
                server_revision=server_revision,
                deletion_tombstone=(
                    local_payload if operation_type == "DELETE" else None
                ),
                update_payload=(
                    local_payload if operation_type == "UPDATE" else None
                ),
                server_snapshot=server_snapshot,
                correlation_id=operation_id,
            )
            session.add(conflict)
            session.add(
                IdempotencyRecord(
                    operation_id=operation_id,
                    client_user_id=actor_user.id,
                    target_entity_id=entity_id,
                    request_hash=request_hash,
                    result_status="CONFLICTED",
                )
            )
            session.add(
                ActivityLog(
                    id=uuid4(),
                    actor_user_id=actor_user.id,
                    workspace_id=workspace_id,
                    target_entity_type="sync_conflict",
                    target_entity_id=conflict.id,
                    action_type="SYNC_CONFLICT_RECORDED",
                    previous_state=None,
                    resulting_state={
                        "operation_id": str(operation_id),
                        "entity_type": entity_type,
                        "entity_id": str(entity_id),
                        "conflict_type": conflict_type,
                        "base_revision": base_revision,
                        "server_revision": server_revision,
                    },
                    correlation_id=operation_id,
                )
            )
            session.flush()
            return conflict


def get_conflict(
    session: Session,
    *,
    conflict_id: UUID,
    user: User,
) -> tuple[SyncConflict, SyncOperation, Matter, Matter | Task | FollowUp, list[str]]:
    conflict = session.scalar(
        select(SyncConflict).where(SyncConflict.id == conflict_id)
    )
    if conflict is None:
        raise SyncConflictNotFound
    operation, matter, entity = _ensure_conflict_access(
        session,
        conflict=conflict,
        user=user,
    )
    return (
        conflict,
        operation,
        matter,
        entity,
        _available_actions(
            operation=operation,
            matter=matter,
            entity=entity,
            user=user,
            session=session,
        ),
    )


def get_conflict_by_operation(
    session: Session,
    *,
    operation_id: UUID,
    user: User,
) -> tuple[SyncConflict, SyncOperation, Matter, Matter | Task | FollowUp, list[str]] | None:
    conflict = session.scalar(
        select(SyncConflict).where(SyncConflict.operation_id == operation_id)
    )
    if conflict is None:
        return None
    try:
        return (
            conflict,
            *_with_actions(session, conflict=conflict, user=user),
        )
    except SyncConflictNotFound:
        return None


def list_conflicts(
    session: Session,
    *,
    user: User,
    resolution_status: str | None,
) -> list[tuple[SyncConflict, SyncOperation, Matter, Matter | Task | FollowUp, list[str]]]:
    query = (
        select(SyncConflict)
        .where(SyncConflict.client_user_id == user.id)
        .order_by(SyncConflict.created_at.desc(), SyncConflict.id)
        .limit(100)
    )
    if resolution_status is not None:
        query = query.where(SyncConflict.resolution_status == resolution_status)
    results = []
    for conflict in session.scalars(query).all():
        try:
            results.append(
                (conflict, *_with_actions(session, conflict=conflict, user=user))
            )
        except SyncConflictNotFound:
            continue
    return results


def _with_actions(
    session: Session,
    *,
    conflict: SyncConflict,
    user: User,
) -> tuple[SyncOperation, Matter, Matter | Task | FollowUp, list[str]]:
    operation, matter, entity = _ensure_conflict_access(
        session,
        conflict=conflict,
        user=user,
    )
    return (
        operation,
        matter,
        entity,
        _available_actions(
            operation=operation,
            matter=matter,
            entity=entity,
            user=user,
            session=session,
        ),
    )


def begin_conflict_resolution(
    session_factory,
    *,
    conflict_id: UUID,
    user: User,
    request: SyncConflictResolutionRequest,
) -> tuple[SyncConflict, SyncOperation, Matter | Task | FollowUp, bool]:
    payload = request.model_dump(mode="json", exclude_none=True)
    with session_factory() as session:
        with session.begin():
            conflict = session.scalar(
                select(SyncConflict)
                .where(SyncConflict.id == conflict_id)
                .with_for_update()
            )
            if conflict is None:
                raise SyncConflictNotFound
            operation, matter, entity = _ensure_conflict_access(
                session,
                conflict=conflict,
                user=user,
            )
            if conflict.resolution_status == "RESOLVED":
                if (
                    conflict.resolution_action == request.action
                    and conflict.resolution_operation_id
                    == request.resolution_operation_id
                    and conflict.resolution_payload == payload
                ):
                    return conflict, operation, entity, True
                raise SyncConflictStateError("Conflict has already been resolved")
            actions = _available_actions(
                operation=operation,
                matter=matter,
                entity=entity,
                user=user,
                session=session,
            )
            if request.action not in actions:
                raise SyncConflictForbidden
            if conflict.resolution_status == "PROCESSING":
                if (
                    conflict.resolution_action != request.action
                    or conflict.resolution_operation_id
                    != request.resolution_operation_id
                    or conflict.resolution_payload != payload
                ):
                    raise SyncConflictStateError(
                        "A different resolution is already in progress"
                    )
                return conflict, operation, entity, False
            current_revision = int(entity.revision)
            if current_revision != request.expected_server_revision:
                raise SyncConflictStateError("Server revision changed; refresh the conflict")
            conflict.resolution_status = "PROCESSING"
            conflict.resolution_action = request.action
            conflict.resolution_operation_id = request.resolution_operation_id
            conflict.resolution_payload = payload
            conflict.updated_at = datetime.now(timezone.utc)
            session.add(
                ActivityLog(
                    id=uuid4(),
                    actor_user_id=user.id,
                    workspace_id=conflict.workspace_id,
                    target_entity_type="sync_conflict",
                    target_entity_id=conflict.id,
                    action_type="SYNC_CONFLICT_RESOLUTION_STARTED",
                    previous_state={"resolution_status": "PENDING"},
                    resulting_state={
                        "resolution_status": "PROCESSING",
                        "action": request.action,
                        "resolution_operation_id": (
                            str(request.resolution_operation_id)
                            if request.resolution_operation_id
                            else None
                        ),
                        "expected_server_revision": request.expected_server_revision,
                    },
                    correlation_id=conflict.correlation_id,
                )
            )
            session.flush()
            return conflict, operation, entity, False


def finish_conflict_resolution(
    session_factory,
    *,
    conflict_id: UUID,
    user: User,
    resolution_action: str,
    resolution_operation_id: UUID | None,
    resolution_revision: int,
) -> SyncConflict:
    with session_factory() as session:
        with session.begin():
            conflict = session.scalar(
                select(SyncConflict)
                .where(SyncConflict.id == conflict_id)
                .with_for_update()
            )
            if conflict is None:
                raise SyncConflictNotFound
            _, _, entity = _ensure_conflict_access(
                session,
                conflict=conflict,
                user=user,
            )
            if (
                conflict.resolution_status == "RESOLVED"
                and conflict.resolution_action == resolution_action
                and conflict.resolution_operation_id == resolution_operation_id
                and conflict.resolved_revision == resolution_revision
            ):
                return conflict
            if (
                conflict.resolution_status != "PROCESSING"
                or conflict.resolution_action != resolution_action
                or conflict.resolution_operation_id != resolution_operation_id
            ):
                raise SyncConflictStateError("Conflict resolution reservation changed")
            if resolution_action == "ACCEPT_SERVER" and entity.revision != resolution_revision:
                raise SyncConflictStateError("Server revision changed during acceptance")
            conflict.resolution_status = "RESOLVED"
            conflict.resolved_by = user.id
            conflict.resolved_at = datetime.now(timezone.utc)
            conflict.resolved_revision = resolution_revision
            conflict.updated_at = conflict.resolved_at
            session.add(
                ActivityLog(
                    id=uuid4(),
                    actor_user_id=user.id,
                    workspace_id=conflict.workspace_id,
                    target_entity_type="sync_conflict",
                    target_entity_id=conflict.id,
                    action_type="SYNC_CONFLICT_RESOLVED",
                    previous_state={"resolution_status": "PROCESSING"},
                    resulting_state={
                        "resolution_status": "RESOLVED",
                        "action": resolution_action,
                        "resolution_operation_id": (
                            str(resolution_operation_id)
                            if resolution_operation_id
                            else None
                        ),
                        "resolved_revision": resolution_revision,
                    },
                    correlation_id=conflict.correlation_id,
                )
            )
            session.flush()
            return conflict


def reset_conflict_resolution(
    session_factory,
    *,
    conflict_id: UUID,
    user: User,
    resolution_operation_id: UUID | None,
) -> None:
    with session_factory() as session:
        with session.begin():
            conflict = session.scalar(
                select(SyncConflict)
                .where(SyncConflict.id == conflict_id)
                .with_for_update()
            )
            if conflict is None or conflict.client_user_id != user.id:
                return
            if (
                conflict.resolution_status == "PROCESSING"
                and conflict.resolution_operation_id == resolution_operation_id
            ):
                conflict.resolution_status = "PENDING"
                conflict.resolution_action = None
                conflict.resolution_operation_id = None
                conflict.resolution_payload = None
                conflict.updated_at = datetime.now(timezone.utc)
