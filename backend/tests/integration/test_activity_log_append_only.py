from __future__ import annotations

from uuid import UUID, uuid4

import pytest
from sqlalchemy import delete, func, insert, select, text, update
from sqlalchemy.engine import Engine
from sqlalchemy.exc import DBAPIError
from sqlalchemy.orm import Session, sessionmaker

from app.db.models.audit import ActivityLog
from app.db.models.identity import TeamWorkspace, User, WorkspaceMember
from app.services.team_workspace_ownership import (
    change_workspace_membership_status,
    create_team_workspace,
    transfer_team_workspace_ownership,
)

APPEND_ONLY_MIGRATION_REVISION = "c3e4f5a6b7c8"
APPEND_ONLY_ERROR = "TUNTAS_ACTIVITY_LOG_APPEND_ONLY"


@pytest.fixture
def audit_session_factory(
    model_test_engine: Engine,
    model_test_schema: None,
) -> sessionmaker[Session]:
    return sessionmaker(
        bind=model_test_engine,
        class_=Session,
        autoflush=False,
        expire_on_commit=False,
    )


def _insert_user(session_factory: sessionmaker[Session]) -> UUID:
    user_id = uuid4()
    with session_factory.begin() as session:
        session.add(
            User(
                id=user_id,
                email=f"{user_id}@activity-log.test",
                global_role="MEMBER",
            )
        )
    return user_id


def _event_values(actor_user_id: UUID, action_type: str = "APPEND_ONLY_TEST") -> dict[str, object]:
    return {
        "id": uuid4(),
        "actor_user_id": actor_user_id,
        "target_entity_type": "test",
        "target_entity_id": uuid4(),
        "action_type": action_type,
    }


def _insert_event(engine: Engine, actor_user_id: UUID, action_type: str) -> UUID:
    values = _event_values(actor_user_id, action_type)
    with engine.begin() as connection:
        connection.execute(insert(ActivityLog.__table__).values(**values))
    return values["id"]


def _assert_mutation_rejected(engine: Engine, statement) -> None:
    with engine.connect() as connection:
        transaction = connection.begin()
        try:
            with pytest.raises(DBAPIError) as raised:
                connection.execute(statement)
            assert raised.value.orig.sqlstate == "55000"
            assert raised.value.orig.diag.message_primary == APPEND_ONLY_ERROR
        finally:
            if transaction.is_active:
                transaction.rollback()


def test_append_only_migration_and_triggers_are_installed(
    model_test_engine: Engine,
    model_test_schema: None,
):
    with model_test_engine.connect() as connection:
        assert connection.scalar(text("SELECT version_num FROM alembic_version")) == (
            APPEND_ONLY_MIGRATION_REVISION
        )
        definitions = dict(
            connection.execute(
                text(
                    """
                    SELECT t.tgname, pg_get_triggerdef(t.oid)
                    FROM pg_trigger AS t
                    JOIN pg_class AS r ON r.oid = t.tgrelid
                    JOIN pg_namespace AS n ON n.oid = r.relnamespace
                    WHERE n.nspname = 'public'
                      AND r.relname = 'activity_logs'
                      AND NOT t.tgisinternal
                      AND t.tgname IN (
                          'trg_activity_logs_reject_update_delete',
                          'trg_activity_logs_reject_truncate'
                      )
                    """
                )
            ).all()
        )
        function_exists = connection.scalar(
            text(
                """
                SELECT to_regprocedure('public.reject_activity_log_mutation()') IS NOT NULL
                """
            )
        )

    assert set(definitions) == {
        "trg_activity_logs_reject_update_delete",
        "trg_activity_logs_reject_truncate",
    }
    assert "BEFORE DELETE OR UPDATE" in definitions["trg_activity_logs_reject_update_delete"]
    assert "BEFORE TRUNCATE" in definitions["trg_activity_logs_reject_truncate"]
    assert function_exists is True


def test_valid_activity_log_insert_succeeds(
    model_test_engine: Engine,
    audit_session_factory: sessionmaker[Session],
):
    actor_user_id = _insert_user(audit_session_factory)
    event_id = _insert_event(model_test_engine, actor_user_id, "VALID_INSERT")

    with audit_session_factory() as session:
        event = session.get(ActivityLog, event_id)
        assert event is not None
        assert event.actor_user_id == actor_user_id
        assert event.action_type == "VALID_INSERT"
        assert event.source == "API"


def test_multiple_activity_log_inserts_commit_in_one_transaction(
    model_test_engine: Engine,
    audit_session_factory: sessionmaker[Session],
):
    actor_user_id = _insert_user(audit_session_factory)
    values = [
        _event_values(actor_user_id, "BATCH_INSERT_ONE"),
        _event_values(actor_user_id, "BATCH_INSERT_TWO"),
    ]

    with model_test_engine.begin() as connection:
        connection.execute(insert(ActivityLog.__table__), values)

    with audit_session_factory() as session:
        saved_ids = set(
            session.scalars(
                select(ActivityLog.id).where(
                    ActivityLog.id.in_([value["id"] for value in values])
                )
            )
        )
    assert saved_ids == {value["id"] for value in values}


