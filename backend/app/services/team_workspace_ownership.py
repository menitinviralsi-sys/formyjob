from __future__ import annotations

from collections.abc import Callable
from datetime import datetime, timezone
from typing import Literal
from uuid import UUID, uuid4

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models.audit import ActivityLog
from app.db.models.identity import TeamWorkspace, User, WorkspaceMember
from app.services.entity_revision import (
    append_entity_revision,
    complete_mutation_operation,
    reserve_mutation_operation,
)

SessionFactory = Callable[[], Session]
FormerOwnerStatus = Literal["ACTIVE", "SUSPENDED", "REVOKED"]
MembershipStatus = Literal["ACTIVE", "SUSPENDED", "REVOKED"]


class OwnershipOperationError(Exception):
    pass


class TeamWorkspaceNotFound(OwnershipOperationError):
    pass


class OwnerAccountNotFound(OwnershipOperationError):
    pass


class OwnerMembershipInvalid(OwnershipOperationError):
    pass


class OwnerTransferNotAuthorized(OwnershipOperationError):
    pass


class TargetMembershipNotActive(OwnershipOperationError):
    pass


class StaleOwnershipTransfer(OwnershipOperationError):
    pass


class OwnerTransferRequired(OwnershipOperationError):
    pass


class ClosedTeamWorkspace(OwnershipOperationError):
    pass


class DuplicateActiveMembership(OwnershipOperationError):
    pass


class InvalidMembershipLifecycle(OwnershipOperationError):
    pass


class TargetUserNotEligible(OwnershipOperationError):
    pass


def _isoformat(value: datetime | None) -> str | None:
    return value.isoformat() if value is not None else None


def _team_workspace_snapshot(workspace: TeamWorkspace) -> dict[str, object]:
    return {
        "schema_version": 1,
        "snapshot_type": "FULL",
        "entity_type": "team_workspace",
        "entity_id": workspace.id,
        "state": {
            "id": str(workspace.id),
            "name": workspace.name,
            "owner_user_id": str(workspace.owner_user_id),
            "status": workspace.status,
            "revision": workspace.revision,
            "deleted_at": _isoformat(workspace.deleted_at),
            "deleted_by": str(workspace.deleted_by) if workspace.deleted_by else None,
            "created_at": _isoformat(workspace.created_at),
            "updated_at": _isoformat(workspace.updated_at),
        },
    }


def _workspace_member_snapshot(membership: WorkspaceMember) -> dict[str, object]:
    return {
        "schema_version": 1,
        "snapshot_type": "FULL",
        "entity_type": "workspace_member",
        "entity_id": membership.id,
        "state": {
            "id": str(membership.id),
            "workspace_id": str(membership.workspace_id),
            "user_id": str(membership.user_id),
            "workspace_role": membership.workspace_role,
            "organization_position": membership.organization_position,
            "reports_to_user_id": (
                str(membership.reports_to_user_id)
                if membership.reports_to_user_id
                else None
            ),
            "status": membership.status,
            "provisioned_at": _isoformat(membership.provisioned_at),
            "status_changed_at": _isoformat(membership.status_changed_at),
            "status_changed_by": str(membership.status_changed_by),
            "revoked_at": _isoformat(membership.revoked_at),
            "revoked_by": str(membership.revoked_by) if membership.revoked_by else None,
            "revision": membership.revision,
            "created_at": _isoformat(membership.created_at),
            "updated_at": _isoformat(membership.updated_at),
        },
    }


