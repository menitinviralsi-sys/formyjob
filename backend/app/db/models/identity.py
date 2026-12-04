from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    String,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import UUID as PostgreSQLUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.db.models.mixins import (
    RevisionMixin,
    SoftDeleteMixin,
    TimestampMixin,
    UUIDPrimaryKeyMixin,
)

if TYPE_CHECKING:
    from app.db.models.matters import Matter


class User(UUIDPrimaryKeyMixin, TimestampMixin, RevisionMixin, SoftDeleteMixin, Base):
    __tablename__ = "users"
    __table_args__ = (
        UniqueConstraint("email", name="uq_users_email"),
        CheckConstraint(
            "global_role IN ('SUPER_ADMIN', 'ADMIN', 'MEMBER', 'PERSONAL')",
            name="ck_users_global_role",
        ),
        CheckConstraint(
            "account_status IN ('ACTIVE', 'SUSPENDED', 'DEACTIVATED')",
            name="ck_users_account_status",
        ),
        CheckConstraint("revision >= 1", name="ck_users_revision_positive"),
        Index("ix_users_account_status_id", "account_status", "id"),
        Index("ix_users_global_role_account_status", "global_role", "account_status"),
    )

    email: Mapped[str] = mapped_column(String(320), nullable=False)
    password_hash: Mapped[str | None] = mapped_column(String(255))
    global_role: Mapped[str] = mapped_column(String(32), nullable=False)
    account_status: Mapped[str] = mapped_column(
        String(32),
        nullable=False,
        server_default=text("'ACTIVE'"),
    )
    last_login_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    personal_workspace: Mapped[PersonalWorkspace | None] = relationship(
        "PersonalWorkspace",
        back_populates="owner",
        foreign_keys="PersonalWorkspace.owner_user_id",
        uselist=False,
    )
    owned_team_workspaces: Mapped[list[TeamWorkspace]] = relationship(
        "TeamWorkspace",
        back_populates="owner",
        foreign_keys="TeamWorkspace.owner_user_id",
        passive_deletes="all",
    )
    memberships: Mapped[list[WorkspaceMember]] = relationship(
        "WorkspaceMember",
        back_populates="user",
        foreign_keys="WorkspaceMember.user_id",
        passive_deletes="all",
    )
    matters_owned: Mapped[list[Matter]] = relationship(
        "Matter",
        back_populates="owner",
        foreign_keys="Matter.owner_user_id",
        passive_deletes="all",
    )


class PersonalWorkspace(UUIDPrimaryKeyMixin, TimestampMixin, RevisionMixin, SoftDeleteMixin, Base):
    __tablename__ = "personal_workspaces"
    __table_args__ = (
        UniqueConstraint("owner_user_id", name="uq_personal_workspaces_owner_user"),
        CheckConstraint("revision >= 1", name="ck_personal_workspaces_revision_positive"),
        Index("ix_personal_workspaces_deleted_owner", "deleted_at", "owner_user_id"),
    )

    owner_user_id: Mapped[UUID] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )

    owner: Mapped[User] = relationship(
        "User",
        back_populates="personal_workspace",
        foreign_keys=[owner_user_id],
    )
    matters: Mapped[list[Matter]] = relationship(
        "Matter",
        back_populates="personal_workspace",
        foreign_keys="Matter.personal_workspace_id",
        passive_deletes="all",
    )


class TeamWorkspace(UUIDPrimaryKeyMixin, TimestampMixin, RevisionMixin, SoftDeleteMixin, Base):
    __tablename__ = "team_workspaces"
    __table_args__ = (
        CheckConstraint("char_length(name) > 0", name="ck_team_workspaces_name_nonempty"),
        CheckConstraint(
            "status IN ('ACTIVE', 'SUSPENDED', 'CLOSED')",
            name="ck_team_workspaces_status",
        ),
        CheckConstraint("revision >= 1", name="ck_team_workspaces_revision_positive"),
        Index("ix_team_workspaces_status_id", "status", "id"),
        Index("ix_team_workspaces_owner_status", "owner_user_id", "status"),
    )

    name: Mapped[str] = mapped_column(String(200), nullable=False)
    owner_user_id: Mapped[UUID] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )
    status: Mapped[str] = mapped_column(
        String(32),
        nullable=False,
        server_default=text("'ACTIVE'"),
    )

    owner: Mapped[User] = relationship(
        "User",
        back_populates="owned_team_workspaces",
        foreign_keys=[owner_user_id],
    )
    members: Mapped[list[WorkspaceMember]] = relationship(
        "WorkspaceMember",
        back_populates="workspace",
        passive_deletes="all",
    )
    admin_scopes: Mapped[list[WorkspaceAdminScope]] = relationship(
        "WorkspaceAdminScope",
        back_populates="workspace",
        passive_deletes="all",
    )
    matters: Mapped[list[Matter]] = relationship(
        "Matter",
        back_populates="team_workspace",
        foreign_keys="Matter.team_workspace_id",
        passive_deletes="all",
    )


