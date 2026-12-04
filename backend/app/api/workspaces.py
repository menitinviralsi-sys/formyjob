from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.dependencies.auth import (
    get_current_user,
    require_team_workspace_member,
    require_workspace_administrator,
)
from app.db import session as database_session
from app.db.models.identity import PersonalWorkspace, TeamWorkspace, User, WorkspaceMember
from app.db.session import get_db
from app.schemas.workspaces import (
    MembershipCreateRequest,
    MembershipPatchRequest,
    MembershipResponse,
    WorkspaceCreateRequest,
    WorkspaceCreateResponse,
    WorkspaceDetail,
    WorkspaceSummary,
)
from app.services.team_workspace_ownership import (
    ClosedTeamWorkspace,
    DuplicateActiveMembership,
    InvalidMembershipLifecycle,
    OwnerAccountNotFound,
    OwnerTransferNotAuthorized,
    OwnerTransferRequired,
    TargetMembershipNotActive,
    TargetUserNotEligible,
    change_workspace_membership_role,
    change_workspace_membership_status,
    create_team_workspace,
    provision_workspace_member,
    transfer_team_workspace_ownership,
)


router = APIRouter(prefix="/workspaces", tags=["workspaces"])


@router.get("", response_model=list[WorkspaceSummary])
def list_workspaces(
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[WorkspaceSummary]:
    workspaces: list[WorkspaceSummary] = []

    personal_workspace = db.scalar(
        select(PersonalWorkspace).where(
            PersonalWorkspace.owner_user_id == current_user.id,
            PersonalWorkspace.deleted_at.is_(None),
        )
    )
    if personal_workspace is not None:
        workspaces.append(
            WorkspaceSummary(
                id=personal_workspace.id,
                workspace_type="PERSONAL",
                name="Personal Workspace",
                status="ACTIVE",
                workspace_role="OWNER",
                revision=personal_workspace.revision,
                mutations_allowed=True,
                organization_position="OWNER",
            )
        )

    if current_user.global_role == "SUPER_ADMIN":
        team_workspaces = db.scalars(
            select(TeamWorkspace)
            .where(
                TeamWorkspace.deleted_at.is_(None),
                TeamWorkspace.status.in_(["ACTIVE", "CLOSED"]),
            )
            .order_by(TeamWorkspace.name)
        ).all()
        for workspace in team_workspaces:
            membership = db.scalar(
                select(WorkspaceMember).where(
                    WorkspaceMember.workspace_id == workspace.id,
                    WorkspaceMember.user_id == current_user.id,
                    WorkspaceMember.status == "ACTIVE",
                )
            )
            workspaces.append(
                WorkspaceSummary(
                    id=workspace.id,
                    workspace_type="TEAM",
                    name=workspace.name,
                    status=workspace.status,
                    workspace_role=membership.workspace_role if membership else None,
                    revision=workspace.revision,
                    mutations_allowed=workspace.status == "ACTIVE",
                    organization_position=(
                        membership.organization_position if membership else None
                    ),
                )
            )
        return workspaces

    team_memberships = db.scalars(
        select(WorkspaceMember)
        .join(TeamWorkspace, TeamWorkspace.id == WorkspaceMember.workspace_id)
        .where(
            WorkspaceMember.user_id == current_user.id,
            WorkspaceMember.status == "ACTIVE",
            TeamWorkspace.deleted_at.is_(None),
            TeamWorkspace.status.in_(["ACTIVE", "CLOSED"]),
        )
        .order_by(TeamWorkspace.name)
    ).all()
    for membership in team_memberships:
        workspace = db.get(TeamWorkspace, membership.workspace_id)
        workspaces.append(
            WorkspaceSummary(
                id=workspace.id,
                workspace_type="TEAM",
                name=workspace.name,
                status=workspace.status,
                workspace_role=membership.workspace_role,
                revision=workspace.revision,
                mutations_allowed=workspace.status == "ACTIVE",
                organization_position=membership.organization_position,
            )
        )

    return workspaces


@router.get("/{workspace_id}", response_model=WorkspaceDetail)
def get_workspace(
    workspace_id: UUID,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
) -> WorkspaceDetail:
    personal_workspace = db.scalar(
        select(PersonalWorkspace).where(
            PersonalWorkspace.id == workspace_id,
            PersonalWorkspace.owner_user_id == current_user.id,
            PersonalWorkspace.deleted_at.is_(None),
        )
    )
    if personal_workspace is not None:
        return WorkspaceDetail(
            id=personal_workspace.id,
            workspace_type="PERSONAL",
            name="Personal Workspace",
            status="ACTIVE",
            workspace_role="OWNER",
            revision=personal_workspace.revision,
            mutations_allowed=True,
            owner_user_id=personal_workspace.owner_user_id,
            updated_at=personal_workspace.updated_at,
            organization_position="OWNER",
        )

    if current_user.global_role == "SUPER_ADMIN":
        workspace = db.get(TeamWorkspace, workspace_id)
        if (
            workspace is None
            or workspace.deleted_at is not None
            or workspace.status == "SUSPENDED"
        ):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Workspace not found",
            )
        membership = db.scalar(
            select(WorkspaceMember).where(
                WorkspaceMember.workspace_id == workspace_id,
                WorkspaceMember.user_id == current_user.id,
                WorkspaceMember.status == "ACTIVE",
            )
        )
        return WorkspaceDetail(
            id=workspace.id,
            workspace_type="TEAM",
            name=workspace.name,
            status=workspace.status,
            workspace_role=membership.workspace_role if membership else None,
            revision=workspace.revision,
            mutations_allowed=workspace.status == "ACTIVE",
            owner_user_id=workspace.owner_user_id,
            updated_at=workspace.updated_at,
            organization_position=(
                membership.organization_position if membership else None
            ),
        )

    workspace, membership = require_team_workspace_member(
        db,
        user=current_user,
        workspace_id=workspace_id,
    )
    return WorkspaceDetail(
        id=workspace.id,
        workspace_type="TEAM",
        name=workspace.name,
        status=workspace.status,
        workspace_role=membership.workspace_role,
        revision=workspace.revision,
        mutations_allowed=workspace.status == "ACTIVE",
        owner_user_id=workspace.owner_user_id,
        updated_at=workspace.updated_at,
        organization_position=membership.organization_position,
    )