def create_team_workspace(
    session_factory: SessionFactory,
    *,
    name: str,
    owner_user_id: UUID,
    actor_user_id: UUID,
    operation_id: UUID,
) -> UUID:
    """Create a workspace and its explicit owner membership in one transaction.

    Callers remain responsible for authenticating and authorizing the actor.
    """
    if not name.strip():
        raise ValueError("Workspace name must not be empty")

    workspace_id = uuid4()
    now = datetime.now(timezone.utc)
    with session_factory() as session:
        with session.begin():
            replay_target = reserve_mutation_operation(
                session,
                operation_id=operation_id,
                actor_user_id=actor_user_id,
                workspace_id=workspace_id,
                entity_type="team_workspace",
                entity_id=workspace_id,
                operation_type="CREATE",
                request_payload={
                    "action": "TEAM_WORKSPACE_CREATED",
                    "name": name,
                    "owner_user_id": str(owner_user_id),
                    "actor_user_id": str(actor_user_id),
                },
            )
            if replay_target is not None:
                return replay_target

            if session.get(User, owner_user_id) is None:
                raise OwnerAccountNotFound("The designated owner account does not exist")
            owner_account = session.get(User, owner_user_id)
            if (
                owner_account is None
                or owner_account.deleted_at is not None
                or owner_account.account_status != "ACTIVE"
            ):
                raise TargetUserNotEligible(
                    "The designated owner account is not eligible"
                )

            workspace = TeamWorkspace(
                id=workspace_id,
                name=name,
                owner_user_id=owner_user_id,
                revision=1,
            )
            session.add(workspace)
            session.flush()

            owner_membership = WorkspaceMember(
                id=uuid4(),
                workspace_id=workspace_id,
                user_id=owner_user_id,
                workspace_role="OWNER",
                organization_position="OWNER",
                reports_to_user_id=None,
                status="ACTIVE",
                status_changed_by=actor_user_id,
                revision=1,
            )
            session.add(owner_membership)
            session.flush()
            session.refresh(workspace)
            session.refresh(owner_membership)

            append_entity_revision(
                session,
                entity_type="team_workspace",
                entity_id=workspace_id,
                revision=workspace.revision,
                operation_id=operation_id,
                actor_user_id=actor_user_id,
                action_type="TEAM_WORKSPACE_CREATED",
                payload_snapshot=_team_workspace_snapshot(workspace),
            )
            append_entity_revision(
                session,
                entity_type="workspace_member",
                entity_id=owner_membership.id,
                revision=owner_membership.revision,
                operation_id=operation_id,
                actor_user_id=actor_user_id,
                action_type="WORKSPACE_MEMBER_CREATED",
                payload_snapshot=_workspace_member_snapshot(owner_membership),
            )

            session.add(
                ActivityLog(
                    id=uuid4(),
                    actor_user_id=actor_user_id,
                    workspace_id=workspace_id,
                    target_entity_type="team_workspace",
                    target_entity_id=workspace_id,
                    action_type="TEAM_WORKSPACE_CREATED",
                    correlation_id=operation_id,
                    resulting_state={
                        "owner_user_id": str(owner_user_id),
                        "workspace_role": "OWNER",
                        "membership_status": "ACTIVE",
                    },
                )
            )
            complete_mutation_operation(
                session,
                operation_id=operation_id,
                actor_user_id=actor_user_id,
                entity_type="team_workspace",
                entity_id=workspace_id,
                result_revision=workspace.revision,
                acknowledged_at=now,
            )
            session.flush()

    return workspace_id


