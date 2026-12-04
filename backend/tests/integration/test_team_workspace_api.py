from __future__ import annotations

from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import func, select
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import Settings
from app.core.tokens import create_access_token
from app.db.models.audit import ActivityLog
from app.db.models.identity import (
    TeamWorkspace,
    User,
    WorkspaceAdminScope,
    WorkspaceMember,
)
from app.db.models.sync import EntityRevision, IdempotencyRecord, SyncOperation
from app.main import app
from app.services.authentication import provision_user


@pytest.fixture
def api_session_factory(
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
def api_settings(model_test_engine: Engine) -> Settings:
    return Settings(
        database_url=str(model_test_engine.url),
        app_env="test",
        jwt_secret_key="test-only-jwt-secret-not-a-production-secret",
        jwt_issuer="TUNTAS",
        jwt_audience="tuntas-api",
    )


def _access_token(settings: Settings, user: User) -> str:
    token, _ = create_access_token(
        settings,
        user_id=user.id,
        email=user.email,
        global_role=user.global_role,
    )
    return token


def _get_user(factory: sessionmaker[Session], user_id) -> User:
    with factory() as session:
        return session.get(User, user_id)


def _provision_super_admin(factory: sessionmaker[Session]) -> str:
    user_id = provision_user(
        factory,
        email=f"{uuid4()}@super.example",
        password="Super-password",
        global_role="MEMBER",
    )
    with factory.begin() as session:
        user = session.get(User, user_id)
        user.global_role = "SUPER_ADMIN"
    return user_id


def test_authenticated_account_creates_own_workspace_and_replays_idempotently(
    api_session_factory: sessionmaker[Session],
    api_settings: Settings,
):
    owner_id = provision_user(
        api_session_factory,
        email=f"{uuid4()}@owner.example",
        password="Owner-password",
        global_role="PERSONAL",
    )
    owner = _get_user(api_session_factory, owner_id)
    token = _access_token(api_settings, owner)
    operation_id = uuid4()
    workspace_name = f"Owner self-registration {uuid4()}"
    client = TestClient(app)

    response = client.post(
        "/api/v1/workspaces",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "name": workspace_name,
            "owner_user_id": str(owner_id),
            "operation_id": str(operation_id),
        },
    )
    assert response.status_code == 201
    data = response.json()
    workspace_id = data["id"]
    assert data["owner_user_id"] == str(owner_id)

    replay = client.post(
        "/api/v1/workspaces",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "name": workspace_name,
            "owner_user_id": str(owner_id),
            "operation_id": str(operation_id),
        },
    )
    assert replay.status_code == 201
    assert replay.json()["id"] == workspace_id

    with api_session_factory() as session:
        workspace = session.scalar(
            select(TeamWorkspace).where(TeamWorkspace.id == workspace_id)
        )
        owner_membership = session.scalar(
            select(WorkspaceMember).where(
                WorkspaceMember.workspace_id == workspace_id,
                WorkspaceMember.user_id == owner_id,
            )
        )
        revisions = session.scalars(
            select(EntityRevision).where(
                EntityRevision.operation_id == operation_id
            )
        ).all()
        audit_count = session.scalar(
            select(func.count()).select_from(ActivityLog).where(
                ActivityLog.correlation_id == operation_id
            )
        )
        operation = session.get(SyncOperation, operation_id)
        idempotency = session.get(IdempotencyRecord, operation_id)
    assert workspace.owner_user_id == owner_id
    assert owner_membership.workspace_role == "OWNER"
    assert owner_membership.organization_position == "OWNER"
    assert owner_membership.status == "ACTIVE"
    assert len(revisions) == 2
    assert audit_count == 1
    assert operation.status == "ACKNOWLEDGED"
    assert str(idempotency.target_entity_id) == str(workspace_id)


def test_account_cannot_assign_another_owner_or_elevate_global_role(
    api_session_factory: sessionmaker[Session],
    api_settings: Settings,
):
    member_id = provision_user(
        api_session_factory,
        email=f"{uuid4()}@member.example",
        password="Member-password",
        global_role="MEMBER",
    )
    member = _get_user(api_session_factory, member_id)
    token = _access_token(api_settings, member)
    client = TestClient(app)

    own_workspace = client.post(
        "/api/v1/workspaces",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "name": "Member-owned workspace",
            "owner_user_id": str(member_id),
            "operation_id": str(uuid4()),
        },
    )
    assert own_workspace.status_code == 201
    own_workspace_id = UUID(own_workspace.json()["id"])

    invalid = client.post(
        "/api/v1/workspaces",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "name": "Other-owned workspace",
            "owner_user_id": str(uuid4()),
            "operation_id": str(uuid4()),
        },
    )
    assert invalid.status_code == 403
    with api_session_factory() as session:
        refreshed_member = session.get(User, member_id)
        owner_membership = session.scalar(
            select(WorkspaceMember).where(
                WorkspaceMember.workspace_id == own_workspace_id,
                WorkspaceMember.user_id == member_id,
            )
        )
        assert session.scalar(
            select(func.count()).select_from(TeamWorkspace).where(
                TeamWorkspace.name == "Other-owned workspace"
            )
        ) == 0
    assert refreshed_member.global_role == "MEMBER"
    assert owner_membership.organization_position == "OWNER"


