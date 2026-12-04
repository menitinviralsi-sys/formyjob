from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from threading import Barrier, Event
from time import sleep
from uuid import UUID, uuid4

import pytest
from sqlalchemy import delete, func, insert, inspect, select, text, update
from sqlalchemy.engine import Engine
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, sessionmaker

from app.db.models.audit import ActivityLog
from app.db.models.identity import TeamWorkspace, User, WorkspaceMember
from app.services.team_workspace_ownership import (
    ClosedTeamWorkspace,
    OwnerAccountNotFound,
    OwnerTransferNotAuthorized,
    OwnerTransferRequired,
    StaleOwnershipTransfer,
    TargetMembershipNotActive,
    change_workspace_membership_status,
    create_team_workspace,
    transfer_team_workspace_ownership,
)

EXPECTED_MIGRATION_HEAD = "c3e4f5a6b7c8"


@pytest.fixture
def ownership_session_factory(
    model_test_engine: Engine,
    model_test_schema: None,
) -> sessionmaker[Session]:
    return sessionmaker(
        bind=model_test_engine,
        class_=Session,
        autoflush=False,
        expire_on_commit=False,
    )


def _insert_user(session_factory: sessionmaker[Session], global_role: str = "MEMBER") -> UUID:
    user_id = uuid4()
    with session_factory.begin() as session:
        session.add(
            User(
                id=user_id,
                email=f"{user_id}@ownership.test",
                global_role=global_role,
            )
        )
    return user_id


def _create_workspace(
    session_factory: sessionmaker[Session],
    owner_user_id: UUID,
    actor_user_id: UUID | None = None,
) -> UUID:
    return create_team_workspace(
        session_factory,
        name=f"Owner test {uuid4()}",
        owner_user_id=owner_user_id,
        actor_user_id=actor_user_id or owner_user_id,
        operation_id=uuid4(),
    )


def _insert_member(
    session_factory: sessionmaker[Session],
    workspace_id: UUID,
    user_id: UUID,
    actor_user_id: UUID,
    *,
    role: str = "MEMBER",
    status: str = "ACTIVE",
) -> UUID:
    membership_id = uuid4()
    with session_factory.begin() as session:
        session.add(
            WorkspaceMember(
                id=membership_id,
                workspace_id=workspace_id,
                user_id=user_id,
                workspace_role=role,
                status=status,
                status_changed_by=actor_user_id,
                revoked_at=func.now() if status == "REVOKED" else None,
                revoked_by=actor_user_id if status == "REVOKED" else None,
            )
        )
    return membership_id


def _assert_commit_rejected(engine: Engine, statements, expected_constraint: str) -> None:
    with engine.connect() as connection:
        transaction = connection.begin()
        try:
            for statement in statements:
                connection.execute(statement)
            with pytest.raises(IntegrityError) as raised:
                transaction.commit()
        finally:
            if transaction.is_active:
                transaction.rollback()

    assert raised.value.orig.diag.constraint_name == expected_constraint


def _owner_state(session_factory: sessionmaker[Session], workspace_id: UUID):
    with session_factory() as session:
        workspace = session.get(TeamWorkspace, workspace_id)
        assert workspace is not None
        memberships = session.scalars(
            select(WorkspaceMember)
            .where(WorkspaceMember.workspace_id == workspace_id)
            .order_by(WorkspaceMember.user_id, WorkspaceMember.created_at)
        ).all()
        active_owners = [
            member
            for member in memberships
            if member.status == "ACTIVE" and member.workspace_role == "OWNER"
        ]
        return workspace, memberships, active_owners


