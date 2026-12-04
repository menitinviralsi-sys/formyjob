from datetime import datetime, timezone
from uuid import uuid4

import pytest
from sqlalchemy import BigInteger, inspect, insert, select, text, update
from sqlalchemy.dialects.postgresql import JSONB, UUID as PostgreSQLUUID
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db.models import (
    EntityRevision,
    FollowUp,
    IdempotencyRecord,
    Matter,
    MatterCollaborator,
    PersonalWorkspace,
    SyncOperation,
    Task,
    TeamWorkspace,
    User,
    WorkspaceMember,
)


EXPECTED_MODEL_TABLES = {
    "users",
    "personal_workspaces",
    "team_workspaces",
    "workspace_members",
    "workspace_admin_scopes",
    "matters",
    "matter_collaborators",
    "tasks",
    "follow_ups",
    "activity_logs",
    "personal_workspace_access_grants",
    "sync_operations",
    "sync_conflicts",
    "idempotency_records",
    "entity_revisions",
    "auth_refresh_sessions",
    "auth_login_attempts",
    "registration_otp_challenges",
    "user_invitations",
    "user_invitation_scopes",
    "otp_identifier_limits",
    "otp_verification_grants",
}


def _insert_user(connection, *, role: str = "MEMBER", status: str = "ACTIVE"):
    user_id = uuid4()
    connection.execute(
        insert(User.__table__).values(
            id=user_id,
            email=f"{user_id}@example.test",
            global_role=role,
            account_status=status,
        )
    )
    return user_id


def _insert_team_workspace(connection, owner_id):
    workspace_id = uuid4()
    connection.execute(
        insert(TeamWorkspace.__table__).values(
            id=workspace_id,
            name=f"Test Workspace {workspace_id}",
            owner_user_id=owner_id,
        )
    )
    return workspace_id


def _insert_matter(connection, owner_id, team_workspace_id, *, personal_workspace_id=None):
    matter_id = uuid4()
    connection.execute(
        insert(Matter.__table__).values(
            id=matter_id,
            owner_user_id=owner_id,
            creator_user_id=owner_id,
            personal_workspace_id=personal_workspace_id,
            team_workspace_id=team_workspace_id,
            category="UNSPECIFIED",
            title=f"Test matter {matter_id}",
        )
    )
    return matter_id


def _expect_integrity_error(connection, statement):
    with pytest.raises(IntegrityError):
        with connection.begin_nested():
            connection.execute(statement)


def test_postgresql_schema_contains_all_model_tables(model_test_connection):
    inspector = inspect(model_test_connection)
    assert set(inspector.get_table_names()) - {"alembic_version"} == EXPECTED_MODEL_TABLES

    foreign_keys = inspector.get_foreign_keys("follow_ups")
    assert any(
        fk["constrained_columns"] == ["task_id", "matter_id"]
        and fk["referred_table"] == "tasks"
        and fk["referred_columns"] == ["id", "matter_id"]
        and fk["options"].get("ondelete") == "RESTRICT"
        for fk in foreign_keys
    )

    matter_constraints = inspector.get_check_constraints("matters")
    assert any(c["name"] == "ck_matters_workspace_xor" for c in matter_constraints)

    indexes = inspector.get_indexes("workspace_members")
    assert any(
        index["name"] == "ux_workspace_members_active_owner"
        and index["unique"]
        and "workspace_role" in index["dialect_options"]["postgresql_where"]
        and "'OWNER'" in index["dialect_options"]["postgresql_where"]
        and "status" in index["dialect_options"]["postgresql_where"]
        and "'ACTIVE'" in index["dialect_options"]["postgresql_where"]
        for index in indexes
    )


def test_postgresql_types_include_uuid_timestamptz_bigint_and_jsonb(model_test_connection):
    columns = {
        table: {column["name"]: column["type"] for column in inspect(model_test_connection).get_columns(table)}
        for table in ("users", "entity_revisions", "activity_logs")
    }

    assert isinstance(columns["users"]["id"], PostgreSQLUUID)
    assert columns["users"]["created_at"].timezone is True
    assert isinstance(columns["users"]["revision"], BigInteger)
    assert isinstance(columns["entity_revisions"]["revision"], BigInteger)
    assert isinstance(columns["activity_logs"]["metadata"], JSONB)
    assert isinstance(columns["entity_revisions"]["payload_snapshot"], JSONB)

    user_id = _insert_user(model_test_connection)
    created_at = model_test_connection.execute(
        select(User.__table__.c.created_at).where(User.__table__.c.id == user_id)
    ).scalar_one()
    assert created_at.tzinfo is not None


