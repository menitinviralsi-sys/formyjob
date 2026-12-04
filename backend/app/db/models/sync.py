from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    Index,
    Integer,
    String,
    UniqueConstraint,
    desc,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID as PostgreSQLUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.db.models.identity import User


class SyncOperation(Base):
    __tablename__ = "sync_operations"
    __table_args__ = (
        UniqueConstraint(
            "operation_id",
            "client_user_id",
            name="uq_sync_operations_operation_client",
        ),
        CheckConstraint(
            "operation_type IN ('CREATE', 'UPDATE', 'DELETE', 'RESTORE')",
            name="ck_sync_operations_operation_type",
        ),
        CheckConstraint(
            "status IN ('PENDING', 'PROCESSING', 'ACKNOWLEDGED', "
            "'CONFLICTED', 'FAILED', 'BLOCKED')",
            name="ck_sync_operations_status",
        ),
        CheckConstraint(
            "base_revision IS NULL OR base_revision >= 1",
            name="ck_sync_operations_base_revision",
        ),
        CheckConstraint(
            "result_revision IS NULL OR result_revision >= 1",
            name="ck_sync_operations_result_revision",
        ),
        CheckConstraint("attempt_count >= 0", name="ck_sync_operations_attempt_count"),
        CheckConstraint(
            "retry_of_operation_id IS NULL OR retry_of_operation_id <> operation_id",
            name="ck_sync_operations_retry_not_self",
        ),
        CheckConstraint(
            "(status = 'ACKNOWLEDGED' AND acknowledged_at IS NOT NULL "
            "AND result_revision IS NOT NULL) OR status <> 'ACKNOWLEDGED'",
            name="ck_sync_operations_acknowledgement",
        ),
        CheckConstraint(
            "(status = 'BLOCKED' AND blocked_reason_code IS NOT NULL "
            "AND blocked_description IS NOT NULL AND blocked_at IS NOT NULL) "
            "OR status <> 'BLOCKED'",
            name="ck_sync_operations_blocked_details",
        ),
        Index(
            "ix_sync_operations_client_status_attempted",
            "client_user_id",
            "status",
            "attempted_at",
        ),
        Index("ix_sync_operations_workspace_status", "workspace_id", "status"),
        Index(
            "ix_sync_operations_entity_result",
            "entity_type",
            "entity_id",
            "result_revision",
        ),
        Index("ix_sync_operations_retry_of", "retry_of_operation_id"),
        Index("ix_sync_operations_status_next_attempt", "status", "next_attempt_at"),
        Index("ix_sync_operations_status_claimed", "status", "claimed_at"),
    )

    operation_id: Mapped[UUID] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        primary_key=True,
    )
    retry_of_operation_id: Mapped[UUID | None] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        ForeignKey("sync_operations.operation_id", ondelete="RESTRICT"),
    )
    client_user_id: Mapped[UUID] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )
    workspace_id: Mapped[UUID] = mapped_column(PostgreSQLUUID(as_uuid=True), nullable=False)
    entity_type: Mapped[str] = mapped_column(String(100), nullable=False)
    entity_id: Mapped[UUID] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        nullable=False,
    )
    operation_type: Mapped[str] = mapped_column(String(30), nullable=False)
    status: Mapped[str] = mapped_column(
        String(32),
        nullable=False,
        server_default=text("'PENDING'"),
    )
    base_revision: Mapped[int | None] = mapped_column(BigInteger)
    result_revision: Mapped[int | None] = mapped_column(BigInteger)
    request_hash: Mapped[str | None] = mapped_column(String(64))
    attempted_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    acknowledged_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    error_code: Mapped[str | None] = mapped_column(String(100))
    attempt_count: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        server_default=text("0"),
    )
    claimed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    claimed_by: Mapped[str | None] = mapped_column(String(100))
    next_attempt_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    blocked_reason_code: Mapped[str | None] = mapped_column(String(100))
    blocked_description: Mapped[str | None] = mapped_column(String(500))
    blocked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    client_user: Mapped[User] = relationship("User", foreign_keys=[client_user_id])
    retry_of: Mapped[SyncOperation | None] = relationship(
        "SyncOperation",
        back_populates="retries",
        remote_side=[operation_id],
        foreign_keys=[retry_of_operation_id],
    )
    retries: Mapped[list[SyncOperation]] = relationship(
        "SyncOperation",
        back_populates="retry_of",
        foreign_keys=[retry_of_operation_id],
        passive_deletes="all",
    )
    conflict: Mapped[SyncConflict | None] = relationship(
        "SyncConflict",
        back_populates="operation",
        uselist=False,
        foreign_keys="SyncConflict.operation_id",
        passive_deletes="all",
    )
    idempotency_record: Mapped[IdempotencyRecord | None] = relationship(
        "IdempotencyRecord",
        back_populates="operation",
        uselist=False,
        foreign_keys="IdempotencyRecord.operation_id",
        passive_deletes="all",
    )
    revisions: Mapped[list[EntityRevision]] = relationship(
        "EntityRevision",
        back_populates="operation",
        passive_deletes="all",
    )


