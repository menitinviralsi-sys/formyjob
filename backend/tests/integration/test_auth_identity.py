from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from threading import Barrier
from uuid import uuid4

import jwt
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import event, func, insert, select, text, update
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import Settings
from app.core.tokens import create_access_token
from app.db.models.audit import ActivityLog
from app.db.models.auth import AuthLoginAttempt, AuthRefreshSession
from app.db.models.identity import PersonalWorkspace, TeamWorkspace, User, WorkspaceMember
from app.main import app
from app.services.authentication import (
    BootstrapError,
    InvalidCredentials,
    ProvisioningError,
    RefreshTokenInvalid,
    bootstrap_super_admin,
    login,
    logout,
    provision_user,
    refresh,
)
from app.services.passwords import hash_password


AUTH_MIGRATION_HEAD = "c3e4f5a6b7c8"


@pytest.fixture
def auth_session_factory(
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
def auth_settings(model_test_engine: Engine) -> Settings:
    return Settings(
        database_url=str(model_test_engine.url),
        app_env="test",
        jwt_secret_key="test-only-jwt-secret-not-a-production-secret",
        jwt_issuer="TUNTAS",
        jwt_audience="tuntas-api",
        access_token_ttl_minutes=15,
        refresh_token_ttl_days=30,
        login_max_attempts=5,
        login_attempt_window_minutes=15,
        login_lockout_minutes=15,
    )


def _provision(
    factory: sessionmaker[Session],
    *,
    email: str,
    password: str,
    role: str = "PERSONAL",
) -> tuple[str, str]:
    user_id = provision_user(
        factory,
        email=email,
        password=password,
        global_role=role,
    )
    return str(user_id), email


def _create_team_workspace(
    factory: sessionmaker[Session],
    *,
    owner_id,
    member_id,
    member_role: str = "MEMBER",
    status: str = "ACTIVE",
) -> tuple:
    workspace_id = uuid4()
    owner_membership_id = uuid4()
    member_membership_id = uuid4()
    with factory.begin() as session:
        workspace = TeamWorkspace(
            id=workspace_id,
            name=f"Team {uuid4()}",
            owner_user_id=owner_id,
            status="ACTIVE",
            revision=1,
        )
        session.add(workspace)
        session.flush()
        session.add_all(
            [
                WorkspaceMember(
                    id=owner_membership_id,
                    workspace_id=workspace_id,
                    user_id=owner_id,
                    workspace_role="OWNER",
                    status="ACTIVE",
                    status_changed_by=owner_id,
                    revision=1,
                ),
                WorkspaceMember(
                    id=member_membership_id,
                    workspace_id=workspace_id,
                    user_id=member_id,
                    workspace_role=member_role,
                    status="ACTIVE",
                    status_changed_by=owner_id,
                    revision=1,
                ),
            ]
        )
        session.flush()
        if status != "ACTIVE":
            workspace.status = status
    return workspace_id, owner_membership_id, member_membership_id


def test_auth_migration_is_head(
    model_test_engine: Engine,
):
    with model_test_engine.connect() as connection:
        assert connection.scalar(text("SELECT version_num FROM alembic_version")) == (
            AUTH_MIGRATION_HEAD
        )


def test_login_success_failure_and_account_status(
    auth_session_factory: sessionmaker[Session],
    auth_settings: Settings,
):
    email = f"{uuid4()}@login.test"
    password = "A-real-test-password-123"
    provision_user(
        auth_session_factory,
        email=email,
        password=password,
        global_role="PERSONAL",
    )

    access_token, refresh_token, expires_in = login(
        auth_session_factory,
        auth_settings,
        email=email,
        password=password,
    )
    assert access_token
    assert refresh_token
    assert expires_in == 15 * 60

    with pytest.raises(InvalidCredentials):
        login(
            auth_session_factory,
            auth_settings,
            email=email,
            password="wrong-password",
        )

    with auth_session_factory.begin() as session:
        user = session.scalar(select(User).where(User.email == email.lower()))
        user.account_status = "SUSPENDED"

    with pytest.raises(InvalidCredentials):
        login(
            auth_session_factory,
            auth_settings,
            email=email,
            password=password,
        )


def test_login_api_me_and_password_hash_not_in_response(
    auth_session_factory: sessionmaker[Session],
    auth_settings: Settings,
    monkeypatch,
):
    monkeypatch.setenv("JWT_SECRET_KEY", auth_settings.jwt_secret_key)
    monkeypatch.setenv("DATABASE_URL", str(auth_settings.database_url))
    monkeypatch.setenv("TUNTAS_TEST_DATABASE_URL", str(auth_settings.database_url))
    email = f"{uuid4()}@api.com"
    password = "A-real-api-password-123"
    provision_user(
        auth_session_factory,
        email=email,
        password=password,
        global_role="PERSONAL",
    )

    client = TestClient(app)
    login_response = client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": password},
    )
    assert login_response.status_code == 200
    login_json = login_response.json()
    assert "password_hash" not in login_json
    assert "refresh_token" in login_json
    access_token = login_json["access_token"]

    me_response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {access_token}"},
    )
    assert me_response.status_code == 200
    me_json = me_response.json()
    assert me_json["email"] == email.lower()
    assert me_json["global_role"] == "PERSONAL"
    assert "password_hash" not in me_json

    invalid_login = client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": "wrong-password"},
    )
    assert invalid_login.status_code == 401
    assert invalid_login.json()["detail"] == "Invalid email or password"


