from __future__ import annotations

from datetime import datetime, timezone
from typing import Literal
from uuid import UUID, uuid4

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models.audit import ActivityLog
from app.db.models.identity import PersonalWorkspace, TeamWorkspace, User
from app.db.models.matters import FollowUp, Matter, Task
from app.services.entity_revision import (
    append_entity_revision,
    complete_mutation_operation,
    reserve_mutation_operation,
)
from app.services.matter_management import (
    MatterNotFound,
    MatterUnauthorized,
    MatterWorkspaceClosed,
    can_mutate_matter,
)


class FollowUpOperationError(Exception):
    pass


class FollowUpNotFound(FollowUpOperationError):
    pass


class FollowUpUnauthorized(FollowUpOperationError):
    pass


class FollowUpStaleRevision(FollowUpOperationError):
    def __init__(self, base_revision: int, server_revision: int) -> None:
        super().__init__("FollowUp base revision is stale")
        self.base_revision = base_revision
        self.server_revision = server_revision


class FollowUpTaskInvalid(FollowUpOperationError):
    pass


def _iso(value: datetime | None) -> str | None:
    return value.isoformat() if value is not None else None


def _follow_up_full_snapshot(follow_up: FollowUp) -> dict[str, object]:
    return {
        "schema_version": 1,
        "snapshot_type": "FULL",
        "entity_type": "follow_up",
        "entity_id": follow_up.id,
        "state": {
            "id": str(follow_up.id),
            "matter_id": str(follow_up.matter_id),
            "task_id": str(follow_up.task_id) if follow_up.task_id is not None else None,
            "owner_user_id": str(follow_up.owner_user_id),
            "note": follow_up.note,
            "status": follow_up.status,
            "due_at": _iso(follow_up.due_at),
            "previous_due_at": _iso(follow_up.previous_due_at),
            "completed_at": _iso(follow_up.completed_at),
            "revision": follow_up.revision,
            "created_at": _iso(follow_up.created_at),
            "updated_at": _iso(follow_up.updated_at),
            "deleted_at": _iso(follow_up.deleted_at),
            "deleted_by": str(follow_up.deleted_by) if follow_up.deleted_by is not None else None,
        },
    }


def _follow_up_partial_snapshot(
    follow_up: FollowUp,
    *,
    changed_fields: dict[str, object],
) -> dict[str, object]:
    state: dict[str, object] = {"id": str(follow_up.id)}
    for field_name in (
        "task_id",
        "owner_user_id",
        "note",
        "status",
        "due_at",
        "previous_due_at",
        "completed_at",
    ):
        if field_name not in changed_fields:
            continue
        value = changed_fields[field_name]
        if isinstance(value, UUID):
            state[field_name] = str(value)
        elif isinstance(value, datetime):
            state[field_name] = value.isoformat()
        else:
            state[field_name] = value
    return {
        "schema_version": 1,
        "snapshot_type": "PARTIAL",
        "entity_type": "follow_up",
        "entity_id": follow_up.id,
        "state": state,
    }


def _normalize_payload(payload: dict[str, object]) -> dict[str, str | None]:
    normalized: dict[str, str | None] = {}
    for key, value in payload.items():
        if value is None:
            normalized[key] = None
        elif isinstance(value, UUID):
            normalized[key] = str(value)
        elif isinstance(value, datetime):
            normalized[key] = value.astimezone(timezone.utc).isoformat()
        else:
            normalized[key] = str(value)
    return normalized


def validate_follow_up_task(
    session: Session,
    *,
    matter: Matter,
    task_id: UUID | None,
) -> Task | None:
    if task_id is None:
        return None
    task = session.scalar(
        select(Task).where(
            Task.id == task_id,
            Task.matter_id == matter.id,
            Task.deleted_at.is_(None),
        )
    )
    if task is None:
        raise FollowUpTaskInvalid(
            "Task must exist in the same active Matter and must not be soft-deleted"
        )
    return task


