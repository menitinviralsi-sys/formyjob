from __future__ import annotations

from datetime import datetime
from uuid import UUID

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Index, Integer, String, text
from sqlalchemy.dialects.postgresql import UUID as PostgreSQLUUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.db.models.mixins import UUIDPrimaryKeyMixin


class UserInvitation(UUIDPrimaryKeyMixin, Base):
    __tablename__ = "user_invitations"
    __table_args__ = (
        CheckConstraint(
            "invitation_type IN ('MANAGER', 'SPV', 'STAFF')",
            name="ck_user_invitations_type",
        ),
        CheckConstraint(
            "global_role IN ('ADMIN', 'MEMBER', 'PERSONAL')",
            name="ck_user_invitations_global_role",
        ),
        CheckConstraint(
            "(invitation_type = 'MANAGER' "
            "AND global_role IN ('MEMBER', 'PERSONAL') "
            "AND workspace_role = 'ADMIN') "
            "OR (invitation_type = 'SPV' "
            "AND global_role IN ('MEMBER', 'PERSONAL') "
            "AND workspace_role = 'ADMIN') "
            "OR (invitation_type = 'STAFF' "
            "AND global_role IN ('MEMBER', 'PERSONAL') "
            "AND workspace_role = 'MEMBER')",
            name="ck_user_invitations_role_contract",
        ),
        CheckConstraint(
            "workspace_role IN ('ADMIN', 'MEMBER')",
            name="ck_user_invitations_workspace_role",
        ),
        CheckConstraint(
            "status IN ('PENDING', 'ACCEPTED', 'REVOKED', 'EXPIRED')",
            name="ck_user_invitations_status",
        ),
        CheckConstraint(
            "expires_at > created_at",
            name="ck_user_invitations_expiry",
        ),
        CheckConstraint(
            "(status = 'ACCEPTED' AND accepted_at IS NOT NULL "
            "AND accepted_by_user_id IS NOT NULL) "
            "OR (status <> 'ACCEPTED')",
            name="ck_user_invitations_acceptance",
        ),
        CheckConstraint(
            "(status = 'REVOKED' AND revoked_at IS NOT NULL "
            "AND revoked_by_user_id IS NOT NULL) "
            "OR (status <> 'REVOKED')",
            name="ck_user_invitations_revocation",
        ),
        CheckConstraint(
            "target_organization_position IS NULL OR "
            "target_organization_position IN ('MANAGER', 'SPV', 'STAFF', 'LEGACY')",
            name="ck_user_invitations_org_positions",
        ),
        CheckConstraint(
            "(target_organization_position IS NULL) "
            "OR (target_organization_position IN ('MANAGER', 'SPV', 'STAFF') "
            "AND supervisor_user_id IS NOT NULL)",
            name="ck_user_invitations_supervisor",
        ),
        CheckConstraint(
            "resend_count >= 0",
            name="ck_user_invitations_resend_count",
        ),
        Index(
            "ix_user_invitations_email_status",
            "email_normalized",
            "status",
        ),
        Index(
            "ix_user_invitations_inviter_status",
            "invited_by_user_id",
            "status",
        ),
        Index(
            "ix_user_invitations_team_status",
            "team_workspace_id",
            "status",
        ),
        Index(
            "ix_user_invitations_expiry_status",
            "expires_at",
            "status",
        ),
        Index(
            "ix_user_invitations_target_position",
            "team_workspace_id",
            "target_organization_position",
            "status",
        ),
        Index(
            "ux_user_invitations_pending_email_type",
            "email_normalized",
            "invitation_type",
            unique=True,
            postgresql_where=text("status = 'PENDING'"),
        ),
    )

    email_normalized: Mapped[str] = mapped_column(
        String(320),
        nullable=False,
    )
    invitation_type: Mapped[str] = mapped_column(
        String(32),
        nullable=False,
    )
    global_role: Mapped[str] = mapped_column(
        String(32),
        nullable=False,
    )
    workspace_role: Mapped[str] = mapped_column(
        String(32),
        nullable=False,
        server_default=text("'MEMBER'"),
    )
    inviter_organization_position: Mapped[str | None] = mapped_column(String(32))
    target_organization_position: Mapped[str | None] = mapped_column(String(32))
    supervisor_user_id: Mapped[UUID | None] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        ForeignKey("users.id", ondelete="RESTRICT"),
    )
    team_workspace_id: Mapped[UUID] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        ForeignKey("team_workspaces.id", ondelete="RESTRICT"),
        nullable=False,
    )
    invited_by_user_id: Mapped[UUID] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )
    status: Mapped[str] = mapped_column(
        String(32),
        nullable=False,
        server_default=text("'PENDING'"),
    )
    expires_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )
    resend_count: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        server_default=text("0"),
    )
    last_sent_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("now()"),
    )
    accepted_by_user_id: Mapped[UUID | None] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        ForeignKey("users.id", ondelete="RESTRICT"),
    )
    accepted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    revoked_by_user_id: Mapped[UUID | None] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        ForeignKey("users.id", ondelete="RESTRICT"),
    )
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("now()"),
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("now()"),
    )


class UserInvitationScope(Base):
    __tablename__ = "user_invitation_scopes"
    __table_args__ = (
        Index(
            "ix_user_invitation_scopes_workspace",
            "team_workspace_id",
        ),
    )

    invitation_id: Mapped[UUID] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        ForeignKey("user_invitations.id", ondelete="RESTRICT"),
        primary_key=True,
    )
    team_workspace_id: Mapped[UUID] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        ForeignKey("team_workspaces.id", ondelete="RESTRICT"),
        primary_key=True,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("now()"),
    )
