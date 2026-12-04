from __future__ import annotations

from datetime import datetime, timedelta, timezone
from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import func, select
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import Settings
from app.core.tokens import create_access_token
from app.db.models.identity import (
    PersonalWorkspace,
    TeamWorkspace,
    User,
    WorkspaceMember,
)
from app.db.models.matters import FollowUp, Matter, Task
from app.db.models.sync import EntityRevision
from app.main import app
from app.services.authentication import provision_user


@pytest.fixture
def follow_up_session_factory(
    model_test_engine: Engine,
    model_test_schema: None,
) -> sessionmaker[Session]:
    return sessionmaker(
        bind=model_test_engine,
        class_=Session,
        autoflush=False,
        expire_on_commit=False,
    )


@pytest.fixture
def follow_up_settings(model_test_engine: Engine) -> Settings:
    return Settings(
        database_url=str(model_test_engine.url),
        app_env="test",
        jwt_secret_key="test-only-jwt-secret-not-a-production-secret",
        jwt_issuer="TUNTAS",
        jwt_audience="tuntas-api",
    )


def _user(factory: sessionmaker[Session], user_id: UUID) -> User:
    with factory() as session:
        return session.get(User, user_id)


def _token(settings: Settings, user: User) -> str:
    token, _ = create_access_token(
        settings,
        user_id=user.id,
        email=user.email,
        global_role=user.global_role,
    )
    return token


def _personal_matter(
    factory: sessionmaker[Session],
    owner_id: UUID,
) -> tuple[UUID, UUID]:
    with factory.begin() as session:
        workspace = session.scalar(
            select(PersonalWorkspace).where(PersonalWorkspace.owner_user_id == owner_id)
        )
        matter_id = uuid4()
        session.add(
            Matter(
                id=matter_id,
                owner_user_id=owner_id,
                creator_user_id=owner_id,
                personal_workspace_id=workspace.id,
                team_workspace_id=None,
                category="PERSONAL",
                priority="MEDIUM",
                status="OPEN",
                title="Personal FollowUp Matter",
                revision=1,
            )
        )
    return workspace.id, matter_id


def _team_matter(
    factory: sessionmaker[Session],
    owner_id: UUID,
    member_ids: list[UUID],
    *,
    status: str = "ACTIVE",
) -> tuple[UUID, UUID]:
    workspace_id = uuid4()
    matter_id = uuid4()
    with factory.begin() as session:
        session.add(
            TeamWorkspace(
                id=workspace_id,
                name=f"FollowUp team {uuid4()}",
                owner_user_id=owner_id,
                status="ACTIVE",
                revision=1,
            )
        )
        session.flush()
        session.add(
            WorkspaceMember(
                id=uuid4(),
                workspace_id=workspace_id,
                user_id=owner_id,
                workspace_role="OWNER",
                status="ACTIVE",
                status_changed_by=owner_id,
                revision=1,
            )
        )
        for member_id in member_ids:
            session.add(
                WorkspaceMember(
                    id=uuid4(),
                    workspace_id=workspace_id,
                    user_id=member_id,
                    workspace_role="MEMBER",
                    status="ACTIVE",
                    status_changed_by=owner_id,
                    revision=1,
                )
            )
        session.flush()
        session.add(
            Matter(
                id=matter_id,
                owner_user_id=owner_id,
                creator_user_id=owner_id,
                personal_workspace_id=None,
                team_workspace_id=workspace_id,
                category="PROJECT",
                priority="MEDIUM",
                status="OPEN",
                title="Team FollowUp Matter",
                revision=1,
            )
        )
        session.flush()
        if status != "ACTIVE":
            session.execute(
                TeamWorkspace.__table__.update()
                .where(TeamWorkspace.__table__.c.id == workspace_id)
                .values(status=status)
            )
    return workspace_id, matter_id