def validate_follow_up_owner(
    session: Session,
    *,
    matter: Matter,
    actor_user: User,
) -> UUID:
    if not can_mutate_matter(session, user=actor_user, matter=matter):
        raise FollowUpUnauthorized("FollowUp owner policy requires Matter mutation authority")

    if matter.personal_workspace_id is not None:
        workspace = session.get(PersonalWorkspace, matter.personal_workspace_id)
        if (
            workspace is None
            or workspace.owner_user_id != actor_user.id
            or matter.owner_user_id != actor_user.id
        ):
            raise FollowUpUnauthorized("Personal FollowUp owner must be the Matter owner")
        return matter.owner_user_id

    if matter.team_workspace_id is not None:
        if matter.owner_user_id != actor_user.id:
            raise FollowUpUnauthorized(
                "Team FollowUp owner defaults to the Matter owner"
            )
        return matter.owner_user_id
    raise FollowUpUnauthorized("FollowUp Matter has no workspace")


def create_follow_up(
    session_factory,
    *,
    actor_user: User,
    matter_id: UUID,
    operation_id: UUID,
    task_id: UUID | None,
    note: str | None,
    status: Literal["PENDING", "COMPLETED", "POSTPONED", "CANCELLED"],
    due_at: datetime,
) -> UUID:
    now = datetime.now(timezone.utc)
    follow_up_id = uuid4()
    with session_factory() as session:
        with session.begin():
            matter = session.get(Matter, matter_id)
            if matter is None:
                raise MatterNotFound("Matter does not exist")
            workspace_id = matter.team_workspace_id or matter.personal_workspace_id
            replay_target = reserve_mutation_operation(
                session,
                operation_id=operation_id,
                actor_user_id=actor_user.id,
                workspace_id=workspace_id,
                entity_type="follow_up",
                entity_id=follow_up_id,
                operation_type="CREATE",
                request_payload=_normalize_payload(
                    {
                        "matter_id": matter_id,
                        "task_id": task_id,
                        "note": note,
                        "status": status,
                        "due_at": due_at,
                    }
                ),
            )
            if replay_target is not None:
                return replay_target

            if matter.deleted_at is not None:
                raise MatterUnauthorized("Soft-deleted Matter cannot receive FollowUps")
            if matter.team_workspace_id is not None:
                team_workspace = session.get(TeamWorkspace, matter.team_workspace_id)
                if (
                    team_workspace is None
                    or team_workspace.deleted_at is not None
                    or team_workspace.status != "ACTIVE"
                ):
                    raise MatterWorkspaceClosed("Team Workspace is not active")

            owner_user_id = validate_follow_up_owner(
                session,
                matter=matter,
                actor_user=actor_user,
            )
            validate_follow_up_task(session, matter=matter, task_id=task_id)

            completed_at = now if status == "COMPLETED" else None
            follow_up = FollowUp(
                id=follow_up_id,
                matter_id=matter_id,
                task_id=task_id,
                owner_user_id=owner_user_id,
                note=note,
                status=status,
                due_at=due_at,
                previous_due_at=None,
                completed_at=completed_at,
                revision=1,
            )
            session.add(follow_up)
            session.flush()
            session.refresh(follow_up)

            append_entity_revision(
                session,
                entity_type="follow_up",
                entity_id=follow_up.id,
                revision=follow_up.revision,
                operation_id=operation_id,
                actor_user_id=actor_user.id,
                action_type="FOLLOW_UP_CREATED",
                payload_snapshot=None,
            )
            session.add(
                ActivityLog(
                    id=uuid4(),
                    actor_user_id=actor_user.id,
                    workspace_id=workspace_id,
                    target_entity_type="follow_up",
                    target_entity_id=follow_up.id,
                    action_type="FOLLOW_UP_CREATED",
                    correlation_id=operation_id,
                    previous_state=None,
                    resulting_state={
                        "matter_id": str(matter_id),
                        "task_id": str(task_id) if task_id is not None else None,
                        "owner_user_id": str(owner_user_id),
                        "status": status,
                        "due_at": due_at.isoformat(),
                    },
                )
            )
            complete_mutation_operation(
                session,
                operation_id=operation_id,
                actor_user_id=actor_user.id,
                entity_type="follow_up",
                entity_id=follow_up.id,
                result_revision=follow_up.revision,
                acknowledged_at=now,
            )
            session.flush()
    return follow_up_id