def test_global_admin_scope_authorizes_membership_operations_only_in_scope(
    api_session_factory: sessionmaker[Session],
    api_settings: Settings,
):
    super_id = _provision_super_admin(api_session_factory)
    admin_id = provision_user(
        api_session_factory,
        email=f"{uuid4()}@global-admin.example",
        password="Admin-password",
        global_role="ADMIN",
    )
    outsider_admin_id = provision_user(
        api_session_factory,
        email=f"{uuid4()}@outside-admin.example",
        password="Outside-password",
        global_role="ADMIN",
    )
    super_admin = _get_user(api_session_factory, super_id)
    super_token = _access_token(api_settings, super_admin)
    client = TestClient(app)

    create_response = client.post(
        "/api/v1/workspaces",
        headers={"Authorization": f"Bearer {super_token}"},
        json={
            "name": "Scoped workspace",
            "owner_user_id": str(super_id),
            "operation_id": str(uuid4()),
        },
    )
    assert create_response.status_code == 201
    workspace_id = create_response.json()["id"]

    with api_session_factory.begin() as session:
        session.add(
            WorkspaceAdminScope(
                id=uuid4(),
                admin_user_id=admin_id,
                team_workspace_id=workspace_id,
                status="ACTIVE",
                granted_by=super_id,
            )
        )

    admin = _get_user(api_session_factory, admin_id)
    outsider = _get_user(api_session_factory, outsider_admin_id)
    admin_token = _access_token(api_settings, admin)
    outsider_token = _access_token(api_settings, outsider)

    candidate_id = provision_user(
        api_session_factory,
        email=f"{uuid4()}@candidate.example",
        password="Candidate-password",
        global_role="MEMBER",
    )
    provision = client.post(
        f"/api/v1/workspaces/{workspace_id}/members",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={
            "operation_id": str(uuid4()),
            "user_id": str(candidate_id),
            "workspace_role": "MEMBER",
        },
    )
    assert provision.status_code == 201

    outsider_response = client.get(
        f"/api/v1/workspaces/{workspace_id}/members",
        headers={"Authorization": f"Bearer {outsider_token}"},
    )
    assert outsider_response.status_code == 403


def test_membership_lifecycle_suspend_activate_role_revoke_owner_protection(
    api_session_factory: sessionmaker[Session],
    api_settings: Settings,
):
    super_id = _provision_super_admin(api_session_factory)
    member_id = provision_user(
        api_session_factory,
        email=f"{uuid4()}@member-lifecycle.example",
        password="Member-password",
        global_role="MEMBER",
    )
    super_admin = _get_user(api_session_factory, super_id)
    super_token = _access_token(api_settings, super_admin)
    client = TestClient(app)

    create = client.post(
        "/api/v1/workspaces",
        headers={"Authorization": f"Bearer {super_token}"},
        json={
            "name": "Membership lifecycle",
            "owner_user_id": str(super_id),
            "operation_id": str(uuid4()),
        },
    )
    assert create.status_code == 201
    workspace_id = create.json()["id"]

    provision_operation_id = str(uuid4())
    provision = client.post(
        f"/api/v1/workspaces/{workspace_id}/members",
        headers={"Authorization": f"Bearer {super_token}"},
        json={
            "operation_id": provision_operation_id,
            "user_id": str(member_id),
            "workspace_role": "MEMBER",
        },
    )
    assert provision.status_code == 201
    replay_provision = client.post(
        f"/api/v1/workspaces/{workspace_id}/members",
        headers={"Authorization": f"Bearer {super_token}"},
        json={
            "operation_id": provision_operation_id,
            "user_id": str(member_id),
            "workspace_role": "MEMBER",
        },
    )
    assert replay_provision.status_code == 201
    assert replay_provision.json()["id"] == provision.json()["id"]

    duplicate = client.post(
        f"/api/v1/workspaces/{workspace_id}/members",
        headers={"Authorization": f"Bearer {super_token}"},
        json={
            "operation_id": str(uuid4()),
            "user_id": str(member_id),
            "workspace_role": "MEMBER",
        },
    )
    assert duplicate.status_code == 409

    suspend = client.patch(
        f"/api/v1/workspaces/{workspace_id}/members/{member_id}",
        headers={"Authorization": f"Bearer {super_token}"},
        json={"operation_id": str(uuid4()), "status": "SUSPENDED"},
    )
    assert suspend.status_code == 200
    assert suspend.json()["status"] == "SUSPENDED"

    reactivate = client.patch(
        f"/api/v1/workspaces/{workspace_id}/members/{member_id}",
        headers={"Authorization": f"Bearer {super_token}"},
        json={"operation_id": str(uuid4()), "status": "ACTIVE"},
    )
    assert reactivate.status_code == 200
    assert reactivate.json()["status"] == "ACTIVE"

    promote = client.patch(
        f"/api/v1/workspaces/{workspace_id}/members/{member_id}",
        headers={"Authorization": f"Bearer {super_token}"},
        json={"operation_id": str(uuid4()), "workspace_role": "ADMIN"},
    )
    assert promote.status_code == 200
    assert promote.json()["workspace_role"] == "ADMIN"

    revoke = client.delete(
        f"/api/v1/workspaces/{workspace_id}/members/{member_id}",
        headers={"Authorization": f"Bearer {super_token}"},
        params={"operation_id": str(uuid4())},
    )
    assert revoke.status_code == 204

    with api_session_factory() as session:
        revoked = session.scalar(
            select(WorkspaceMember).where(
                WorkspaceMember.workspace_id == workspace_id,
                WorkspaceMember.user_id == member_id,
            )
        )
        assert revoked.status == "REVOKED"
        assert revoked.revoked_at is not None

    reactivate_revoked = client.patch(
        f"/api/v1/workspaces/{workspace_id}/members/{member_id}",
        headers={"Authorization": f"Bearer {super_token}"},
        json={"operation_id": str(uuid4()), "status": "ACTIVE"},
    )
    assert reactivate_revoked.status_code == 409

    owner_suspend = client.patch(
        f"/api/v1/workspaces/{workspace_id}/members/{super_id}",
        headers={"Authorization": f"Bearer {super_token}"},
        json={"operation_id": str(uuid4()), "status": "SUSPENDED"},
    )
    assert owner_suspend.status_code == 409