class WorkspaceMember(UUIDPrimaryKeyMixin, TimestampMixin, RevisionMixin, Base):
    __tablename__ = "workspace_members"
    __table_args__ = (
        CheckConstraint(
            "workspace_role IN ('OWNER', 'ADMIN', 'MEMBER')",
            name="ck_workspace_members_role",
        ),
        CheckConstraint(
            "status IN ('ACTIVE', 'SUSPENDED', 'REVOKED')",
            name="ck_workspace_members_status",
        ),
        CheckConstraint(
            "(status = 'REVOKED' AND revoked_at IS NOT NULL AND revoked_by IS NOT NULL) "
            "OR (status <> 'REVOKED')",
            name="ck_workspace_members_revocation",
        ),
        CheckConstraint("revision >= 1", name="ck_workspace_members_revision_positive"),
        CheckConstraint(
            "organization_position IS NULL OR organization_position IN "
            "('OWNER', 'MANAGER', 'SPV', 'STAFF', 'LEGACY')",
            name="ck_workspace_members_org_position",
        ),
        CheckConstraint(
            "(organization_position = 'OWNER' AND reports_to_user_id IS NULL) "
            "OR (organization_position IN ('MANAGER', 'SPV', 'STAFF') "
            "AND reports_to_user_id IS NOT NULL) "
            "OR (organization_position IS NULL OR organization_position = 'LEGACY')",
            name="ck_workspace_members_reporting",
        ),
        Index(
            "ux_workspace_members_active_user",
            "workspace_id",
            "user_id",
            unique=True,
            postgresql_where=text("status = 'ACTIVE'"),
        ),
        Index(
            "ux_workspace_members_active_owner",
            "workspace_id",
            unique=True,
            postgresql_where=text("status = 'ACTIVE' AND workspace_role = 'OWNER'"),
        ),
        Index(
            "ix_workspace_members_workspace_status_role",
            "workspace_id",
            "status",
            "workspace_role",
        ),
        Index("ix_workspace_members_user_status", "user_id", "status"),
        Index("ix_workspace_members_status_changed_at", "status_changed_at"),
        Index(
            "ix_workspace_members_workspace_position",
            "workspace_id",
            "organization_position",
            "status",
        ),
        Index(
            "ix_workspace_members_reports_to",
            "workspace_id",
            "reports_to_user_id",
            "status",
        ),
    )

    workspace_id: Mapped[UUID] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        ForeignKey("team_workspaces.id", ondelete="RESTRICT"),
        nullable=False,
    )
    user_id: Mapped[UUID] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )
    workspace_role: Mapped[str] = mapped_column(
        String(32),
        nullable=False,
        server_default=text("'MEMBER'"),
    )
    organization_position: Mapped[str | None] = mapped_column(String(32))
    reports_to_user_id: Mapped[UUID | None] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        ForeignKey("users.id", ondelete="RESTRICT"),
    )
    status: Mapped[str] = mapped_column(
        String(32),
        nullable=False,
        server_default=text("'ACTIVE'"),
    )
    provisioned_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    status_changed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    status_changed_by: Mapped[UUID] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    revoked_by: Mapped[UUID | None] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        ForeignKey("users.id", ondelete="RESTRICT"),
    )

    workspace: Mapped[TeamWorkspace] = relationship("TeamWorkspace", back_populates="members")
    user: Mapped[User] = relationship(
        "User",
        back_populates="memberships",
        foreign_keys=[user_id],
    )