def test_owner_migration_has_deferred_triggers_and_keeps_partial_indexes(
    model_test_engine: Engine,
    model_test_schema: None,
):
    with model_test_engine.connect() as connection:
        assert connection.scalar(text("SELECT version_num FROM alembic_version")) == (
            EXPECTED_MIGRATION_HEAD
        )
        triggers = connection.execute(
            text(
                """
                SELECT t.tgname, t.tgdeferrable, t.tginitdeferred,
                       t.tgconstraint <> 0 AS is_constraint_trigger
                FROM pg_trigger AS t
                JOIN pg_class AS r ON r.oid = t.tgrelid
                JOIN pg_namespace AS n ON n.oid = r.relnamespace
                WHERE n.nspname = 'public'
                  AND NOT t.tgisinternal
                  AND t.tgname IN (
                      'ctrg_team_workspaces_owner_invariant',
                      'ctrg_workspace_members_owner_invariant'
                  )
                """
            )
        ).mappings()
        trigger_properties = {row["tgname"]: row for row in triggers}
        assert set(trigger_properties) == {
            "ctrg_team_workspaces_owner_invariant",
            "ctrg_workspace_members_owner_invariant",
        }
        assert all(
            row["tgdeferrable"] and row["tginitdeferred"] and row["is_constraint_trigger"]
            for row in trigger_properties.values()
        )

        functions = set(
            connection.scalars(
                text(
                    """
                    SELECT p.proname
                    FROM pg_proc AS p
                    JOIN pg_namespace AS n ON n.oid = p.pronamespace
                    WHERE n.nspname = 'public'
                      AND p.proname IN (
                          'assert_team_workspace_owner_invariant',
                          'guard_closed_team_workspace_membership',
                          'preserve_team_workspace_membership_history'
                      )
                    """
                )
            )
        )

    assert functions == {
        "assert_team_workspace_owner_invariant",
        "guard_closed_team_workspace_membership",
        "preserve_team_workspace_membership_history",
    }

    indexes = {
        index["name"]: index
        for index in inspect(model_test_engine).get_indexes("workspace_members")
    }
    assert indexes["ux_workspace_members_active_owner"]["unique"]
    assert indexes["ux_workspace_members_active_user"]["unique"]


def test_workspace_creation_assigns_explicit_owner_and_preserves_global_roles(
    ownership_session_factory: sessionmaker[Session],
):
    creator_id = _insert_user(ownership_session_factory, "ADMIN")
    owner_id = _insert_user(ownership_session_factory, "PERSONAL")
    workspace_id = _create_workspace(ownership_session_factory, owner_id, creator_id)

    workspace, memberships, active_owners = _owner_state(
        ownership_session_factory,
        workspace_id,
    )
    assert workspace.owner_user_id == owner_id
    assert len(active_owners) == 1
    assert active_owners[0].user_id == owner_id
    assert active_owners[0].workspace_role == "OWNER"
    assert all(member.user_id != creator_id for member in memberships)

    with ownership_session_factory() as session:
        assert session.get(User, creator_id).global_role == "ADMIN"
        assert session.get(User, owner_id).global_role == "PERSONAL"
        audit = session.scalar(
            select(ActivityLog).where(
                ActivityLog.target_entity_id == workspace_id,
                ActivityLog.action_type == "TEAM_WORKSPACE_CREATED",
            )
        )
        assert audit is not None


def test_creation_with_invalid_owner_fails_without_creating_workspace(
    ownership_session_factory: sessionmaker[Session],
):
    creator_id = _insert_user(ownership_session_factory)

    with pytest.raises(OwnerAccountNotFound):
        create_team_workspace(
            ownership_session_factory,
            name=f"Invalid owner {uuid4()}",
            owner_user_id=uuid4(),
            actor_user_id=creator_id,
            operation_id=uuid4(),
        )


def test_workspace_and_owner_membership_rollback_if_membership_insert_fails(
    ownership_session_factory: sessionmaker[Session],
):
    owner_id = _insert_user(ownership_session_factory)
    workspace_name = f"Rollback creation {uuid4()}"

    with pytest.raises(IntegrityError):
        create_team_workspace(
            ownership_session_factory,
            name=workspace_name,
            owner_user_id=owner_id,
            actor_user_id=uuid4(),
            operation_id=uuid4(),
        )

    with ownership_session_factory() as session:
        assert session.scalar(
            select(func.count())
            .select_from(TeamWorkspace)
            .where(TeamWorkspace.name == workspace_name)
        ) == 0


def test_workspace_without_owner_is_rejected_at_commit(
    model_test_engine: Engine,
    ownership_session_factory: sessionmaker[Session],
):
    owner_id = _insert_user(ownership_session_factory)
    workspace_id = uuid4()

    _assert_commit_rejected(
        model_test_engine,
        [
            insert(TeamWorkspace.__table__).values(
                id=workspace_id,
                name=f"Missing owner {workspace_id}",
                owner_user_id=owner_id,
            )
        ],
        "ck_team_workspace_owner_invariant",
    )