def update_follow_up(
    session_factory,
    *,
    actor_user: User,
    follow_up_id: UUID,
    operation_id: UUID,
    base_revision: int,
    changes: dict[str, object],
    retry_of_operation_id: UUID | None = None,
) -> FollowUp:
    now = datetime.now(timezone.utc)
    with session_factory() as session:
        with session.begin():
            follow_up = session.scalar(
                select(FollowUp)
                .where(FollowUp.id == follow_up_id)
                .with_for_update()
            )
            if follow_up is None:
                raise FollowUpNotFound("FollowUp does not exist")
            matter = session.get(Matter, follow_up.matter_id)
            if matter is None:
                raise MatterNotFound("FollowUp parent Matter does not exist")

            replay_target = reserve_mutation_operation(
                session,
                operation_id=operation_id,
                actor_user_id=actor_user.id,
                workspace_id=matter.team_workspace_id or matter.personal_workspace_id,
                entity_type="follow_up",
                entity_id=follow_up.id,
                operation_type="UPDATE",
                request_payload=_normalize_payload({
                    **changes,
                    "base_revision": base_revision,
                }),
                base_revision=base_revision,
                retry_of_operation_id=retry_of_operation_id,
            )
            if replay_target is not None:
                return session.get(FollowUp, replay_target)

            if matter.deleted_at is not None:
                raise MatterUnauthorized("Soft-deleted Matter cannot receive FollowUp updates")
            if not can_mutate_matter(session, user=actor_user, matter=matter):
                raise FollowUpUnauthorized("FollowUp mutation is not authorized")
            if follow_up.deleted_at is not None:
                raise FollowUpUnauthorized("Deleted FollowUp must be restored before update")
            if follow_up.revision != base_revision:
                raise FollowUpStaleRevision(base_revision, follow_up.revision)

            previous_state = {
                "task_id": str(follow_up.task_id) if follow_up.task_id is not None else None,
                "owner_user_id": str(follow_up.owner_user_id),
                "note": follow_up.note,
                "status": follow_up.status,
                "due_at": _iso(follow_up.due_at),
                "previous_due_at": _iso(follow_up.previous_due_at),
                "completed_at": _iso(follow_up.completed_at),
            }
            changed_fields: dict[str, object] = {}
            action_type = "FOLLOW_UP_UPDATED"

            if "task_id" in changes:
                task_id = changes["task_id"]
                validate_follow_up_task(session, matter=matter, task_id=task_id)
                follow_up.task_id = task_id
                changed_fields["task_id"] = task_id

            if "owner_user_id" in changes:
                raise FollowUpUnauthorized(
                    "FollowUp owner reassignment is not permitted in this phase"
                )

            if "due_at" in changes:
                new_due_at = changes["due_at"]
                if follow_up.due_at != new_due_at:
                    follow_up.previous_due_at = follow_up.due_at
                    follow_up.due_at = new_due_at
                    changed_fields["previous_due_at"] = follow_up.previous_due_at
                    changed_fields["due_at"] = new_due_at
                    action_type = "FOLLOW_UP_RESCHEDULED"

            if "note" in changes:
                follow_up.note = changes["note"]
                changed_fields["note"] = changes["note"]

            if "status" in changes:
                new_status = changes["status"]
                if new_status == "COMPLETED":
                    follow_up.completed_at = now
                    action_type = "FOLLOW_UP_COMPLETED"
                elif follow_up.status == "COMPLETED":
                    follow_up.completed_at = None
                follow_up.status = new_status
                changed_fields["status"] = new_status
                changed_fields["completed_at"] = follow_up.completed_at

            follow_up.revision += 1
            follow_up.updated_at = now
            session.flush()
            session.refresh(follow_up)

            append_entity_revision(
                session,
                entity_type="follow_up",
                entity_id=follow_up.id,
                revision=follow_up.revision,
                operation_id=operation_id,
                actor_user_id=actor_user.id,
                action_type=action_type,
                payload_snapshot=_follow_up_partial_snapshot(
                    follow_up,
                    changed_fields=changed_fields,
                ),
            )
            session.add(
                ActivityLog(
                    id=uuid4(),
                    actor_user_id=actor_user.id,
                    workspace_id=matter.team_workspace_id or matter.personal_workspace_id,
                    target_entity_type="follow_up",
                    target_entity_id=follow_up.id,
                    action_type=action_type,
                    correlation_id=operation_id,
                    previous_state=previous_state,
                    resulting_state={
                        "matter_id": str(matter.id),
                        "task_id": str(follow_up.task_id) if follow_up.task_id is not None else None,
                        "owner_user_id": str(follow_up.owner_user_id),
                        "status": follow_up.status,
                        "due_at": _iso(follow_up.due_at),
                        "previous_due_at": _iso(follow_up.previous_due_at),
                        "completed_at": _iso(follow_up.completed_at),
                    },
                )
            )
            complete_mutation_operation(
                session,
                operation_id=operation_id,
                actor_user_id=actor_user.id,
                entity_type="follow_up",
                entity_id=follow_up.id,
                result_revision=follow_up.revision,
                acknowledged_at=now,
            )
            session.flush()
            return follow_up


