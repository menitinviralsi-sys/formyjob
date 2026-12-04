from __future__ import annotations

from datetime import datetime, timezone
from typing import Literal
from uuid import UUID, uuid4

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models.audit import ActivityLog
from app.db.models.identity import PersonalWorkspace, TeamWorkspace, User, WorkspaceMember
from app.db.models.matters import Matter, Task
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


class TaskOperationError(Exception):
    pass


class TaskNotFound(TaskOperationError):
    pass


class TaskUnauthorized(TaskOperationError):
    pass


class TaskStaleRevision(TaskOperationError):
    def __init__(self, base_revision: int, server_revision: int) -> None:
        super().__init__("Task base revision is stale")
        self.base_revision = base_revision
        self.server_revision = server_revision


class TaskAssigneeInvalid(TaskOperationError):
    pass


def _iso(value: datetime | None) -> str | None:
    return value.isoformat() if value is not None else None


def _task_full_snapshot(task: Task) -> dict[str, object]:
    return {
        "schema_version": 1,
        "snapshot_type": "FULL",
        "entity_type": "task",
        "entity_id": task.id,
        "state": {
            "id": str(task.id),
            "matter_id": str(task.matter_id),
            "assignee_user_id": (
                str(task.assignee_user_id) if task.assignee_user_id is not None else None
            ),
            "title": task.title,
            "description": task.description,
            "status": task.status,
            "sequence_number": task.sequence_number,
            "due_at": _iso(task.due_at),
            "revision": task.revision,
            "created_at": _iso(task.created_at),
            "updated_at": _iso(task.updated_at),
            "deleted_at": _iso(task.deleted_at),
            "deleted_by": str(task.deleted_by) if task.deleted_by is not None else None,
        },
    }


def _task_partial_snapshot(
    task: Task,
    *,
    changed_fields: dict[str, object],
) -> dict[str, object]:
    state: dict[str, object] = {"id": str(task.id)}
    for field_name in (
        "assignee_user_id",
        "title",
        "description",
        "status",
        "sequence_number",
        "due_at",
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
        "entity_type": "task",
        "entity_id": task.id,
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


def validate_task_assignee(
    session: Session,
    *,
    matter: Matter,
    assignee_user_id: UUID | None,
) -> None:
    if assignee_user_id is None:
        return
    assignee = session.get(User, assignee_user_id)
    if (
        assignee is None
        or assignee.deleted_at is not None
        or assignee.account_status != "ACTIVE"
    ):
        raise TaskAssigneeInvalid("Assignee account is not active")

    if matter.personal_workspace_id is not None:
        workspace = session.get(PersonalWorkspace, matter.personal_workspace_id)
        if (
            workspace is None
            or workspace.owner_user_id != assignee_user_id
            or matter.owner_user_id != assignee_user_id
        ):
            raise TaskAssigneeInvalid(
                "Personal Task assignee must be the Personal Workspace owner"
            )
        return

    if matter.team_workspace_id is None:
        raise TaskAssigneeInvalid("Task parent Matter has no workspace")
    membership = session.scalar(
        select(WorkspaceMember).where(
            WorkspaceMember.workspace_id == matter.team_workspace_id,
            WorkspaceMember.user_id == assignee_user_id,
            WorkspaceMember.status == "ACTIVE",
        )
    )
    if membership is None:
        raise TaskAssigneeInvalid(
            "Team Task assignee must be an active member of the same Team Workspace"
        )


def create_task(
    session_factory,
    *,
    actor_user: User,
    matter_id: UUID,
    operation_id: UUID,
    title: str,
    description: str | None,
    assignee_user_id: UUID | None,
    status: Literal["OPEN", "IN_PROGRESS", "COMPLETED", "CANCELLED"],
    sequence_number: int | None,
    due_at: datetime | None,
) -> UUID:
    now = datetime.now(timezone.utc)
    task_id = uuid4()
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
                entity_type="task",
                entity_id=task_id,
                operation_type="CREATE",
                request_payload=_normalize_payload(
                    {
                        "matter_id": matter_id,
                        "title": title,
                        "description": description,
                        "assignee_user_id": assignee_user_id,
                        "status": status,
                        "sequence_number": sequence_number,
                        "due_at": due_at,
                    }
                ),
            )
            if replay_target is not None:
                return replay_target

            if matter.deleted_at is not None:
                raise MatterUnauthorized("Soft-deleted Matter cannot receive Tasks")
            if not can_mutate_matter(session, user=actor_user, matter=matter):
                raise MatterUnauthorized("Task creation is not authorized")
            validate_task_assignee(
                session,
                matter=matter,
                assignee_user_id=assignee_user_id,
            )

            task = Task(
                id=task_id,
                matter_id=matter_id,
                assignee_user_id=assignee_user_id,
                title=title,
                description=description,
                status=status,
                sequence_number=sequence_number,
                due_at=due_at,
                revision=1,
            )
            session.add(task)
            session.flush()
            session.refresh(task)

            append_entity_revision(
                session,
                entity_type="task",
                entity_id=task.id,
                revision=task.revision,
                operation_id=operation_id,
                actor_user_id=actor_user.id,
                action_type="TASK_CREATED",
                payload_snapshot=None,
            )
            session.add(
                ActivityLog(
                    id=uuid4(),
                    actor_user_id=actor_user.id,
                    workspace_id=workspace_id,
                    target_entity_type="task",
                    target_entity_id=task.id,
                    action_type="TASK_CREATED",
                    correlation_id=operation_id,
                    previous_state=None,
                    resulting_state={
                        "matter_id": str(matter_id),
                        "status": task.status,
                        "assignee_user_id": (
                            str(task.assignee_user_id)
                            if task.assignee_user_id is not None
                            else None
                        ),
                        "sequence_number": task.sequence_number,
                    },
                )
            )
            complete_mutation_operation(
                session,
                operation_id=operation_id,
                actor_user_id=actor_user.id,
                entity_type="task",
                entity_id=task.id,
                result_revision=task.revision,
                acknowledged_at=now,
            )
            session.flush()
    return task_id


