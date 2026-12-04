from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy import DateTime, ForeignKey, Index, String, desc, func
from sqlalchemy.dialects.postgresql import JSONB, UUID as PostgreSQLUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.db.models.mixins import UUIDPrimaryKeyMixin

if TYPE_CHECKING:
    from app.db.models.identity import User


class ActivityLog(UUIDPrimaryKeyMixin, Base):
    __tablename__ = "activity_logs"
    __table_args__ = (
        Index(
            "ix_activity_logs_workspace_occurred",
            "workspace_id",
            desc("occurred_at"),
        ),
        Index(
            "ix_activity_logs_actor_occurred",
            "actor_user_id",
            desc("occurred_at"),
        ),
        Index(
            "ix_activity_logs_target_occurred",
            "target_entity_type",
            "target_entity_id",
            desc("occurred_at"),
        ),
        Index("ix_activity_logs_correlation", "correlation_id"),
    )

    actor_user_id: Mapped[UUID] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )
    workspace_id: Mapped[UUID | None] = mapped_column(PostgreSQLUUID(as_uuid=True))
    target_entity_type: Mapped[str] = mapped_column(String(100), nullable=False)
    target_entity_id: Mapped[UUID] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        nullable=False,
    )
    action_type: Mapped[str] = mapped_column(String(100), nullable=False)
    previous_state: Mapped[dict[str, object] | None] = mapped_column(JSONB)
    resulting_state: Mapped[dict[str, object] | None] = mapped_column(JSONB)
    metadata_json: Mapped[dict[str, object] | None] = mapped_column("metadata", JSONB)
    source: Mapped[str] = mapped_column(
        String(32),
        nullable=False,
        server_default="API",
    )
    correlation_id: Mapped[UUID | None] = mapped_column(PostgreSQLUUID(as_uuid=True))
    occurred_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    actor: Mapped[User] = relationship("User", foreign_keys=[actor_user_id])