def test_personal_follow_up_create_reschedule_complete_restore_and_filters(
    follow_up_session_factory: sessionmaker[Session],
    follow_up_settings: Settings,
):
    owner_id = provision_user(
        follow_up_session_factory,
        email=f"{uuid4()}@follow-owner.example",
        password="Owner-password",
        global_role="PERSONAL",
    )
    other_id = provision_user(
        follow_up_session_factory,
        email=f"{uuid4()}@follow-other.example",
        password="Other-password",
        global_role="PERSONAL",
    )
    _, matter_id = _personal_matter(follow_up_session_factory, owner_id)
    owner = _user(follow_up_session_factory, owner_id)
    other = _user(follow_up_session_factory, other_id)
    owner_token = _token(follow_up_settings, owner)
    other_token = _token(follow_up_settings, other)
    client = TestClient(app)

    original_due = datetime.now(timezone.utc) + timedelta(days=5)
    create_operation = uuid4()
    create = client.post(
        f"/api/v1/matters/{matter_id}/follow-ups",
        headers={"Authorization": f"Bearer {owner_token}"},
        json={
            "operation_id": str(create_operation),
            "note": "Call back tomorrow",
            "status": "PENDING",
            "due_at": original_due.isoformat(),
        },
    )
    assert create.status_code == 201
    follow_up_id = create.json()["id"]
    assert create.json()["owner_user_id"] == str(owner_id)

    replay = client.post(
        f"/api/v1/matters/{matter_id}/follow-ups",
        headers={"Authorization": f"Bearer {owner_token}"},
        json={
            "operation_id": str(create_operation),
            "note": "Call back tomorrow",
            "status": "PENDING",
            "due_at": original_due.isoformat(),
        },
    )
    assert replay.status_code == 201
    assert replay.json()["id"] == follow_up_id

    other_read = client.get(
        f"/api/v1/follow-ups/{follow_up_id}",
        headers={"Authorization": f"Bearer {other_token}"},
    )
    assert other_read.status_code == 404

    reschedule_operation = uuid4()
    rescheduled = client.patch(
        f"/api/v1/follow-ups/{follow_up_id}",
        headers={"Authorization": f"Bearer {owner_token}"},
        json={
            "operation_id": str(reschedule_operation),
            "base_revision": 1,
            "due_at": (original_due + timedelta(days=2)).isoformat(),
        },
    )
    assert rescheduled.status_code == 200
    assert rescheduled.json()["revision"] == 2
    assert rescheduled.json()["previous_due_at"] == create.json()["due_at"]

    replay_reschedule = client.patch(
        f"/api/v1/follow-ups/{follow_up_id}",
        headers={"Authorization": f"Bearer {owner_token}"},
        json={
            "operation_id": str(reschedule_operation),
            "base_revision": 1,
            "due_at": (original_due + timedelta(days=2)).isoformat(),
        },
    )
    assert replay_reschedule.status_code == 200
    assert replay_reschedule.json()["revision"] == 2

    stale = client.patch(
        f"/api/v1/follow-ups/{follow_up_id}",
        headers={"Authorization": f"Bearer {owner_token}"},
        json={
            "operation_id": str(uuid4()),
            "base_revision": 99,
            "note": "Stale",
        },
    )
    assert stale.status_code == 409
    assert stale.json()["error_code"] == "REVISION_CONFLICT"
    assert stale.json()["base_revision"] == 99
    assert stale.json()["server_revision"] == 2

    complete = client.patch(
        f"/api/v1/follow-ups/{follow_up_id}",
        headers={"Authorization": f"Bearer {owner_token}"},
        json={
            "operation_id": str(uuid4()),
            "base_revision": 2,
            "status": "COMPLETED",
        },
    )
    assert complete.status_code == 200
    assert complete.json()["completed_at"] is not None

    reopen = client.patch(
        f"/api/v1/follow-ups/{follow_up_id}",
        headers={"Authorization": f"Bearer {owner_token}"},
        json={
            "operation_id": str(uuid4()),
            "base_revision": 3,
            "status": "PENDING",
        },
    )
    assert reopen.status_code == 200
    assert reopen.json()["completed_at"] is None

    stale_delete = client.delete(
        f"/api/v1/follow-ups/{follow_up_id}",
        headers={"Authorization": f"Bearer {owner_token}"},
        params={
            "operation_id": str(uuid4()),
            "base_revision": reopen.json()["revision"] - 1,
        },
    )
    assert stale_delete.status_code == 409
    assert stale_delete.json()["error_code"] == "REVISION_CONFLICT"
    assert stale_delete.json()["server_revision"] == reopen.json()["revision"]
    assert stale_delete.json()["server_entity"]["deleted_at"] is None

    deleted = client.delete(
        f"/api/v1/follow-ups/{follow_up_id}",
        headers={"Authorization": f"Bearer {owner_token}"},
        params={
            "operation_id": str(uuid4()),
            "base_revision": reopen.json()["revision"],
        },
    )
    assert deleted.status_code == 200
    assert deleted.json()["result_revision"] == reopen.json()["revision"] + 1

    repeated_delete = client.delete(
        f"/api/v1/follow-ups/{follow_up_id}",
        headers={"Authorization": f"Bearer {owner_token}"},
        params={
            "operation_id": str(uuid4()),
            "base_revision": deleted.json()["result_revision"],
        },
    )
    assert repeated_delete.status_code == 200

    restored = client.post(
        f"/api/v1/follow-ups/{follow_up_id}/restore",
        headers={"Authorization": f"Bearer {owner_token}"},
        params={"operation_id": str(uuid4())},
    )
    assert restored.status_code == 200
    assert restored.json()["deleted_at"] is None

    list_result = client.get(
        f"/api/v1/matters/{matter_id}/follow-ups",
        headers={"Authorization": f"Bearer {owner_token}"},
        params={"status": "PENDING", "upcoming": "true"},
    )
    assert list_result.status_code == 200
    assert len(list_result.json()) >= 1

    with follow_up_session_factory() as session:
        follow_up = session.get(FollowUp, follow_up_id)
        revision_count = session.scalar(
            select(func.count()).select_from(EntityRevision).where(
                EntityRevision.entity_type == "follow_up",
                EntityRevision.entity_id == follow_up_id,
            )
        )
        delete_revision = session.scalar(
            select(EntityRevision).where(
                EntityRevision.entity_type == "follow_up",
                EntityRevision.entity_id == follow_up_id,
                EntityRevision.action_type == "FOLLOW_UP_SOFT_DELETED",
            )
        )
        restore_revision = session.scalar(
            select(EntityRevision).where(
                EntityRevision.entity_type == "follow_up",
                EntityRevision.entity_id == follow_up_id,
                EntityRevision.action_type == "FOLLOW_UP_RESTORED",
            )
        )
    assert follow_up.revision == 6
    assert revision_count == 6
    assert delete_revision.payload_snapshot["snapshot_type"] == "FULL"
    assert restore_revision.payload_snapshot["snapshot_type"] == "FULL"


