from __future__ import annotations

from datetime import datetime, timezone
from typing import Literal
from uuid import UUID, uuid4

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models.audit import ActivityLog
from app.db.models.identity import (
    PersonalWorkspace,
    TeamWorkspace,
    User,
    WorkspaceAdminScope,
    WorkspaceMember,
)
from app.db.models.matters import Matter, MatterCollaborator
from app.services.entity_revision import (
    append_entity_revision,
    complete_mutation_operation,
    reserve_mutation_operation,
)

SessionFactory = object


class MatterOperationError(Exception):
    pass


class MatterNotFound(MatterOperationError):
    pass


class MatterUnauthorized(MatterOperationError):
    pass


class MatterWorkspaceClosed(MatterOperationError):
    pass


class MatterOwnerInvalid(MatterOperationError):
    pass


class MatterStaleRevision(MatterOperationError):
    def __init__(self, base_revision: int, server_revision: int) -> None:
        super().__init__("Matter base revision is stale")
        self.base_revision = base_revision
        self.server_revision = server_revision


class MatterAlreadyDeleted(MatterOperationError):
    pass


def _iso(value: datetime | None) -> str | None:
    return value.isoformat() if value is not None else None


def _matter_full_snapshot(matter: Matter) -> dict[str, object]:
    return {
        "schema_version": 1,
        "snapshot_type": "FULL",
        "entity_type": "matter",
        "entity_id": matter.id,
        "state": {
            "id": str(matter.id),
            "owner_user_id": str(matter.owner_user_id),
            "creator_user_id": str(matter.creator_user_id),
            "personal_workspace_id": (
                str(matter.personal_workspace_id)
                if matter.personal_workspace_id is not None
                else None
            ),
            "team_workspace_id": (
                str(matter.team_workspace_id)
                if matter.team_workspace_id is not None
                else None
            ),
            "category": matter.category,
            "priority": matter.priority,
            "status": matter.status,
            "title": matter.title,
            "description": matter.description,
            "due_at": _iso(matter.due_at),
            "revision": matter.revision,
            "created_at": _iso(matter.created_at),
            "updated_at": _iso(matter.updated_at),
            "deleted_at": _iso(matter.deleted_at),
            "deleted_by": str(matter.deleted_by) if matter.deleted_by is not None else None,
        },
    }


def _matter_partial_snapshot(
    matter: Matter,
    *,
    changed_fields: dict[str, object],
) -> dict[str, object]:
    state: dict[str, object] = {"id": str(matter.id)}
    for field_name in (
        "owner_user_id",
        "personal_workspace_id",
        "team_workspace_id",
        "category",
        "priority",
        "status",
        "title",
        "description",
        "due_at",
    ):
        if field_name in changed_fields:
            value = changed_fields[field_name]
            if isinstance(value, UUID):
                state[field_name] = str(value)
            elif isinstance(value, datetime):
                state[field_name] = value.isoformat()
            else:
                state[field_name] = value
    if not state:
        state["id"] = str(matter.id)
    return {
        "schema_version": 1,
        "snapshot_type": "PARTIAL",
        "entity_type": "matter",
        "entity_id": matter.id,
        "state": state,
    }


def _normalize_request_payload(payload: dict[str, object]) -> dict[str, str | None]:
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


