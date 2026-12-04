from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from uuid import UUID, uuid4

import pytest
from sqlalchemy import delete, event, func, insert, select, text, update
from sqlalchemy.engine import Engine
from sqlalchemy.exc import DBAPIError, IntegrityError
from sqlalchemy.orm import Session, sessionmaker

from app.db.models.audit import ActivityLog
from app.db.models.identity import TeamWorkspace, User, WorkspaceMember
from app.db.models.sync import EntityRevision, IdempotencyRecord, SyncOperation
from app.services.entity_revision import OperationIdCollision, validate_revision_snapshot
from app.services.team_workspace_ownership import (
    StaleOwnershipTransfer,
    change_workspace_membership_status,
    create_team_workspace,
    transfer_team_workspace_ownership,
)

APPEND_ONLY_ERROR = "TUNTAS_ENTITY_REVISION_APPEND_ONLY"


@pytest.fixture
def revision_session_factory(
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
                email=f"{user_id}@entity-revision.test",
                global_role="MEMBER",
            )
        )
    return user_id


def _insert_member(
    session_factory: sessionmaker[Session],
    *,
    workspace_id: UUID,
    user_id: UUID,
    actor_user_id: UUID,
) -> UUID:
    membership_id = uuid4()
    with session_factory.begin() as session:
        session.add(
            WorkspaceMember(
                id=membership_id,
                workspace_id=workspace_id,
                user_id=user_id,
                workspace_role="MEMBER",
                status="ACTIVE",
                status_changed_by=actor_user_id,
            )
        )
    return membership_id


def _create_workspace(
    session_factory: sessionmaker[Session],
    *,
    actor_user_id: UUID,
    owner_user_id: UUID,
    operation_id: UUID | None = None,
) -> tuple[UUID, UUID]:
    operation_id = operation_id or uuid4()
    name = f"Revision workspace {uuid4()}"
    workspace_id = create_team_workspace(
        session_factory,
        name=name,
        owner_user_id=owner_user_id,
        actor_user_id=actor_user_id,
        operation_id=operation_id,
    )
    return workspace_id, operation_id


def _revisions_for_operation(session_factory: sessionmaker[Session], operation_id: UUID):
    with session_factory() as session:
        return session.scalars(
            select(EntityRevision)
            .where(EntityRevision.operation_id == operation_id)
            .order_by(EntityRevision.entity_type, EntityRevision.entity_id)
        ).all()


def _snapshot_keys(value: object) -> set[str]:
    keys: set[str] = set()
    if isinstance(value, dict):
        for key, nested_value in value.items():
            keys.add(str(key).lower())
            keys.update(_snapshot_keys(nested_value))
    elif isinstance(value, list):
        for nested_value in value:
            keys.update(_snapshot_keys(nested_value))
    return keys


def _assert_prohibited_mutation_rejected(engine: Engine, statement) -> None:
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


def test_workspace_creation_records_revision_and_replay_is_idempotent(
    revision_session_factory: sessionmaker[Session],
):
    actor_id = _insert_user(revision_session_factory)
    owner_id = _insert_user(revision_session_factory)
    operation_id = uuid4()
    name = f"Idempotent create {uuid4()}"
    first_workspace_id = create_team_workspace(
        revision_session_factory,
        name=name,
        owner_user_id=owner_id,
        actor_user_id=actor_id,
        operation_id=operation_id,
    )

    revisions = _revisions_for_operation(revision_session_factory, operation_id)
    assert len(revisions) == 2
    assert {(row.entity_type, row.revision, row.actor_user_id) for row in revisions} == {
        ("team_workspace", 1, actor_id),
        ("workspace_member", 1, actor_id),
    }
    assert {row.action_type for row in revisions} == {
        "TEAM_WORKSPACE_CREATED",
        "WORKSPACE_MEMBER_CREATED",
    }
    assert all(row.payload_snapshot["schema_version"] == 1 for row in revisions)
    assert all(row.payload_snapshot["snapshot_type"] == "FULL" for row in revisions)

    replayed_workspace_id = create_team_workspace(
        revision_session_factory,
        name=name,
        owner_user_id=owner_id,
        actor_user_id=actor_id,
        operation_id=operation_id,
    )
    assert replayed_workspace_id == first_workspace_id
    assert len(_revisions_for_operation(revision_session_factory, operation_id)) == 2
    with pytest.raises(OperationIdCollision):
        create_team_workspace(
            revision_session_factory,
            name=f"Changed request {uuid4()}",
            owner_user_id=owner_id,
            actor_user_id=actor_id,
            operation_id=operation_id,
        )
    assert len(_revisions_for_operation(revision_session_factory, operation_id)) == 2

    with revision_session_factory() as session:
        operation = session.get(SyncOperation, operation_id)
        record = session.get(IdempotencyRecord, operation_id)
    assert operation.status == "ACKNOWLEDGED"
    assert operation.result_revision == 1
    assert record.target_entity_id == first_workspace_id
    assert record.result_status == "ACKNOWLEDGED"