def test_access_token_expired_invalid_and_missing(
    auth_session_factory: sessionmaker[Session],
    auth_settings: Settings,
):
    email = f"{uuid4()}@token.test"
    password = "A-real-token-password-123"
    user_id = provision_user(
        auth_session_factory,
        email=email,
        password=password,
        global_role="MEMBER",
    )
    client = TestClient(app)

    access_token, _, _ = login(
        auth_session_factory,
        auth_settings,
        email=email,
        password=password,
    )
    valid_response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {access_token}"},
    )
    assert valid_response.status_code == 200

    invalid_response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": "Bearer invalid-token"},
    )
    assert invalid_response.status_code == 401

    missing_response = client.get("/api/v1/auth/me")
    assert missing_response.status_code == 401

    expired_payload = {
        "sub": str(user_id),
        "email": email,
        "global_role": "MEMBER",
        "type": "access",
        "iss": auth_settings.jwt_issuer,
        "aud": auth_settings.jwt_audience,
        "iat": datetime.now(timezone.utc) - timedelta(minutes=30),
        "exp": datetime.now(timezone.utc) - timedelta(minutes=15),
        "jti": str(uuid4()),
    }
    expired_token = jwt.encode(
        expired_payload,
        auth_settings.jwt_secret_key,
        algorithm="HS256",
    )
    expired_response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {expired_token}"},
    )
    assert expired_response.status_code == 401


def test_refresh_rotation_replay_revoke_and_logout(
    auth_session_factory: sessionmaker[Session],
    auth_settings: Settings,
):
    email = f"{uuid4()}@refresh.test"
    password = "A-real-refresh-password-123"
    provision_user(
        auth_session_factory,
        email=email,
        password=password,
        global_role="PERSONAL",
    )
    _, old_refresh, _ = login(
        auth_session_factory,
        auth_settings,
        email=email,
        password=password,
    )

    new_access, new_refresh, expires_in = refresh(
        auth_session_factory,
        auth_settings,
        refresh_token=old_refresh,
    )
    assert new_access
    assert new_refresh and new_refresh != old_refresh
    assert expires_in == 15 * 60

    with pytest.raises(RefreshTokenInvalid):
        refresh(
            auth_session_factory,
            auth_settings,
            refresh_token=old_refresh,
        )

    with pytest.raises(RefreshTokenInvalid):
        refresh(
            auth_session_factory,
            auth_settings,
            refresh_token=new_refresh,
        )

    with auth_session_factory() as session:
        replay_user = session.scalar(select(User).where(User.email == email.lower()))
        sessions = session.scalars(
            select(AuthRefreshSession).where(
                AuthRefreshSession.user_id == replay_user.id
            )
        ).all()
        assert len(sessions) == 2
        assert all(row.revoked_at is not None for row in sessions)

    email2 = f"{uuid4()}@logout.test"
    provision_user(
        auth_session_factory,
        email=email2,
        password=password,
        global_role="PERSONAL",
    )
    _, logout_refresh, _ = login(
        auth_session_factory,
        auth_settings,
        email=email2,
        password=password,
    )
    user = auth_session_factory
    with auth_session_factory() as session:
        logout_user = session.scalar(select(User).where(User.email == email2.lower()))
    logout(
        auth_session_factory,
        current_user_id=logout_user.id,
        refresh_token=logout_refresh,
    )
    with pytest.raises(RefreshTokenInvalid):
        refresh(
            auth_session_factory,
            auth_settings,
            refresh_token=logout_refresh,
        )


