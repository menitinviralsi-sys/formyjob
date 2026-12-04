from __future__ import annotations

from uuid import UUID, uuid4

from fastapi.testclient import TestClient
from sqlalchemy import func, select
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import Settings
from app.core.tokens import create_access_token
from app.db.models.audit import ActivityLog
from app.db.models.identity import PersonalWorkspace, User
from app.db.models.matters import Matter
from app.db.models.sync import EntityRevision, SyncConflict, SyncOperation
from app.main import app
from app.services.authentication import provision_user


def _session_factory(engine: Engine) -> sessionmaker[Session]:
    return sessionmaker(
        bind=engine,
        class_=Session,
        autoflush=False,
        expire_on_commit=False,
    )


def _user_and_token(
    factory: sessionmaker[Session],
    settings: Settings,
) -> tuple[User, str]:
    user_id = provision_user(
        factory,
        email=f"{uuid4()}@sync-conflict.test",
        password="Conflict-test-password",
        global_role="PERSONAL",
    )
    with factory() as session:
        user = session.get(User, user_id)
    access_token, _ = create_access_token(
        settings,
        user_id=user.id,
        email=user.email,
        global_role=user.global_role,
    )
    return user, access_token


def _settings(engine: Engine) -> Settings:
    return Settings(
        database_url=str(engine.url),
        app_env="test",
        jwt_secret_key="test-only-jwt-secret-not-a-production-secret",
        jwt_issuer="TUNTAS",
        jwt_audience="tuntas-api",
    )


def _create_matter(
    client: TestClient,
    *,
    token: str,
    factory: sessionmaker[Session],
    owner: User,
) -> str:
    with factory() as session:
        workspace = session.scalar(
            select(PersonalWorkspace).where(
                PersonalWorkspace.owner_user_id == owner.id
            )
        )
    response = client.post(
        f"/api/v1/workspaces/{workspace.id}/matters",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "operation_id": str(uuid4()),
            "owner_user_id": str(owner.id),
            "category": "PROJECT",
            "priority": "MEDIUM",
            "status": "OPEN",
            "title": "Conflict test matter",
        },
    )
    assert response.status_code == 201, response.json()
    return response.json()["id"]


def _server_update(
    client: TestClient,
    *,
    token: str,
    matter_id: str,
) -> None:
    response = client.patch(
        f"/api/v1/matters/{matter_id}",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "operation_id": str(uuid4()),
            "base_revision": 1,
            "title": "Authoritative server version",
        },
    )
    assert response.status_code == 200, response.json()
    assert response.json()["revision"] == 2


def test_persisted_conflict_is_account_scoped_and_accept_server_is_audited(
    model_test_engine: Engine,
):
    factory = _session_factory(model_test_engine)
    settings = _settings(model_test_engine)
    owner, owner_token = _user_and_token(factory, settings)
    other, other_token = _user_and_token(factory, settings)
    client = TestClient(app)
    matter_id = _create_matter(
        client,
        token=owner_token,
        factory=factory,
        owner=owner,
    )
    _server_update(client, token=owner_token, matter_id=matter_id)

    original_operation_id = uuid4()
    conflict_response = client.patch(
        f"/api/v1/matters/{matter_id}",
        headers={"Authorization": f"Bearer {owner_token}"},
        json={
            "operation_id": str(original_operation_id),
            "base_revision": 1,
            "title": "Local version",
        },
    )
    assert conflict_response.status_code == 409
    conflict = conflict_response.json()
    conflict_id = conflict["conflict_id"]
    assert conflict["resolution_status"] == "PENDING"
    assert conflict["server_revision"] == 2
    assert conflict["local_payload"] == {"title": "Local version"}

    replayed_conflict = client.patch(
        f"/api/v1/matters/{matter_id}",
        headers={"Authorization": f"Bearer {owner_token}"},
        json={
            "operation_id": str(original_operation_id),
            "base_revision": 1,
            "title": "Local version",
        },
    )
    assert replayed_conflict.status_code == 409
    assert replayed_conflict.json()["conflict_id"] == conflict_id
    assert replayed_conflict.json()["server_revision"] == 2

    hidden = client.get(
        f"/api/v1/sync/conflicts/{conflict_id}",
        headers={"Authorization": f"Bearer {other_token}"},
    )
    assert hidden.status_code == 404
    other_list = client.get(
        "/api/v1/sync/conflicts",
        headers={"Authorization": f"Bearer {other_token}"},
    )
    assert other_list.status_code == 200
    assert other_list.json() == []

    detail = client.get(
        f"/api/v1/sync/conflicts/{conflict_id}",
        headers={"Authorization": f"Bearer {owner_token}"},
    )
    assert detail.status_code == 200
    assert detail.json()["current_server_snapshot"]["revision"] == 2
    assert detail.json()["available_actions"] == ["ACCEPT_SERVER", "REAPPLY_LOCAL", "MANUAL"]

    resolved = client.post(
        f"/api/v1/sync/conflicts/{conflict_id}/resolve",
        headers={"Authorization": f"Bearer {owner_token}"},
        json={
            "action": "ACCEPT_SERVER",
            "expected_server_revision": 2,
        },
    )
    assert resolved.status_code == 200, resolved.json()
    assert resolved.json()["resolution_status"] == "RESOLVED"
    assert resolved.json()["resolved_revision"] == 2
    assert resolved.json()["current_server_snapshot"]["title"] == "Authoritative server version"

    replay = client.post(
        f"/api/v1/sync/conflicts/{conflict_id}/resolve",
        headers={"Authorization": f"Bearer {owner_token}"},
        json={
            "action": "ACCEPT_SERVER",
            "expected_server_revision": 2,
        },
    )
    assert replay.status_code == 200
    assert replay.json()["resolved_revision"] == 2

    with factory() as session:
        operation = session.get(SyncOperation, original_operation_id)
        stored_conflict = session.get(SyncConflict, UUID(conflict_id))
        matter = session.get(Matter, UUID(matter_id))
        revision_count = session.scalar(
            select(func.count()).select_from(EntityRevision).where(
                EntityRevision.entity_type == "matter",
                EntityRevision.entity_id == UUID(matter_id),
            )
        )
        audit_count = session.scalar(
            select(func.count()).select_from(ActivityLog).where(
                ActivityLog.target_entity_type == "sync_conflict",
                ActivityLog.target_entity_id == UUID(conflict_id),
            )
        )
    assert operation.status == "CONFLICTED"
    assert stored_conflict.resolution_status == "RESOLVED"
    assert matter.revision == 2
    assert revision_count == 2
    assert audit_count == 3