def test_rolled_back_activity_log_inserts_are_not_persisted(
    model_test_engine: Engine,
    audit_session_factory: sessionmaker[Session],
):
    actor_user_id = _insert_user(audit_session_factory)
    values = [
        _event_values(actor_user_id, "ROLLBACK_ONE"),
        _event_values(actor_user_id, "ROLLBACK_TWO"),
    ]
    event_ids = [value["id"] for value in values]

    with model_test_engine.connect() as connection:
        transaction = connection.begin()
        connection.execute(insert(ActivityLog.__table__), values)
        transaction.rollback()

    with audit_session_factory() as session:
        saved_count = session.scalar(
            select(func.count()).select_from(ActivityLog).where(ActivityLog.id.in_(event_ids))
        )
    assert saved_count == 0


def test_activity_log_update_is_rejected_and_original_row_remains(
    model_test_engine: Engine,
    audit_session_factory: sessionmaker[Session],
):
    actor_user_id = _insert_user(audit_session_factory)
    event_id = _insert_event(model_test_engine, actor_user_id, "IMMUTABLE_UPDATE")

    _assert_mutation_rejected(
        model_test_engine,
        update(ActivityLog.__table__)
        .where(ActivityLog.__table__.c.id == event_id)
        .values(action_type="CORRUPTED"),
    )

    with audit_session_factory() as session:
        assert session.get(ActivityLog, event_id).action_type == "IMMUTABLE_UPDATE"


def test_activity_log_delete_is_rejected_and_original_row_remains(
    model_test_engine: Engine,
    audit_session_factory: sessionmaker[Session],
):
    actor_user_id = _insert_user(audit_session_factory)
    event_id = _insert_event(model_test_engine, actor_user_id, "IMMUTABLE_DELETE")

    _assert_mutation_rejected(
        model_test_engine,
        delete(ActivityLog.__table__).where(ActivityLog.__table__.c.id == event_id),
    )

    with audit_session_factory() as session:
        assert session.get(ActivityLog, event_id) is not None


def test_activity_log_truncate_is_rejected_and_history_remains(
    model_test_engine: Engine,
    audit_session_factory: sessionmaker[Session],
):
    actor_user_id = _insert_user(audit_session_factory)
    event_id = _insert_event(model_test_engine, actor_user_id, "IMMUTABLE_TRUNCATE")
    with audit_session_factory() as session:
        before_count = session.scalar(select(func.count()).select_from(ActivityLog))

    _assert_mutation_rejected(model_test_engine, text("TRUNCATE TABLE public.activity_logs"))

    with audit_session_factory() as session:
        assert session.get(ActivityLog, event_id) is not None
        assert session.scalar(select(func.count()).select_from(ActivityLog)) == before_count


def test_ownership_and_allowed_membership_services_append_audit_events(
    audit_session_factory: sessionmaker[Session],
):
    owner_user_id = _insert_user(audit_session_factory)
    new_owner_user_id = _insert_user(audit_session_factory)
    member_user_id = _insert_user(audit_session_factory)
    actor_user_id = _insert_user(audit_session_factory)

    workspace_id = create_team_workspace(
        audit_session_factory,
        name=f"Append-only compatibility {uuid4()}",
        owner_user_id=owner_user_id,
        actor_user_id=actor_user_id,
        operation_id=uuid4(),
    )
    with audit_session_factory.begin() as session:
        session.add(
            WorkspaceMember(
                id=uuid4(),
                workspace_id=workspace_id,
                user_id=new_owner_user_id,
                workspace_role="MEMBER",
                status="ACTIVE",
                status_changed_by=actor_user_id,
            )
        )
        session.add(
            WorkspaceMember(
                id=uuid4(),
                workspace_id=workspace_id,
                user_id=member_user_id,
                workspace_role="MEMBER",
                status="ACTIVE",
                status_changed_by=actor_user_id,
            )
        )

    transfer_team_workspace_ownership(
        audit_session_factory,
        workspace_id=workspace_id,
        expected_owner_user_id=owner_user_id,
        new_owner_user_id=new_owner_user_id,
        actor_user_id=owner_user_id,
        operation_id=uuid4(),
    )
    change_workspace_membership_status(
        audit_session_factory,
        workspace_id=workspace_id,
        user_id=owner_user_id,
        actor_user_id=actor_user_id,
        operation_id=uuid4(),
        status="REVOKED",
    )
    change_workspace_membership_status(
        audit_session_factory,
        workspace_id=workspace_id,
        user_id=member_user_id,
        actor_user_id=actor_user_id,
        operation_id=uuid4(),
        status="SUSPENDED",
    )

    with audit_session_factory() as session:
        actions = set(
            session.scalars(
                select(ActivityLog.action_type).where(ActivityLog.workspace_id == workspace_id)
            )
        )
        workspace = session.get(TeamWorkspace, workspace_id)
    assert actions == {
        "TEAM_WORKSPACE_CREATED",
        "TEAM_WORKSPACE_OWNER_TRANSFERRED",
        "TEAM_WORKSPACE_MEMBER_REVOKED",
        "TEAM_WORKSPACE_MEMBER_SUSPENDED",
    }
    assert workspace.owner_user_id == new_owner_user_id