def test_owner_reference_without_matching_membership_is_rejected_at_commit(
    model_test_engine: Engine,
    ownership_session_factory: sessionmaker[Session],
):
    owner_id = _insert_user(ownership_session_factory)
    different_user_id = _insert_user(ownership_session_factory)
    workspace_id = uuid4()

    _assert_commit_rejected(
        model_test_engine,
        [
            insert(TeamWorkspace.__table__).values(
                id=workspace_id,
                name=f"Mismatched owner {workspace_id}",
                owner_user_id=owner_id,
            ),
            insert(WorkspaceMember.__table__).values(
                id=uuid4(),
                workspace_id=workspace_id,
                user_id=different_user_id,
                workspace_role="OWNER",
                status="ACTIVE",
                status_changed_by=different_user_id,
            ),
        ],
        "ck_team_workspace_owner_invariant",
    )


def test_direct_owner_reference_change_without_matching_membership_is_rejected(
    model_test_engine: Engine,
    ownership_session_factory: sessionmaker[Session],
):
    owner_id = _insert_user(ownership_session_factory)
    target_id = _insert_user(ownership_session_factory)
    workspace_id = _create_workspace(ownership_session_factory, owner_id)
    _insert_member(ownership_session_factory, workspace_id, target_id, owner_id)

    _assert_commit_rejected(
        model_test_engine,
        [
            update(TeamWorkspace.__table__)
            .where(TeamWorkspace.__table__.c.id == workspace_id)
            .values(owner_user_id=target_id)
        ],
        "ck_team_workspace_owner_invariant",
    )


@pytest.mark.parametrize("status", ["SUSPENDED", "REVOKED"])
def test_direct_owner_status_change_without_transfer_is_rejected(
    model_test_engine: Engine,
    ownership_session_factory: sessionmaker[Session],
    status: str,
):
    owner_id = _insert_user(ownership_session_factory)
    workspace_id = _create_workspace(ownership_session_factory, owner_id)
    values = {"status": status}
    if status == "REVOKED":
        values.update(revoked_at=func.now(), revoked_by=owner_id)

    _assert_commit_rejected(
        model_test_engine,
        [
            update(WorkspaceMember.__table__)
            .where(
                WorkspaceMember.__table__.c.workspace_id == workspace_id,
                WorkspaceMember.__table__.c.user_id == owner_id,
            )
            .values(**values)
        ],
        "ck_team_workspace_owner_invariant",
    )


def test_direct_owner_role_change_without_owner_reference_update_is_rejected(
    model_test_engine: Engine,
    ownership_session_factory: sessionmaker[Session],
):
    owner_id = _insert_user(ownership_session_factory)
    target_id = _insert_user(ownership_session_factory)
    workspace_id = _create_workspace(ownership_session_factory, owner_id)
    target_membership_id = _insert_member(
        ownership_session_factory,
        workspace_id,
        target_id,
        owner_id,
    )
    with ownership_session_factory() as session:
        owner_membership_id = session.scalar(
            select(WorkspaceMember.id).where(
                WorkspaceMember.workspace_id == workspace_id,
                WorkspaceMember.user_id == owner_id,
            )
        )

    _assert_commit_rejected(
        model_test_engine,
        [
            update(WorkspaceMember.__table__)
            .where(WorkspaceMember.__table__.c.id == owner_membership_id)
            .values(workspace_role="MEMBER"),
            update(WorkspaceMember.__table__)
            .where(WorkspaceMember.__table__.c.id == target_membership_id)
            .values(workspace_role="OWNER"),
        ],
        "ck_team_workspace_owner_invariant",
    )


