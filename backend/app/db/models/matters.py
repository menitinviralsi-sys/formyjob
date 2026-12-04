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
    Text,
    UniqueConstraint,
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
    from app.db.models.identity import PersonalWorkspace, TeamWorkspace, User


class Matter(UUIDPrimaryKeyMixin, TimestampMixin, RevisionMixin, SoftDeleteMixin, Base):
    __tablename__ = "matters"
    __table_args__ = (
        CheckConstraint(
            "priority IN ('LOW', 'MEDIUM', 'HIGH', 'CRITICAL')",
            name="ck_matters_priority",
        ),
        CheckConstraint(
            "status IN ('DRAFT', 'OPEN', 'IN_PROGRESS', 'COMPLETED', 'REOPENED', 'CANCELLED')",
            name="ck_matters_status",
        ),
        CheckConstraint("char_length(title) > 0", name="ck_matters_title_nonempty"),
        CheckConstraint(
            "(personal_workspace_id IS NOT NULL AND team_workspace_id IS NULL) OR "
            "(personal_workspace_id IS NULL AND team_workspace_id IS NOT NULL)",
            name="ck_matters_workspace_xor",
        ),
        CheckConstraint("revision >= 1", name="ck_matters_revision_positive"),
        Index(
            "ix_matters_personal_status_due",
            "personal_workspace_id",
            "status",
            "due_at",
        ),
        Index("ix_matters_team_status_due", "team_workspace_id", "status", "due_at"),
        Index("ix_matters_owner_status_due", "owner_user_id", "status", "due_at"),
        Index("ix_matters_created_at", "created_at"),
        Index("ix_matters_deleted_team_workspace", "deleted_at", "team_workspace_id"),
        Index(
            "ix_matters_deleted_personal_workspace",
            "deleted_at",
            "personal_workspace_id",
        ),
    )

    owner_user_id: Mapped[UUID] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )
    creator_user_id: Mapped[UUID] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )
    personal_workspace_id: Mapped[UUID | None] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        ForeignKey("personal_workspaces.id", ondelete="RESTRICT"),
    )
    team_workspace_id: Mapped[UUID | None] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        ForeignKey("team_workspaces.id", ondelete="RESTRICT"),
    )
    category: Mapped[str] = mapped_column(String(64), nullable=False)
    priority: Mapped[str] = mapped_column(
        String(32),
        nullable=False,
        server_default=text("'MEDIUM'"),
    )
    status: Mapped[str] = mapped_column(
        String(32),
        nullable=False,
        server_default=text("'DRAFT'"),
    )
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    due_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    owner: Mapped[User] = relationship(
        "User",
        back_populates="matters_owned",
        foreign_keys=[owner_user_id],
    )
    creator: Mapped[User] = relationship(
        "User",
        foreign_keys=[creator_user_id],
    )
    personal_workspace: Mapped[PersonalWorkspace | None] = relationship(
        "PersonalWorkspace",
        back_populates="matters",
        foreign_keys=[personal_workspace_id],
    )
    team_workspace: Mapped[TeamWorkspace | None] = relationship(
        "TeamWorkspace",
        back_populates="matters",
        foreign_keys=[team_workspace_id],
    )
    collaborators: Mapped[list[MatterCollaborator]] = relationship(
        "MatterCollaborator",
        back_populates="matter",
        passive_deletes="all",
    )
    tasks: Mapped[list[Task]] = relationship(
        "Task",
        back_populates="matter",
        passive_deletes="all",
    )
    follow_ups: Mapped[list[FollowUp]] = relationship(
        "FollowUp",
        back_populates="matter",
        foreign_keys="FollowUp.matter_id",
        passive_deletes="all",
    )


class MatterCollaborator(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "matter_collaborators"
    __table_args__ = (
        CheckConstraint(
            "access_role IN ('OWNER', 'EDITOR', 'VIEWER')",
            name="ck_matter_collaborators_access_role",
        ),
        CheckConstraint(
            "status IN ('ACTIVE', 'SUSPENDED', 'REVOKED')",
            name="ck_matter_collaborators_status",
        ),
        Index(
            "ux_matter_collaborators_active",
            "matter_id",
            "user_id",
            unique=True,
            postgresql_where=text("status = 'ACTIVE'"),
        ),
        Index(
            "ix_matter_collaborators_matter_status_role",
            "matter_id",
            "status",
            "access_role",
        ),
        Index("ix_matter_collaborators_user_status", "user_id", "status"),
    )

    matter_id: Mapped[UUID] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        ForeignKey("matters.id", ondelete="RESTRICT"),
        nullable=False,
    )
    user_id: Mapped[UUID] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )
    access_role: Mapped[str] = mapped_column(
        String(32),
        nullable=False,
        server_default=text("'VIEWER'"),
    )
    status: Mapped[str] = mapped_column(
        String(32),
        nullable=False,
        server_default=text("'ACTIVE'"),
    )
    granted_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("now()"),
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

    matter: Mapped[Matter] = relationship("Matter", back_populates="collaborators")
    user: Mapped[User] = relationship("User", foreign_keys=[user_id])
    grantor: Mapped[User] = relationship("User", foreign_keys=[granted_by])