def test_owner_transfer_via_patch_keeps_owner_invariant(
    api_session_factory: sessionmaker[Session],
    api_settings: Settings,
):
    owner_id = provision_user(
        api_session_factory,
        email=f"{uuid4()}@old-owner.example",
        password="Owner-password",
        global_role="MEMBER",
    )
    target_id = provision_user(
        api_session_factory,
        email=f"{uuid4()}@new-owner.example",
        password="Target-password",
        global_role="MEMBER",
    )
    manager_id = provision_user(
        api_session_factory,
        email=f"{uuid4()}@manager.example",
        password="Manager-password",
        global_role="MEMBER",
    )
    owner = _get_user(api_session_factory, owner_id)
    manager = _get_user(api_session_factory, manager_id)
    owner_token = _access_token(api_settings, owner)
    manager_token = _access_token(api_settings, manager)
    client = TestClient(app)
    create = client.post(
        "/api/v1/workspaces",
        headers={"Authorization": f"Bearer {owner_token}"},
        json={
            "name": "Owner transfer",
            "owner_user_id": str(owner_id),
            "operation_id": str(uuid4()),
        },
    )
    assert create.status_code == 201, create.json()
    workspace_id = create.json()["id"]
    provision = client.post(
        f"/api/v1/workspaces/{workspace_id}/members",
        headers={"Authorization": f"Bearer {owner_token}"},
        json={
            "operation_id": str(uuid4()),
            "user_id": str(target_id),
            "workspace_role": "MEMBER",
        },
    )
    assert provision.status_code == 201

    provision_manager = client.post(
        f"/api/v1/workspaces/{workspace_id}/members",
        headers={"Authorization": f"Bearer {owner_token}"},
        json={
            "operation_id": str(uuid4()),
            "user_id": str(manager_id),
            "workspace_role": "ADMIN",
        },
    )
    assert provision_manager.status_code == 201

    self_promotion = client.patch(
        f"/api/v1/workspaces/{workspace_id}/members/{manager_id}",
        headers={"Authorization": f"Bearer {manager_token}"},
        json={"operation_id": str(uuid4()), "workspace_role": "OWNER"},
    )
    assert self_promotion.status_code == 403

    manager_transfer = client.patch(
        f"/api/v1/workspaces/{workspace_id}/members/{target_id}",
        headers={"Authorization": f"Bearer {manager_token}"},
        json={"operation_id": str(uuid4()), "workspace_role": "OWNER"},
    )
    assert manager_transfer.status_code == 403

    with api_session_factory() as session:
        unchanged_workspace = session.get(TeamWorkspace, workspace_id)
        unchanged_manager = session.scalar(
            select(WorkspaceMember).where(
                WorkspaceMember.workspace_id == workspace_id,
                WorkspaceMember.user_id == manager_id,
            )
        )
    assert unchanged_workspace.owner_user_id == owner_id
    assert unchanged_manager.workspace_role == "ADMIN"

    transfer = client.patch(
        f"/api/v1/workspaces/{workspace_id}/members/{target_id}",
        headers={"Authorization": f"Bearer {owner_token}"},
        json={"operation_id": str(uuid4()), "workspace_role": "OWNER"},
    )
    assert transfer.status_code == 200
    assert transfer.json()["workspace_role"] == "OWNER"

    with api_session_factory() as session:
        workspace = session.get(TeamWorkspace, workspace_id)
        old_member = session.scalar(
            select(WorkspaceMember).where(
                WorkspaceMember.workspace_id == workspace_id,
                WorkspaceMember.user_id == owner_id,
            )
        )
        new_member = session.scalar(
            select(WorkspaceMember).where(
                WorkspaceMember.workspace_id == workspace_id,
                WorkspaceMember.user_id == target_id,
            )
        )
    assert workspace.owner_user_id == target_id
    assert old_member.workspace_role == "MEMBER"
    assert new_member.workspace_role == "OWNER"


