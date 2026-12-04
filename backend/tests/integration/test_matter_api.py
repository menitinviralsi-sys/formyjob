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
from app.db.models.identity import TeamWorkspace, User, WorkspaceMember
from app.db.models.matters import Matter, MatterCollaborator
from app.db.models.sync import EntityRevision, IdempotencyRecord, SyncOperation
from app.main import app
from app.services.authentication import provision_user


@pytest.fixture
def matter_session_factory(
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
def matter_settings(model_test_engine: Engine) -> Settings:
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


def _team_workspace(
    factory: sessionmaker[Session],
    *,
    owner_id: UUID,
    members: list[tuple[UUID, str]] | None = None,
    status: str = "ACTIVE",
) -> UUID:
    workspace_id = uuid4()
    with factory.begin() as session:
        session.add(
            TeamWorkspace(
                id=workspace_id,
                name=f"Matter team {uuid4()}",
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
        for user_id, role in members or []:
            session.add(
                WorkspaceMember(
                    id=uuid4(),
                    workspace_id=workspace_id,
                    user_id=user_id,
                    workspace_role=role,
                    status="ACTIVE",
                    status_changed_by=owner_id,
                    revision=1,
                )
            )
        if status != "ACTIVE":
            session.flush()
            workspace = session.get(TeamWorkspace, workspace_id)
            workspace.status = status
    return workspace_id


def test_personal_matter_create_read_update_delete_restore(
    matter_session_factory: sessionmaker[Session],
    matter_settings: Settings,
):
    owner_id = provision_user(
        matter_session_factory,
        email=f"{uuid4()}@matter-owner.example",
        password="Owner-password",
        global_role="PERSONAL",
    )
    other_id = provision_user(
        matter_session_factory,
        email=f"{uuid4()}@matter-other.example",
        password="Other-password",
        global_role="PERSONAL",
    )
    owner = _user(matter_session_factory, owner_id)
    other = _user(matter_session_factory, other_id)
    owner_token = _token(matter_settings, owner)
    other_token = _token(matter_settings, other)

    with matter_session_factory() as session:
        from app.db.models.identity import PersonalWorkspace
        personal_workspace = session.scalar(
            select(PersonalWorkspace).where(PersonalWorkspace.owner_user_id == owner_id)
        )

    client = TestClient(app)
    operation_id = uuid4()
    create = client.post(
        f"/api/v1/workspaces/{personal_workspace.id}/matters",
        headers={"Authorization": f"Bearer {owner_token}"},
        json={
            "operation_id": str(operation_id),
            "owner_user_id": str(owner_id),
            "category": "LEGAL",
            "priority": "HIGH",
            "status": "OPEN",
            "title": "Personal matter",
            "description": "Private matter",
            "due_at": (datetime.now(timezone.utc) + timedelta(days=7)).isoformat(),
        },
    )
    assert create.status_code == 201
    matter_id = create.json()["id"]

    replay = client.post(
        f"/api/v1/workspaces/{personal_workspace.id}/matters",
        headers={"Authorization": f"Bearer {owner_token}"},
        json={
            "operation_id": str(operation_id),
            "owner_user_id": str(owner_id),
            "category": "LEGAL",
            "priority": "HIGH",
            "status": "OPEN",
            "title": "Personal matter",
            "description": "Private matter",
            "due_at": create.json()["due_at"],
        },
    )
    assert replay.status_code == 201
    assert replay.json()["id"] == matter_id

    owner_read = client.get(
        f"/api/v1/matters/{matter_id}",
        headers={"Authorization": f"Bearer {owner_token}"},
    )
    assert owner_read.status_code == 200
    other_read = client.get(
        f"/api/v1/matters/{matter_id}",
        headers={"Authorization": f"Bearer {other_token}"},
    )
    assert other_read.status_code == 404

    stale = client.patch(
        f"/api/v1/matters/{matter_id}",
        headers={"Authorization": f"Bearer {owner_token}"},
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
        f"/api/v1/matters/{matter_id}",
        headers={"Authorization": f"Bearer {owner_token}"},
        json={
            "operation_id": str(update_operation),
            "base_revision": 1,
            "title": "Updated personal matter",
            "priority": "CRITICAL",
        },
    )
    assert update.status_code == 200
    assert update.json()["revision"] == 2

    replay_update = client.patch(
        f"/api/v1/matters/{matter_id}",
        headers={"Authorization": f"Bearer {owner_token}"},
        json={
            "operation_id": str(update_operation),
            "base_revision": 1,
            "title": "Updated personal matter",
            "priority": "CRITICAL",
        },
    )
    assert replay_update.status_code == 200
    assert replay_update.json()["revision"] == 2

    stale_delete = client.delete(
        f"/api/v1/matters/{matter_id}",
        headers={"Authorization": f"Bearer {owner_token}"},
        params={"operation_id": str(uuid4()), "base_revision": 1},
    )
    assert stale_delete.status_code == 409
    assert stale_delete.json()["error_code"] == "REVISION_CONFLICT"
    assert stale_delete.json()["server_revision"] == 2
    assert stale_delete.json()["server_entity"]["deleted_at"] is None

    delete_operation = uuid4()
    deleted = client.delete(
        f"/api/v1/matters/{matter_id}",
        headers={"Authorization": f"Bearer {owner_token}"},
        params={
            "operation_id": str(delete_operation),
            "base_revision": update.json()["revision"],
        },
    )
    assert deleted.status_code == 200
    assert deleted.json()["operation_id"] == str(delete_operation)
    assert deleted.json()["result_revision"] == 3

    repeated_delete = client.delete(
        f"/api/v1/matters/{matter_id}",
        headers={"Authorization": f"Bearer {owner_token}"},
        params={
            "operation_id": str(uuid4()),
            "base_revision": deleted.json()["result_revision"],
        },
    )
    assert repeated_delete.status_code == 200

    restore = client.post(
        f"/api/v1/matters/{matter_id}/restore",
        headers={"Authorization": f"Bearer {owner_token}"},
        json={"operation_id": str(uuid4())},
    )
    assert restore.status_code == 200
    assert restore.json()["deleted_at"] is None
    assert restore.json()["revision"] == 4

    timeline = client.get(
        f"/api/v1/matters/{matter_id}/timeline",
        headers={"Authorization": f"Bearer {owner_token}"},
        params={"limit": 10, "offset": 0},
    )
    assert timeline.status_code == 200
    assert len(timeline.json()) >= 4
    assert all("password" not in str(event).lower() for event in timeline.json())
    assert all("refresh_token" not in str(event).lower() for event in timeline.json())

    with matter_session_factory() as session:
        matter = session.get(Matter, matter_id)
        revision_count = session.scalar(
            select(func.count()).select_from(EntityRevision).where(
                EntityRevision.entity_type == "matter",
                EntityRevision.entity_id == matter_id,
            )
        )
        delete_revision = session.scalar(
            select(EntityRevision).where(
                EntityRevision.entity_type == "matter",
                EntityRevision.entity_id == matter_id,
                EntityRevision.action_type == "MATTER_DELETED",
            )
        )
        restore_revision = session.scalar(
            select(EntityRevision).where(
                EntityRevision.entity_type == "matter",
                EntityRevision.entity_id == matter_id,
                EntityRevision.action_type == "MATTER_RESTORED",
            )
        )
        sync_operation = session.get(SyncOperation, operation_id)
        idempotency = session.get(IdempotencyRecord, operation_id)
    assert matter.revision == 4
    assert revision_count == 4
    assert delete_revision.payload_snapshot["snapshot_type"] == "FULL"
    assert restore_revision.payload_snapshot["snapshot_type"] == "FULL"
    assert sync_operation.status == "ACKNOWLEDGED"
    assert str(idempotency.target_entity_id) == str(matter_id)


def test_team_matter_creation_and_tenant_isolation(
    matter_session_factory: sessionmaker[Session],
    matter_settings: Settings,
):
    owner_id = provision_user(
        matter_session_factory,
        email=f"{uuid4()}@team-owner.example",
        password="Owner-password",
        global_role="MEMBER",
    )
    member_id = provision_user(
        matter_session_factory,
        email=f"{uuid4()}@team-member.example",
        password="Member-password",
        global_role="MEMBER",
    )
    outsider_id = provision_user(
        matter_session_factory,
        email=f"{uuid4()}@team-outsider.example",
        password="Outsider-password",
        global_role="MEMBER",
    )
    workspace_id = _team_workspace(
        matter_session_factory,
        owner_id=owner_id,
        members=[(member_id, "MEMBER")],
    )
    owner = _user(matter_session_factory, owner_id)
    outsider = _user(matter_session_factory, outsider_id)
    owner_token = _token(matter_settings, owner)
    outsider_token = _token(matter_settings, outsider)
    client = TestClient(app)

    operation_id = uuid4()
    create = client.post(
        f"/api/v1/workspaces/{workspace_id}/matters",
        headers={"Authorization": f"Bearer {owner_token}"},
        json={
            "operation_id": str(operation_id),
            "owner_user_id": str(owner_id),
            "category": "PROJECT",
            "priority": "MEDIUM",
            "status": "DRAFT",
            "title": "Team matter",
        },
    )
    assert create.status_code == 201
    matter_id = create.json()["id"]

    outsider_read = client.get(
        f"/api/v1/matters/{matter_id}",
        headers={"Authorization": f"Bearer {outsider_token}"},
    )
    assert outsider_read.status_code == 404

    list_result = client.get(
        f"/api/v1/workspaces/{workspace_id}/matters",
        headers={"Authorization": f"Bearer {owner_token}"},
        params={"status": "DRAFT", "priority": "MEDIUM", "category": "PROJECT"},
    )
    assert list_result.status_code == 200
    assert len(list_result.json()) >= 1

    with matter_session_factory() as session:
        matter = session.get(Matter, matter_id)
        assert matter.team_workspace_id == UUID(str(workspace_id))
        assert matter.personal_workspace_id is None


def test_team_closed_workspace_rejects_matter_mutation(
    matter_session_factory: sessionmaker[Session],
    matter_settings: Settings,
):
    owner_id = provision_user(
        matter_session_factory,
        email=f"{uuid4()}@closed-team-owner.example",
        password="Owner-password",
        global_role="MEMBER",
    )
    workspace_id = _team_workspace(
        matter_session_factory,
        owner_id=owner_id,
        status="CLOSED",
    )
    owner = _user(matter_session_factory, owner_id)
    owner_token = _token(matter_settings, owner)
    client = TestClient(app)

    create = client.post(
        f"/api/v1/workspaces/{workspace_id}/matters",
        headers={"Authorization": f"Bearer {owner_token}"},
        json={
            "operation_id": str(uuid4()),
            "owner_user_id": str(owner_id),
            "category": "PROJECT",
            "priority": "MEDIUM",
            "status": "DRAFT",
            "title": "Rejected closed matter",
        },
    )
    assert create.status_code == 409


def test_team_matter_collaborator_read_and_owner_write(
    matter_session_factory: sessionmaker[Session],
    matter_settings: Settings,
):
    owner_id = provision_user(
        matter_session_factory,
        email=f"{uuid4()}@collab-owner.example",
        password="Owner-password",
        global_role="MEMBER",
    )
    collaborator_id = provision_user(
        matter_session_factory,
        email=f"{uuid4()}@collaborator.example",
        password="Collaborator-password",
        global_role="MEMBER",
    )
    workspace_id = _team_workspace(
        matter_session_factory,
        owner_id=owner_id,
        members=[(collaborator_id, "MEMBER")],
    )
    owner = _user(matter_session_factory, owner_id)
    collaborator = _user(matter_session_factory, collaborator_id)
    client = TestClient(app)
    owner_token = _token(matter_settings, owner)
    collaborator_token = _token(matter_settings, collaborator)
    create = client.post(
        f"/api/v1/workspaces/{workspace_id}/matters",
        headers={"Authorization": f"Bearer {owner_token}"},
        json={
            "operation_id": str(uuid4()),
            "owner_user_id": str(owner_id),
            "category": "PROJECT",
            "priority": "LOW",
            "status": "OPEN",
            "title": "Collaborator matter",
        },
    )
    assert create.status_code == 201
    matter_id = create.json()["id"]
    with matter_session_factory.begin() as session:
        session.add(
            MatterCollaborator(
                id=uuid4(),
                matter_id=matter_id,
                user_id=collaborator_id,
                access_role="EDITOR",
                status="ACTIVE",
                granted_by=owner_id,
            )
        )

    read = client.get(
        f"/api/v1/matters/{matter_id}",
        headers={"Authorization": f"Bearer {collaborator_token}"},
    )
    assert read.status_code == 200

    unauthorized_update = client.patch(
        f"/api/v1/matters/{matter_id}",
        headers={"Authorization": f"Bearer {collaborator_token}"},
        json={
            "operation_id": str(uuid4()),
            "base_revision": 1,
            "title": "Collaborator cannot update",
        },
    )
    assert unauthorized_update.status_code == 403


def test_invalid_matter_values_are_rejected(
    matter_session_factory: sessionmaker[Session],
    matter_settings: Settings,
):
    owner_id = provision_user(
        matter_session_factory,
        email=f"{uuid4()}@invalid-matter.example",
        password="Owner-password",
        global_role="PERSONAL",
    )
    owner = _user(matter_session_factory, owner_id)
    token = _token(matter_settings, owner)
    with matter_session_factory() as session:
        from app.db.models.identity import PersonalWorkspace
        workspace = session.scalar(
            select(PersonalWorkspace).where(PersonalWorkspace.owner_user_id == owner_id)
        )
    client = TestClient(app)
    invalid_priority = client.post(
        f"/api/v1/workspaces/{workspace.id}/matters",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "operation_id": str(uuid4()),
            "owner_user_id": str(owner_id),
            "category": "LEGAL",
            "priority": "URGENT",
            "status": "OPEN",
            "title": "Invalid",
        },
    )
    assert invalid_priority.status_code == 422