def delete_follow_up(
    session_factory,
    *,
    actor_user: User,
    follow_up_id: UUID,
    operation_id: UUID,
    base_revision: int,
    retry_of_operation_id: UUID | None = None,
) -> UUID:
    now = datetime.now(timezone.utc)
    with session_factory() as session:
        with session.begin():
            follow_up = session.get(FollowUp, follow_up_id)
            if follow_up is None:
                raise FollowUpNotFound("FollowUp does not exist")
            matter = session.get(Matter, follow_up.matter_id)
            if matter is None:
                raise MatterNotFound("FollowUp parent Matter does not exist")
            replay_target = reserve_mutation_operation(
                session,
                operation_id=operation_id,
                actor_user_id=actor_user.id,
                workspace_id=matter.team_workspace_id or matter.personal_workspace_id,
                entity_type="follow_up",
                entity_id=follow_up.id,
                operation_type="DELETE",
                request_payload={
                    "action": "FOLLOW_UP_SOFT_DELETED",
                    "follow_up_id": str(follow_up.id),
                    "base_revision": str(base_revision),
                },
                base_revision=base_revision,
                retry_of_operation_id=retry_of_operation_id,
            )
            if replay_target is not None:
                return replay_target
            if not can_mutate_matter(session, user=actor_user, matter=matter):
                raise FollowUpUnauthorized("FollowUp deletion is not authorized")
            if follow_up.revision != base_revision:
                raise FollowUpStaleRevision(base_revision, follow_up.revision)
            if follow_up.deleted_at is not None:
                complete_mutation_operation(
                    session,
                    operation_id=operation_id,
                    actor_user_id=actor_user.id,
                    entity_type="follow_up",
                    entity_id=follow_up.id,
                    result_revision=follow_up.revision,
                    acknowledged_at=now,
                )
                session.flush()
                return follow_up.id

            follow_up.deleted_at = now
            follow_up.deleted_by = actor_user.id
            follow_up.revision += 1
            follow_up.updated_at = now
            session.flush()
            session.refresh(follow_up)
            append_entity_revision(
                session,
                entity_type="follow_up",
                entity_id=follow_up.id,
                revision=follow_up.revision,
                operation_id=operation_id,
                actor_user_id=actor_user.id,
                action_type="FOLLOW_UP_SOFT_DELETED",
                payload_snapshot=_follow_up_full_snapshot(follow_up),
            )
            session.add(
                ActivityLog(
                    id=uuid4(),
                    actor_user_id=actor_user.id,
                    workspace_id=matter.team_workspace_id or matter.personal_workspace_id,
                    target_entity_type="follow_up",
                    target_entity_id=follow_up.id,
                    action_type="FOLLOW_UP_SOFT_DELETED",
                    correlation_id=operation_id,
                    previous_state={"deleted_at": None, "deleted_by": None},
                    resulting_state={
                        "matter_id": str(matter.id),
                        "task_id": str(follow_up.task_id) if follow_up.task_id else None,
                        "deleted_at": now.isoformat(),
                        "deleted_by": str(actor_user.id),
                        "revision": follow_up.revision,
                    },
                )
            )
            complete_mutation_operation(
                session,
                operation_id=operation_id,
                actor_user_id=actor_user.id,
                entity_type="follow_up",
                entity_id=follow_up.id,
                result_revision=follow_up.revision,
                acknowledged_at=now,
            )
            session.flush()
    return follow_up_id