def test_deferred_trigger_allows_intermediate_transfer_state(
    ownership_session_factory: sessionmaker[Session],
):
    owner_id = _insert_user(ownership_session_factory)
    new_owner_id = _insert_user(ownership_session_factory)
    workspace_id = _create_workspace(ownership_session_factory, owner_id)
    _insert_member(ownership_session_factory, workspace_id, new_owner_id, owner_id)

    with ownership_session_factory() as session:
        with session.begin():
            session.execute(text("SET CONSTRAINTS ALL DEFERRED"))
            workspace = session.scalar(
                select(TeamWorkspace)
                .where(TeamWorkspace.id == workspace_id)
                .with_for_update()
            )
            members = {
                member.user_id: member
                for member in session.scalars(
                    select(WorkspaceMember)
                    .where(WorkspaceMember.workspace_id == workspace_id)
                    .order_by(WorkspaceMember.user_id)
                    .with_for_update()
                )
            }
            members[owner_id].workspace_role = "MEMBER"
            session.flush()
            members[new_owner_id].workspace_role = "OWNER"
            session.flush()
            assert workspace.owner_user_id == owner_id
            assert members[new_owner_id].workspace_role == "OWNER"

            workspace.owner_user_id = new_owner_id

    workspace, _, active_owners = _owner_state(ownership_session_factory, workspace_id)
    assert workspace.owner_user_id == new_owner_id
    assert len(active_owners) == 1
    assert active_owners[0].user_id == new_owner_id


def test_owner_transfer_is_atomic_preserves_membership_and_does_not_change_global_role(
    ownership_session_factory: sessionmaker[Session],
):
    old_owner_id = _insert_user(ownership_session_factory, "MEMBER")
    new_owner_id = _insert_user(ownership_session_factory, "PERSONAL")
    actor_id = _insert_user(ownership_session_factory, "ADMIN")
    workspace_id = _create_workspace(ownership_session_factory, old_owner_id, actor_id)
    new_membership_id = _insert_member(
        ownership_session_factory,
        workspace_id,
        new_owner_id,
        actor_id,
        role="ADMIN",
    )

    transfer_team_workspace_ownership(
        ownership_session_factory,
        workspace_id=workspace_id,
        expected_owner_user_id=old_owner_id,
        new_owner_user_id=new_owner_id,
        actor_user_id=old_owner_id,
        operation_id=uuid4(),
    )

    workspace, memberships, active_owners = _owner_state(
        ownership_session_factory,
        workspace_id,
    )
    assert workspace.owner_user_id == new_owner_id
    assert len(active_owners) == 1
    assert active_owners[0].user_id == new_owner_id
    by_user = {membership.user_id: membership for membership in memberships}
    assert by_user[old_owner_id].workspace_role == "MEMBER"
    assert by_user[old_owner_id].status == "ACTIVE"
    assert by_user[new_owner_id].id == new_membership_id
    assert by_user[new_owner_id].workspace_role == "OWNER"
    assert len(memberships) == 2
    assert workspace.revision == 2
    assert by_user[old_owner_id].revision == 2
    assert by_user[new_owner_id].revision == 2

    with ownership_session_factory() as session:
        assert session.get(User, new_owner_id).global_role == "PERSONAL"
        assert session.get(User, old_owner_id).global_role == "MEMBER"
        audit = session.scalar(
            select(ActivityLog).where(
                ActivityLog.target_entity_id == workspace_id,
                ActivityLog.action_type == "TEAM_WORKSPACE_OWNER_TRANSFERRED",
            )
        )
        assert audit is not None
        assert audit.previous_state["owner_user_id"] == str(old_owner_id)
        assert audit.resulting_state["owner_user_id"] == str(new_owner_id)


def test_transfer_can_revoke_former_owner_in_the_same_transaction(
    ownership_session_factory: sessionmaker[Session],
):
    old_owner_id = _insert_user(ownership_session_factory)
    new_owner_id = _insert_user(ownership_session_factory)
    actor_id = _insert_user(ownership_session_factory)
    workspace_id = _create_workspace(ownership_session_factory, old_owner_id)
    _insert_member(ownership_session_factory, workspace_id, new_owner_id, actor_id)

    transfer_team_workspace_ownership(
        ownership_session_factory,
        workspace_id=workspace_id,
        expected_owner_user_id=old_owner_id,
        new_owner_user_id=new_owner_id,
        actor_user_id=old_owner_id,
        operation_id=uuid4(),
        former_owner_status="REVOKED",
    )

    workspace, memberships, active_owners = _owner_state(
        ownership_session_factory,
        workspace_id,
    )
    former_owner = next(member for member in memberships if member.user_id == old_owner_id)
    assert workspace.owner_user_id == new_owner_id
    assert len(active_owners) == 1 and active_owners[0].user_id == new_owner_id
    assert former_owner.workspace_role == "MEMBER"
    assert former_owner.status == "REVOKED"
    assert former_owner.revoked_at is not None
    assert former_owner.revoked_by == old_owner_id