class SyncConflict(Base):
    __tablename__ = "sync_conflicts"
    __table_args__ = (
        UniqueConstraint("operation_id", name="uq_sync_conflicts_operation"),
        UniqueConstraint(
            "resolution_operation_id",
            name="uq_sync_conflicts_resolution_operation",
        ),
        CheckConstraint(
            "base_revision >= 1",
            name="ck_sync_conflicts_base_revision",
        ),
        CheckConstraint(
            "server_revision >= 1",
            name="ck_sync_conflicts_server_revision",
        ),
        CheckConstraint(
            "resolution_status IN ('PENDING', 'PROCESSING', 'RESOLVED', 'REJECTED')",
            name="ck_sync_conflicts_resolution_status",
        ),
        CheckConstraint(
            "resolved_revision IS NULL OR resolved_revision >= 1",
            name="ck_sync_conflicts_resolved_revision",
        ),
        CheckConstraint(
            "(resolution_status = 'RESOLVED' AND resolved_by IS NOT NULL "
            "AND resolved_at IS NOT NULL AND resolved_revision IS NOT NULL "
            "AND resolution_action IS NOT NULL "
            "AND ((resolution_action = 'ACCEPT_SERVER' "
            "AND resolution_operation_id IS NULL) OR "
            "(resolution_action IN ('REAPPLY_LOCAL', 'MANUAL') "
            "AND resolution_operation_id IS NOT NULL))) "
            "OR resolution_status <> 'RESOLVED'",
            name="ck_sync_conflicts_resolution_complete",
        ),
        CheckConstraint(
            "resolution_action IS NULL OR resolution_action IN "
            "('ACCEPT_SERVER', 'REAPPLY_LOCAL', 'MANUAL')",
            name="ck_sync_conflicts_resolution_action",
        ),
        CheckConstraint(
            "conflict_type IN ('CONCURRENT_UPDATE', 'DELETE_VS_UPDATE', "
            "'UPDATE_VS_DELETE')",
            name="ck_sync_conflicts_type",
        ),
        Index(
            "ix_sync_conflicts_entity_resolution",
            "entity_type",
            "entity_id",
            "resolution_status",
        ),
        Index(
            "ix_sync_conflicts_account_workspace_status",
            "client_user_id",
            "workspace_id",
            "resolution_status",
        ),
        Index("ix_sync_conflicts_resolved_at", "resolved_at"),
        Index("ix_sync_conflicts_correlation", "correlation_id"),
    )

    id: Mapped[UUID] = mapped_column(PostgreSQLUUID(as_uuid=True), primary_key=True)
    operation_id: Mapped[UUID] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        ForeignKey("sync_operations.operation_id", ondelete="RESTRICT"),
        nullable=False,
    )
    client_user_id: Mapped[UUID] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )
    workspace_id: Mapped[UUID] = mapped_column(PostgreSQLUUID(as_uuid=True), nullable=False)
    matter_id: Mapped[UUID] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        ForeignKey("matters.id", ondelete="RESTRICT"),
        nullable=False,
    )
    entity_type: Mapped[str] = mapped_column(String(100), nullable=False)
    entity_id: Mapped[UUID] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        nullable=False,
    )
    conflict_type: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        server_default=text("'CONCURRENT_UPDATE'"),
    )
    base_revision: Mapped[int] = mapped_column(BigInteger, nullable=False)
    server_revision: Mapped[int] = mapped_column(BigInteger, nullable=False)
    deletion_tombstone: Mapped[dict[str, object] | None] = mapped_column(JSONB)
    update_payload: Mapped[dict[str, object] | None] = mapped_column(JSONB)
    server_snapshot: Mapped[dict[str, object]] = mapped_column(JSONB, nullable=False)
    resolution_status: Mapped[str] = mapped_column(
        String(32),
        nullable=False,
        server_default=text("'PENDING'"),
    )
    resolution_action: Mapped[str | None] = mapped_column(String(32))
    resolution_operation_id: Mapped[UUID | None] = mapped_column(PostgreSQLUUID(as_uuid=True))
    resolution_payload: Mapped[dict[str, object] | None] = mapped_column(JSONB)
    resolved_by: Mapped[UUID | None] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        ForeignKey("users.id", ondelete="RESTRICT"),
    )
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    resolved_revision: Mapped[int | None] = mapped_column(BigInteger)
    correlation_id: Mapped[UUID | None] = mapped_column(PostgreSQLUUID(as_uuid=True))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    operation: Mapped[SyncOperation] = relationship(
        "SyncOperation",
        back_populates="conflict",
        foreign_keys=[operation_id],
    )
    resolver: Mapped[User | None] = relationship("User", foreign_keys=[resolved_by])