def can_read_matter(
    session: Session,
    *,
    user: User,
    matter: Matter,
    include_deleted: bool = False,
) -> bool:
    if matter.deleted_at is not None and not include_deleted:
        return False
    if matter.personal_workspace_id is not None:
        if user.global_role == "SUPER_ADMIN":
            return False
        workspace = session.get(PersonalWorkspace, matter.personal_workspace_id)
        return (
            workspace is not None
            and workspace.owner_user_id == user.id
            and workspace.deleted_at is None
        )

    if matter.team_workspace_id is None:
        return False
    workspace = session.get(TeamWorkspace, matter.team_workspace_id)
    if workspace is None or workspace.deleted_at is not None or workspace.status == "SUSPENDED":
        return False
    if matter.owner_user_id == user.id:
        membership = session.scalar(
            select(WorkspaceMember).where(
                WorkspaceMember.workspace_id == matter.team_workspace_id,
                WorkspaceMember.user_id == user.id,
                WorkspaceMember.status == "ACTIVE",
            )
        )
        return membership is not None

    collaborator = session.scalar(
        select(MatterCollaborator).where(
            MatterCollaborator.matter_id == matter.id,
            MatterCollaborator.user_id == user.id,
            MatterCollaborator.status == "ACTIVE",
            MatterCollaborator.access_role.in_(["OWNER", "EDITOR", "VIEWER"]),
        )
    )
    if collaborator is None:
        return False
    membership = session.scalar(
        select(WorkspaceMember).where(
            WorkspaceMember.workspace_id == matter.team_workspace_id,
            WorkspaceMember.user_id == user.id,
            WorkspaceMember.status == "ACTIVE",
        )
    )
    return membership is not None


def can_mutate_matter(session: Session, *, user: User, matter: Matter) -> bool:
    if matter.deleted_at is not None:
        return False
    if matter.personal_workspace_id is not None:
        workspace = session.get(PersonalWorkspace, matter.personal_workspace_id)
        return (
            user.global_role != "SUPER_ADMIN"
            and workspace is not None
            and workspace.owner_user_id == user.id
            and matter.owner_user_id == user.id
            and workspace.deleted_at is None
        )
    if matter.team_workspace_id is None:
        return False
    workspace = session.get(TeamWorkspace, matter.team_workspace_id)
    if (
        workspace is None
        or workspace.deleted_at is not None
        or workspace.status != "ACTIVE"
    ):
        return False
    if matter.owner_user_id != user.id:
        return False
    membership = session.scalar(
        select(WorkspaceMember).where(
            WorkspaceMember.workspace_id == matter.team_workspace_id,
            WorkspaceMember.user_id == user.id,
            WorkspaceMember.status == "ACTIVE",
        )
    )
    return membership is not None