def test_soft_delete_metadata_uses_timestamp_actor_and_revision(model_test_connection):
    soft_delete_tables = (
        "users",
        "personal_workspaces",
        "team_workspaces",
        "matters",
        "tasks",
        "follow_ups",
    )
    inspector = inspect(model_test_connection)

    for table in soft_delete_tables:
        columns = {column["name"]: column for column in inspector.get_columns(table)}
        assert "deletion_status" not in columns
        assert columns["deleted_at"]["nullable"]
        assert columns["deleted_at"]["type"].timezone
        assert columns["deleted_by"]["nullable"]
        assert isinstance(columns["deleted_by"]["type"], PostgreSQLUUID)
        assert isinstance(columns["revision"]["type"], BigInteger)

        deleted_by_fks = [
            fk for fk in inspector.get_foreign_keys(table)
            if fk["constrained_columns"] == ["deleted_by"]
        ]
        assert len(deleted_by_fks) == 1
        assert deleted_by_fks[0]["referred_table"] == "users"
        assert deleted_by_fks[0]["options"].get("ondelete") == "RESTRICT"


def test_owner_selected_column_lengths_and_defaults(model_test_connection):
    inspector = inspect(model_test_connection)
    sync_columns = {
        column["name"]: column for column in inspector.get_columns("sync_operations")
    }
    activity_columns = {
        column["name"]: column for column in inspector.get_columns("activity_logs")
    }
    member_columns = {
        column["name"]: column for column in inspector.get_columns("workspace_members")
    }
    matter_columns = {
        column["name"]: column for column in inspector.get_columns("matters")
    }
    collaborator_columns = {
        column["name"]: column
        for column in inspector.get_columns("matter_collaborators")
    }

    assert sync_columns["operation_type"]["type"].length == 30
    assert activity_columns["source"]["type"].length == 32
    assert "MEMBER" in str(member_columns["workspace_role"]["default"])
    assert "MEDIUM" in str(matter_columns["priority"]["default"])
    assert "VIEWER" in str(collaborator_columns["access_role"]["default"])

    owner_id = _insert_user(model_test_connection)
    workspace_id = _insert_team_workspace(model_test_connection, owner_id)
    matter_id = _insert_matter(model_test_connection, owner_id, workspace_id)
    member_id = uuid4()
    model_test_connection.execute(
        insert(WorkspaceMember.__table__).values(
            id=member_id,
            workspace_id=workspace_id,
            user_id=owner_id,
            status_changed_by=owner_id,
        )
    )
    collaborator_id = uuid4()
    model_test_connection.execute(
        insert(MatterCollaborator.__table__).values(
            id=collaborator_id,
            matter_id=matter_id,
            user_id=owner_id,
            granted_by=owner_id,
        )
    )
    assert model_test_connection.scalar(
        select(WorkspaceMember.__table__.c.workspace_role).where(
            WorkspaceMember.__table__.c.id == member_id
        )
    ) == "MEMBER"
    assert model_test_connection.scalar(
        select(Matter.__table__.c.priority).where(Matter.__table__.c.id == matter_id)
    ) == "MEDIUM"
    assert model_test_connection.scalar(
        select(MatterCollaborator.__table__.c.access_role).where(
            MatterCollaborator.__table__.c.id == collaborator_id
        )
    ) == "VIEWER"


def test_matter_xor_check_rejects_both_and_neither_workspace(model_test_connection):
    owner_id = _insert_user(model_test_connection)
    personal_workspace_id = uuid4()
    model_test_connection.execute(
        insert(PersonalWorkspace.__table__).values(
            id=personal_workspace_id,
            owner_user_id=owner_id,
        )
    )
    team_workspace_id = _insert_team_workspace(model_test_connection, owner_id)

    both_set = insert(Matter.__table__).values(
        id=uuid4(),
        owner_user_id=owner_id,
        creator_user_id=owner_id,
        personal_workspace_id=personal_workspace_id,
        team_workspace_id=team_workspace_id,
        category="UNSPECIFIED",
        title="Invalid both-workspaces matter",
    )
    neither_set = insert(Matter.__table__).values(
        id=uuid4(),
        owner_user_id=owner_id,
        creator_user_id=owner_id,
        category="UNSPECIFIED",
        title="Invalid no-workspace matter",
    )
    _expect_integrity_error(model_test_connection, both_set)
    _expect_integrity_error(model_test_connection, neither_set)