def update_task(
    session_factory,
    *,
    actor_user: User,
    task_id: UUID,
    operation_id: UUID,
    base_revision: int,
    changes: dict[str, object],
    retry_of_operation_id: UUID | None = None,
) -> Task:
    now = datetime.now(timezone.utc)
    with session_factory() as session:
        with session.begin():
            task = session.scalar(
                select(Task)
                .where(Task.id == task_id)
                .with_for_update()
            )
            if task is None:
                raise TaskNotFound("Task does not exist")
            matter = session.scalar(
                select(Matter)
                .where(Matter.id == task.matter_id)
                .with_for_update()
            )
            if matter is None:
                raise MatterNotFound("Task parent Matter does not exist")

            replay_target = reserve_mutation_operation(
                session,
                operation_id=operation_id,
                actor_user_id=actor_user.id,
                workspace_id=matter.team_workspace_id or matter.personal_workspace_id,
                entity_type="task",
                entity_id=task.id,
                operation_type="UPDATE",
                request_payload=_normalize_payload({
                    **changes,
                    "base_revision": base_revision,
                }),
                base_revision=base_revision,
                retry_of_operation_id=retry_of_operation_id,
            )
            if replay_target is not None:
                return session.get(Task, replay_target)

            if matter.deleted_at is not None:
                raise MatterUnauthorized("Soft-deleted Matter cannot receive Task updates")
            if not can_mutate_matter(session, user=actor_user, matter=matter):
                raise TaskUnauthorized("Task mutation is not authorized")
            if task.deleted_at is not None:
                raise TaskUnauthorized("Deleted Task must be restored before update")
            if task.revision != base_revision:
                raise TaskStaleRevision(base_revision, task.revision)

            if "assignee_user_id" in changes:
                validate_task_assignee(
                    session,
                    matter=matter,
                    assignee_user_id=changes["assignee_user_id"],
                )

            previous_state = {
                "title": task.title,
                "description": task.description,
                "assignee_user_id": (
                    str(task.assignee_user_id)
                    if task.assignee_user_id is not None
                    else None
                ),
                "status": task.status,
                "sequence_number": task.sequence_number,
                "due_at": _iso(task.due_at),
            }
            changed_fields: dict[str, object] = {}
            action_type = "TASK_UPDATED"
            assignee_changed = "assignee_user_id" in changes
            status_changed = "status" in changes
            for field_name in (
                "title",
                "description",
                "assignee_user_id",
                "status",
                "sequence_number",
                "due_at",
            ):
                if field_name not in changes:
                    continue
                setattr(task, field_name, changes[field_name])
                changed_fields[field_name] = changes[field_name]

            if assignee_changed:
                action_type = "TASK_ASSIGNED"
            if status_changed:
                action_type = "TASK_STATUS_CHANGED"
            if assignee_changed and status_changed:
                action_type = "TASK_UPDATED"
            task.revision += 1
            task.updated_at = now
            session.flush()
            session.refresh(task)

            append_entity_revision(
                session,
                entity_type="task",
                entity_id=task.id,
                revision=task.revision,
                operation_id=operation_id,
                actor_user_id=actor_user.id,
                action_type=action_type,
                payload_snapshot=_task_partial_snapshot(
                    task,
                    changed_fields=changed_fields,
                ),
            )
            session.add(
                ActivityLog(
                    id=uuid4(),
                    actor_user_id=actor_user.id,
                    workspace_id=matter.team_workspace_id or matter.personal_workspace_id,
                    target_entity_type="task",
                    target_entity_id=task.id,
                    action_type=action_type,
                    correlation_id=operation_id,
                    previous_state=previous_state,
                    resulting_state={
                        "matter_id": str(matter.id),
                        "title": task.title,
                        "description": task.description,
                        "assignee_user_id": (
                            str(task.assignee_user_id)
                            if task.assignee_user_id is not None
                            else None
                        ),
                        "status": task.status,
                        "sequence_number": task.sequence_number,
                        "due_at": _iso(task.due_at),
                    },
                )
            )
            complete_mutation_operation(
                session,
                operation_id=operation_id,
                actor_user_id=actor_user.id,
                entity_type="task",
                entity_id=task.id,
                result_revision=task.revision,
                acknowledged_at=now,
            )
            session.flush()
            return task