def test_invalid_or_stale_transfer_is_rejected_without_state_change(
    ownership_session_factory: sessionmaker[Session],
):
    old_owner_id = _insert_user(ownership_session_factory)
    new_owner_id = _insert_user(ownership_session_factory)
    workspace_id = _create_workspace(ownership_session_factory, old_owner_id)
    _insert_member(ownership_session_factory, workspace_id, new_owner_id, old_owner_id)

    with pytest.raises(TargetMembershipNotActive):
        transfer_team_workspace_ownership(
            ownership_session_factory,
            workspace_id=workspace_id,
            expected_owner_user_id=old_owner_id,
            new_owner_user_id=uuid4(),
            actor_user_id=old_owner_id,
            operation_id=uuid4(),
        )
    with pytest.raises(StaleOwnershipTransfer):
        transfer_team_workspace_ownership(
            ownership_session_factory,
            workspace_id=workspace_id,
            expected_owner_user_id=uuid4(),
            new_owner_user_id=new_owner_id,
            actor_user_id=old_owner_id,
            operation_id=uuid4(),
        )

    workspace, _, active_owners = _owner_state(ownership_session_factory, workspace_id)
    assert workspace.owner_user_id == old_owner_id
    assert len(active_owners) == 1 and active_owners[0].user_id == old_owner_id


def test_transfer_to_inactive_membership_is_rejected(
    ownership_session_factory: sessionmaker[Session],
):
    old_owner_id = _insert_user(ownership_session_factory)
    candidate_id = _insert_user(ownership_session_factory)
    workspace_id = _create_workspace(ownership_session_factory, old_owner_id)
    _insert_member(
        ownership_session_factory,
        workspace_id,
        candidate_id,
        old_owner_id,
        status="SUSPENDED",
    )

    with pytest.raises(TargetMembershipNotActive):
        transfer_team_workspace_ownership(
            ownership_session_factory,
            workspace_id=workspace_id,
            expected_owner_user_id=old_owner_id,
            new_owner_user_id=candidate_id,
            actor_user_id=old_owner_id,
            operation_id=uuid4(),
        )


def test_transfer_to_same_owner_is_idempotent(
    ownership_session_factory: sessionmaker[Session],
):
    owner_id = _insert_user(ownership_session_factory)
    workspace_id = _create_workspace(ownership_session_factory, owner_id)
    workspace, memberships, _ = _owner_state(ownership_session_factory, workspace_id)
    initial_revision = workspace.revision
    initial_membership_revision = memberships[0].revision

    transfer_team_workspace_ownership(
        ownership_session_factory,
        workspace_id=workspace_id,
        expected_owner_user_id=owner_id,
        new_owner_user_id=owner_id,
        actor_user_id=owner_id,
        operation_id=uuid4(),
    )

    workspace, memberships, active_owners = _owner_state(
        ownership_session_factory,
        workspace_id,
    )
    assert workspace.revision == initial_revision
    assert memberships[0].revision == initial_membership_revision
    assert len(active_owners) == 1


def test_non_owner_transfer_is_rejected_without_state_change(
    ownership_session_factory: sessionmaker[Session],
):
    old_owner_id = _insert_user(ownership_session_factory)
    new_owner_id = _insert_user(ownership_session_factory)
    non_owner_id = _insert_user(ownership_session_factory)
    workspace_id = _create_workspace(ownership_session_factory, old_owner_id)
    _insert_member(ownership_session_factory, workspace_id, new_owner_id, old_owner_id)

    with pytest.raises(OwnerTransferNotAuthorized):
        transfer_team_workspace_ownership(
            ownership_session_factory,
            workspace_id=workspace_id,
            expected_owner_user_id=old_owner_id,
            new_owner_user_id=new_owner_id,
            actor_user_id=non_owner_id,
            operation_id=uuid4(),
        )

    workspace, _, active_owners = _owner_state(ownership_session_factory, workspace_id)
    assert workspace.owner_user_id == old_owner_id
    assert len(active_owners) == 1 and active_owners[0].user_id == old_owner_id