def test_read_and_rejected_mutation_do_not_create_revisions(
    revision_session_factory: sessionmaker[Session],
):
    actor_id = _insert_user(revision_session_factory)
    owner_id = _insert_user(revision_session_factory)
    candidate_id = _insert_user(revision_session_factory)
    workspace_id, _ = _create_workspace(
        revision_session_factory,
        actor_user_id=actor_id,
        owner_user_id=owner_id,
    )
    _insert_member(
        revision_session_factory,
        workspace_id=workspace_id,
        user_id=candidate_id,
        actor_user_id=actor_id,
    )

    with revision_session_factory() as session:
        assert session.get(TeamWorkspace, workspace_id).owner_user_id == owner_id
        before_count = session.scalar(
            select(func.count()).select_from(EntityRevision).where(
                EntityRevision.entity_id == workspace_id
            )
        )

    rejected_operation_id = uuid4()
    with pytest.raises(StaleOwnershipTransfer):
        transfer_team_workspace_ownership(
            revision_session_factory,
            workspace_id=workspace_id,
            expected_owner_user_id=uuid4(),
            new_owner_user_id=candidate_id,
            actor_user_id=actor_id,
            operation_id=rejected_operation_id,
        )

    with revision_session_factory() as session:
        after_count = session.scalar(
            select(func.count()).select_from(EntityRevision).where(
                EntityRevision.entity_id == workspace_id
            )
        )
        assert session.get(SyncOperation, rejected_operation_id) is None
    assert after_count == before_count == 1


def test_entity_and_revision_writes_rollback_after_database_flush(
    model_test_engine: Engine,
    model_test_schema: None,
):
    operation_id = uuid4()
    name = f"Rollback after revisions {uuid4()}"

    class AbortAfterRevisionSession(Session):
        pass

    def mark_revision_flush(session, flush_context):
        if any(isinstance(item, EntityRevision) for item in session.new):
            session.info["revision_rows_flushed"] = True

    def abort_after_revision_flush(session, flush_context):
        if session.info.pop("revision_rows_flushed", False):
            raise RuntimeError("intentional test rollback after revision flush")

    event.listen(AbortAfterRevisionSession, "after_flush", mark_revision_flush)
    event.listen(AbortAfterRevisionSession, "after_flush_postexec", abort_after_revision_flush)
    factory = sessionmaker(
        bind=model_test_engine,
        class_=AbortAfterRevisionSession,
        autoflush=False,
        expire_on_commit=False,
    )
    base_factory = sessionmaker(
        bind=model_test_engine,
        class_=Session,
        autoflush=False,
        expire_on_commit=False,
    )
    actor_id = _insert_user(base_factory)
    owner_id = _insert_user(base_factory)
    try:
        with pytest.raises(RuntimeError, match="intentional test rollback"):
            create_team_workspace(
                factory,
                name=name,
                owner_user_id=owner_id,
                actor_user_id=actor_id,
                operation_id=operation_id,
            )
    finally:
        event.remove(AbortAfterRevisionSession, "after_flush", mark_revision_flush)
        event.remove(
            AbortAfterRevisionSession,
            "after_flush_postexec",
            abort_after_revision_flush,
        )

    with model_test_engine.connect() as connection:
        assert connection.scalar(
            select(func.count()).select_from(TeamWorkspace).where(TeamWorkspace.name == name)
        ) == 0
        assert connection.scalar(
            select(func.count()).select_from(EntityRevision).where(
                EntityRevision.operation_id == operation_id
            )
        ) == 0
        assert connection.scalar(
            select(func.count()).select_from(SyncOperation).where(
                SyncOperation.operation_id == operation_id
            )
        ) == 0
        assert connection.scalar(
            select(func.count()).select_from(ActivityLog).where(
                ActivityLog.correlation_id == operation_id
            )
        ) == 0


