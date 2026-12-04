"""registration otp and account invitations

Revision ID: 2d4f9a1c7e83
Revises: c6d3f1a2b8e4
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "2d4f9a1c7e83"
down_revision: Union[str, None] = "c6d3f1a2b8e4"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "registration_otp_challenges",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("email_normalized", sa.String(length=320), nullable=False),
        sa.Column("purpose", sa.String(length=32), server_default=sa.text("'REGISTRATION'"), nullable=False),
        sa.Column("verifier_hash", sa.String(length=64), nullable=False),
        sa.Column("status", sa.String(length=32), server_default=sa.text("'PENDING'"), nullable=False),
        sa.Column("failed_attempts", sa.Integer(), server_default=sa.text("0"), nullable=False),
        sa.Column("resend_count", sa.Integer(), server_default=sa.text("0"), nullable=False),
        sa.Column("last_sent_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("verified_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("consumed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("invalidated_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.CheckConstraint("purpose = 'REGISTRATION'", name="ck_registration_otp_challenges_purpose"),
        sa.CheckConstraint(
            "status IN ('PENDING', 'VERIFIED', 'EXPIRED', 'CONSUMED', 'INVALIDATED')",
            name="ck_registration_otp_challenges_status",
        ),
        sa.CheckConstraint("failed_attempts >= 0", name="ck_registration_otp_challenges_failed_attempts"),
        sa.CheckConstraint("expires_at > created_at", name="ck_registration_otp_challenges_expiry"),
        sa.CheckConstraint("resend_count >= 0", name="ck_registration_otp_challenges_resend_count"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_registration_otp_email_status",
        "registration_otp_challenges",
        ["email_normalized", "status"],
        unique=False,
    )
    op.create_index(
        "ix_registration_otp_expiry_status",
        "registration_otp_challenges",
        ["expires_at", "status"],
        unique=False,
    )
    op.create_index(
        "ux_registration_otp_pending_email",
        "registration_otp_challenges",
        ["email_normalized"],
        unique=True,
        postgresql_where=sa.text("status = 'PENDING'"),
    )
    op.create_table(
        "user_invitations",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("email_normalized", sa.String(length=320), nullable=False),
        sa.Column("invitation_type", sa.String(length=32), nullable=False),
        sa.Column("global_role", sa.String(length=32), nullable=False),
        sa.Column("workspace_role", sa.String(length=32), server_default=sa.text("'MEMBER'"), nullable=False),
        sa.Column("team_workspace_id", sa.UUID(), nullable=False),
        sa.Column("invited_by_user_id", sa.UUID(), nullable=False),
        sa.Column("status", sa.String(length=32), server_default=sa.text("'PENDING'"), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("resend_count", sa.Integer(), server_default=sa.text("0"), nullable=False),
        sa.Column("last_sent_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("accepted_by_user_id", sa.UUID(), nullable=True),
        sa.Column("accepted_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("revoked_by_user_id", sa.UUID(), nullable=True),
        sa.Column("revoked_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.CheckConstraint("invitation_type IN ('SPV', 'STAFF')", name="ck_user_invitations_type"),
        sa.CheckConstraint("global_role IN ('ADMIN', 'MEMBER', 'PERSONAL')", name="ck_user_invitations_global_role"),
        sa.CheckConstraint(
            "(invitation_type = 'SPV' AND global_role = 'ADMIN' AND workspace_role = 'MEMBER') "
            "OR (invitation_type = 'STAFF' AND global_role IN ('MEMBER', 'PERSONAL') AND workspace_role = 'MEMBER')",
            name="ck_user_invitations_role_contract",
        ),
        sa.CheckConstraint("workspace_role = 'MEMBER'", name="ck_user_invitations_workspace_role"),
        sa.CheckConstraint(
            "status IN ('PENDING', 'ACCEPTED', 'REVOKED', 'EXPIRED')",
            name="ck_user_invitations_status",
        ),
        sa.CheckConstraint("expires_at > created_at", name="ck_user_invitations_expiry"),
        sa.CheckConstraint(
            "(status = 'ACCEPTED' AND accepted_at IS NOT NULL AND accepted_by_user_id IS NOT NULL) "
            "OR (status <> 'ACCEPTED')",
            name="ck_user_invitations_acceptance",
        ),
        sa.CheckConstraint(
            "(status = 'REVOKED' AND revoked_at IS NOT NULL AND revoked_by_user_id IS NOT NULL) "
            "OR (status <> 'REVOKED')",
            name="ck_user_invitations_revocation",
        ),
        sa.CheckConstraint("resend_count >= 0", name="ck_user_invitations_resend_count"),
        sa.ForeignKeyConstraint(["team_workspace_id"], ["team_workspaces.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["invited_by_user_id"], ["users.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["accepted_by_user_id"], ["users.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["revoked_by_user_id"], ["users.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_user_invitations_email_status", "user_invitations", ["email_normalized", "status"], unique=False)
    op.create_index("ix_user_invitations_inviter_status", "user_invitations", ["invited_by_user_id", "status"], unique=False)
    op.create_index("ix_user_invitations_team_status", "user_invitations", ["team_workspace_id", "status"], unique=False)
    op.create_index("ix_user_invitations_expiry_status", "user_invitations", ["expires_at", "status"], unique=False)
    op.create_index(
        "ux_user_invitations_pending_email_type",
        "user_invitations",
        ["email_normalized", "invitation_type"],
        unique=True,
        postgresql_where=sa.text("status = 'PENDING'"),
    )
    op.create_table(
        "user_invitation_scopes",
        sa.Column("invitation_id", sa.UUID(), nullable=False),
        sa.Column("team_workspace_id", sa.UUID(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["invitation_id"], ["user_invitations.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["team_workspace_id"], ["team_workspaces.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("invitation_id", "team_workspace_id"),
    )
    op.create_index(
        "ix_user_invitation_scopes_workspace",
        "user_invitation_scopes",
        ["team_workspace_id"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index(
        "ux_user_invitations_pending_email_type",
        table_name="user_invitations",
    )
    op.drop_index("ix_user_invitation_scopes_workspace", table_name="user_invitation_scopes")
    op.drop_table("user_invitation_scopes")
    op.drop_index("ix_user_invitations_expiry_status", table_name="user_invitations")
    op.drop_index("ix_user_invitations_team_status", table_name="user_invitations")
    op.drop_index("ix_user_invitations_inviter_status", table_name="user_invitations")
    op.drop_index("ix_user_invitations_email_status", table_name="user_invitations")
    op.drop_table("user_invitations")
    op.drop_index(
        "ux_registration_otp_pending_email",
        table_name="registration_otp_challenges",
    )
    op.drop_index("ix_registration_otp_expiry_status", table_name="registration_otp_challenges")
    op.drop_index("ix_registration_otp_email_status", table_name="registration_otp_challenges")
    op.drop_table("registration_otp_challenges")