class WorkspaceAdminScope(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "workspace_admin_scopes"
    __table_args__ = (
        CheckConstraint(
            "status IN ('ACTIVE', 'REVOKED')",
            name="ck_workspace_admin_scopes_status",
        ),
        CheckConstraint(
            "(status = 'REVOKED' AND revoked_at IS NOT NULL AND revoked_by IS NOT NULL) "
            "OR (status = 'ACTIVE')",
            name="ck_workspace_admin_scopes_revocation",
        ),
        Index(
            "ux_workspace_admin_scopes_active",
            "admin_user_id",
            "team_workspace_id",
            unique=True,
            postgresql_where=text("status = 'ACTIVE'"),
        ),
        Index("ix_workspace_admin_scopes_admin_status", "admin_user_id", "status"),
        Index(
            "ix_workspace_admin_scopes_workspace_status",
            "team_workspace_id",
            "status",
        ),
    )

    admin_user_id: Mapped[UUID] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )
    team_workspace_id: Mapped[UUID] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        ForeignKey("team_workspaces.id", ondelete="RESTRICT"),
        nullable=False,
    )
    status: Mapped[str] = mapped_column(
        String(32),
        nullable=False,
        server_default=text("'ACTIVE'"),
    )
    granted_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    granted_by: Mapped[UUID] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    revoked_by: Mapped[UUID | None] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        ForeignKey("users.id", ondelete="RESTRICT"),
    )

    admin_user: Mapped[User] = relationship("User", foreign_keys=[admin_user_id])
    workspace: Mapped[TeamWorkspace] = relationship(
        "TeamWorkspace",
        back_populates="admin_scopes",
    )


class PersonalWorkspaceAccessGrant(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "personal_workspace_access_grants"
    __table_args__ = (
        CheckConstraint(
            "char_length(purpose) > 0",
            name="ck_personal_workspace_access_grants_purpose_nonempty",
        ),
        CheckConstraint(
            "status IN ('ACTIVE', 'EXPIRED', 'REVOKED')",
            name="ck_personal_workspace_access_grants_status",
        ),
        CheckConstraint(
            "expires_at > granted_at",
            name="ck_personal_workspace_access_grants_expiry",
        ),
        CheckConstraint(
            "(status = 'REVOKED' AND revoked_at IS NOT NULL AND revoked_by IS NOT NULL) "
            "OR (status <> 'REVOKED')",
            name="ck_personal_workspace_access_grants_revocation",
        ),
        Index(
            "ux_personal_workspace_access_grants_active",
            "authorized_super_admin_user_id",
            "personal_workspace_id",
            "resource_scope",
            unique=True,
            postgresql_where=text("status = 'ACTIVE'"),
        ),
        Index(
            "ix_pw_access_grants_admin_ws_status_expiry",
            "authorized_super_admin_user_id",
            "personal_workspace_id",
            "status",
            "expires_at",
        ),
        Index(
            "ix_personal_workspace_access_grants_workspace_status_expiry",
            "personal_workspace_id",
            "status",
            "expires_at",
        ),
        Index(
            "ix_personal_workspace_access_grants_expiry_status",
            "expires_at",
            "status",
        ),
        Index("ix_personal_workspace_access_grants_correlation", "correlation_id"),
    )

    personal_workspace_id: Mapped[UUID] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        ForeignKey("personal_workspaces.id", ondelete="RESTRICT"),
        nullable=False,
    )
    authorized_super_admin_user_id: Mapped[UUID] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )
    authorizing_user_id: Mapped[UUID] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )
    purpose: Mapped[str] = mapped_column(String(500), nullable=False)
    resource_scope: Mapped[str] = mapped_column(String(500), nullable=False)
    status: Mapped[str] = mapped_column(
        String(32),
        nullable=False,
        server_default=text("'ACTIVE'"),
    )
    granted_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    revoked_by: Mapped[UUID | None] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        ForeignKey("users.id", ondelete="RESTRICT"),
    )
    correlation_id: Mapped[UUID | None] = mapped_column(PostgreSQLUUID(as_uuid=True))

    personal_workspace: Mapped[PersonalWorkspace] = relationship("PersonalWorkspace")
    authorized_super_admin: Mapped[User] = relationship(
        "User",
        foreign_keys=[authorized_super_admin_user_id],
    )