def test_owner_transfer_atomically_revisions_workspace_and_membership_roles(
    revision_session_factory: sessionmaker[Session],
):
    actor_id = _insert_user(revision_session_factory)
    old_owner_id = _insert_user(revision_session_factory)
    new_owner_id = _insert_user(revision_session_factory)
    workspace_id, _ = _create_workspace(
        revision_session_factory,
        actor_user_id=actor_id,
        owner_user_id=old_owner_id,
    )
    former_membership_id = uuid4()
    with revision_session_factory.begin() as session:
        former_membership_id = session.scalar(
            select(WorkspaceMember.id).where(
                WorkspaceMember.workspace_id == workspace_id,
                WorkspaceMember.user_id == old_owner_id,
            )
        )
    new_membership_id = _insert_member(
        revision_session_factory,
        workspace_id=workspace_id,
        user_id=new_owner_id,
        actor_user_id=actor_id,
    )
    operation_id = uuid4()

    transfer_team_workspace_ownership(
        revision_session_factory,
        workspace_id=workspace_id,
        expected_owner_user_id=old_owner_id,
        new_owner_user_id=new_owner_id,
        actor_user_id=old_owner_id,
        operation_id=operation_id,
    )

    revisions = _revisions_for_operation(revision_session_factory, operation_id)
    assert {
        (row.entity_type, row.entity_id, row.revision, row.actor_user_id)
        for row in revisions
    } == {
        ("team_workspace", workspace_id, 2, old_owner_id),
        ("workspace_member", former_membership_id, 2, old_owner_id),
        ("workspace_member", new_membership_id, 2, old_owner_id),
    }
    assert sum(row.action_type == "WORKSPACE_MEMBER_ROLE_CHANGED" for row in revisions) == 2
    assert all(row.payload_snapshot["snapshot_type"] == "FULL" for row in revisions)
    assert all(row.payload_snapshot["schema_version"] == 1 for row in revisions)
    assert all(
        not _snapshot_keys(row.payload_snapshot).intersection(
            {"password", "token", "secret", "authorization", "apikey", "privatekey"}
        )
        for row in revisions
    )

    with revision_session_factory() as session:
        workspace = session.get(TeamWorkspace, workspace_id)
        members = {
            member.id: member
            for member in session.scalars(
                select(WorkspaceMember).where(WorkspaceMember.id.in_(
                    [former_membership_id, new_membership_id]
                ))
            )
        }
        audit = session.scalar(
            select(ActivityLog).where(ActivityLog.correlation_id == operation_id)
        )
    assert workspace.owner_user_id == new_owner_id and workspace.revision == 2
    assert members[former_membership_id].workspace_role == "MEMBER"
    assert members[new_membership_id].workspace_role == "OWNER"
    assert all(member.revision == 2 for member in members.values())
    assert audit.action_type == "TEAM_WORKSPACE_OWNER_TRANSFERRED"
    assert audit.resulting_state["owner_user_id"] == str(new_owner_id)