class IdempotencyRecord(Base):
    __tablename__ = "idempotency_records"
    __table_args__ = (
        UniqueConstraint(
            "client_user_id",
            "operation_id",
            name="uq_idempotency_records_client_operation",
        ),
        ForeignKeyConstraint(
            ["operation_id", "client_user_id"],
            ["sync_operations.operation_id", "sync_operations.client_user_id"],
            name="fk_idempotency_records_operation_client",
            ondelete="RESTRICT",
        ),
        CheckConstraint(
            "result_status IN ('APPLIED', 'ACKNOWLEDGED', 'CONFLICTED', 'BLOCKED')",
            name="ck_idempotency_records_result_status",
        ),
        Index("ix_idempotency_records_target_entity", "target_entity_id"),
        Index("ix_idempotency_records_expires_at", "expires_at"),
    )

    operation_id: Mapped[UUID] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        primary_key=True,
    )
    client_user_id: Mapped[UUID] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )
    target_entity_id: Mapped[UUID] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        nullable=False,
    )
    request_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    result_status: Mapped[str] = mapped_column(String(32), nullable=False)
    result_payload_hash: Mapped[str | None] = mapped_column(String(64))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    operation: Mapped[SyncOperation] = relationship(
        "SyncOperation",
        back_populates="idempotency_record",
        foreign_keys=[operation_id],
    )
    client_user: Mapped[User] = relationship("User", foreign_keys=[client_user_id])


class EntityRevision(Base):
    __tablename__ = "entity_revisions"
    __table_args__ = (
        CheckConstraint("revision >= 1", name="ck_entity_revisions_revision_positive"),
        UniqueConstraint(
            "operation_id",
            "entity_type",
            "entity_id",
            name="uq_entity_revisions_operation_entity",
        ),
        Index(
            "ix_entity_revisions_entity_revision_desc",
            "entity_type",
            "entity_id",
            desc("revision"),
        ),
    )

    entity_type: Mapped[str] = mapped_column(String(100), primary_key=True)
    entity_id: Mapped[UUID] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        primary_key=True,
    )
    revision: Mapped[int] = mapped_column(BigInteger, primary_key=True, nullable=False)
    operation_id: Mapped[UUID] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        ForeignKey("sync_operations.operation_id", ondelete="RESTRICT"),
        nullable=False,
    )
    actor_user_id: Mapped[UUID] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )
    action_type: Mapped[str] = mapped_column(String(100), nullable=False)
    payload_snapshot: Mapped[dict[str, object] | None] = mapped_column(JSONB)
    changed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    operation: Mapped[SyncOperation] = relationship(
        "SyncOperation",
        back_populates="revisions",
    )
    actor: Mapped[User] = relationship("User", foreign_keys=[actor_user_id])