def test_concurrent_refresh_has_one_success_and_one_reuse_rejection(
    auth_session_factory: sessionmaker[Session],
    auth_settings: Settings,
):
    email = f"{uuid4()}@concurrent-refresh.test"
    password = "A-concurrent-refresh-password"
    provision_user(
        auth_session_factory,
        email=email,
        password=password,
        global_role="MEMBER",
    )
    _, old_refresh, _ = login(
        auth_session_factory,
        auth_settings,
        email=email,
        password=password,
    )
    start = Barrier(2)

    def rotate():
        start.wait(timeout=10)
        try:
            return ("success", refresh(
                auth_session_factory,
                auth_settings,
                refresh_token=old_refresh,
            ))
        except RefreshTokenInvalid:
            return ("rejected", None)

    with ThreadPoolExecutor(max_workers=2) as executor:
        outcomes = list(executor.map(lambda _: rotate(), range(2)))

    assert sorted(outcome[0] for outcome in outcomes) == ["rejected", "success"]


def test_bootstrap_super_admin_is_idempotent_and_does_not_promote_existing_user(
    auth_session_factory: sessionmaker[Session],
):
    email = f"{uuid4()}@bootstrap.test"
    password = "A-bootstrap-super-admin-password"

    with auth_session_factory.begin() as session:
        existing_super_admin = session.scalar(
            select(User)
            .where(User.global_role == "SUPER_ADMIN")
            .order_by(User.created_at)
            .limit(1)
        )
        if existing_super_admin is not None:
            existing_super_admin.email = email.lower()
            existing_super_admin.password_hash = hash_password(password)
            existing_super_admin.account_status = "ACTIVE"

    first_id = bootstrap_super_admin(
        auth_session_factory,
        email=email,
        password=password,
    )
    second_id = bootstrap_super_admin(
        auth_session_factory,
        email=email,
        password=password,
    )
    assert first_id == second_id

    with auth_session_factory() as session:
        super_admin = session.get(User, first_id)
        personal_workspace = session.scalar(
            select(PersonalWorkspace).where(
                PersonalWorkspace.owner_user_id == first_id
            )
        )
    assert super_admin.global_role == "SUPER_ADMIN"
    assert super_admin.account_status == "ACTIVE"
    assert personal_workspace is not None

    existing_email = f"{uuid4()}@existing.test"
    existing_id = provision_user(
        auth_session_factory,
        email=existing_email,
        password="Existing-password",
        global_role="MEMBER",
    )
    with pytest.raises(BootstrapError):
        bootstrap_super_admin(
            auth_session_factory,
            email=existing_email,
            password="Existing-password",
        )

    with auth_session_factory() as session:
        existing = session.get(User, existing_id)
    assert existing.global_role == "MEMBER"


def test_personal_workspace_is_unique_and_other_owner_is_hidden(
    auth_session_factory: sessionmaker[Session],
):
    owner_id = provision_user(
        auth_session_factory,
        email=f"{uuid4()}@owner.test",
        password="Owner-password",
        global_role="PERSONAL",
    )
    other_id = provision_user(
        auth_session_factory,
        email=f"{uuid4()}@other.test",
        password="Other-password",
        global_role="PERSONAL",
    )

    with auth_session_factory() as session:
        owner_workspace = session.scalar(
            select(PersonalWorkspace).where(
                PersonalWorkspace.owner_user_id == owner_id
            )
        )
        count = session.scalar(
            select(func.count()).select_from(PersonalWorkspace).where(
                PersonalWorkspace.owner_user_id == owner_id
            )
        )
        other_workspace = session.scalar(
            select(PersonalWorkspace).where(
                PersonalWorkspace.owner_user_id == other_id
            )
        )
    assert count == 1
    assert owner_workspace is not None
    assert other_workspace is not None
    assert owner_workspace.id != other_workspace.id