@pytest.mark.parametrize("status", ["SUSPENDED", "REVOKED"])
def test_active_owner_cannot_be_suspended_or_revoked_without_transfer(
    ownership_session_factory: sessionmaker[Session],
    status: str,
):
    owner_id = _insert_user(ownership_session_factory)
    workspace_id = _create_workspace(ownership_session_factory, owner_id)

    with pytest.raises(OwnerTransferRequired):
        change_workspace_membership_status(
            ownership_session_factory,
            workspace_id=workspace_id,
            user_id=owner_id,
            actor_user_id=owner_id,
            operation_id=uuid4(),
            status=status,
        )

    workspace, _, active_owners = _owner_state(ownership_session_factory, workspace_id)
    assert workspace.owner_user_id == owner_id
    assert len(active_owners) == 1 and active_owners[0].user_id == owner_id


def test_non_owner_revocation_preserves_membership_row(
    ownership_session_factory: sessionmaker[Session],
):
    owner_id = _insert_user(ownership_session_factory)
    member_id = _insert_user(ownership_session_factory)
    workspace_id = _create_workspace(ownership_session_factory, owner_id)
    membership_id = _insert_member(
        ownership_session_factory,
        workspace_id,
        member_id,
        owner_id,
    )

    change_workspace_membership_status(
        ownership_session_factory,
        workspace_id=workspace_id,
        user_id=member_id,
        actor_user_id=owner_id,
        operation_id=uuid4(),
        status="REVOKED",
    )

    _, memberships, active_owners = _owner_state(ownership_session_factory, workspace_id)
    revoked = next(membership for membership in memberships if membership.id == membership_id)
    assert revoked.status == "REVOKED"
    assert revoked.revoked_at is not None
    assert revoked.revoked_by == owner_id
    assert len(active_owners) == 1 and active_owners[0].user_id == owner_id


def test_workspace_closure_retains_owner_and_blocks_membership_changes(
    model_test_engine: Engine,
    ownership_session_factory: sessionmaker[Session],
):
    owner_id = _insert_user(ownership_session_factory)
    member_id = _insert_user(ownership_session_factory)
    workspace_id = _create_workspace(ownership_session_factory, owner_id)
    _insert_member(ownership_session_factory, workspace_id, member_id, owner_id)
    with ownership_session_factory.begin() as session:
        workspace = session.scalar(
            select(TeamWorkspace)
            .where(TeamWorkspace.id == workspace_id)
            .with_for_update()
        )
        workspace.status = "CLOSED"

    workspace, _, active_owners = _owner_state(ownership_session_factory, workspace_id)
    assert workspace.status == "CLOSED"
    assert len(active_owners) == 1 and active_owners[0].user_id == owner_id

    with pytest.raises(ClosedTeamWorkspace):
        transfer_team_workspace_ownership(
            ownership_session_factory,
            workspace_id=workspace_id,
            expected_owner_user_id=owner_id,
            new_owner_user_id=member_id,
            actor_user_id=owner_id,
            operation_id=uuid4(),
        )

    with pytest.raises(ClosedTeamWorkspace):
        change_workspace_membership_status(
            ownership_session_factory,
            workspace_id=workspace_id,
            user_id=member_id,
            actor_user_id=owner_id,
            operation_id=uuid4(),
            status="SUSPENDED",
        )

    with model_test_engine.connect() as connection:
        transaction = connection.begin()
        try:
            with pytest.raises(IntegrityError) as raised:
                connection.execute(
                    insert(WorkspaceMember.__table__).values(
                        id=uuid4(),
                        workspace_id=workspace_id,
                        user_id=uuid4(),
                        workspace_role="MEMBER",
                        status="ACTIVE",
                        status_changed_by=owner_id,
                    )
                )
            assert (
                raised.value.orig.diag.constraint_name
                == "ck_team_workspace_closed_membership_change"
            )
        finally:
            if transaction.is_active:
                transaction.rollback()