@pytest.mark.parametrize("status", ["SUSPENDED", "REVOKED"])
def test_membership_status_mutation_records_full_revision(
    revision_session_factory: sessionmaker[Session],
    status: str,
):
    actor_id = _insert_user(revision_session_factory)
    owner_id = _insert_user(revision_session_factory)
    member_id = _insert_user(revision_session_factory)
    workspace_id, _ = _create_workspace(
        revision_session_factory,
        actor_user_id=actor_id,
        owner_user_id=owner_id,
    )
    membership_id = _insert_member(
        revision_session_factory,
        workspace_id=workspace_id,
        user_id=member_id,
        actor_user_id=actor_id,
    )
    operation_id = uuid4()

    change_workspace_membership_status(
        revision_session_factory,
        workspace_id=workspace_id,
        user_id=member_id,
        actor_user_id=actor_id,
        operation_id=operation_id,
        status=status,
    )

    rows = _revisions_for_operation(revision_session_factory, operation_id)
    assert len(rows) == 1
    revision = rows[0]
    assert (revision.entity_type, revision.entity_id, revision.revision) == (
        "workspace_member",
        membership_id,
        2,
    )
    assert revision.actor_user_id == actor_id
    assert revision.action_type == "WORKSPACE_MEMBER_STATUS_CHANGED"
    assert revision.payload_snapshot["snapshot_type"] == "FULL"
    assert revision.payload_snapshot["state"]["status"] == status
    assert revision.payload_snapshot["state"]["revision"] == 2


def test_sequential_mutations_have_contiguous_revisions(
    revision_session_factory: sessionmaker[Session],
):
    actor_id = _insert_user(revision_session_factory)
    owner_id = _insert_user(revision_session_factory)
    first_candidate = _insert_user(revision_session_factory)
    second_candidate = _insert_user(revision_session_factory)
    workspace_id, creation_operation_id = _create_workspace(
        revision_session_factory,
        actor_user_id=actor_id,
        owner_user_id=owner_id,
    )
    _insert_member(
        revision_session_factory,
        workspace_id=workspace_id,
        user_id=first_candidate,
        actor_user_id=actor_id,
    )
    _insert_member(
        revision_session_factory,
        workspace_id=workspace_id,
        user_id=second_candidate,
        actor_user_id=actor_id,
    )

    transfer_operation_ids = [uuid4(), uuid4()]
    for expected_owner, new_owner, operation_id in (
        (owner_id, first_candidate, transfer_operation_ids[0]),
        (first_candidate, second_candidate, transfer_operation_ids[1]),
    ):
        transfer_team_workspace_ownership(
            revision_session_factory,
            workspace_id=workspace_id,
            expected_owner_user_id=expected_owner,
            new_owner_user_id=new_owner,
            actor_user_id=expected_owner,
            operation_id=operation_id,
        )

    with revision_session_factory() as session:
        revisions = session.scalars(
            select(EntityRevision.revision)
            .where(
                EntityRevision.entity_type == "team_workspace",
                EntityRevision.entity_id == workspace_id,
            )
            .order_by(EntityRevision.revision)
        ).all()
    assert revisions == [1, 2, 3]
    assert creation_operation_id != transfer_operation_ids[0] != transfer_operation_ids[1]


def test_concurrent_transfers_do_not_duplicate_or_skip_revisions(
    revision_session_factory: sessionmaker[Session],
):
    actor_id = _insert_user(revision_session_factory)
    owner_id = _insert_user(revision_session_factory)
    candidates = [_insert_user(revision_session_factory) for _ in range(2)]
    workspace_id, _ = _create_workspace(
        revision_session_factory,
        actor_user_id=actor_id,
        owner_user_id=owner_id,
    )
    for candidate_id in candidates:
        _insert_member(
            revision_session_factory,
            workspace_id=workspace_id,
            user_id=candidate_id,
            actor_user_id=actor_id,
        )
    start = Barrier(2)

    def transfer(candidate_id: UUID):
        operation_id = uuid4()
        start.wait(timeout=10)
        try:
            transfer_team_workspace_ownership(
                revision_session_factory,
                workspace_id=workspace_id,
                expected_owner_user_id=owner_id,
                new_owner_user_id=candidate_id,
                actor_user_id=owner_id,
                operation_id=operation_id,
            )
            return "accepted", operation_id, candidate_id
        except StaleOwnershipTransfer:
            return "rejected", operation_id, candidate_id

    with ThreadPoolExecutor(max_workers=2) as executor:
        outcomes = list(executor.map(transfer, candidates))

    accepted = [item for item in outcomes if item[0] == "accepted"]
    rejected = [item for item in outcomes if item[0] == "rejected"]
    assert len(accepted) == len(rejected) == 1
    with revision_session_factory() as session:
        workspace = session.get(TeamWorkspace, workspace_id)
        revisions = session.scalars(
            select(EntityRevision.revision)
            .where(
                EntityRevision.entity_type == "team_workspace",
                EntityRevision.entity_id == workspace_id,
            )
            .order_by(EntityRevision.revision)
        ).all()
        winner_revisions = session.scalars(
            select(EntityRevision).where(EntityRevision.operation_id == accepted[0][1])
        ).all()
        assert session.get(SyncOperation, rejected[0][1]) is None
    assert workspace.owner_user_id == accepted[0][2]
    assert workspace.revision == 2
    assert revisions == [1, 2]
    assert len(winner_revisions) == 3