def test_team_task_follow_up_scope_and_cross_matter_rejection(
    follow_up_session_factory: sessionmaker[Session],
    follow_up_settings: Settings,
):
    owner_id = provision_user(
        follow_up_session_factory,
        email=f"{uuid4()}@team-follow-owner.example",
        password="Owner-password",
        global_role="MEMBER",
    )
    member_id = provision_user(
        follow_up_session_factory,
        email=f"{uuid4()}@team-follow-member.example",
        password="Member-password",
        global_role="MEMBER",
    )
    outsider_id = provision_user(
        follow_up_session_factory,
        email=f"{uuid4()}@team-follow-outsider.example",
        password="Outsider-password",
        global_role="MEMBER",
    )
    _, matter_id = _team_matter(
        follow_up_session_factory,
        owner_id,
        [member_id],
    )
    _, other_matter_id = _team_matter(
        follow_up_session_factory,
        outsider_id,
        [],
    )
    owner = _user(follow_up_session_factory, owner_id)
    member = _user(follow_up_session_factory, member_id)
    outsider = _user(follow_up_session_factory, outsider_id)
    owner_token = _token(follow_up_settings, owner)
    member_token = _token(follow_up_settings, member)
    outsider_token = _token(follow_up_settings, outsider)
    client = TestClient(app)

    with follow_up_session_factory.begin() as session:
        task_id = uuid4()
        session.add(
            Task(
                id=task_id,
                matter_id=matter_id,
                assignee_user_id=member_id,
                title="FollowUp Task",
                status="OPEN",
                revision=1,
            )
        )
        other_task_id = uuid4()
        session.add(
            Task(
                id=other_task_id,
                matter_id=other_matter_id,
                assignee_user_id=outsider_id,
                title="Other Task",
                status="OPEN",
                revision=1,
            )
        )

    create_valid = client.post(
        f"/api/v1/matters/{matter_id}/follow-ups",
        headers={"Authorization": f"Bearer {owner_token}"},
        json={
            "operation_id": str(uuid4()),
            "task_id": str(task_id),
            "note": "Review task",
            "status": "PENDING",
            "due_at": (datetime.now(timezone.utc) + timedelta(days=1)).isoformat(),
        },
    )
    assert create_valid.status_code == 201

    cross_matter = client.post(
        f"/api/v1/matters/{matter_id}/follow-ups",
        headers={"Authorization": f"Bearer {owner_token}"},
        json={
            "operation_id": str(uuid4()),
            "task_id": str(other_task_id),
            "note": "Cross-matter task",
            "status": "PENDING",
            "due_at": (datetime.now(timezone.utc) + timedelta(days=1)).isoformat(),
        },
    )
    assert cross_matter.status_code == 422

    member_read = client.get(
        f"/api/v1/matters/{matter_id}/follow-ups",
        headers={"Authorization": f"Bearer {member_token}"},
    )
    assert member_read.status_code in {200, 404}

    outsider_read = client.get(
        f"/api/v1/matters/{matter_id}/follow-ups",
        headers={"Authorization": f"Bearer {outsider_token}"},
    )
    assert outsider_read.status_code == 404