@router.post("", response_model=WorkspaceCreateResponse, status_code=status.HTTP_201_CREATED)
def create_workspace(
    request: WorkspaceCreateRequest,
    current_user=Depends(get_current_user),
) -> WorkspaceCreateResponse:
    if request.owner_user_id is not None and request.owner_user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="The organization owner must be the authenticated user",
        )

    try:
        workspace_id = create_team_workspace(
            lambda: database_session.SessionLocal(),
            name=request.name,
            owner_user_id=current_user.id,
            actor_user_id=current_user.id,
            operation_id=request.operation_id,
        )
    except OwnerAccountNotFound as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Owner account not found",
        ) from exc
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        ) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Workspace creation could not be committed",
        ) from exc

    with database_session.SessionLocal() as session:
        workspace = session.get(TeamWorkspace, workspace_id)
    if workspace is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workspace not found",
        )
    return WorkspaceCreateResponse(
        id=workspace.id,
        name=workspace.name,
        status=workspace.status,
        owner_user_id=workspace.owner_user_id,
        revision=workspace.revision,
    )


@router.get("/{workspace_id}/organization-position")
def get_organization_position(
    workspace_id: UUID,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, object]:
    workspace, membership = require_team_workspace_member(
        db,
        user=current_user,
        workspace_id=workspace_id,
    )
    position = membership.organization_position
    if position is None:
        position = "LEGACY"
    return {
        "workspace_id": str(workspace.id),
        "organization_position": position,
        "workspace_role": membership.workspace_role,
        "can_invite_manager": position == "OWNER",
        "can_invite_spv": position == "MANAGER",
        "can_invite_staff": position == "SPV",
        "can_manage_personnel": position in {"OWNER", "MANAGER", "SPV"},
    }


@router.get("/{workspace_id}/members", response_model=list[MembershipResponse])
def list_workspace_members(
    workspace_id: UUID,
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[MembershipResponse]:
    require_workspace_administrator(
        db,
        user=current_user,
        workspace_id=workspace_id,
    )
    members = db.scalars(
        select(WorkspaceMember)
        .where(WorkspaceMember.workspace_id == workspace_id)
        .order_by(WorkspaceMember.created_at, WorkspaceMember.id)
        .offset(offset)
        .limit(limit)
    ).all()
    return [
        MembershipResponse(
            id=member.id,
            workspace_id=member.workspace_id,
            user_id=member.user_id,
            workspace_role=member.workspace_role,
            status=member.status,
            revision=member.revision,
            status_changed_at=member.status_changed_at,
            revoked_at=member.revoked_at,
            organization_position=member.organization_position,
            reports_to_user_id=member.reports_to_user_id,
        )
        for member in members
    ]


@router.post(
    "/{workspace_id}/members",
    response_model=MembershipResponse,
    status_code=status.HTTP_201_CREATED,
)
def provision_workspace_membership(
    workspace_id: UUID,
    request: MembershipCreateRequest,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
) -> MembershipResponse:
    workspace, _ = require_workspace_administrator(
        db,
        user=current_user,
        workspace_id=workspace_id,
    )
    if workspace.status in {"CLOSED", "SUSPENDED"}:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Workspace membership cannot be changed",
        )

    target_user_id = request.user_id
    if target_user_id is None:
        target_user = db.scalar(
            select(User).where(User.email == str(request.email).lower())
        )
        if target_user is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found",
            )
        target_user_id = target_user.id

    try:
        membership_id = provision_workspace_member(
            lambda: database_session.SessionLocal(),
            workspace_id=workspace_id,
            user_id=target_user_id,
            actor_user_id=current_user.id,
            operation_id=request.operation_id,
            workspace_role=request.workspace_role,
        )
    except (TargetUserNotEligible, TargetMembershipNotActive) as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Target user or membership is not eligible",
        ) from exc
    except DuplicateActiveMembership as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="ACTIVE membership already exists",
        ) from exc
    except InvalidMembershipLifecycle as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc
    except ClosedTeamWorkspace as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc

    with database_session.SessionLocal() as session:
        membership = session.get(WorkspaceMember, membership_id)
    if membership is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Membership not found",
        )
    return MembershipResponse(
        id=membership.id,
        workspace_id=membership.workspace_id,
        user_id=membership.user_id,
        workspace_role=membership.workspace_role,
        status=membership.status,
        revision=membership.revision,
        status_changed_at=membership.status_changed_at,
        revoked_at=membership.revoked_at,
        organization_position=membership.organization_position,
        reports_to_user_id=membership.reports_to_user_id,
    )