def test_membership_delete_and_truncate_are_rejected(
    model_test_engine: Engine,
    ownership_session_factory: sessionmaker[Session],
):
    owner_id = _insert_user(ownership_session_factory)
    workspace_id = _create_workspace(ownership_session_factory, owner_id)
    with ownership_session_factory() as session:
        membership_id = session.scalar(
            select(WorkspaceMember.id).where(
                WorkspaceMember.workspace_id == workspace_id,
                WorkspaceMember.user_id == owner_id,
            )
        )

    with model_test_engine.connect() as connection:
        transaction = connection.begin()
        try:
            with pytest.raises(IntegrityError) as raised:
                connection.execute(
                    delete(WorkspaceMember.__table__).where(
                        WorkspaceMember.__table__.c.id == membership_id
                    )
                )
            assert raised.value.orig.diag.constraint_name == (
                "ck_workspace_members_history_preserved"
            )
        finally:
            if transaction.is_active:
                transaction.rollback()

        transaction = connection.begin()
        try:
            with pytest.raises(IntegrityError) as raised:
                connection.execute(text("TRUNCATE TABLE workspace_members"))
            assert raised.value.orig.diag.constraint_name == (
                "ck_workspace_members_history_preserved"
            )
        finally:
            if transaction.is_active:
                transaction.rollback()


def test_two_workspaces_with_distinct_owners_are_valid(
    ownership_session_factory: sessionmaker[Session],
):
    first_owner = _insert_user(ownership_session_factory)
    second_owner = _insert_user(ownership_session_factory)
    first_workspace = _create_workspace(ownership_session_factory, first_owner)
    second_workspace = _create_workspace(ownership_session_factory, second_owner)

    first, _, first_owners = _owner_state(ownership_session_factory, first_workspace)
    second, _, second_owners = _owner_state(ownership_session_factory, second_workspace)
    assert first.owner_user_id == first_owner
    assert second.owner_user_id == second_owner
    assert len(first_owners) == len(second_owners) == 1
    assert first_owners[0].user_id != second_owners[0].user_id


def test_concurrent_transfers_serialize_and_reject_stale_owner(
    ownership_session_factory: sessionmaker[Session],
):
    owner_id = _insert_user(ownership_session_factory)
    first_candidate = _insert_user(ownership_session_factory, "PERSONAL")
    second_candidate = _insert_user(ownership_session_factory, "ADMIN")
    actor_id = _insert_user(ownership_session_factory)
    workspace_id = _create_workspace(ownership_session_factory, owner_id)
    _insert_member(ownership_session_factory, workspace_id, first_candidate, actor_id)
    _insert_member(ownership_session_factory, workspace_id, second_candidate, actor_id)
    start = Barrier(2)

    def transfer(candidate_id: UUID):
        start.wait(timeout=10)
        try:
            transfer_team_workspace_ownership(
                ownership_session_factory,
                workspace_id=workspace_id,
                expected_owner_user_id=owner_id,
                new_owner_user_id=candidate_id,
                actor_user_id=owner_id,
                operation_id=uuid4(),
            )
        except StaleOwnershipTransfer:
            return "stale"
        return "transferred"

    with ThreadPoolExecutor(max_workers=2) as executor:
        futures = [
            executor.submit(transfer, candidate)
            for candidate in (first_candidate, second_candidate)
        ]
        outcomes = [future.result(timeout=20) for future in futures]

    assert sorted(outcomes) == ["stale", "transferred"]
    workspace, _, active_owners = _owner_state(ownership_session_factory, workspace_id)
    assert workspace.owner_user_id in {first_candidate, second_candidate}
    assert len(active_owners) == 1
    assert active_owners[0].user_id == workspace.owner_user_id
    with ownership_session_factory() as session:
        assert session.get(User, first_candidate).global_role == "PERSONAL"
        assert session.get(User, second_candidate).global_role == "ADMIN"