def test_manual_resolution_uses_new_operation_and_is_idempotent(
    model_test_engine: Engine,
):
    factory = _session_factory(model_test_engine)
    settings = _settings(model_test_engine)
    owner, token = _user_and_token(factory, settings)
    client = TestClient(app)
    matter_id = _create_matter(client, token=token, factory=factory, owner=owner)
    _server_update(client, token=token, matter_id=matter_id)
    conflict_response = client.patch(
        f"/api/v1/matters/{matter_id}",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "operation_id": str(uuid4()),
            "base_revision": 1,
            "title": "Local version",
        },
    )
    assert conflict_response.status_code == 409
    conflict_id = conflict_response.json()["conflict_id"]
    resolution_operation_id = uuid4()
    resolution_request = {
        "action": "MANUAL",
        "expected_server_revision": 2,
        "resolution_operation_id": str(resolution_operation_id),
        "changes": {"title": "Chosen version"},
    }

    resolved = client.post(
        f"/api/v1/sync/conflicts/{conflict_id}/resolve",
        headers={"Authorization": f"Bearer {token}"},
        json=resolution_request,
    )
    assert resolved.status_code == 200, resolved.json()
    assert resolved.json()["resolved_revision"] == 3
    assert resolved.json()["current_server_snapshot"]["title"] == "Chosen version"

    replay = client.post(
        f"/api/v1/sync/conflicts/{conflict_id}/resolve",
        headers={"Authorization": f"Bearer {token}"},
        json=resolution_request,
    )
    assert replay.status_code == 200
    assert replay.json()["resolved_revision"] == 3

    with factory() as session:
        old_operation = session.get(SyncOperation, UUID(conflict_response.json()["operation_id"]))
        new_operation = session.get(SyncOperation, resolution_operation_id)
        matter = session.get(Matter, UUID(matter_id))
        revision_count = session.scalar(
            select(func.count()).select_from(EntityRevision).where(
                EntityRevision.entity_type == "matter",
                EntityRevision.entity_id == UUID(matter_id),
            )
        )
    assert old_operation.status == "CONFLICTED"
    assert new_operation.status == "ACKNOWLEDGED"
    assert new_operation.retry_of_operation_id == old_operation.operation_id
    assert matter.revision == 3
    assert revision_count == 3


def test_delete_conflict_reapply_uses_latest_revision_without_manual_action(
    model_test_engine: Engine,
):
    factory = _session_factory(model_test_engine)
    settings = _settings(model_test_engine)
    owner, token = _user_and_token(factory, settings)
    client = TestClient(app)
    matter_id = _create_matter(client, token=token, factory=factory, owner=owner)
    _server_update(client, token=token, matter_id=matter_id)
    original_operation_id = uuid4()
    conflict_response = client.delete(
        f"/api/v1/matters/{matter_id}",
        headers={"Authorization": f"Bearer {token}"},
        params={
            "operation_id": str(original_operation_id),
            "base_revision": 1,
        },
    )
    assert conflict_response.status_code == 409
    conflict = conflict_response.json()
    assert conflict["conflict_type"] == "DELETE_VS_UPDATE"
    detail = client.get(
        f"/api/v1/sync/conflicts/{conflict['conflict_id']}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert detail.status_code == 200
    assert detail.json()["available_actions"] == ["ACCEPT_SERVER", "REAPPLY_LOCAL"]

    resolution_operation_id = uuid4()
    resolved = client.post(
        f"/api/v1/sync/conflicts/{conflict['conflict_id']}/resolve",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "action": "REAPPLY_LOCAL",
            "expected_server_revision": 2,
            "resolution_operation_id": str(resolution_operation_id),
        },
    )
    assert resolved.status_code == 200, resolved.json()
    assert resolved.json()["resolved_revision"] == 3
    assert resolved.json()["current_server_snapshot"]["deleted_at"] is not None

    with factory() as session:
        old_operation = session.get(SyncOperation, original_operation_id)
        new_operation = session.get(SyncOperation, resolution_operation_id)
        matter = session.get(Matter, UUID(matter_id))
    assert old_operation.status == "CONFLICTED"
    assert new_operation.status == "ACKNOWLEDGED"
    assert new_operation.retry_of_operation_id == original_operation_id
    assert matter.revision == 3