def create_matter(
    session_factory,
    *,
    actor_user: User,
    workspace_id: UUID,
    workspace_type: Literal["PERSONAL", "TEAM"],
    owner_user_id: UUID,
    operation_id: UUID,
    category: str,
    priority: Literal["LOW", "MEDIUM", "HIGH", "CRITICAL"],
    status: Literal["DRAFT", "OPEN", "IN_PROGRESS", "COMPLETED", "REOPENED", "CANCELLED"],
    title: str,
    description: str | None,
    due_at: datetime | None,
) -> UUID:
    now = datetime.now(timezone.utc)
    matter_id = uuid4()
    with session_factory() as session:
        with session.begin():
            replay_target = reserve_mutation_operation(
                session,
                operation_id=operation_id,
                actor_user_id=actor_user.id,
                workspace_id=workspace_id,
                entity_type="matter",
                entity_id=matter_id,
                operation_type="CREATE",
                request_payload=_normalize_request_payload(
                    {
                        "workspace_type": workspace_type,
                        "workspace_id": workspace_id,
                        "owner_user_id": owner_user_id,
                        "category": category,
                        "priority": priority,
                        "status": status,
                        "title": title,
                        "description": description,
                        "due_at": due_at,
                    }
                ),
            )
            if replay_target is not None:
                return replay_target

            personal_workspace_id: UUID | None = None
            team_workspace_id: UUID | None = None
            if workspace_type == "PERSONAL":
                if actor_user.global_role == "SUPER_ADMIN":
                    raise MatterUnauthorized("SUPER_ADMIN cannot access private Personal Workspace")
                workspace = session.get(PersonalWorkspace, workspace_id)
                if (
                    workspace is None
                    or workspace.deleted_at is not None
                    or workspace.owner_user_id != actor_user.id
                    or owner_user_id != actor_user.id
                ):
                    raise MatterUnauthorized("Personal Matter owner is not the Workspace owner")
                personal_workspace_id = workspace.id
            else:
                workspace = session.get(TeamWorkspace, workspace_id)
                if (
                    workspace is None
                    or workspace.deleted_at is not None
                    or workspace.status != "ACTIVE"
                ):
                    raise MatterWorkspaceClosed("Team Workspace is not active")
                membership = session.scalar(
                    select(WorkspaceMember).where(
                        WorkspaceMember.workspace_id == workspace_id,
                        WorkspaceMember.user_id == actor_user.id,
                        WorkspaceMember.status == "ACTIVE",
                    )
                )
                if membership is None:
                    raise MatterUnauthorized("Active Team Workspace membership is required")

                owner_membership = session.scalar(
                    select(WorkspaceMember).where(
                        WorkspaceMember.workspace_id == workspace_id,
                        WorkspaceMember.user_id == owner_user_id,
                        WorkspaceMember.status == "ACTIVE",
                    )
                )
                owner = session.get(User, owner_user_id)
                if (
                    owner is None
                    or owner.deleted_at is not None
                    or owner.account_status != "ACTIVE"
                    or owner_membership is None
                ):
                    raise MatterOwnerInvalid("Owner must be an active Team Workspace member")

                can_designate = (
                    membership.workspace_role in {"OWNER", "ADMIN"}
                    or actor_user.global_role == "SUPER_ADMIN"
                )
                if actor_user.global_role == "ADMIN":
                    scoped_admin = session.scalar(
                        select(WorkspaceAdminScope).where(
                            WorkspaceAdminScope.admin_user_id == actor_user.id,
                            WorkspaceAdminScope.team_workspace_id == workspace_id,
                            WorkspaceAdminScope.status == "ACTIVE",
                            WorkspaceAdminScope.revoked_at.is_(None),
                        )
                    )
                    can_designate = scoped_admin is not None
                if owner_user_id != actor_user.id and not can_designate:
                    raise MatterUnauthorized("Only owner/admin actors may designate another owner")
                team_workspace_id = workspace.id

            matter = Matter(
                id=matter_id,
                owner_user_id=owner_user_id,
                creator_user_id=actor_user.id,
                personal_workspace_id=personal_workspace_id,
                team_workspace_id=team_workspace_id,
                category=category,
                priority=priority,
                status=status,
                title=title,
                description=description,
                due_at=due_at,
                revision=1,
            )
            session.add(matter)
            session.flush()
            session.refresh(matter)

            append_entity_revision(
                session,
                entity_type="matter",
                entity_id=matter.id,
                revision=matter.revision,
                operation_id=operation_id,
                actor_user_id=actor_user.id,
                action_type="MATTER_CREATED",
                payload_snapshot=None,
            )
            session.add(
                ActivityLog(
                    id=uuid4(),
                    actor_user_id=actor_user.id,
                    workspace_id=workspace_id,
                    target_entity_type="matter",
                    target_entity_id=matter.id,
                    action_type="MATTER_CREATED",
                    correlation_id=operation_id,
                    previous_state=None,
                    resulting_state={
                        "status": matter.status,
                        "priority": matter.priority,
                        "owner_user_id": str(matter.owner_user_id),
                        "category": matter.category,
                    },
                )
            )
            complete_mutation_operation(
                session,
                operation_id=operation_id,
                actor_user_id=actor_user.id,
                entity_type="matter",
                entity_id=matter.id,
                result_revision=matter.revision,
                acknowledged_at=now,
            )
            session.flush()
    return matter_id