def test_one_personal_workspace_per_owner_is_enforced(model_test_connection):
    owner_id = _insert_user(model_test_connection)
    model_test_connection.execute(
        insert(PersonalWorkspace.__table__).values(id=uuid4(), owner_user_id=owner_id)
    )
    duplicate = insert(PersonalWorkspace.__table__).values(
        id=uuid4(),
        owner_user_id=owner_id,
    )

    _expect_integrity_error(model_test_connection, duplicate)


def test_partial_unique_active_membership_and_owner_indexes(model_test_connection):
    owner_id = _insert_user(model_test_connection)
    second_user_id = _insert_user(model_test_connection)
    workspace_id = _insert_team_workspace(model_test_connection, owner_id)

    owner_member = {
        "id": uuid4(),
        "workspace_id": workspace_id,
        "user_id": owner_id,
        "workspace_role": "OWNER",
        "status_changed_by": owner_id,
    }
    model_test_connection.execute(insert(WorkspaceMember.__table__).values(**owner_member))

    duplicate_active_user = {
        **owner_member,
        "id": uuid4(),
        "workspace_role": "MEMBER",
    }
    _expect_integrity_error(
        model_test_connection,
        insert(WorkspaceMember.__table__).values(**duplicate_active_user),
    )

    duplicate_active_owner = {
        "id": uuid4(),
        "workspace_id": workspace_id,
        "user_id": second_user_id,
        "workspace_role": "OWNER",
        "status_changed_by": owner_id,
    }
    _expect_integrity_error(
        model_test_connection,
        insert(WorkspaceMember.__table__).values(**duplicate_active_owner),
    )

    suspended_duplicate = {
        **owner_member,
        "id": uuid4(),
        "status": "SUSPENDED",
    }
    model_test_connection.execute(insert(WorkspaceMember.__table__).values(**suspended_duplicate))


def test_deferred_owner_trigger_rejects_owner_reference_mismatch(model_test_connection):
    designated_owner_id = _insert_user(model_test_connection)
    different_user_id = _insert_user(model_test_connection)
    workspace_id = _insert_team_workspace(model_test_connection, designated_owner_id)

    with pytest.raises(IntegrityError) as raised:
        with model_test_connection.begin_nested():
            matching_membership_id = uuid4()
            model_test_connection.execute(
                insert(WorkspaceMember.__table__).values(
                    id=matching_membership_id,
                    workspace_id=workspace_id,
                    user_id=designated_owner_id,
                    workspace_role="OWNER",
                    status_changed_by=designated_owner_id,
                )
            )
            model_test_connection.execute(
                update(WorkspaceMember.__table__)
                .where(WorkspaceMember.__table__.c.id == matching_membership_id)
                .values(workspace_role="MEMBER")
            )
            model_test_connection.execute(
                insert(WorkspaceMember.__table__).values(
                    id=uuid4(),
                    workspace_id=workspace_id,
                    user_id=different_user_id,
                    workspace_role="OWNER",
                    status_changed_by=designated_owner_id,
                )
            )
            model_test_connection.execute(text("SET CONSTRAINTS ALL IMMEDIATE"))
    assert raised.value.orig.diag.message_primary == "TUNTAS_TEAM_OWNER_MISMATCH"