def transfer_team_workspace_ownership(
    session_factory: SessionFactory,
    *,
    workspace_id: UUID,
    expected_owner_user_id: UUID,
    new_owner_user_id: UUID,
    actor_user_id: UUID,
    operation_id: UUID,
    former_owner_status: FormerOwnerStatus = "ACTIVE",
) -> UUID:
    """Atomically transfer ownership, optionally suspending/revoking the former owner."""
    if former_owner_status not in {"ACTIVE", "SUSPENDED", "REVOKED"}:
        raise ValueError("Unsupported former-owner membership status")

    now = datetime.now(timezone.utc)
    with session_factory() as session:
        with session.begin():
            replay_target = reserve_mutation_operation(
                session,
                operation_id=operation_id,
                actor_user_id=actor_user_id,
                workspace_id=workspace_id,
                entity_type="team_workspace",
                entity_id=workspace_id,
                operation_type="UPDATE",
                request_payload={
                    "action": "TEAM_WORKSPACE_OWNER_TRANSFERRED",
                    "workspace_id": str(workspace_id),
                    "expected_owner_user_id": str(expected_owner_user_id),
                    "new_owner_user_id": str(new_owner_user_id),
                    "actor_user_id": str(actor_user_id),
                    "former_owner_status": former_owner_status,
                },
            )
            if replay_target is not None:
                return replay_target

            workspace = session.scalar(
                select(TeamWorkspace)
                .where(TeamWorkspace.id == workspace_id)
                .with_for_update()
            )
            if workspace is None:
                raise TeamWorkspaceNotFound("Team Workspace does not exist")
            if workspace.status == "CLOSED":
                raise ClosedTeamWorkspace("Ownership cannot change in a CLOSED workspace")
            if workspace.owner_user_id != expected_owner_user_id:
                raise StaleOwnershipTransfer("The expected owner is no longer current")
            if actor_user_id != workspace.owner_user_id:
                raise OwnerTransferNotAuthorized(
                    "Only the current workspace OWNER may transfer ownership"
                )

            current_owner_user_id = workspace.owner_user_id
            member_ids = sorted(
                {current_owner_user_id, new_owner_user_id},
                key=lambda value: value.int,
            )
            memberships = session.scalars(
                select(WorkspaceMember)
                .where(
                    WorkspaceMember.workspace_id == workspace_id,
                    WorkspaceMember.user_id.in_(member_ids),
                    WorkspaceMember.status == "ACTIVE",
                )
                .order_by(WorkspaceMember.user_id, WorkspaceMember.id)
                .with_for_update()
            ).all()
            memberships_by_user = {membership.user_id: membership for membership in memberships}

            former_owner = memberships_by_user.get(current_owner_user_id)
            if (
                former_owner is None
                or former_owner.workspace_role != "OWNER"
            ):
                raise OwnerMembershipInvalid("Current workspace owner membership is invalid")

            if new_owner_user_id == current_owner_user_id:
                if former_owner_status != "ACTIVE":
                    raise ValueError("An idempotent transfer cannot change former-owner status")
                complete_mutation_operation(
                    session,
                    operation_id=operation_id,
                    actor_user_id=actor_user_id,
                    entity_type="team_workspace",
                    entity_id=workspace_id,
                    result_revision=workspace.revision,
                    acknowledged_at=now,
                )
                return workspace_id

            new_owner = memberships_by_user.get(new_owner_user_id)
            if new_owner is None:
                raise TargetMembershipNotActive("The new owner must have an ACTIVE membership")
            if new_owner.workspace_role == "OWNER":
                raise OwnerMembershipInvalid("Another ACTIVE OWNER membership already exists")

            previous_state = {
                "owner_user_id": str(current_owner_user_id),
                "former_owner_role": former_owner.workspace_role,
                "former_owner_status": former_owner.status,
                "new_owner_role": new_owner.workspace_role,
                "new_owner_status": new_owner.status,
            }

            former_owner.workspace_role = "MEMBER"
            former_owner.revision += 1
            former_owner.updated_at = now
            if former_owner_status != "ACTIVE":
                former_owner.status = former_owner_status
                former_owner.status_changed_at = now
                former_owner.status_changed_by = actor_user_id
                former_owner.revoked_at = now if former_owner_status == "REVOKED" else None
                former_owner.revoked_by = (
                    actor_user_id if former_owner_status == "REVOKED" else None
                )

            session.flush()

            new_owner.workspace_role = "OWNER"
            new_owner.revision += 1
            new_owner.updated_at = now

            workspace.owner_user_id = new_owner_user_id
            workspace.revision += 1
            workspace.updated_at = now
            session.flush()
            session.refresh(workspace)
            session.refresh(former_owner)
            session.refresh(new_owner)

            append_entity_revision(
                session,
                entity_type="team_workspace",
                entity_id=workspace.id,
                revision=workspace.revision,
                operation_id=operation_id,
                actor_user_id=actor_user_id,
                action_type="TEAM_WORKSPACE_OWNER_TRANSFERRED",
                payload_snapshot=_team_workspace_snapshot(workspace),
            )
            for membership in (former_owner, new_owner):
                append_entity_revision(
                    session,
                    entity_type="workspace_member",
                    entity_id=membership.id,
                    revision=membership.revision,
                    operation_id=operation_id,
                    actor_user_id=actor_user_id,
                    action_type="WORKSPACE_MEMBER_ROLE_CHANGED",
                    payload_snapshot=_workspace_member_snapshot(membership),
                )

            session.add(
                ActivityLog(
                    id=uuid4(),
                    actor_user_id=actor_user_id,
                    workspace_id=workspace_id,
                    target_entity_type="team_workspace",
                    target_entity_id=workspace_id,
                    action_type="TEAM_WORKSPACE_OWNER_TRANSFERRED",
                    correlation_id=operation_id,
                    previous_state=previous_state,
                    resulting_state={
                        "owner_user_id": str(new_owner_user_id),
                        "former_owner_role": "MEMBER",
                        "former_owner_status": former_owner_status,
                        "new_owner_role": "OWNER",
                        "new_owner_status": "ACTIVE",
                    },
                )
            )
            complete_mutation_operation(
                session,
                operation_id=operation_id,
                actor_user_id=actor_user_id,
                entity_type="team_workspace",
                entity_id=workspace_id,
                result_revision=workspace.revision,
                acknowledged_at=now,
            )
            session.flush()

    return workspace_id