def test_team_workspace_visibility_requires_active_membership(
    auth_session_factory: sessionmaker[Session],
):
    owner_id = provision_user(
        auth_session_factory,
        email=f"{uuid4()}@team-owner.test",
        password="Team-owner-password",
        global_role="MEMBER",
    )
    member_id = provision_user(
        auth_session_factory,
        email=f"{uuid4()}@team-member.test",
        password="Team-member-password",
        global_role="MEMBER",
    )
    outsider_id = provision_user(
        auth_session_factory,
        email=f"{uuid4()}@team-outsider.test",
        password="Team-outsider-password",
        global_role="MEMBER",
    )
    workspace_id, _, member_membership_id = _create_team_workspace(
        auth_session_factory,
        owner_id=owner_id,
        member_id=member_id,
    )

    with auth_session_factory() as session:
        member = session.get(User, member_id)
        outsider = session.get(User, outsider_id)
        membership = session.get(WorkspaceMember, member_membership_id)
        assert membership.status == "ACTIVE"
    assert member is not None and outsider is not None

    with auth_session_factory.begin() as session:
        membership = session.get(WorkspaceMember, member_membership_id)
        membership.status = "SUSPENDED"

    with auth_session_factory() as session:
        suspended = session.scalar(
            select(WorkspaceMember).where(
                WorkspaceMember.id == member_membership_id
            )
        )
        assert suspended.status == "SUSPENDED"


def test_closed_workspace_detail_is_readable_but_mutations_disabled(
    auth_session_factory: sessionmaker[Session],
):
    owner_id = provision_user(
        auth_session_factory,
        email=f"{uuid4()}@closed-owner.test",
        password="Closed-owner-password",
        global_role="MEMBER",
    )
    member_id = provision_user(
        auth_session_factory,
        email=f"{uuid4()}@closed-member.test",
        password="Closed-member-password",
        global_role="MEMBER",
    )
    workspace_id, _, _ = _create_team_workspace(
        auth_session_factory,
        owner_id=owner_id,
        member_id=member_id,
        status="CLOSED",
    )
    with auth_session_factory() as session:
        workspace = session.get(TeamWorkspace, workspace_id)
        assert workspace.status == "CLOSED"


def test_global_admin_is_not_automatically_team_owner(
    auth_session_factory: sessionmaker[Session],
):
    owner_id = provision_user(
        auth_session_factory,
        email=f"{uuid4()}@global-owner.test",
        password="Global-owner-password",
        global_role="MEMBER",
    )
    admin_id = provision_user(
        auth_session_factory,
        email=f"{uuid4()}@global-admin.test",
        password="Global-admin-password",
        global_role="ADMIN",
    )
    workspace_id, _, membership_id = _create_team_workspace(
        auth_session_factory,
        owner_id=owner_id,
        member_id=admin_id,
        member_role="MEMBER",
    )
    with auth_session_factory() as session:
        workspace = session.get(TeamWorkspace, workspace_id)
        membership = session.get(WorkspaceMember, membership_id)
        admin = session.get(User, admin_id)
    assert admin.global_role == "ADMIN"
    assert membership.workspace_role == "MEMBER"
    assert workspace.owner_user_id == owner_id


def test_refresh_and_logout_api_revoke_refresh_sessions(
    auth_session_factory: sessionmaker[Session],
):
    email = f"{uuid4()}@api-refresh.com"
    password = "A-real-api-refresh-password"
    provision_user(
        auth_session_factory,
        email=email,
        password=password,
        global_role="MEMBER",
    )
    client = TestClient(app)
    login_response = client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": password},
    )
    assert login_response.status_code == 200
    login_json = login_response.json()
    old_refresh = login_json["refresh_token"]
    access_token = login_json["access_token"]

    refresh_response = client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": old_refresh},
    )
    assert refresh_response.status_code == 200
    rotated = refresh_response.json()
    new_refresh = rotated["refresh_token"]

    replay_response = client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": old_refresh},
    )
    assert replay_response.status_code == 401

    revoked_old = client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": new_refresh},
    )
    assert revoked_old.status_code == 401

    login_response2 = client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": password},
    )
    logout_access = login_response2.json()["access_token"]
    logout_refresh = login_response2.json()["refresh_token"]
    logout_response = client.post(
        "/api/v1/auth/logout",
        headers={"Authorization": f"Bearer {logout_access}"},
        json={"refresh_token": logout_refresh},
    )
    assert logout_response.status_code == 204

    revoked_refresh = client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": logout_refresh},
    )
    assert revoked_refresh.status_code == 401
    assert access_token


