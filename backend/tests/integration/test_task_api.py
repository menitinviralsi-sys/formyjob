from __future__ import annotations

from datetime import datetime, timedelta, timezone
from uuid import uuid4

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
from app.db.models.matters import Matter, MatterCollaborator, Task
from app.db.models.sync import EntityRevision
from app.main import app
from app.services.authentication import provision_user


@pytest.fixture
def task_session_factory(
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
def task_settings(model_test_engine: Engine) -> Settings:
    return Settings(
        database_url=str(model_test_engine.url),
        app_env="test",
        jwt_secret_key="test-only-jwt-secret-not-a-production-secret",
        jwt_issuer="TUNTAS",
        jwt_audience="tuntas-api",
    )


def _get_user(factory: sessionmaker[Session], user_id):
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
    *,
    owner_id,
) -> tuple:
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
                category="LEGAL",
                priority="MEDIUM",
                status="OPEN",
                title="Personal Task Matter",
                revision=1,
            )
        )
    return workspace.id, matter_id


def _team_matter(
    factory: sessionmaker[Session],
    *,
    owner_id,
    member_ids: list,
    status: str = "ACTIVE",
) -> tuple:
    workspace_id = uuid4()
    matter_id = uuid4()
    with factory.begin() as session:
        session.add(
            TeamWorkspace(
                id=workspace_id,
                name=f"Task team {uuid4()}",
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
        if status == "ACTIVE":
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
                    title="Team Task Matter",
                    revision=1,
                )
            )
        else:
            session.flush()
            if status == "CLOSED":
                session.execute(
                    TeamWorkspace.__table__.update()
                    .where(TeamWorkspace.__table__.c.id == workspace_id)
                    .values(status="CLOSED")
                )
    if status != "ACTIVE":
        with factory.begin() as session:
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
                    title="Team Task Matter",
                    revision=1,
                )
            )
    return workspace_id, matter_id