def delete_task(
    session_factory,
    *,
    actor_user: User,
    task_id: UUID,
    operation_id: UUID,
    base_revision: int,
    retry_of_operation_id: UUID | None = None,
) -> UUID:
    now = datetime.now(timezone.utc)
    with session_factory() as session:
        with session.begin():
            task = session.scalar(
                select(Task)
                .where(Task.id == task_id)
                .with_for_update()
            )
            if task is None:
                raise TaskNotFound("Task does not exist")
            matter = session.get(Matter, task.matter_id)
            if matter is None:
                raise MatterNotFound("Task parent Matter does not exist")
            replay_target = reserve_mutation_operation(
                session,
                operation_id=operation_id,
                actor_user_id=actor_user.id,
                workspace_id=matter.team_workspace_id or matter.personal_workspace_id,
                entity_type="task",
                entity_id=task.id,
                operation_type="DELETE",
                request_payload={
                    "action": "TASK_SOFT_DELETED",
                    "task_id": str(task.id),
                    "base_revision": str(base_revision),
                },
                base_revision=base_revision,
                retry_of_operation_id=retry_of_operation_id,
            )
            if replay_target is not None:
                return replay_target
            if matter.deleted_at is not None:
                raise MatterUnauthorized("Soft-deleted Matter cannot receive Task changes")
            if not can_mutate_matter(session, user=actor_user, matter=matter):
                raise TaskUnauthorized("Task deletion is not authorized")
            if task.revision != base_revision:
                raise TaskStaleRevision(base_revision, task.revision)
            if task.deleted_at is not None:
                complete_mutation_operation(
                    session,
                    operation_id=operation_id,
                    actor_user_id=actor_user.id,
                    entity_type="task",
                    entity_id=task.id,
                    result_revision=task.revision,
                    acknowledged_at=now,
                )
                session.flush()
                return task.id

            task.deleted_at = now
            task.deleted_by = actor_user.id
            task.revision += 1
            task.updated_at = now
            session.flush()
            session.refresh(task)
            append_entity_revision(
                session,
                entity_type="task",
                entity_id=task.id,
                revision=task.revision,
                operation_id=operation_id,
                actor_user_id=actor_user.id,
                action_type="TASK_SOFT_DELETED",
                payload_snapshot=_task_full_snapshot(task),
            )
            session.add(
                ActivityLog(
                    id=uuid4(),
                    actor_user_id=actor_user.id,
                    workspace_id=matter.team_workspace_id or matter.personal_workspace_id,
                    target_entity_type="task",
                    target_entity_id=task.id,
                    action_type="TASK_SOFT_DELETED",
                    correlation_id=operation_id,
                    previous_state={"deleted_at": None, "deleted_by": None},
                    resulting_state={
                        "matter_id": str(matter.id),
                        "deleted_at": now.isoformat(),
                        "deleted_by": str(actor_user.id),
                        "revision": task.revision,
                    },
                )
            )
            complete_mutation_operation(
                session,
                operation_id=operation_id,
                actor_user_id=actor_user.id,
                entity_type="task",
                entity_id=task.id,
                result_revision=task.revision,
                acknowledged_at=now,
            )
            session.flush()
    return task_id


