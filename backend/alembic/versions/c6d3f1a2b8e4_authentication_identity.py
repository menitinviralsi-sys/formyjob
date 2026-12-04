"""add authentication identity persistence

Revision ID: c6d3f1a2b8e4
Revises: b91f65c8d204
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op


revision: str = "c6d3f1a2b8e4"
down_revision: Union[str, None] = "b91f65c8d204"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "users",
        sa.Column("password_hash", sa.String(length=255), nullable=True),
    )

    op.create_table(
        "auth_refresh_sessions",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("user_id", sa.UUID(), nullable=False),
        sa.Column("token_hash", sa.String(length=64), nullable=False),
        sa.Column("family_id", sa.UUID(), nullable=False),
        sa.Column("issued_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("revoked_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("rotated_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("replaced_by_session_id", sa.UUID(), nullable=True),
        sa.Column("revoked_reason", sa.String(length=32), nullable=True),
        sa.CheckConstraint(
            "expires_at > issued_at",
            name="ck_auth_refresh_sessions_expiry",
        ),
        sa.CheckConstraint(
            "(replaced_by_session_id IS NULL AND revoked_reason IS NULL)"
            " OR (replaced_by_session_id IS NOT NULL "
            "AND revoked_reason IN ('ROTATED', 'REVOKED'))"
            " OR revoked_reason IN ('LOGOUT', 'REUSE', 'REVOKED', 'ACCOUNT_REVOKED')",
            name="ck_auth_refresh_sessions_revocation",
        ),
        sa.ForeignKeyConstraint(["replaced_by_session_id"], ["auth_refresh_sessions.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("token_hash", name="uq_auth_refresh_sessions_token_hash"),
    )
    op.create_index(
        "ix_auth_refresh_sessions_user_revoked",
        "auth_refresh_sessions",
        ["user_id", "revoked_at"],
        unique=False,
    )
    op.create_index(
        "ix_auth_refresh_sessions_family",
        "auth_refresh_sessions",
        ["family_id", "revoked_at"],
        unique=False,
    )

    op.create_table(
        "auth_login_attempts",
        sa.Column("identifier_hash", sa.String(length=64), nullable=False),
        sa.Column("failed_attempts", sa.Integer(), server_default=sa.text("0"), nullable=False),
        sa.Column("first_attempt_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("blocked_until", sa.DateTime(timezone=True), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.CheckConstraint(
            "failed_attempts >= 0",
            name="ck_auth_login_attempts_failed_nonnegative",
        ),
        sa.PrimaryKeyConstraint("identifier_hash"),
    )
    op.create_index(
        "ix_auth_login_attempts_blocked",
        "auth_login_attempts",
        ["blocked_until"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index("ix_auth_login_attempts_blocked", table_name="auth_login_attempts")
    op.drop_table("auth_login_attempts")
    op.drop_index("ix_auth_refresh_sessions_family", table_name="auth_refresh_sessions")
    op.drop_index("ix_auth_refresh_sessions_user_revoked", table_name="auth_refresh_sessions")
    op.drop_table("auth_refresh_sessions")
    op.drop_column("users", "password_hash")
