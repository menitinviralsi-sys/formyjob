"""otp security and invitation hardening

Revision ID: a1b2c3d4e5f6
Revises: 2d4f9a1c7e83
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "a1b2c3d4e5f6"
down_revision: Union[str, None] = "2d4f9a1c7e83"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "registration_otp_challenges",
        sa.Column("verifier_key_version", sa.Integer(), server_default=sa.text("1"), nullable=False),
    )
    op.drop_constraint(
        "ck_registration_otp_challenges_purpose",
        "registration_otp_challenges",
        type_="check",
    )
    op.create_check_constraint(
        "ck_registration_otp_challenges_purpose",
        "registration_otp_challenges",
        "purpose IN ('REGISTRATION', 'INVITATION_ACCEPTANCE')",
    )
    op.drop_index(
        "ux_registration_otp_pending_email",
        table_name="registration_otp_challenges",
    )
    op.create_index(
        "ux_registration_otp_pending_email_purpose",
        "registration_otp_challenges",
        ["email_normalized", "purpose"],
        unique=True,
        postgresql_where=sa.text("status = 'PENDING'"),
    )
    op.execute(
        """
        UPDATE registration_otp_challenges
        SET status = 'INVALIDATED',
            invalidated_at = now(),
            updated_at = now()
        WHERE status = 'PENDING'
          AND (purpose = 'REGISTRATION' OR verifier_key_version = 1)
        """
    )

    op.create_table(
        "otp_identifier_limits",
        sa.Column("identifier_hash", sa.String(length=64), nullable=False),
        sa.Column("identifier_type", sa.String(length=16), nullable=False),
        sa.Column("action_type", sa.String(length=16), nullable=False),
        sa.Column("window_started_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("request_count", sa.Integer(), server_default=sa.text("0"), nullable=False),
        sa.Column("verification_count", sa.Integer(), server_default=sa.text("0"), nullable=False),
        sa.Column("blocked_until", sa.DateTime(timezone=True), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.CheckConstraint(
            "identifier_type IN ('EMAIL', 'IP')",
            name="ck_otp_identifier_limits_type",
        ),
        sa.CheckConstraint(
            "action_type IN ('REQUEST', 'VERIFY')",
            name="ck_otp_identifier_limits_action",
        ),
        sa.CheckConstraint("request_count >= 0", name="ck_otp_identifier_limits_request"),
        sa.CheckConstraint("verification_count >= 0", name="ck_otp_identifier_limits_verify"),
        sa.PrimaryKeyConstraint("identifier_hash"),
    )
    op.create_index(
        "ix_otp_identifier_limits_blocked",
        "otp_identifier_limits",
        ["identifier_type", "action_type", "blocked_until"],
    )

    op.create_table(
        "otp_verification_grants",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("challenge_id", sa.UUID(), nullable=False),
        sa.Column("email_normalized", sa.String(length=320), nullable=False),
        sa.Column("purpose", sa.String(length=32), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("used_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.CheckConstraint(
            "purpose = 'INVITATION_ACCEPTANCE'",
            name="ck_otp_verification_grants_purpose",
        ),
        sa.CheckConstraint("expires_at > created_at", name="ck_otp_verification_grants_expiry"),
        sa.ForeignKeyConstraint(
            ["challenge_id"],
            ["registration_otp_challenges.id"],
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_otp_verification_grants_email_purpose",
        "otp_verification_grants",
        ["email_normalized", "purpose", "expires_at"],
    )


def downgrade() -> None:
    op.drop_index(
        "ix_otp_verification_grants_email_purpose",
        table_name="otp_verification_grants",
    )
    op.drop_table("otp_verification_grants")
    op.drop_index("ix_otp_identifier_limits_blocked", table_name="otp_identifier_limits")
    op.drop_table("otp_identifier_limits")
    op.drop_index(
        "ux_registration_otp_pending_email_purpose",
        table_name="registration_otp_challenges",
    )
    op.create_index(
        "ux_registration_otp_pending_email",
        "registration_otp_challenges",
        ["email_normalized"],
        unique=True,
        postgresql_where=sa.text("status = 'PENDING'"),
    )
    op.drop_constraint(
        "ck_registration_otp_challenges_purpose",
        "registration_otp_challenges",
        type_="check",
    )
    op.create_check_constraint(
        "ck_registration_otp_challenges_purpose",
        "registration_otp_challenges",
        "purpose = 'REGISTRATION'",
    )
    op.drop_column("registration_otp_challenges", "verifier_key_version")