def test_role_and_status_checks_reject_illegal_values(model_test_connection):
    user_id = _insert_user(model_test_connection)

    _expect_integrity_error(
        model_test_connection,
        insert(User.__table__).values(
            id=uuid4(),
            email="invalid-role@example.test",
            global_role="ROOT",
        ),
    )
    _expect_integrity_error(
        model_test_connection,
        insert(User.__table__).values(
            id=uuid4(),
            email="invalid-account-status@example.test",
            global_role="MEMBER",
            account_status="DELETED",
        ),
    )

    workspace_id = _insert_team_workspace(model_test_connection, user_id)
    _expect_integrity_error(
        model_test_connection,
        insert(TeamWorkspace.__table__).values(
            id=uuid4(),
            name="Invalid Workspace Status",
            owner_user_id=user_id,
            status="ARCHIVED",
        ),
    )
    _expect_integrity_error(
        model_test_connection,
        insert(WorkspaceMember.__table__).values(
            id=uuid4(),
            workspace_id=workspace_id,
            user_id=user_id,
            workspace_role="SUPER_ADMIN",
            status_changed_by=user_id,
        ),
    )
    matter_id = _insert_matter(model_test_connection, user_id, workspace_id)
    _expect_integrity_error(
        model_test_connection,
        insert(Matter.__table__).values(
            id=uuid4(),
            owner_user_id=user_id,
            creator_user_id=user_id,
            team_workspace_id=workspace_id,
            category="UNSPECIFIED",
            priority="URGENT",
            title="Invalid Matter Priority",
        ),
    )
    _expect_integrity_error(
        model_test_connection,
        insert(Matter.__table__).values(
            id=uuid4(),
            owner_user_id=user_id,
            creator_user_id=user_id,
            team_workspace_id=workspace_id,
            category="UNSPECIFIED",
            status="RESOLVED",
            title="Invalid Matter Status",
        ),
    )
    _expect_integrity_error(
        model_test_connection,
        insert(Task.__table__).values(
            id=uuid4(),
            matter_id=matter_id,
            title="Invalid Task Status",
            status="PENDING",
        ),
    )
    _expect_integrity_error(
        model_test_connection,
        insert(SyncOperation.__table__).values(
            operation_id=uuid4(),
            client_user_id=user_id,
            workspace_id=workspace_id,
            entity_type="matter",
            entity_id=matter_id,
            operation_type="UPDATE",
            status="RESOLVED",
        ),
    )


def test_foreign_key_rejects_nonexistent_user(model_test_connection):
    _expect_integrity_error(
        model_test_connection,
        insert(TeamWorkspace.__table__).values(
            id=uuid4(),
            name="Orphan Workspace",
            owner_user_id=uuid4(),
        ),
    )


def test_task_and_follow_up_keys_and_matter_foreign_keys(model_test_connection):
    inspector = inspect(model_test_connection)
    assert inspector.get_pk_constraint("tasks")["constrained_columns"] == ["id"]
    assert inspector.get_pk_constraint("follow_ups")["constrained_columns"] == ["id"]

    task_matter_fk = inspector.get_foreign_keys("tasks")
    assert any(
        fk["constrained_columns"] == ["matter_id"]
        and fk["referred_table"] == "matters"
        and fk["referred_columns"] == ["id"]
        and fk["options"].get("ondelete") == "RESTRICT"
        for fk in task_matter_fk
    )
    follow_up_fks = inspector.get_foreign_keys("follow_ups")
    assert any(
        fk["constrained_columns"] == ["matter_id"]
        and fk["referred_table"] == "matters"
        and fk["options"].get("ondelete") == "RESTRICT"
        for fk in follow_up_fks
    )

    owner_id = _insert_user(model_test_connection)
    workspace_id = _insert_team_workspace(model_test_connection, owner_id)
    matter_id = _insert_matter(model_test_connection, owner_id, workspace_id)
    task_id = uuid4()
    model_test_connection.execute(
        insert(Task.__table__).values(
            id=task_id,
            matter_id=matter_id,
            title="Same-matter task",
        )
    )
    follow_up_id = uuid4()
    model_test_connection.execute(
        insert(FollowUp.__table__).values(
            id=follow_up_id,
            matter_id=matter_id,
            task_id=task_id,
            owner_user_id=owner_id,
            due_at=datetime.now(timezone.utc),
        )
    )

    _expect_integrity_error(
        model_test_connection,
        insert(Task.__table__).values(
            id=uuid4(),
            matter_id=uuid4(),
            title="Task with missing matter",
        ),
    )
    _expect_integrity_error(
        model_test_connection,
        insert(FollowUp.__table__).values(
            id=uuid4(),
            matter_id=uuid4(),
            owner_user_id=owner_id,
            due_at=datetime.now(timezone.utc),
        ),
    )


