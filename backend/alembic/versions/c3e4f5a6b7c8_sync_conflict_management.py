"""persist conflict context and resolution audit metadata

Revision ID: c3e4f5a6b7c8
Revises: b2c3d4e5f6a7
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision: str = "c3e4f5a6b7c8"
down_revision: Union[str, None] = "b2c3d4e5f6a7"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "sync_conflicts",
        sa.Column("client_user_id", postgresql.UUID(as_uuid=True), nullable=True),
    )
    op.add_column(
        "sync_conflicts",
        sa.Column("workspace_id", postgresql.UUID(as_uuid=True), nullable=True),
    )
    op.add_column(
        "sync_conflicts",
        sa.Column("matter_id", postgresql.UUID(as_uuid=True), nullable=True),
    )
    op.add_column(
        "sync_conflicts",
        sa.Column(
            "conflict_type",
            sa.String(length=50),
            server_default=sa.text("'CONCURRENT_UPDATE'"),
            nullable=False,
        ),
    )
    op.add_column(
        "sync_conflicts",
        sa.Column(
            "server_snapshot",
            postgresql.JSONB(astext_type=sa.Text()),
            nullable=True,
        ),
    )
    op.add_column(
        "sync_conflicts",
        sa.Column("resolution_action", sa.String(length=32), nullable=True),
    )
    op.add_column(
        "sync_conflicts",
        sa.Column(
            "resolution_operation_id",
            postgresql.UUID(as_uuid=True),
            nullable=True,
        ),
    )
    op.add_column(
        "sync_conflicts",
        sa.Column(
            "resolution_payload",
            postgresql.JSONB(astext_type=sa.Text()),
            nullable=True,
        ),
    )

    op.execute(
        """
        UPDATE sync_conflicts AS conflict
        SET client_user_id = operation.client_user_id,
            workspace_id = operation.workspace_id,
            matter_id = CASE
                WHEN conflict.entity_type = 'matter' THEN conflict.entity_id
                WHEN conflict.entity_type = 'task' THEN task.matter_id
                WHEN conflict.entity_type = 'follow_up' THEN follow_up.matter_id
                ELSE NULL
            END,
            conflict_type = CASE
                WHEN operation.operation_type = 'DELETE' THEN 'DELETE_VS_UPDATE'
                ELSE 'CONCURRENT_UPDATE'
            END,
            server_snapshot = COALESCE(
                CASE
                    WHEN conflict.entity_type = 'matter' THEN to_jsonb(matter)
                    WHEN conflict.entity_type = 'task' THEN to_jsonb(task)
                    WHEN conflict.entity_type = 'follow_up' THEN to_jsonb(follow_up)
                    ELSE NULL
                END,
                conflict.deletion_tombstone,
                conflict.update_payload,
                '{}'::jsonb
            )
        FROM sync_operations AS operation
        LEFT JOIN matters AS matter
            ON matter.id = operation.entity_id AND operation.entity_type = 'matter'
        LEFT JOIN tasks AS task
            ON task.id = operation.entity_id AND operation.entity_type = 'task'
        LEFT JOIN follow_ups AS follow_up
            ON follow_up.id = operation.entity_id AND operation.entity_type = 'follow_up'
        WHERE conflict.operation_id = operation.operation_id
        """
    )

    op.alter_column("sync_conflicts", "client_user_id", nullable=False)
    op.alter_column("sync_conflicts", "workspace_id", nullable=False)
    op.alter_column("sync_conflicts", "matter_id", nullable=False)
    op.alter_column("sync_conflicts", "server_snapshot", nullable=False)
    op.create_foreign_key(
        "fk_sync_conflicts_client_user_id_users",
        "sync_conflicts",
        "users",
        ["client_user_id"],
        ["id"],
        ondelete="RESTRICT",
    )
    op.create_foreign_key(
        "fk_sync_conflicts_matter_id_matters",
        "sync_conflicts",
        "matters",
        ["matter_id"],
        ["id"],
        ondelete="RESTRICT",
    )
    op.create_unique_constraint(
        "uq_sync_conflicts_resolution_operation",
        "sync_conflicts",
        ["resolution_operation_id"],
    )
    op.create_check_constraint(
        "ck_sync_conflicts_resolution_action",
        "sync_conflicts",
        "resolution_action IS NULL OR resolution_action IN "
        "('ACCEPT_SERVER', 'REAPPLY_LOCAL', 'MANUAL')",
    )
    op.create_check_constraint(
        "ck_sync_conflicts_type",
        "sync_conflicts",
        "conflict_type IN ('CONCURRENT_UPDATE', 'DELETE_VS_UPDATE', "
        "'UPDATE_VS_DELETE')",
    )
    op.drop_constraint(
        "ck_sync_conflicts_resolution_complete",
        "sync_conflicts",
        type_="check",
    )
    op.create_check_constraint(
        "ck_sync_conflicts_resolution_complete",
        "sync_conflicts",
        "(resolution_status = 'RESOLVED' AND resolved_by IS NOT NULL "
        "AND resolved_at IS NOT NULL AND resolved_revision IS NOT NULL "
        "AND resolution_action IS NOT NULL "
        "AND ((resolution_action = 'ACCEPT_SERVER' "
        "AND resolution_operation_id IS NULL) OR "
        "(resolution_action IN ('REAPPLY_LOCAL', 'MANUAL') "
        "AND resolution_operation_id IS NOT NULL))) "
        "OR resolution_status <> 'RESOLVED'",
    )
    op.create_index(
        "ix_sync_conflicts_account_workspace_status",
        "sync_conflicts",
        ["client_user_id", "workspace_id", "resolution_status"],
    )


def downgrade() -> None:
    op.drop_index(
        "ix_sync_conflicts_account_workspace_status",
        table_name="sync_conflicts",
    )
    op.drop_constraint(
        "ck_sync_conflicts_resolution_complete",
        "sync_conflicts",
        type_="check",
    )
    op.create_check_constraint(
        "ck_sync_conflicts_resolution_complete",
        "sync_conflicts",
        "(resolution_status = 'RESOLVED' AND resolved_by IS NOT NULL "
        "AND resolved_at IS NOT NULL AND resolved_revision IS NOT NULL) "
        "OR resolution_status <> 'RESOLVED'",
    )
    op.drop_constraint("ck_sync_conflicts_type", "sync_conflicts", type_="check")
    op.drop_constraint(
        "ck_sync_conflicts_resolution_action",
        "sync_conflicts",
        type_="check",
    )
    op.drop_constraint(
        "uq_sync_conflicts_resolution_operation",
        "sync_conflicts",
        type_="unique",
    )
    op.drop_constraint(
        "fk_sync_conflicts_matter_id_matters",
        "sync_conflicts",
        type_="foreignkey",
    )
    op.drop_constraint(
        "fk_sync_conflicts_client_user_id_users",
        "sync_conflicts",
        type_="foreignkey",
    )
    op.drop_column("sync_conflicts", "resolution_payload")
    op.drop_column("sync_conflicts", "resolution_operation_id")
    op.drop_column("sync_conflicts", "resolution_action")
    op.drop_column("sync_conflicts", "server_snapshot")
    op.drop_column("sync_conflicts", "conflict_type")
    op.drop_column("sync_conflicts", "matter_id")
    op.drop_column("sync_conflicts", "workspace_id")
    op.drop_column("sync_conflicts", "client_user_id")