def test_stale_jwt_role_and_tenant_isolation(
    api_session_factory: sessionmaker[Session],
    api_settings: Settings,
):
    member_id = provision_user(
        api_session_factory,
        email=f"{uuid4()}@stale-jwt.example",
        password="Member-password",
        global_role="MEMBER",
    )
    member = _get_user(api_session_factory, member_id)
    stale_token, _ = create_access_token(
        api_settings,
        user_id=member.id,
        email=member.email,
        global_role="SUPER_ADMIN",
    )
    client = TestClient(app)
    own_workspace = client.post(
        "/api/v1/workspaces",
        headers={"Authorization": f"Bearer {stale_token}"},
        json={
            "name": "Stale JWT cannot elevate",
            "owner_user_id": str(member_id),
            "operation_id": str(uuid4()),
        },
    )
    assert own_workspace.status_code == 201, own_workspace.json()
    assert own_workspace.json()["owner_user_id"] == str(member_id)
    with api_session_factory() as session:
        assert session.get(User, member_id).global_role == "MEMBER"

    owner_id = provision_user(
        api_session_factory,
        email=f"{uuid4()}@isolation-owner.example",
        password="Owner-password",
        global_role="MEMBER",
    )
    owner = _get_user(api_session_factory, owner_id)
    owner_token = _access_token(api_settings, owner)
    create = client.post(
        "/api/v1/workspaces",
        headers={"Authorization": f"Bearer {owner_token}"},
        json={
            "name": "Tenant isolation",
            "owner_user_id": str(owner_id),
            "operation_id": str(uuid4()),
        },
    )
    assert create.status_code == 201, create.json()
    workspace_id = create.json()["id"]

    outsider = client.get(
        f"/api/v1/workspaces/{workspace_id}/members",
        headers={"Authorization": f"Bearer {stale_token}"},
    )
    assert outsider.status_code == 403


def test_closed_workspace_rejects_membership_mutation(
    api_session_factory: sessionmaker[Session],
    api_settings: Settings,
):
    super_id = _provision_super_admin(api_session_factory)
    member_id = provision_user(
        api_session_factory,
        email=f"{uuid4()}@closed-member.example",
        password="Member-password",
        global_role="MEMBER",
    )
    super_admin = _get_user(api_session_factory, super_id)
    token = _access_token(api_settings, super_admin)
    client = TestClient(app)
    create = client.post(
        "/api/v1/workspaces",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "name": "Closed workspace",
            "owner_user_id": str(super_id),
            "operation_id": str(uuid4()),
        },
    )
    workspace_id = create.json()["id"]
    provision = client.post(
        f"/api/v1/workspaces/{workspace_id}/members",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "operation_id": str(uuid4()),
            "user_id": str(member_id),
            "workspace_role": "MEMBER",
        },
    )
    assert provision.status_code == 201

    with api_session_factory.begin() as session:
        workspace = session.get(TeamWorkspace, workspace_id)
        workspace.status = "CLOSED"

    rejected_create = client.post(
        f"/api/v1/workspaces/{workspace_id}/members",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "operation_id": str(uuid4()),
            "user_id": str(member_id),
            "workspace_role": "ADMIN",
        },
    )
    assert rejected_create.status_code == 409

    rejected_patch = client.patch(
        f"/api/v1/workspaces/{workspace_id}/members/{member_id}",
        headers={"Authorization": f"Bearer {token}"},
        json={"operation_id": str(uuid4()), "status": "SUSPENDED"},
    )
    assert rejected_patch.status_code == 409

    detail = client.get(
        f"/api/v1/workspaces/{workspace_id}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert detail.status_code == 200
    assert detail.json()["status"] == "CLOSED"
    assert detail.json()["mutations_allowed"] is False