def restore_task(
    session_factory,
    *,
    actor_user: User,
    task_id: UUID,
    operation_id: UUID,
) -> UUID:
    now = datetime.now(timezone.utc)
    with session_factory() as session:
        with session.begin():
            task = session.scalar(
                select(Task)
                .where(Task.id == task_id)
                .with_for_update()
            )
            if task is None:
                raise TaskNotFound("Task does not exist")
            matter = session.get(Matter, task.matter_id)
            if matter is None:
                raise MatterNotFound("Task parent Matter does not exist")
            replay_target = reserve_mutation_operation(
                session,
                operation_id=operation_id,
                actor_user_id=actor_user.id,
                workspace_id=matter.team_workspace_id or matter.personal_workspace_id,
                entity_type="task",
                entity_id=task.id,
                operation_type="RESTORE",
                request_payload={
                    "action": "TASK_RESTORED",
                    "task_id": str(task.id),
                },
            )
            if replay_target is not None:
                return replay_target
            if task.deleted_at is None:
                complete_mutation_operation(
                    session,
                    operation_id=operation_id,
                    actor_user_id=actor_user.id,
                    entity_type="task",
                    entity_id=task.id,
                    result_revision=task.revision,
                    acknowledged_at=now,
                )
                session.flush()
                return task.id
            if matter.deleted_at is not None:
                raise MatterUnauthorized("Soft-deleted Matter cannot receive Task restores")
            if not can_mutate_matter(session, user=actor_user, matter=matter):
                raise TaskUnauthorized("Task restore is not authorized")

            prior_deleted_at = task.deleted_at
            prior_deleted_by = task.deleted_by
            task.deleted_at = None
            task.deleted_by = None
            task.revision += 1
            task.updated_at = now
            session.flush()
            session.refresh(task)
            append_entity_revision(
                session,
                entity_type="task",
                entity_id=task.id,
                revision=task.revision,
                operation_id=operation_id,
                actor_user_id=actor_user.id,
                action_type="TASK_RESTORED",
                payload_snapshot=_task_full_snapshot(task),
            )
            session.add(
                ActivityLog(
                    id=uuid4(),
                    actor_user_id=actor_user.id,
                    workspace_id=matter.team_workspace_id or matter.personal_workspace_id,
                    target_entity_type="task",
                    target_entity_id=task.id,
                    action_type="TASK_RESTORED",
                    correlation_id=operation_id,
                    previous_state={
                        "deleted_at": prior_deleted_at.isoformat(),
                        "deleted_by": str(prior_deleted_by) if prior_deleted_by else None,
                    },
                    resulting_state={
                        "matter_id": str(matter.id),
                        "deleted_at": None,
                        "deleted_by": None,
                        "revision": task.revision,
                    },
                )
            )
            complete_mutation_operation(
                session,
                operation_id=operation_id,
                actor_user_id=actor_user.id,
                entity_type="task",
                entity_id=task.id,
                result_revision=task.revision,
                acknowledged_at=now,
            )
            session.flush()
    return task_id


def derive_matter_progress(session: Session, matter_id: UUID) -> dict[str, int]:
    from sqlalchemy import func

    total = session.scalar(
        select(func.count()).select_from(Task).where(
            Task.matter_id == matter_id,
            Task.deleted_at.is_(None),
        )
    ) or 0
    completed = session.scalar(
        select(func.count()).select_from(Task).where(
            Task.matter_id == matter_id,
            Task.deleted_at.is_(None),
            Task.status == "COMPLETED",
        )
    ) or 0
    pending = total - completed
    percentage = round((completed / total) * 100) if total else 0
    return {
        "total_tasks": total,
        "completed_tasks": completed,
        "pending_tasks": pending,
        "calculated_progress_percentage": percentage,
    }