def update_matter(
    session_factory,
    *,
    actor_user: User,
    matter_id: UUID,
    operation_id: UUID,
    base_revision: int,
    changes: dict[str, object],
    retry_of_operation_id: UUID | None = None,
) -> Matter:
    now = datetime.now(timezone.utc)
    with session_factory() as session:
        with session.begin():
            matter = session.get(Matter, matter_id)
            if matter is None:
                raise MatterNotFound("Matter does not exist")
            replay_target = reserve_mutation_operation(
                session,
                operation_id=operation_id,
                actor_user_id=actor_user.id,
                workspace_id=matter.team_workspace_id or matter.personal_workspace_id,
                entity_type="matter",
                entity_id=matter_id,
                operation_type="UPDATE",
                request_payload=_normalize_request_payload({
                    **changes,
                    "base_revision": base_revision,
                }),
                base_revision=base_revision,
                retry_of_operation_id=retry_of_operation_id,
            )
            if replay_target is not None:
                return session.get(Matter, replay_target)

            if not can_mutate_matter(session, user=actor_user, matter=matter):
                raise MatterUnauthorized("Matter mutation is not authorized")
            if matter.revision != base_revision:
                raise MatterStaleRevision(base_revision, matter.revision)
            if not changes:
                complete_mutation_operation(
                    session,
                    operation_id=operation_id,
                    actor_user_id=actor_user.id,
                    entity_type="matter",
                    entity_id=matter.id,
                    result_revision=matter.revision,
                    acknowledged_at=now,
                )
                session.flush()
                return matter

            previous_state = {
                "owner_user_id": str(matter.owner_user_id),
                "category": matter.category,
                "priority": matter.priority,
                "status": matter.status,
                "title": matter.title,
                "description": matter.description,
                "due_at": _iso(matter.due_at),
            }
            changed_fields: dict[str, object] = {}
            for field_name in (
                "category",
                "priority",
                "status",
                "title",
                "description",
                "due_at",
                "owner_user_id",
            ):
                if field_name not in changes:
                    continue
                value = changes[field_name]
                if field_name == "owner_user_id":
                    if matter.team_workspace_id is not None:
                        owner_member = session.scalar(
                            select(WorkspaceMember).where(
                                WorkspaceMember.workspace_id == matter.team_workspace_id,
                                WorkspaceMember.user_id == value,
                                WorkspaceMember.status == "ACTIVE",
                            )
                        )
                        if owner_member is None:
                            raise MatterOwnerInvalid(
                                "New owner must be an active Team Workspace member"
                            )
                    elif value != matter.owner_user_id:
                        raise MatterUnauthorized(
                            "Personal Matter owner cannot be changed"
                        )
                setattr(matter, field_name, value)
                changed_fields[field_name] = value

            matter.revision += 1
            matter.updated_at = now
            session.flush()
            session.refresh(matter)

            append_entity_revision(
                session,
                entity_type="matter",
                entity_id=matter.id,
                revision=matter.revision,
                operation_id=operation_id,
                actor_user_id=actor_user.id,
                action_type="MATTER_UPDATED",
                payload_snapshot=_matter_partial_snapshot(
                    matter,
                    changed_fields=changed_fields,
                ),
            )
            session.add(
                ActivityLog(
                    id=uuid4(),
                    actor_user_id=actor_user.id,
                    workspace_id=matter.team_workspace_id or matter.personal_workspace_id,
                    target_entity_type="matter",
                    target_entity_id=matter.id,
                    action_type="MATTER_UPDATED",
                    correlation_id=operation_id,
                    previous_state=previous_state,
                    resulting_state={
                        "owner_user_id": str(matter.owner_user_id),
                        "category": matter.category,
                        "priority": matter.priority,
                        "status": matter.status,
                        "title": matter.title,
                        "description": matter.description,
                        "due_at": _iso(matter.due_at),
                    },
                )
            )
            complete_mutation_operation(
                session,
                operation_id=operation_id,
                actor_user_id=actor_user.id,
                entity_type="matter",
                entity_id=matter.id,
                result_revision=matter.revision,
                acknowledged_at=now,
            )
            session.flush()
            return matter


