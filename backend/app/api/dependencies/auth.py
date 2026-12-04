from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from uuid import UUID
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.core.tokens import InvalidAccessToken, verify_access_token
from app.db.models.identity import (
    PersonalWorkspace,
    TeamWorkspace,
    User,
    WorkspaceAdminScope,
    WorkspaceMember,
)
from app.db.session import get_db


bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> User:
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
            headers={"WWW-Authenticate": "Bearer"},
        )
    try:
        payload = verify_access_token(settings, credentials.credentials)
        user_id = payload["sub"]
    except (InvalidAccessToken, RuntimeError) as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired access token",
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc

    user = db.get(User, user_id)
    if user is None or user.deleted_at is not None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired access token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if user.account_status != "ACTIVE":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is not active",
        )
    return user


def require_personal_workspace_owner(
    db: Session,
    *,
    user: User,
    personal_workspace_id,
) -> PersonalWorkspace:
    workspace = db.scalar(
        select(PersonalWorkspace).where(
            PersonalWorkspace.id == personal_workspace_id,
            PersonalWorkspace.owner_user_id == user.id,
            PersonalWorkspace.deleted_at.is_(None),
        )
    )
    if workspace is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workspace not found",
        )
    return workspace


def require_team_workspace_member(
    db: Session,
    *,
    user: User,
    workspace_id,
) -> tuple[TeamWorkspace, WorkspaceMember]:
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
            WorkspaceMember.user_id == user.id,
            WorkspaceMember.status == "ACTIVE",
        )
    )
    if membership is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workspace not found",
        )
    return workspace, membership


def require_team_mutation_allowed(
    db: Session,
    *,
    user: User,
    workspace_id,
) -> tuple[TeamWorkspace, WorkspaceMember]:
    workspace, membership = require_team_workspace_member(
        db,
        user=user,
        workspace_id=workspace_id,
    )
    if workspace.status == "CLOSED":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Workspace is closed",
        )
    return workspace, membership


def require_workspace_administrator(
    db: Session,
    *,
    user: User,
    workspace_id: UUID,
) -> tuple[TeamWorkspace, WorkspaceMember | None]:
    workspace = db.get(TeamWorkspace, workspace_id)
    if workspace is None or workspace.deleted_at is not None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workspace not found",
        )

    if user.global_role == "SUPER_ADMIN":
        membership = db.scalar(
            select(WorkspaceMember).where(
                WorkspaceMember.workspace_id == workspace_id,
                WorkspaceMember.user_id == user.id,
                WorkspaceMember.status == "ACTIVE",
            )
        )
        return workspace, membership

    scoped_admin = db.scalar(
        select(WorkspaceAdminScope).where(
            WorkspaceAdminScope.admin_user_id == user.id,
            WorkspaceAdminScope.team_workspace_id == workspace_id,
            WorkspaceAdminScope.status == "ACTIVE",
            WorkspaceAdminScope.revoked_at.is_(None),
        )
    ) if user.global_role == "ADMIN" else None
    if scoped_admin is not None:
        return workspace, None

    membership = db.scalar(
        select(WorkspaceMember).where(
            WorkspaceMember.workspace_id == workspace_id,
            WorkspaceMember.user_id == user.id,
            WorkspaceMember.status == "ACTIVE",
        )
    )
    if membership is not None and membership.workspace_role in {"OWNER", "ADMIN"}:
        return workspace, membership

    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="Workspace administration is not authorized",
    )