def test_overdue_upcoming_and_naive_timestamp_validation(
    follow_up_session_factory: sessionmaker[Session],
    follow_up_settings: Settings,
):
    owner_id = provision_user(
        follow_up_session_factory,
        email=f"{uuid4()}@follow-overdue.example",
        password="Owner-password",
        global_role="PERSONAL",
    )
    _, matter_id = _personal_matter(follow_up_session_factory, owner_id)
    owner = _user(follow_up_session_factory, owner_id)
    token = _token(follow_up_settings, owner)
    client = TestClient(app)

    overdue = client.post(
        f"/api/v1/matters/{matter_id}/follow-ups",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "operation_id": str(uuid4()),
            "note": "Past follow-up",
            "status": "PENDING",
            "due_at": (datetime.now(timezone.utc) - timedelta(days=1)).isoformat(),
        },
    )
    assert overdue.status_code == 201
    overdue_id = overdue.json()["id"]

    upcoming = client.post(
        f"/api/v1/matters/{matter_id}/follow-ups",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "operation_id": str(uuid4()),
            "note": "Future follow-up",
            "status": "PENDING",
            "due_at": (datetime.now(timezone.utc) + timedelta(days=1)).isoformat(),
        },
    )
    assert upcoming.status_code == 201

    overdue_list = client.get(
        f"/api/v1/matters/{matter_id}/follow-ups",
        headers={"Authorization": f"Bearer {token}"},
        params={"overdue": "true"},
    )
    assert overdue_list.status_code == 200
    assert any(row["id"] == overdue_id for row in overdue_list.json())

    naive = client.post(
        f"/api/v1/matters/{matter_id}/follow-ups",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "operation_id": str(uuid4()),
            "note": "Naive timestamp",
            "status": "PENDING",
            "due_at": "2026-12-01T10:00:00",
        },
    )
    assert naive.status_code == 422