def delete_matter(
    session_factory,
    *,
    actor_user: User,
    matter_id: UUID,
    operation_id: UUID,
    base_revision: int,
    retry_of_operation_id: UUID | None = None,
) -> UUID:
    now = datetime.now(timezone.utc)
    with session_factory() as session:
        with session.begin():
            matter = session.get(Matter, matter_id)
            if matter is None:
                raise MatterNotFound("Matter does not exist")
            replay_target = reserve_mutation_operation(
                session,
                operation_id=operation_id,
                actor_user_id=actor_user.id,
                workspace_id=matter.team_workspace_id or matter.personal_workspace_id,
                entity_type="matter",
                entity_id=matter.id,
                operation_type="DELETE",
                request_payload={
                    "action": "MATTER_DELETED",
                    "matter_id": str(matter.id),
                    "base_revision": str(base_revision),
                },
                base_revision=base_revision,
                retry_of_operation_id=retry_of_operation_id,
            )
            if replay_target is not None:
                return replay_target
            if matter.deleted_at is not None:
                personal_owner = False
                if matter.personal_workspace_id is not None:
                    personal_workspace = session.get(
                        PersonalWorkspace,
                        matter.personal_workspace_id,
                    )
                    personal_owner = (
                        personal_workspace is not None
                        and personal_workspace.owner_user_id == actor_user.id
                    )
                team_owner = False
                if matter.team_workspace_id is not None:
                    team_owner_membership = session.scalar(
                        select(WorkspaceMember).where(
                            WorkspaceMember.workspace_id == matter.team_workspace_id,
                            WorkspaceMember.user_id == actor_user.id,
                            WorkspaceMember.status == "ACTIVE",
                        )
                    )
                    team_owner = (
                        matter.owner_user_id == actor_user.id
                        and team_owner_membership is not None
                    )
                if not (
                    can_mutate_matter(session, user=actor_user, matter=matter)
                    or personal_owner
                    or team_owner
                ):
                    raise MatterUnauthorized("Matter deletion is not authorized")
                if matter.revision != base_revision:
                    raise MatterStaleRevision(base_revision, matter.revision)
                complete_mutation_operation(
                    session,
                    operation_id=operation_id,
                    actor_user_id=actor_user.id,
                    entity_type="matter",
                    entity_id=matter.id,
                    result_revision=matter.revision,
                    acknowledged_at=now,
                )
                session.flush()
                return matter.id

            if not can_mutate_matter(session, user=actor_user, matter=matter):
                raise MatterUnauthorized("Matter deletion is not authorized")
            if matter.revision != base_revision:
                raise MatterStaleRevision(base_revision, matter.revision)

            matter.deleted_at = now
            matter.deleted_by = actor_user.id
            matter.revision += 1
            matter.updated_at = now
            session.flush()
            session.refresh(matter)
            append_entity_revision(
                session,
                entity_type="matter",
                entity_id=matter.id,
                revision=matter.revision,
                operation_id=operation_id,
                actor_user_id=actor_user.id,
                action_type="MATTER_DELETED",
                payload_snapshot=_matter_full_snapshot(matter),
            )
            session.add(
                ActivityLog(
                    id=uuid4(),
                    actor_user_id=actor_user.id,
                    workspace_id=matter.team_workspace_id or matter.personal_workspace_id,
                    target_entity_type="matter",
                    target_entity_id=matter.id,
                    action_type="MATTER_DELETED",
                    correlation_id=operation_id,
                    previous_state={"deleted_at": None, "deleted_by": None},
                    resulting_state={
                        "deleted_at": now.isoformat(),
                        "deleted_by": str(actor_user.id),
                        "revision": matter.revision,
                    },
                )
            )
            complete_mutation_operation(
                session,
                operation_id=operation_id,
                actor_user_id=actor_user.id,
                entity_type="matter",
                entity_id=matter.id,
                result_revision=matter.revision,
                acknowledged_at=now,
            )
            session.flush()
    return matter_id


