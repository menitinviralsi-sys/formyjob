"""four level organization hierarchy

Revision ID: b2c3d4e5f6a7
Revises: a1b2c3d4e5f6
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "b2c3d4e5f6a7"
down_revision: Union[str, None] = "a1b2c3d4e5f6"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "workspace_members",
        sa.Column("organization_position", sa.String(length=32), nullable=True),
    )
    op.add_column(
        "workspace_members",
        sa.Column("reports_to_user_id", sa.UUID(), nullable=True),
    )
    op.create_foreign_key(
        "fk_workspace_members_reports_to",
        "workspace_members",
        "users",
        ["reports_to_user_id"],
        ["id"],
        ondelete="RESTRICT",
    )
    op.create_check_constraint(
        "ck_workspace_members_org_position",
        "workspace_members",
        "organization_position IS NULL OR organization_position IN "
        "('OWNER', 'MANAGER', 'SPV', 'STAFF', 'LEGACY')",
    )
    op.create_check_constraint(
        "ck_workspace_members_reporting",
        "workspace_members",
        "(organization_position = 'OWNER' AND reports_to_user_id IS NULL) "
        "OR (organization_position IN ('MANAGER', 'SPV', 'STAFF') "
        "AND reports_to_user_id IS NOT NULL) "
        "OR (organization_position IS NULL OR organization_position = 'LEGACY')",
    )
    op.create_index(
        "ix_workspace_members_workspace_position",
        "workspace_members",
        ["workspace_id", "organization_position", "status"],
        unique=False,
    )
    op.create_index(
        "ix_workspace_members_reports_to",
        "workspace_members",
        ["workspace_id", "reports_to_user_id", "status"],
        unique=False,
    )

    op.execute(
        """
        UPDATE workspace_members wm
        SET organization_position = 'OWNER'
        FROM team_workspaces tw
        WHERE tw.id = wm.workspace_id
          AND tw.owner_user_id = wm.user_id
          AND wm.workspace_role = 'OWNER'
          AND wm.status = 'ACTIVE'
        """
    )
    op.execute(
        """
        UPDATE workspace_members
        SET organization_position = 'LEGACY'
        WHERE organization_position IS NULL
        """
    )

    op.add_column(
        "user_invitations",
        sa.Column("inviter_organization_position", sa.String(length=32), nullable=True),
    )
    op.add_column(
        "user_invitations",
        sa.Column("target_organization_position", sa.String(length=32), nullable=True),
    )
    op.add_column(
        "user_invitations",
        sa.Column("supervisor_user_id", sa.UUID(), nullable=True),
    )
    op.create_foreign_key(
        "fk_user_invitations_supervisor",
        "user_invitations",
        "users",
        ["supervisor_user_id"],
        ["id"],
        ondelete="RESTRICT",
    )
    op.create_check_constraint(
        "ck_user_invitations_org_positions",
        "user_invitations",
        "target_organization_position IS NULL OR "
        "target_organization_position IN ('MANAGER', 'SPV', 'STAFF', 'LEGACY')",
    )
    op.create_check_constraint(
        "ck_user_invitations_supervisor",
        "user_invitations",
        "(target_organization_position IS NULL) "
        "OR (target_organization_position IN ('MANAGER', 'SPV', 'STAFF') "
        "AND supervisor_user_id IS NOT NULL)",
    )

    op.execute(
        """
        UPDATE user_invitations
        SET target_organization_position = CASE
                WHEN invitation_type = 'SPV' THEN 'SPV'
                WHEN invitation_type = 'STAFF' THEN 'STAFF'
                ELSE NULL
            END,
            inviter_organization_position =
                CASE WHEN invitation_type = 'SPV' THEN 'OWNER'
                     WHEN invitation_type = 'STAFF' THEN 'SPV'
                     ELSE NULL END,
            supervisor_user_id = invited_by_user_id
        """
    )
    op.execute(
        """
        UPDATE user_invitations
        SET global_role = 'MEMBER',
            workspace_role = CASE
                WHEN invitation_type = 'SPV' THEN 'ADMIN'
                ELSE 'MEMBER'
            END
        WHERE invitation_type IN ('SPV', 'STAFF')
        """
    )

    op.drop_constraint(
        "ck_user_invitations_role_contract",
        "user_invitations",
        type_="check",
    )
    op.drop_constraint(
        "ck_user_invitations_workspace_role",
        "user_invitations",
        type_="check",
    )
    op.create_check_constraint(
        "ck_user_invitations_role_contract",
        "user_invitations",
        "(invitation_type = 'MANAGER' "
        "AND global_role IN ('MEMBER', 'PERSONAL') "
        "AND workspace_role = 'ADMIN') "
        "OR (invitation_type = 'SPV' "
        "AND global_role IN ('MEMBER', 'PERSONAL') "
        "AND workspace_role = 'ADMIN') "
        "OR (invitation_type = 'STAFF' "
        "AND global_role IN ('MEMBER', 'PERSONAL') "
        "AND workspace_role = 'MEMBER')",
    )
    op.create_check_constraint(
        "ck_user_invitations_workspace_role",
        "user_invitations",
        "workspace_role IN ('ADMIN', 'MEMBER')",
    )

    op.drop_constraint(
        "ck_user_invitations_type",
        "user_invitations",
        type_="check",
    )
    op.create_check_constraint(
        "ck_user_invitations_type",
        "user_invitations",
        "invitation_type IN ('MANAGER', 'SPV', 'STAFF')",
    )
    op.create_index(
        "ix_user_invitations_target_position",
        "user_invitations",
        ["team_workspace_id", "target_organization_position", "status"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index(
        "ix_user_invitations_target_position",
        table_name="user_invitations",
    )
    op.drop_constraint(
        "ck_user_invitations_role_contract",
        "user_invitations",
        type_="check",
    )
    op.drop_constraint(
        "ck_user_invitations_workspace_role",
        "user_invitations",
        type_="check",
    )
    op.execute(
        """
        UPDATE user_invitations
        SET invitation_type = 'SPV',
            global_role = 'ADMIN',
            workspace_role = 'MEMBER'
        WHERE invitation_type IN ('MANAGER', 'SPV')
        """
    )
    op.create_check_constraint(
        "ck_user_invitations_role_contract",
        "user_invitations",
        "(invitation_type = 'SPV' AND global_role = 'ADMIN' "
        "AND workspace_role = 'MEMBER') "
        "OR (invitation_type = 'STAFF' "
        "AND global_role IN ('MEMBER', 'PERSONAL') "
        "AND workspace_role = 'MEMBER')",
    )
    op.create_check_constraint(
        "ck_user_invitations_workspace_role",
        "user_invitations",
        "workspace_role = 'MEMBER'",
    )
    op.execute(
        """
        UPDATE user_invitations
        SET global_role = CASE WHEN invitation_type = 'SPV' THEN 'ADMIN'
                               ELSE global_role END,
            workspace_role = 'MEMBER'
        WHERE invitation_type IN ('SPV', 'STAFF')
        """
    )
    op.drop_constraint(
        "ck_user_invitations_type",
        "user_invitations",
        type_="check",
    )
    op.create_check_constraint(
        "ck_user_invitations_type",
        "user_invitations",
        "invitation_type IN ('SPV', 'STAFF')",
    )
    op.drop_constraint(
        "ck_user_invitations_supervisor",
        "user_invitations",
        type_="check",
    )
    op.drop_constraint(
        "ck_user_invitations_org_positions",
        "user_invitations",
        type_="check",
    )
    op.drop_constraint(
        "fk_user_invitations_supervisor",
        "user_invitations",
        type_="foreignkey",
    )
    op.drop_column("user_invitations", "supervisor_user_id")
    op.drop_column("user_invitations", "target_organization_position")
    op.drop_column("user_invitations", "inviter_organization_position")

    op.drop_index(
        "ix_workspace_members_reports_to",
        table_name="workspace_members",
    )
    op.drop_index(
        "ix_workspace_members_workspace_position",
        table_name="workspace_members",
    )
    op.drop_constraint(
        "ck_workspace_members_reporting",
        "workspace_members",
        type_="check",
    )
    op.drop_constraint(
        "ck_workspace_members_org_position",
        "workspace_members",
        type_="check",
    )
    op.drop_constraint(
        "fk_workspace_members_reports_to",
        "workspace_members",
        type_="foreignkey",
    )
    op.drop_column("workspace_members", "reports_to_user_id")
    op.drop_column("workspace_members", "organization_position")