def provision_workspace_member(
    session_factory: SessionFactory,
    *,
    workspace_id: UUID,
    user_id: UUID,
    actor_user_id: UUID,
    operation_id: UUID,
    workspace_role: Literal["ADMIN", "MEMBER"] = "MEMBER",
) -> UUID:
    if workspace_role not in {"ADMIN", "MEMBER"}:
        raise ValueError("Provisioned workspace role must be ADMIN or MEMBER")

    now = datetime.now(timezone.utc)
    membership_id = uuid4()
    with session_factory() as session:
        with session.begin():
            replay_target = reserve_mutation_operation(
                session,
                operation_id=operation_id,
                actor_user_id=actor_user_id,
                workspace_id=workspace_id,
                entity_type="workspace_member",
                entity_id=membership_id,
                operation_type="CREATE",
                request_payload={
                    "action": "TEAM_WORKSPACE_MEMBER_PROVISIONED",
                    "workspace_id": str(workspace_id),
                    "user_id": str(user_id),
                    "actor_user_id": str(actor_user_id),
                    "workspace_role": workspace_role,
                },
            )
            if replay_target is not None:
                return replay_target

            workspace = session.scalar(
                select(TeamWorkspace)
                .where(TeamWorkspace.id == workspace_id)
                .with_for_update()
            )
            if workspace is None:
                raise TeamWorkspaceNotFound("Team Workspace does not exist")
            if workspace.deleted_at is not None or workspace.status in {"SUSPENDED", "CLOSED"}:
                raise ClosedTeamWorkspace(
                    "Membership cannot be provisioned while the workspace is unavailable"
                )

            user = session.get(User, user_id)
            if (
                user is None
                or user.deleted_at is not None
                or user.account_status != "ACTIVE"
            ):
                raise TargetUserNotEligible("The target user account is not eligible")

            existing = session.scalar(
                select(WorkspaceMember)
                .where(
                    WorkspaceMember.workspace_id == workspace_id,
                    WorkspaceMember.user_id == user_id,
                )
                .order_by(WorkspaceMember.created_at.desc())
                .with_for_update()
            )
            if existing is not None:
                if existing.status == "ACTIVE":
                    raise DuplicateActiveMembership(
                        "The user already has an ACTIVE workspace membership"
                    )
                if existing.status == "REVOKED":
                    raise InvalidMembershipLifecycle(
                        "A revoked membership cannot be silently reactivated"
                    )
                raise InvalidMembershipLifecycle(
                    "A suspended membership must be reactivated through a status transition"
                )

            membership = WorkspaceMember(
                id=membership_id,
                workspace_id=workspace_id,
                user_id=user_id,
                workspace_role=workspace_role,
                status="ACTIVE",
                status_changed_by=actor_user_id,
                revision=1,
            )
            session.add(membership)
            session.flush()
            session.refresh(membership)

            append_entity_revision(
                session,
                entity_type="workspace_member",
                entity_id=membership.id,
                revision=membership.revision,
                operation_id=operation_id,
                actor_user_id=actor_user_id,
                action_type="WORKSPACE_MEMBER_CREATED",
                payload_snapshot=_workspace_member_snapshot(membership),
            )
            session.add(
                ActivityLog(
                    id=uuid4(),
                    actor_user_id=actor_user_id,
                    workspace_id=workspace_id,
                    target_entity_type="workspace_member",
                    target_entity_id=membership.id,
                    action_type="TEAM_WORKSPACE_MEMBER_PROVISIONED",
                    correlation_id=operation_id,
                    resulting_state={
                        "user_id": str(user_id),
                        "workspace_role": workspace_role,
                        "membership_status": "ACTIVE",
                    },
                )
            )
            complete_mutation_operation(
                session,
                operation_id=operation_id,
                actor_user_id=actor_user_id,
                entity_type="workspace_member",
                entity_id=membership.id,
                result_revision=membership.revision,
                acknowledged_at=now,
            )
            session.flush()
    return membership_id