def restore_matter(
    session_factory,
    *,
    actor_user: User,
    matter_id: UUID,
    operation_id: UUID,
) -> UUID:
    now = datetime.now(timezone.utc)
    with session_factory() as session:
        with session.begin():
            matter = session.get(Matter, matter_id)
            if matter is None:
                raise MatterNotFound("Matter does not exist")
            replay_target = reserve_mutation_operation(
                session,
                operation_id=operation_id,
                actor_user_id=actor_user.id,
                workspace_id=matter.team_workspace_id or matter.personal_workspace_id,
                entity_type="matter",
                entity_id=matter.id,
                operation_type="RESTORE",
                request_payload={
                    "action": "MATTER_RESTORED",
                    "matter_id": str(matter.id),
                },
            )
            if replay_target is not None:
                return replay_target

            workspace = (
                session.get(TeamWorkspace, matter.team_workspace_id)
                if matter.team_workspace_id is not None
                else session.get(PersonalWorkspace, matter.personal_workspace_id)
            )
            if (
                workspace is None
                or getattr(workspace, "deleted_at", None) is not None
            ):
                raise MatterUnauthorized("Matter workspace is unavailable")
            if matter.team_workspace_id is not None:
                team_workspace = workspace
                if team_workspace.status != "ACTIVE":
                    raise MatterWorkspaceClosed("Team Workspace is not active")
                owner_membership = session.scalar(
                    select(WorkspaceMember).where(
                        WorkspaceMember.workspace_id == matter.team_workspace_id,
                        WorkspaceMember.user_id == actor_user.id,
                        WorkspaceMember.status == "ACTIVE",
                    )
                )
            else:
                owner_membership = None
            if not (
                can_mutate_matter(session, user=actor_user, matter=matter)
                or (
                    matter.deleted_at is not None
                    and (
                        (
                            matter.personal_workspace_id is not None
                            and getattr(workspace, "owner_user_id", None) == actor_user.id
                        )
                        or (
                            matter.team_workspace_id is not None
                            and matter.owner_user_id == actor_user.id
                            and owner_membership is not None
                        )
                    )
                )
            ):
                raise MatterUnauthorized("Matter restoration is not authorized")
            if matter.deleted_at is None:
                complete_mutation_operation(
                    session,
                    operation_id=operation_id,
                    actor_user_id=actor_user.id,
                    entity_type="matter",
                    entity_id=matter.id,
                    result_revision=matter.revision,
                    acknowledged_at=now,
                )
                session.flush()
                return matter.id

            prior_deleted_at = matter.deleted_at
            prior_deleted_by = matter.deleted_by
            matter.deleted_at = None
            matter.deleted_by = None
            matter.revision += 1
            matter.updated_at = now
            session.flush()
            session.refresh(matter)
            append_entity_revision(
                session,
                entity_type="matter",
                entity_id=matter.id,
                revision=matter.revision,
                operation_id=operation_id,
                actor_user_id=actor_user.id,
                action_type="MATTER_RESTORED",
                payload_snapshot=_matter_full_snapshot(matter),
            )
            session.add(
                ActivityLog(
                    id=uuid4(),
                    actor_user_id=actor_user.id,
                    workspace_id=matter.team_workspace_id or matter.personal_workspace_id,
                    target_entity_type="matter",
                    target_entity_id=matter.id,
                    action_type="MATTER_RESTORED",
                    correlation_id=operation_id,
                    previous_state={
                        "deleted_at": prior_deleted_at.isoformat(),
                        "deleted_by": str(prior_deleted_by) if prior_deleted_by else None,
                    },
                    resulting_state={
                        "deleted_at": None,
                        "deleted_by": None,
                        "revision": matter.revision,
                    },
                )
            )
            complete_mutation_operation(
                session,
                operation_id=operation_id,
                actor_user_id=actor_user.id,
                entity_type="matter",
                entity_id=matter.id,
                result_revision=matter.revision,
                acknowledged_at=now,
            )
            session.flush()
    return matter_id