def restore_follow_up(
    session_factory,
    *,
    actor_user: User,
    follow_up_id: UUID,
    operation_id: UUID,
) -> UUID:
    now = datetime.now(timezone.utc)
    with session_factory() as session:
        with session.begin():
            follow_up = session.get(FollowUp, follow_up_id)
            if follow_up is None:
                raise FollowUpNotFound("FollowUp does not exist")
            matter = session.get(Matter, follow_up.matter_id)
            if matter is None:
                raise MatterNotFound("FollowUp parent Matter does not exist")
            replay_target = reserve_mutation_operation(
                session,
                operation_id=operation_id,
                actor_user_id=actor_user.id,
                workspace_id=matter.team_workspace_id or matter.personal_workspace_id,
                entity_type="follow_up",
                entity_id=follow_up.id,
                operation_type="RESTORE",
                request_payload={
                    "action": "FOLLOW_UP_RESTORED",
                    "follow_up_id": str(follow_up.id),
                },
            )
            if replay_target is not None:
                return replay_target
            if not can_mutate_matter(session, user=actor_user, matter=matter):
                raise FollowUpUnauthorized("FollowUp restore is not authorized")
            if follow_up.deleted_at is None:
                complete_mutation_operation(
                    session,
                    operation_id=operation_id,
                    actor_user_id=actor_user.id,
                    entity_type="follow_up",
                    entity_id=follow_up.id,
                    result_revision=follow_up.revision,
                    acknowledged_at=now,
                )
                session.flush()
                return follow_up.id

            prior_deleted_at = follow_up.deleted_at
            prior_deleted_by = follow_up.deleted_by
            follow_up.deleted_at = None
            follow_up.deleted_by = None
            follow_up.revision += 1
            follow_up.updated_at = now
            session.flush()
            session.refresh(follow_up)
            append_entity_revision(
                session,
                entity_type="follow_up",
                entity_id=follow_up.id,
                revision=follow_up.revision,
                operation_id=operation_id,
                actor_user_id=actor_user.id,
                action_type="FOLLOW_UP_RESTORED",
                payload_snapshot=_follow_up_full_snapshot(follow_up),
            )
            session.add(
                ActivityLog(
                    id=uuid4(),
                    actor_user_id=actor_user.id,
                    workspace_id=matter.team_workspace_id or matter.personal_workspace_id,
                    target_entity_type="follow_up",
                    target_entity_id=follow_up.id,
                    action_type="FOLLOW_UP_RESTORED",
                    correlation_id=operation_id,
                    previous_state={
                        "deleted_at": prior_deleted_at.isoformat(),
                        "deleted_by": str(prior_deleted_by) if prior_deleted_by else None,
                    },
                    resulting_state={
                        "matter_id": str(matter.id),
                        "task_id": str(follow_up.task_id) if follow_up.task_id else None,
                        "deleted_at": None,
                        "deleted_by": None,
                        "revision": follow_up.revision,
                    },
                )
            )
            complete_mutation_operation(
                session,
                operation_id=operation_id,
                actor_user_id=actor_user.id,
                entity_type="follow_up",
                entity_id=follow_up.id,
                result_revision=follow_up.revision,
                acknowledged_at=now,
            )
            session.flush()
    return follow_up_id