@router.patch("/{workspace_id}/members/{user_id}", response_model=MembershipResponse)
def update_workspace_membership(
    workspace_id: UUID,
    user_id: UUID,
    request: MembershipPatchRequest,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
) -> MembershipResponse:
    workspace, _ = require_workspace_administrator(
        db,
        user=current_user,
        workspace_id=workspace_id,
    )
    if workspace.status in {"CLOSED", "SUSPENDED"}:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Workspace membership cannot be changed",
        )

    membership = db.scalar(
        select(WorkspaceMember).where(
            WorkspaceMember.workspace_id == workspace_id,
            WorkspaceMember.user_id == user_id,
        )
    )
    if membership is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Membership not found",
        )

    try:
        if request.workspace_role == "OWNER":
            transfer_team_workspace_ownership(
                lambda: database_session.SessionLocal(),
                workspace_id=workspace_id,
                expected_owner_user_id=workspace.owner_user_id,
                new_owner_user_id=user_id,
                actor_user_id=current_user.id,
                operation_id=request.operation_id,
            )
        elif request.workspace_role in {"ADMIN", "MEMBER"}:
            change_workspace_membership_role(
                lambda: database_session.SessionLocal(),
                workspace_id=workspace_id,
                user_id=user_id,
                actor_user_id=current_user.id,
                operation_id=request.operation_id,
                workspace_role=request.workspace_role,
            )
        elif request.status is not None:
            change_workspace_membership_status(
                lambda: database_session.SessionLocal(),
                workspace_id=workspace_id,
                user_id=user_id,
                actor_user_id=current_user.id,
                operation_id=request.operation_id,
                status=request.status,
            )
    except (ClosedTeamWorkspace, TargetMembershipNotActive) as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc
    except OwnerTransferNotAuthorized as exc:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(exc),
        ) from exc
    except (OwnerTransferRequired, InvalidMembershipLifecycle) as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Membership transition could not be committed",
        ) from exc

    with database_session.SessionLocal() as session:
        updated = session.scalar(
            select(WorkspaceMember).where(
                WorkspaceMember.workspace_id == workspace_id,
                WorkspaceMember.user_id == user_id,
            )
        )
    if updated is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Membership not found",
        )
    return MembershipResponse(
        id=updated.id,
        workspace_id=updated.workspace_id,
        user_id=updated.user_id,
        workspace_role=updated.workspace_role,
        status=updated.status,
        revision=updated.revision,
        status_changed_at=updated.status_changed_at,
        revoked_at=updated.revoked_at,
    )


@router.delete("/{workspace_id}/members/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def revoke_workspace_membership(
    workspace_id: UUID,
    user_id: UUID,
    operation_id: UUID = Query(...),
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
) -> None:
    workspace, _ = require_workspace_administrator(
        db,
        user=current_user,
        workspace_id=workspace_id,
    )
    if workspace.status in {"CLOSED", "SUSPENDED"}:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Workspace membership cannot be changed",
        )
    try:
        change_workspace_membership_status(
            lambda: database_session.SessionLocal(),
            workspace_id=workspace_id,
            user_id=user_id,
            actor_user_id=current_user.id,
            operation_id=operation_id,
            status="REVOKED",
        )
    except OwnerTransferRequired as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Transfer ownership before revoking the OWNER",
        ) from exc
    except (TargetMembershipNotActive, InvalidMembershipLifecycle, ClosedTeamWorkspace) as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc
    return None