def test_follow_up_composite_foreign_key_rejects_task_from_other_matter(
    model_test_connection,
):
    owner_id = _insert_user(model_test_connection)
    workspace_id = _insert_team_workspace(model_test_connection, owner_id)
    first_matter_id = _insert_matter(model_test_connection, owner_id, workspace_id)
    second_matter_id = _insert_matter(model_test_connection, owner_id, workspace_id)
    task_id = uuid4()
    model_test_connection.execute(
        insert(Task.__table__).values(
            id=task_id,
            matter_id=second_matter_id,
            title="Task belonging to second matter",
        )
    )

    wrong_parent = insert(FollowUp.__table__).values(
        id=uuid4(),
        matter_id=first_matter_id,
        task_id=task_id,
        owner_user_id=owner_id,
        due_at=datetime.now(timezone.utc),
    )
    _expect_integrity_error(model_test_connection, wrong_parent)


def test_operation_idempotency_scope_and_retry_foreign_key(model_test_connection):
    client_user_id = _insert_user(model_test_connection)
    workspace_id = _insert_team_workspace(model_test_connection, client_user_id)
    original_operation_id = uuid4()
    operation_id = uuid4()
    original_record = {
        "operation_id": original_operation_id,
        "client_user_id": client_user_id,
        "target_entity_id": uuid4(),
        "request_hash": "b" * 64,
        "result_status": "BLOCKED",
    }
    model_test_connection.execute(
        insert(SyncOperation.__table__).values(
            operation_id=original_operation_id,
            client_user_id=client_user_id,
            workspace_id=workspace_id,
            entity_type="matter",
            entity_id=uuid4(),
            operation_type="CREATE",
            status="BLOCKED",
            blocked_reason_code="WORKSPACE_CLOSED",
            blocked_description="Workspace is closed",
            blocked_at=datetime.now(timezone.utc),
        )
    )
    model_test_connection.execute(
        insert(SyncOperation.__table__).values(
            operation_id=operation_id,
            retry_of_operation_id=original_operation_id,
            client_user_id=client_user_id,
            workspace_id=workspace_id,
            entity_type="matter",
            entity_id=uuid4(),
            operation_type="CREATE",
        )
    )
    model_test_connection.execute(
        insert(IdempotencyRecord.__table__).values(**original_record)
    )
    record = {
        "operation_id": operation_id,
        "client_user_id": client_user_id,
        "target_entity_id": uuid4(),
        "request_hash": "a" * 64,
        "result_status": "APPLIED",
    }
    model_test_connection.execute(insert(IdempotencyRecord.__table__).values(**record))

    operations = model_test_connection.execute(
        select(
            SyncOperation.__table__.c.operation_id,
            SyncOperation.__table__.c.status,
            SyncOperation.__table__.c.retry_of_operation_id,
        )
        .where(
            SyncOperation.__table__.c.operation_id.in_(
                (original_operation_id, operation_id)
            )
        )
        .order_by(SyncOperation.__table__.c.operation_id)
    ).all()
    assert len(operations) == 2
    assert {row.operation_id for row in operations} == {
        original_operation_id,
        operation_id,
    }
    original = next(row for row in operations if row.operation_id == original_operation_id)
    retry = next(row for row in operations if row.operation_id == operation_id)
    assert original.status == "BLOCKED"
    assert original.retry_of_operation_id is None
    assert retry.retry_of_operation_id == original_operation_id
    records = {
        row.operation_id: (row.result_status, row.request_hash)
        for row in model_test_connection.execute(
            select(
                IdempotencyRecord.__table__.c.operation_id,
                IdempotencyRecord.__table__.c.result_status,
                IdempotencyRecord.__table__.c.request_hash,
            ).where(
                IdempotencyRecord.__table__.c.operation_id.in_(
                    (original_operation_id, operation_id)
                )
            )
        )
    }
    assert records == {
        original_operation_id: ("BLOCKED", original_record["request_hash"]),
        operation_id: ("APPLIED", record["request_hash"]),
    }

    _expect_integrity_error(
        model_test_connection,
        insert(IdempotencyRecord.__table__).values(**record),
    )
    wrong_client_id = _insert_user(model_test_connection)
    _expect_integrity_error(
        model_test_connection,
        insert(IdempotencyRecord.__table__).values(
            **{
                **record,
                "operation_id": original_operation_id,
                "client_user_id": wrong_client_id,
                "target_entity_id": uuid4(),
            }
        ),
    )
    _expect_integrity_error(
        model_test_connection,
        insert(SyncOperation.__table__).values(
            operation_id=uuid4(),
            retry_of_operation_id=uuid4(),
            client_user_id=client_user_id,
            workspace_id=workspace_id,
            entity_type="matter",
            entity_id=uuid4(),
            operation_type="CREATE",
        ),
    )
    self_referencing_id = uuid4()
    _expect_integrity_error(
        model_test_connection,
        insert(SyncOperation.__table__).values(
            operation_id=self_referencing_id,
            retry_of_operation_id=self_referencing_id,
            client_user_id=client_user_id,
            workspace_id=workspace_id,
            entity_type="matter",
            entity_id=uuid4(),
            operation_type="CREATE",
        ),
    )
    _expect_integrity_error(
        model_test_connection,
        insert(SyncOperation.__table__).values(
            operation_id=uuid4(),
            client_user_id=client_user_id,
            workspace_id=workspace_id,
            entity_type="matter",
            entity_id=uuid4(),
            operation_type="CREATE",
            status="BLOCKED",
            blocked_reason_code="WORKSPACE_CLOSED",
            blocked_description="Workspace is closed",
        ),
    )