def test_revision_snapshots_reject_secret_fields_and_unsupported_versions(
    revision_session_factory: sessionmaker[Session],
):
    actor_id = _insert_user(revision_session_factory)
    owner_id = _insert_user(revision_session_factory)
    workspace_id, operation_id = _create_workspace(
        revision_session_factory,
        actor_user_id=actor_id,
        owner_user_id=owner_id,
    )
    snapshot = _revisions_for_operation(revision_session_factory, operation_id)[0].payload_snapshot

    secret_snapshot = dict(snapshot)
    secret_snapshot["state"] = {**snapshot["state"], "name": {"api_token": "do-not-store"}}
    with pytest.raises(ValueError, match="secret fields"):
        validate_revision_snapshot(secret_snapshot)

    unsupported_snapshot = dict(snapshot)
    unsupported_snapshot["schema_version"] = 2
    with pytest.raises(ValueError):
        validate_revision_snapshot(unsupported_snapshot)

    assert snapshot["entity_id"] == str(workspace_id)


def test_revision_rows_reject_update_delete_truncate_and_reused_operation_entity(
    model_test_engine: Engine,
    revision_session_factory: sessionmaker[Session],
):
    actor_id = _insert_user(revision_session_factory)
    owner_id = _insert_user(revision_session_factory)
    workspace_id, operation_id = _create_workspace(
        revision_session_factory,
        actor_user_id=actor_id,
        owner_user_id=owner_id,
    )
    revision = _revisions_for_operation(revision_session_factory, operation_id)[0]

    _assert_prohibited_mutation_rejected(
        model_test_engine,
        update(EntityRevision.__table__)
        .where(
            EntityRevision.__table__.c.entity_type == revision.entity_type,
            EntityRevision.__table__.c.entity_id == revision.entity_id,
            EntityRevision.__table__.c.revision == revision.revision,
        )
        .values(action_type="CORRUPTED"),
    )
    _assert_prohibited_mutation_rejected(
        model_test_engine,
        delete(EntityRevision.__table__).where(
            EntityRevision.__table__.c.entity_type == revision.entity_type,
            EntityRevision.__table__.c.entity_id == revision.entity_id,
            EntityRevision.__table__.c.revision == revision.revision,
        ),
    )
    _assert_prohibited_mutation_rejected(
        model_test_engine,
        text("TRUNCATE TABLE public.entity_revisions"),
    )

    with pytest.raises(IntegrityError) as raised:
        with model_test_engine.begin() as connection:
            connection.execute(
                insert(EntityRevision.__table__).values(
                    entity_type=revision.entity_type,
                    entity_id=revision.entity_id,
                    revision=revision.revision + 1,
                    operation_id=operation_id,
                    actor_user_id=actor_id,
                    action_type="DUPLICATE_OPERATION_ENTITY",
                    payload_snapshot=revision.payload_snapshot,
                )
            )
    assert raised.value.orig.diag.constraint_name == "uq_entity_revisions_operation_entity"

    with revision_session_factory() as session:
        assert session.get(
            EntityRevision,
            (revision.entity_type, revision.entity_id, revision.revision),
        ) is not None
