from __future__ import annotations

from datetime import datetime
from uuid import UUID

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Index, Integer, String, text
from sqlalchemy.dialects.postgresql import UUID as PostgreSQLUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.db.models.identity import User


class AuthRefreshSession(Base):
    __tablename__ = "auth_refresh_sessions"
    __table_args__ = (
        CheckConstraint(
            "expires_at > issued_at",
            name="ck_auth_refresh_sessions_expiry",
        ),
        CheckConstraint(
            "(replaced_by_session_id IS NULL AND revoked_reason IS NULL)"
            " OR (replaced_by_session_id IS NOT NULL "
            "AND revoked_reason IN ('ROTATED', 'REVOKED'))"
            " OR revoked_reason IN ('LOGOUT', 'REUSE', 'REVOKED', 'ACCOUNT_REVOKED')",
            name="ck_auth_refresh_sessions_revocation",
        ),
        Index(
            "ix_auth_refresh_sessions_user_revoked",
            "user_id",
            "revoked_at",
        ),
        Index(
            "ix_auth_refresh_sessions_family",
            "family_id",
            "revoked_at",
        ),
    )

    id: Mapped[UUID] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        primary_key=True,
    )
    user_id: Mapped[UUID] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )
    token_hash: Mapped[str] = mapped_column(
        String(64),
        nullable=False,
        unique=True,
    )
    family_id: Mapped[UUID] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        nullable=False,
    )
    issued_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("now()"),
    )
    expires_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    rotated_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    replaced_by_session_id: Mapped[UUID | None] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        ForeignKey("auth_refresh_sessions.id", ondelete="RESTRICT"),
    )
    revoked_reason: Mapped[str | None] = mapped_column(String(32))

    user: Mapped[User] = relationship("User", foreign_keys=[user_id])
    replaced_by: Mapped[AuthRefreshSession | None] = relationship(
        "AuthRefreshSession",
        remote_side="AuthRefreshSession.id",
        foreign_keys=[replaced_by_session_id],
    )


class AuthLoginAttempt(Base):
    __tablename__ = "auth_login_attempts"
    __table_args__ = (
        CheckConstraint(
            "failed_attempts >= 0",
            name="ck_auth_login_attempts_failed_nonnegative",
        ),
        Index(
            "ix_auth_login_attempts_blocked",
            "blocked_until",
        ),
    )

    identifier_hash: Mapped[str] = mapped_column(
        String(64),
        primary_key=True,
    )
    failed_attempts: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        server_default=text("0"),
    )
    first_attempt_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("now()"),
    )
    blocked_until: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("now()"),
    )


class OtpIdentifierLimit(Base):
    __tablename__ = "otp_identifier_limits"
    __table_args__ = (
        CheckConstraint(
            "identifier_type IN ('EMAIL', 'IP')",
            name="ck_otp_identifier_limits_type",
        ),
        CheckConstraint(
            "action_type IN ('REQUEST', 'VERIFY')",
            name="ck_otp_identifier_limits_action",
        ),
        CheckConstraint("request_count >= 0", name="ck_otp_identifier_limits_request"),
        CheckConstraint("verification_count >= 0", name="ck_otp_identifier_limits_verify"),
        Index(
            "ix_otp_identifier_limits_blocked",
            "identifier_type",
            "action_type",
            "blocked_until",
        ),
    )

    identifier_hash: Mapped[str] = mapped_column(String(64), primary_key=True)
    identifier_type: Mapped[str] = mapped_column(String(16), nullable=False)
    action_type: Mapped[str] = mapped_column(String(16), nullable=False)
    window_started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )
    request_count: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        server_default=text("0"),
    )
    verification_count: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        server_default=text("0"),
    )
    blocked_until: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("now()"),
    )


class OtpVerificationGrant(Base):
    __tablename__ = "otp_verification_grants"
    __table_args__ = (
        CheckConstraint(
            "purpose = 'INVITATION_ACCEPTANCE'",
            name="ck_otp_verification_grants_purpose",
        ),
        CheckConstraint(
            "expires_at > created_at",
            name="ck_otp_verification_grants_expiry",
        ),
        Index(
            "ix_otp_verification_grants_email_purpose",
            "email_normalized",
            "purpose",
            "expires_at",
        ),
    )

    id: Mapped[UUID] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        primary_key=True,
    )
    challenge_id: Mapped[UUID] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        ForeignKey("registration_otp_challenges.id", ondelete="RESTRICT"),
        nullable=False,
    )
    email_normalized: Mapped[str] = mapped_column(String(320), nullable=False)
    purpose: Mapped[str] = mapped_column(String(32), nullable=False)
    expires_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )
    used_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("now()"),
    )


class RegistrationOtpChallenge(Base):
    __tablename__ = "registration_otp_challenges"
    __table_args__ = (
        CheckConstraint(
            "purpose IN ('REGISTRATION', 'INVITATION_ACCEPTANCE')",
            name="ck_registration_otp_challenges_purpose",
        ),
        CheckConstraint(
            "status IN ('PENDING', 'VERIFIED', 'EXPIRED', 'CONSUMED', 'INVALIDATED')",
            name="ck_registration_otp_challenges_status",
        ),
        CheckConstraint(
            "failed_attempts >= 0",
            name="ck_registration_otp_challenges_failed_attempts",
        ),
        CheckConstraint(
            "expires_at > created_at",
            name="ck_registration_otp_challenges_expiry",
        ),
        CheckConstraint(
            "resend_count >= 0",
            name="ck_registration_otp_challenges_resend_count",
        ),
        Index(
            "ix_registration_otp_email_status",
            "email_normalized",
            "status",
        ),
        Index(
            "ix_registration_otp_expiry_status",
            "expires_at",
            "status",
        ),
        Index(
            "ux_registration_otp_pending_email_purpose",
            "email_normalized",
            "purpose",
            unique=True,
            postgresql_where=text("status = 'PENDING'"),
        ),
    )

    id: Mapped[UUID] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        primary_key=True,
    )
    email_normalized: Mapped[str] = mapped_column(
        String(320),
        nullable=False,
    )
    purpose: Mapped[str] = mapped_column(
        String(32),
        nullable=False,
        server_default=text("'REGISTRATION'"),
    )
    verifier_hash: Mapped[str] = mapped_column(
        String(64),
        nullable=False,
    )
    verifier_key_version: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        server_default=text("1"),
    )
    status: Mapped[str] = mapped_column(
        String(32),
        nullable=False,
        server_default=text("'PENDING'"),
    )
    failed_attempts: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        server_default=text("0"),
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
    expires_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )
    verified_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    consumed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    invalidated_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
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