def test_jsonb_revision_snapshot_and_timezone_aware_timestamps(model_test_connection):
    actor_id = _insert_user(model_test_connection)
    workspace_id = _insert_team_workspace(model_test_connection, actor_id)
    operation_id = uuid4()
    entity_id = uuid4()
    model_test_connection.execute(
        insert(SyncOperation.__table__).values(
            operation_id=operation_id,
            client_user_id=actor_id,
            workspace_id=workspace_id,
            entity_type="matter",
            entity_id=entity_id,
            operation_type="CREATE",
        )
    )
    snapshot = {"schema_version": 1, "state": {"title": "A test snapshot"}}
    model_test_connection.execute(
        insert(EntityRevision.__table__).values(
            entity_type="matter",
            entity_id=entity_id,
            revision=1,
            operation_id=operation_id,
            actor_user_id=actor_id,
            action_type="MATTER_CREATED",
            payload_snapshot=snapshot,
        )
    )

    row = model_test_connection.execute(
        select(EntityRevision.__table__.c.revision, EntityRevision.__table__.c.payload_snapshot)
        .where(
            EntityRevision.__table__.c.entity_type == "matter",
            EntityRevision.__table__.c.entity_id == entity_id,
        )
    ).one()
    assert row.revision == 1
    assert row.payload_snapshot == snapshot

    revision_columns = {
        column["name"]: column
        for column in inspect(model_test_connection).get_columns("entity_revisions")
    }
    for required_column in (
        "entity_type",
        "entity_id",
        "revision",
        "operation_id",
        "actor_user_id",
        "action_type",
        "changed_at",
    ):
        assert not revision_columns[required_column]["nullable"]
    assert revision_columns["payload_snapshot"]["nullable"]
    primary_key = inspect(model_test_connection).get_pk_constraint("entity_revisions")
    assert primary_key["constrained_columns"] == ["entity_type", "entity_id", "revision"]
    revision_fks = inspect(model_test_connection).get_foreign_keys("entity_revisions")
    assert {
        (fk["constrained_columns"][0], fk["referred_table"], fk["options"].get("ondelete"))
        for fk in revision_fks
    } == {
        ("operation_id", "sync_operations", "RESTRICT"),
        ("actor_user_id", "users", "RESTRICT"),
    }

    _expect_integrity_error(
        model_test_connection,
        insert(EntityRevision.__table__).values(
            entity_type="matter",
            entity_id=entity_id,
            revision=1,
            operation_id=operation_id,
            actor_user_id=actor_id,
            action_type="MATTER_CREATED",
            payload_snapshot=snapshot,
        ),
    )
    _expect_integrity_error(
        model_test_connection,
        insert(EntityRevision.__table__).values(
            entity_type="matter",
            entity_id=entity_id,
            revision=0,
            operation_id=operation_id,
            actor_user_id=actor_id,
            action_type="INVALID_REVISION",
        ),
    )