def change_workspace_membership_role(
    session_factory: SessionFactory,
    *,
    workspace_id: UUID,
    user_id: UUID,
    actor_user_id: UUID,
    operation_id: UUID,
    workspace_role: Literal["ADMIN", "MEMBER"],
) -> None:
    if workspace_role not in {"ADMIN", "MEMBER"}:
        raise ValueError("Workspace membership role must be ADMIN or MEMBER")

    now = datetime.now(timezone.utc)
    with session_factory() as session:
        with session.begin():
            workspace = session.scalar(
                select(TeamWorkspace)
                .where(TeamWorkspace.id == workspace_id)
                .with_for_update()
            )
            if workspace is None:
                raise TeamWorkspaceNotFound("Team Workspace does not exist")
            if workspace.deleted_at is not None or workspace.status == "CLOSED":
                raise ClosedTeamWorkspace("Membership cannot change in a CLOSED workspace")

            membership = session.scalar(
                select(WorkspaceMember)
                .where(
                    WorkspaceMember.workspace_id == workspace_id,
                    WorkspaceMember.user_id == user_id,
                )
                .with_for_update()
            )
            if membership is None:
                raise TargetMembershipNotActive("The membership does not exist")
            if membership.status != "ACTIVE":
                raise InvalidMembershipLifecycle(
                    "Only an ACTIVE membership can change workspace role"
                )
            if membership.workspace_role == "OWNER":
                raise OwnerTransferRequired(
                    "Use ownership transfer before changing the OWNER role"
                )

            replay_target = reserve_mutation_operation(
                session,
                operation_id=operation_id,
                actor_user_id=actor_user_id,
                workspace_id=workspace_id,
                entity_type="workspace_member",
                entity_id=membership.id,
                operation_type="UPDATE",
                request_payload={
                    "action": "WORKSPACE_MEMBER_ROLE_CHANGED",
                    "workspace_id": str(workspace_id),
                    "user_id": str(user_id),
                    "actor_user_id": str(actor_user_id),
                    "workspace_role": workspace_role,
                },
            )
            if replay_target is not None:
                return

            if membership.workspace_role == workspace_role:
                complete_mutation_operation(
                    session,
                    operation_id=operation_id,
                    actor_user_id=actor_user_id,
                    entity_type="workspace_member",
                    entity_id=membership.id,
                    result_revision=membership.revision,
                    acknowledged_at=now,
                )
                session.flush()
                return

            previous_role = membership.workspace_role
            membership.workspace_role = workspace_role
            membership.revision += 1
            membership.status_changed_at = now
            membership.status_changed_by = actor_user_id
            membership.updated_at = now
            session.flush()
            session.refresh(membership)

            append_entity_revision(
                session,
                entity_type="workspace_member",
                entity_id=membership.id,
                revision=membership.revision,
                operation_id=operation_id,
                actor_user_id=actor_user_id,
                action_type="WORKSPACE_MEMBER_ROLE_CHANGED",
                payload_snapshot=_workspace_member_snapshot(membership),
            )
            session.add(
                ActivityLog(
                    id=uuid4(),
                    actor_user_id=actor_user_id,
                    workspace_id=workspace_id,
                    target_entity_type="workspace_member",
                    target_entity_id=membership.id,
                    action_type="TEAM_WORKSPACE_MEMBER_ROLE_CHANGED",
                    correlation_id=operation_id,
                    previous_state={
                        "user_id": str(user_id),
                        "workspace_role": previous_role,
                        "membership_status": membership.status,
                    },
                    resulting_state={
                        "user_id": str(user_id),
                        "workspace_role": workspace_role,
                        "membership_status": membership.status,
                    },
                )
            )
            complete_mutation_operation(
                session,
                operation_id=operation_id,
                actor_user_id=actor_user_id,
                entity_type="workspace_member",
                entity_id=membership.id,
                result_revision=membership.revision,
                acknowledged_at=now,
            )
            session.flush()