def test_personal_task_create_read_update_delete_restore_progress(
    task_session_factory: sessionmaker[Session],
    task_settings: Settings,
):
    owner_id = provision_user(
        task_session_factory,
        email=f"{uuid4()}@task-owner.example",
        password="Owner-password",
        global_role="PERSONAL",
    )
    _, matter_id = _personal_matter(task_session_factory, owner_id=owner_id)
    owner = _get_user(task_session_factory, owner_id)
    token = _token(task_settings, owner)
    client = TestClient(app)

    operation_id = uuid4()
    create = client.post(
        f"/api/v1/matters/{matter_id}/tasks",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "operation_id": str(operation_id),
            "title": "First Task",
            "description": "Task description",
            "assignee_user_id": str(owner_id),
            "status": "OPEN",
            "sequence_number": 1,
            "due_at": (datetime.now(timezone.utc) + timedelta(days=3)).isoformat(),
        },
    )
    assert create.status_code == 201, create.json()
    task_id = create.json()["id"]

    replay = client.post(
        f"/api/v1/matters/{matter_id}/tasks",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "operation_id": str(operation_id),
            "title": "First Task",
            "description": "Task description",
            "assignee_user_id": str(owner_id),
            "status": "OPEN",
            "sequence_number": 1,
            "due_at": create.json()["due_at"],
        },
    )
    assert replay.status_code == 201
    assert replay.json()["id"] == task_id

    detail = client.get(
        f"/api/v1/tasks/{task_id}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert detail.status_code == 200

    stale = client.patch(
        f"/api/v1/tasks/{task_id}",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "operation_id": str(uuid4()),
            "base_revision": 99,
            "title": "Stale",
        },
    )
    assert stale.status_code == 409
    assert stale.json()["error_code"] == "REVISION_CONFLICT"
    assert stale.json()["base_revision"] == 99
    assert stale.json()["server_revision"] == 1

    update_operation = uuid4()
    update = client.patch(
        f"/api/v1/tasks/{task_id}",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "operation_id": str(update_operation),
            "base_revision": 1,
            "status": "COMPLETED",
        },
    )
    assert update.status_code == 200
    assert update.json()["revision"] == 2

    replay_update = client.patch(
        f"/api/v1/tasks/{task_id}",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "operation_id": str(update_operation),
            "base_revision": 1,
            "status": "COMPLETED",
        },
    )
    assert replay_update.status_code == 200
    assert replay_update.json()["revision"] == 2

    matter_detail = client.get(
        f"/api/v1/matters/{matter_id}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert matter_detail.status_code == 200
    assert matter_detail.json()["total_tasks"] == 1
    assert matter_detail.json()["completed_tasks"] == 1
    assert matter_detail.json()["pending_tasks"] == 0
    assert matter_detail.json()["calculated_progress_percentage"] == 100

    stale_delete = client.delete(
        f"/api/v1/tasks/{task_id}",
        headers={"Authorization": f"Bearer {token}"},
        params={"operation_id": str(uuid4()), "base_revision": 1},
    )
    assert stale_delete.status_code == 409
    assert stale_delete.json()["error_code"] == "REVISION_CONFLICT"
    assert stale_delete.json()["server_revision"] == 2
    assert stale_delete.json()["server_entity"]["deleted_at"] is None

    delete_operation = uuid4()
    deleted = client.delete(
        f"/api/v1/tasks/{task_id}",
        headers={"Authorization": f"Bearer {token}"},
        params={
            "operation_id": str(delete_operation),
            "base_revision": update.json()["revision"],
        },
    )
    assert deleted.status_code == 200
    assert deleted.json()["operation_id"] == str(delete_operation)
    assert deleted.json()["result_revision"] == 3

    repeated = client.delete(
        f"/api/v1/tasks/{task_id}",
        headers={"Authorization": f"Bearer {token}"},
        params={
            "operation_id": str(uuid4()),
            "base_revision": deleted.json()["result_revision"],
        },
    )
    assert repeated.status_code == 200

    restored = client.post(
        f"/api/v1/tasks/{task_id}/restore",
        headers={"Authorization": f"Bearer {token}"},
        params={"operation_id": str(uuid4())},
    )
    assert restored.status_code == 200
    assert restored.json()["deleted_at"] is None

    list_result = client.get(
        f"/api/v1/matters/{matter_id}/tasks",
        headers={"Authorization": f"Bearer {token}"},
        params={"status": "COMPLETED"},
    )
    assert list_result.status_code == 200
    assert len(list_result.json()) == 1

    with task_session_factory() as session:
        revision_count = session.scalar(
            select(func.count()).select_from(EntityRevision).where(
                EntityRevision.entity_type == "task",
                EntityRevision.entity_id == task_id,
            )
        )
        delete_revision = session.scalar(
            select(EntityRevision).where(
                EntityRevision.entity_type == "task",
                EntityRevision.entity_id == task_id,
                EntityRevision.action_type == "TASK_SOFT_DELETED",
            )
        )
        restore_revision = session.scalar(
            select(EntityRevision).where(
                EntityRevision.entity_type == "task",
                EntityRevision.entity_id == task_id,
                EntityRevision.action_type == "TASK_RESTORED",
            )
        )
        task = session.get(Task, task_id)
    assert revision_count == 4
    assert task.revision == 4
    assert delete_revision.payload_snapshot["snapshot_type"] == "FULL"
    assert restore_revision.payload_snapshot["snapshot_type"] == "FULL"


def test_team_task_assignee_scope_and_collaborator_read(
    task_session_factory: sessionmaker[Session],
    task_settings: Settings,
):
    owner_id = provision_user(
        task_session_factory,
        email=f"{uuid4()}@team-task-owner.example",
        password="Owner-password",
        global_role="MEMBER",
    )
    member_id = provision_user(
        task_session_factory,
        email=f"{uuid4()}@team-task-member.example",
        password="Member-password",
        global_role="MEMBER",
    )
    outsider_id = provision_user(
        task_session_factory,
        email=f"{uuid4()}@team-task-outsider.example",
        password="Outsider-password",
        global_role="MEMBER",
    )
    workspace_id, matter_id = _team_matter(
        task_session_factory,
        owner_id=owner_id,
        member_ids=[member_id],
    )
    owner = _get_user(task_session_factory, owner_id)
    member = _get_user(task_session_factory, member_id)
    outsider = _get_user(task_session_factory, outsider_id)
    owner_token = _token(task_settings, owner)
    member_token = _token(task_settings, member)
    outsider_token = _token(task_settings, outsider)
    client = TestClient(app)

    cross = client.post(
        f"/api/v1/matters/{matter_id}/tasks",
        headers={"Authorization": f"Bearer {owner_token}"},
        json={
            "operation_id": str(uuid4()),
            "title": "Cross workspace",
            "assignee_user_id": str(outsider_id),
            "status": "OPEN",
        },
    )
    assert cross.status_code == 422

    create = client.post(
        f"/api/v1/matters/{matter_id}/tasks",
        headers={"Authorization": f"Bearer {owner_token}"},
        json={
            "operation_id": str(uuid4()),
            "title": "Team task",
            "assignee_user_id": str(member_id),
            "status": "OPEN",
            "sequence_number": 1,
        },
    )
    assert create.status_code == 201
    task_id = create.json()["id"]

    with task_session_factory.begin() as session:
        session.add(
            MatterCollaborator(
                id=uuid4(),
                matter_id=matter_id,
                user_id=member_id,
                access_role="EDITOR",
                status="ACTIVE",
                granted_by=owner_id,
            )
        )

    read = client.get(
        f"/api/v1/tasks/{task_id}",
        headers={"Authorization": f"Bearer {member_token}"},
    )
    assert read.status_code == 200

    outsider_read = client.get(
        f"/api/v1/tasks/{task_id}",
        headers={"Authorization": f"Bearer {outsider_token}"},
    )
    assert outsider_read.status_code == 404

    collaborator_update = client.patch(
        f"/api/v1/tasks/{task_id}",
        headers={"Authorization": f"Bearer {member_token}"},
        json={
            "operation_id": str(uuid4()),
            "base_revision": 1,
            "status": "COMPLETED",
        },
    )
    assert collaborator_update.status_code == 403


def test_closed_team_matter_rejects_task_creation(
    task_session_factory: sessionmaker[Session],
    task_settings: Settings,
):
    owner_id = provision_user(
        task_session_factory,
        email=f"{uuid4()}@closed-task-owner.example",
        password="Owner-password",
        global_role="MEMBER",
    )
    workspace_id, matter_id = _team_matter(
        task_session_factory,
        owner_id=owner_id,
        member_ids=[],
        status="CLOSED",
    )
    owner = _get_user(task_session_factory, owner_id)
    token = _token(task_settings, owner)
    client = TestClient(app)
    create = client.post(
        f"/api/v1/matters/{matter_id}/tasks",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "operation_id": str(uuid4()),
            "title": "Rejected closed task",
            "status": "OPEN",
        },
    )
    assert create.status_code in {403, 409}