@pytest.mark.parametrize("status", ["SUSPENDED", "REVOKED"])
def test_concurrent_transfer_and_owner_status_change_preserve_invariant(
    ownership_session_factory: sessionmaker[Session],
    status: str,
):
    owner_id = _insert_user(ownership_session_factory)
    target_id = _insert_user(ownership_session_factory)
    actor_id = _insert_user(ownership_session_factory)
    workspace_id = _create_workspace(ownership_session_factory, owner_id)
    _insert_member(ownership_session_factory, workspace_id, target_id, actor_id)
    start = Barrier(2)

    def transfer():
        start.wait(timeout=10)
        transfer_team_workspace_ownership(
            ownership_session_factory,
            workspace_id=workspace_id,
            expected_owner_user_id=owner_id,
            new_owner_user_id=target_id,
            actor_user_id=owner_id,
            operation_id=uuid4(),
        )
        return "transferred"

    def suspend_old_owner():
        start.wait(timeout=10)
        try:
            change_workspace_membership_status(
                ownership_session_factory,
                workspace_id=workspace_id,
                user_id=owner_id,
                actor_user_id=actor_id,
                operation_id=uuid4(),
                status=status,
            )
        except OwnerTransferRequired:
            return "protected"
        return "suspended"

    with ThreadPoolExecutor(max_workers=2) as executor:
        transfer_future = executor.submit(transfer)
        suspension_future = executor.submit(suspend_old_owner)
        assert transfer_future.result(timeout=20) == "transferred"
        assert suspension_future.result(timeout=20) in {"protected", "suspended"}

    workspace, memberships, active_owners = _owner_state(
        ownership_session_factory,
        workspace_id,
    )
    former_owner = next(member for member in memberships if member.user_id == owner_id)
    assert workspace.owner_user_id == target_id
    assert len(active_owners) == 1 and active_owners[0].user_id == target_id
    assert former_owner.workspace_role == "MEMBER"
    assert former_owner.status in {"ACTIVE", status}
    if former_owner.status == "REVOKED":
        assert former_owner.revoked_at is not None
        assert former_owner.revoked_by == actor_id


def test_workspace_creation_serializes_with_conflicting_owner_membership_insert(
    model_test_engine: Engine,
    ownership_session_factory: sessionmaker[Session],
):
    owner_id = _insert_user(ownership_session_factory)
    competing_owner_id = _insert_user(ownership_session_factory)
    workspace_id = uuid4()
    workspace_inserted = Event()
    membership_attempting = Event()

    def insert_competing_owner():
        assert workspace_inserted.wait(timeout=10)
        with model_test_engine.connect() as connection:
            transaction = connection.begin()
            try:
                membership_attempting.set()
                connection.execute(
                    insert(WorkspaceMember.__table__).values(
                        id=uuid4(),
                        workspace_id=workspace_id,
                        user_id=competing_owner_id,
                        workspace_role="OWNER",
                        status="ACTIVE",
                        status_changed_by=competing_owner_id,
                    )
                )
                transaction.commit()
                return "committed"
            except IntegrityError as error:
                if transaction.is_active:
                    transaction.rollback()
                return error.orig.diag.constraint_name

    with ThreadPoolExecutor(max_workers=1) as executor:
        competing_future = executor.submit(insert_competing_owner)
        with model_test_engine.connect() as connection:
            transaction = connection.begin()
            try:
                connection.execute(
                    insert(TeamWorkspace.__table__).values(
                        id=workspace_id,
                        name=f"Concurrent creation {workspace_id}",
                        owner_user_id=owner_id,
                    )
                )
                workspace_inserted.set()
                assert membership_attempting.wait(timeout=10)
                sleep(0.15)
                blocked_by_uncommitted_workspace = not competing_future.done()
                connection.execute(
                    insert(WorkspaceMember.__table__).values(
                        id=uuid4(),
                        workspace_id=workspace_id,
                        user_id=owner_id,
                        workspace_role="OWNER",
                        status="ACTIVE",
                        status_changed_by=owner_id,
                    )
                )
                transaction.commit()
            except Exception:
                if transaction.is_active:
                    transaction.rollback()
                raise

        competing_result = competing_future.result(timeout=20)
        if blocked_by_uncommitted_workspace:
            assert competing_result == "ux_workspace_members_active_owner"
        else:
            assert competing_result == "workspace_members_workspace_id_fkey"

    workspace, _, active_owners = _owner_state(ownership_session_factory, workspace_id)
    assert workspace.owner_user_id == owner_id
    assert len(active_owners) == 1 and active_owners[0].user_id == owner_id