class Task(UUIDPrimaryKeyMixin, TimestampMixin, RevisionMixin, SoftDeleteMixin, Base):
    __tablename__ = "tasks"
    __table_args__ = (
        CheckConstraint(
            "status IN ('OPEN', 'IN_PROGRESS', 'COMPLETED', 'CANCELLED')",
            name="ck_tasks_status",
        ),
        CheckConstraint("char_length(title) > 0", name="ck_tasks_title_nonempty"),
        CheckConstraint(
            "sequence_number IS NULL OR sequence_number >= 0",
            name="ck_tasks_sequence_number",
        ),
        CheckConstraint("revision >= 1", name="ck_tasks_revision_positive"),
        UniqueConstraint("id", "matter_id", name="uq_tasks_id_matter"),
        Index("ix_tasks_matter_status_sequence", "matter_id", "status", "sequence_number"),
        Index(
            "ix_tasks_assignee_status_due",
            "assignee_user_id",
            "status",
            "due_at",
        ),
        Index("ix_tasks_due_status", "due_at", "status"),
    )

    matter_id: Mapped[UUID] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        ForeignKey("matters.id", ondelete="RESTRICT"),
        nullable=False,
    )
    assignee_user_id: Mapped[UUID | None] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        ForeignKey("users.id", ondelete="RESTRICT"),
    )
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    status: Mapped[str] = mapped_column(
        String(32),
        nullable=False,
        server_default=text("'OPEN'"),
    )
    sequence_number: Mapped[int | None] = mapped_column(Integer)
    due_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    matter: Mapped[Matter] = relationship("Matter", back_populates="tasks")
    assignee: Mapped[User | None] = relationship("User", foreign_keys=[assignee_user_id])
    follow_ups: Mapped[list[FollowUp]] = relationship(
        "FollowUp",
        back_populates="task",
        foreign_keys="FollowUp.task_id",
        passive_deletes="all",
    )


class FollowUp(UUIDPrimaryKeyMixin, TimestampMixin, RevisionMixin, SoftDeleteMixin, Base):
    __tablename__ = "follow_ups"
    __table_args__ = (
        CheckConstraint(
            "status IN ('PENDING', 'COMPLETED', 'POSTPONED', 'CANCELLED')",
            name="ck_follow_ups_status",
        ),
        CheckConstraint("revision >= 1", name="ck_follow_ups_revision_positive"),
        ForeignKeyConstraint(
            ["task_id", "matter_id"],
            ["tasks.id", "tasks.matter_id"],
            name="fk_follow_ups_task_same_matter",
            ondelete="RESTRICT",
        ),
        Index("ix_follow_ups_matter_status_due", "matter_id", "status", "due_at"),
        Index(
            "ix_follow_ups_owner_status_due",
            "owner_user_id",
            "status",
            "due_at",
        ),
        Index("ix_follow_ups_task_status", "task_id", "status"),
        Index("ix_follow_ups_due_status", "due_at", "status"),
    )

    matter_id: Mapped[UUID] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        ForeignKey("matters.id", ondelete="RESTRICT"),
        nullable=False,
    )
    task_id: Mapped[UUID | None] = mapped_column(PostgreSQLUUID(as_uuid=True))
    owner_user_id: Mapped[UUID] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )
    note: Mapped[str | None] = mapped_column(Text)
    status: Mapped[str] = mapped_column(
        String(32),
        nullable=False,
        server_default=text("'PENDING'"),
    )
    due_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    previous_due_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    matter: Mapped[Matter] = relationship(
        "Matter",
        back_populates="follow_ups",
        foreign_keys=[matter_id],
    )
    task: Mapped[Task | None] = relationship(
        "Task",
        back_populates="follow_ups",
        foreign_keys=[task_id],
    )
    owner: Mapped[User] = relationship("User", foreign_keys=[owner_user_id])