def change_workspace_membership_status(
    session_factory: SessionFactory,
    *,
    workspace_id: UUID,
    user_id: UUID,
    actor_user_id: UUID,
    operation_id: UUID,
    status: MembershipStatus,
) -> None:
    """Apply an approved ACTIVE/SUSPENDED/REVOKED membership transition."""
    if status not in {"ACTIVE", "SUSPENDED", "REVOKED"}:
        raise ValueError("Unsupported membership status")

    now = datetime.now(timezone.utc)
    with session_factory() as session:
        with session.begin():
            workspace = session.scalar(
                select(TeamWorkspace)
                .where(TeamWorkspace.id == workspace_id)
                .with_for_update()
            )
            if workspace is None:
                raise TeamWorkspaceNotFound("Team Workspace does not exist")
            if workspace.status == "CLOSED":
                raise ClosedTeamWorkspace("Membership cannot change in a CLOSED workspace")

            membership = session.scalar(
                select(WorkspaceMember)
                .where(
                    WorkspaceMember.workspace_id == workspace_id,
                    WorkspaceMember.user_id == user_id,
                )
                .with_for_update()
            )
            if membership is None:
                raise TargetMembershipNotActive("The membership does not exist")

            if status in {"SUSPENDED", "REVOKED"}:
                if membership.status != "ACTIVE":
                    raise InvalidMembershipLifecycle(
                        "Only an ACTIVE membership can be suspended or revoked"
                    )
            elif status == "ACTIVE":
                if membership.status != "SUSPENDED":
                    if membership.status == "REVOKED":
                        raise InvalidMembershipLifecycle(
                            "A revoked membership cannot be reactivated"
                        )

            if membership.workspace_role == "OWNER" and status != "ACTIVE":
                raise OwnerTransferRequired(
                    "Transfer ownership before suspending or revoking the OWNER"
                )

            replay_target = reserve_mutation_operation(
                session,
                operation_id=operation_id,
                actor_user_id=actor_user_id,
                workspace_id=workspace_id,
                entity_type="workspace_member",
                entity_id=membership.id,
                operation_type="UPDATE",
                request_payload={
                    "action": "WORKSPACE_MEMBER_STATUS_CHANGED",
                    "workspace_id": str(workspace_id),
                    "user_id": str(user_id),
                    "actor_user_id": str(actor_user_id),
                    "status": status,
                },
            )
            if replay_target is not None:
                return
            if status == "ACTIVE" and membership.status == "ACTIVE":
                complete_mutation_operation(
                    session,
                    operation_id=operation_id,
                    actor_user_id=actor_user_id,
                    entity_type="workspace_member",
                    entity_id=membership.id,
                    result_revision=membership.revision,
                    acknowledged_at=now,
                )
                session.flush()
                return

            previous_state = {
                "user_id": str(user_id),
                "workspace_role": membership.workspace_role,
                "membership_status": membership.status,
            }
            membership.status = status
            membership.status_changed_at = now
            membership.status_changed_by = actor_user_id
            membership.updated_at = now
            membership.revision += 1
            membership.revoked_at = now if status == "REVOKED" else None
            membership.revoked_by = actor_user_id if status == "REVOKED" else None
            session.flush()
            session.refresh(membership)

            append_entity_revision(
                session,
                entity_type="workspace_member",
                entity_id=membership.id,
                revision=membership.revision,
                operation_id=operation_id,
                actor_user_id=actor_user_id,
                action_type="WORKSPACE_MEMBER_STATUS_CHANGED",
                payload_snapshot=_workspace_member_snapshot(membership),
            )

            session.add(
                ActivityLog(
                    id=uuid4(),
                    actor_user_id=actor_user_id,
                    workspace_id=workspace_id,
                    target_entity_type="workspace_member",
                    target_entity_id=membership.id,
                    action_type=f"TEAM_WORKSPACE_MEMBER_{status}",
                    correlation_id=operation_id,
                    previous_state=previous_state,
                    resulting_state={
                        "user_id": str(user_id),
                        "workspace_role": membership.workspace_role,
                        "membership_status": status,
                    },
                )
            )
            complete_mutation_operation(
                session,
                operation_id=operation_id,
                actor_user_id=actor_user_id,
                entity_type="workspace_member",
                entity_id=membership.id,
                result_revision=membership.revision,
                acknowledged_at=now,
            )
            session.flush()