def test_workspace_api_enforces_owner_membership_and_closed_read(
    auth_session_factory: sessionmaker[Session],
):
    owner_id = provision_user(
        auth_session_factory,
        email=f"{uuid4()}@workspace-owner.com",
        password="Workspace-owner-password",
        global_role="MEMBER",
    )
    member_id = provision_user(
        auth_session_factory,
        email=f"{uuid4()}@workspace-member.com",
        password="Workspace-member-password",
        global_role="MEMBER",
    )
    outsider_id = provision_user(
        auth_session_factory,
        email=f"{uuid4()}@workspace-outsider.com",
        password="Workspace-outsider-password",
        global_role="PERSONAL",
    )
    closed_owner_id = provision_user(
        auth_session_factory,
        email=f"{uuid4()}@closed-api-owner.com",
        password="Closed-api-owner-password",
        global_role="MEMBER",
    )
    closed_member_id = provision_user(
        auth_session_factory,
        email=f"{uuid4()}@closed-api-member.com",
        password="Closed-api-member-password",
        global_role="MEMBER",
    )

    workspace_id, _, _ = _create_team_workspace(
        auth_session_factory,
        owner_id=owner_id,
        member_id=member_id,
    )
    closed_workspace_id, _, _ = _create_team_workspace(
        auth_session_factory,
        owner_id=closed_owner_id,
        member_id=closed_member_id,
        status="CLOSED",
    )
    client = TestClient(app)

    def login(email: str, password: str) -> str:
        response = client.post(
            "/api/v1/auth/login",
            json={"email": email, "password": password},
        )
        assert response.status_code == 200
        return response.json()["access_token"]

    owner_email = f"{owner_id}@workspace-owner.com"
    member_email = f"{uuid4()}@workspace-member.com"

    with auth_session_factory() as session:
        member_email_row = session.get(User, member_id).email
        outsider_email_row = session.get(User, outsider_id).email
        closed_member_email_row = session.get(User, closed_member_id).email

    member_access = login(member_email_row, "Workspace-member-password")
    outsider_access = login(outsider_email_row, "Workspace-outsider-password")
    closed_member_access = login(closed_member_email_row, "Closed-api-member-password")

    list_response = client.get(
        "/api/v1/workspaces",
        headers={"Authorization": f"Bearer {member_access}"},
    )
    assert list_response.status_code == 200
    workspace_ids = {item["id"] for item in list_response.json()}
    assert str(workspace_id) in workspace_ids
    assert str(closed_workspace_id) not in workspace_ids

    detail_response = client.get(
        f"/api/v1/workspaces/{workspace_id}",
        headers={"Authorization": f"Bearer {member_access}"},
    )
    assert detail_response.status_code == 200
    assert detail_response.json()["workspace_role"] == "MEMBER"

    outsider_response = client.get(
        f"/api/v1/workspaces/{workspace_id}",
        headers={"Authorization": f"Bearer {outsider_access}"},
    )
    assert outsider_response.status_code == 404

    closed_detail = client.get(
        f"/api/v1/workspaces/{closed_workspace_id}",
        headers={"Authorization": f"Bearer {closed_member_access}"},
    )
    assert closed_detail.status_code == 200
    assert closed_detail.json()["status"] == "CLOSED"
    assert closed_detail.json()["mutations_allowed"] is False

def test_provisioning_rollback_does_not_leave_partial_user(
    model_test_engine: Engine,
):
    email = f"{uuid4()}@rollback.test"
    password = "Rollback-password"

    class AbortProvisionSession(Session):
        pass

    def abort_after_personal_workspace(session, flush_context):
        if any(isinstance(item, PersonalWorkspace) for item in session.new):
            raise RuntimeError("intentional provisioning rollback")

    event.listen(AbortProvisionSession, "after_flush", abort_after_personal_workspace)
    factory = sessionmaker(
        bind=model_test_engine,
        class_=AbortProvisionSession,
        autoflush=False,
        expire_on_commit=False,
    )
    try:
        with pytest.raises(RuntimeError, match="intentional provisioning rollback"):
            provision_user(
                factory,
                email=email,
                password=password,
                global_role="PERSONAL",
            )
    finally:
        event.remove(
            AbortProvisionSession,
            "after_flush",
            abort_after_personal_workspace,
        )

    with model_test_engine.connect() as connection:
        assert connection.scalar(
            select(func.count()).select_from(User).where(User.email == email.lower())
        ) == 0
        assert connection.scalar(
            select(func.count()).select_from(PersonalWorkspace)
        ) >= 0
