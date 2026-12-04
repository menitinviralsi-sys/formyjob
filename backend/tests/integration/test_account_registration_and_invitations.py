from __future__ import annotations

from datetime import datetime, timezone
from uuid import uuid4

import pytest
from sqlalchemy import select
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import Settings
from app.db.models.auth import OtpVerificationGrant
from app.db.models.identity import (
    PersonalWorkspace,
    TeamWorkspace,
    User,
    WorkspaceAdminScope,
    WorkspaceMember,
)
from app.db.models.invitations import UserInvitation
from app.services.account_registration import (
    InvitationInvalid,
    InvitationUnauthorized,
    OtpInvalid,
    accept_invitation,
    create_invitation,
    register_personal_account,
    request_invitation_otp,
    request_registration_otp,
    verify_invitation_otp,
)
from app.services.email import EmailSender
from app.services.authentication import provision_user


class RecordingEmailSender(EmailSender):
    def __init__(self) -> None:
        self.otp_codes: list[str] = []

    def send_otp(self, *, email: str, otp: str, purpose: str) -> None:
        assert purpose in {"REGISTRATION", "INVITATION_ACCEPTANCE"}
        self.otp_codes.append(otp)

    def send_invitation(self, *, email: str, invitation_id: str) -> None:
        assert invitation_id


@pytest.fixture
def registration_factory(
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
def registration_settings(model_test_engine: Engine) -> Settings:
    return Settings(
        database_url=str(model_test_engine.url),
        app_env="test",
        jwt_secret_key="test-only-jwt-secret-not-a-production-secret",
        otp_verifier_pepper="test-only-otp-pepper-at-least-32-characters",
    )


def test_public_registration_provisions_personal_role_and_workspace(
    registration_factory: sessionmaker[Session],
    registration_settings: Settings,
):
    email = f"{uuid4()}@registration.test"
    sender = RecordingEmailSender()

    request_registration_otp(
        registration_factory,
        settings=registration_settings,
        sender=sender,
        email=email,
    )
    assert len(sender.otp_codes) == 1
    otp = sender.otp_codes[-1]

    user_id = register_personal_account(
        registration_factory,
        settings=registration_settings,
        email=email,
        otp=otp,
        password="A-real-registration-password",
    )

    with registration_factory() as session:
        user = session.get(User, user_id)
        workspace = session.scalar(
            select(PersonalWorkspace).where(
                PersonalWorkspace.owner_user_id == user_id
            )
        )
        count = session.scalar(
            select(PersonalWorkspace).where(
                PersonalWorkspace.owner_user_id == user_id
            )
        )
    assert user is not None
    assert user.global_role == "PERSONAL"
    assert workspace is not None
    assert count is not None


def test_otp_reuse_is_rejected(
    registration_factory: sessionmaker[Session],
    registration_settings: Settings,
):
    email = f"{uuid4()}@otp-reuse.test"
    sender = RecordingEmailSender()
    request_registration_otp(
        registration_factory,
        settings=registration_settings,
        sender=sender,
        email=email,
    )
    otp = sender.otp_codes[-1]
    register_personal_account(
        registration_factory,
        settings=registration_settings,
        email=email,
        otp=otp,
        password="A-real-registration-password",
    )
    with pytest.raises(OtpInvalid):
        register_personal_account(
            registration_factory,
            settings=registration_settings,
            email=email,
            otp=otp,
            password="A-real-registration-password",
        )


def test_new_invitee_accepts_with_verified_grant_without_reusing_otp(
    registration_factory: sessionmaker[Session],
    registration_settings: Settings,
):
    owner_id = provision_user(
        registration_factory,
        email=f"{uuid4()}@owner.test",
        password="A-real-owner-password",
        global_role="MEMBER",
    )
    invited_email = f"{uuid4()}@new-manager.test"
    workspace_id = uuid4()
    with registration_factory.begin() as session:
        session.add(
            TeamWorkspace(
                id=workspace_id,
                name="Invitation acceptance",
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
                organization_position="OWNER",
                status="ACTIVE",
                status_changed_by=owner_id,
                revision=1,
            )
        )

    sender = RecordingEmailSender()
    invitation_id = create_invitation(
        registration_factory,
        settings=registration_settings,
        sender=sender,
        invited_by_user_id=owner_id,
        email=invited_email,
        invitation_type="MANAGER",
        team_workspace_ids=[workspace_id],
    )
    request_invitation_otp(
        registration_factory,
        settings=registration_settings,
        sender=sender,
        email=invited_email,
    )
    grant_id = verify_invitation_otp(
        registration_factory,
        settings=registration_settings,
        email=invited_email,
        otp=sender.otp_codes[-1],
    )

    with pytest.raises(InvitationUnauthorized):
        accept_invitation(
            registration_factory,
            invitation_id=invitation_id,
            email=invited_email,
            password="A-real-manager-password",
            accepted_by_user_id=owner_id,
            grant_id=grant_id,
        )

    invited_user_id = accept_invitation(
        registration_factory,
        invitation_id=invitation_id,
        email=invited_email,
        password="A-real-manager-password",
        accepted_by_user_id=None,
        grant_id=grant_id,
    )

    with registration_factory() as session:
        user = session.get(User, invited_user_id)
        personal_workspace = session.scalar(
            select(PersonalWorkspace).where(
                PersonalWorkspace.owner_user_id == invited_user_id
            )
        )
        membership = session.scalar(
            select(WorkspaceMember).where(
                WorkspaceMember.workspace_id == workspace_id,
                WorkspaceMember.user_id == invited_user_id,
            )
        )
        admin_scope = session.scalar(
            select(WorkspaceAdminScope).where(
                WorkspaceAdminScope.admin_user_id == invited_user_id,
                WorkspaceAdminScope.team_workspace_id == workspace_id,
            )
        )
        grant = session.get(OtpVerificationGrant, grant_id)
        invitation = session.get(UserInvitation, invitation_id)

    assert user.global_role == "MEMBER"
    assert personal_workspace is not None
    assert membership.workspace_role == "ADMIN"
    assert membership.organization_position == "MANAGER"
    assert membership.reports_to_user_id == owner_id
    assert admin_scope is not None and admin_scope.status == "ACTIVE"
    assert grant.used_at is not None
    assert invitation.status == "ACCEPTED"


def test_manager_invites_spv_and_spv_invites_staff(
    registration_factory: sessionmaker[Session],
    registration_settings: Settings,
):
    owner_id = provision_user(
        registration_factory,
        email=f"{uuid4()}@owner.test",
        password="A-real-owner-password",
        global_role="MEMBER",
    )
    spv_id = provision_user(
        registration_factory,
        email=f"{uuid4()}@spv.test",
        password="A-spv-password",
        global_role="MEMBER",
    )
    manager_id = provision_user(
        registration_factory,
        email=f"{uuid4()}@manager.test",
        password="A-manager-password",
        global_role="MEMBER",
    )
    workspace_id = uuid4()
    outsider_workspace_id = uuid4()
    with registration_factory.begin() as session:
        for workspace in (
            TeamWorkspace(
                id=workspace_id,
                name="SPV Workspace",
                owner_user_id=owner_id,
                status="ACTIVE",
                revision=1,
            ),
            TeamWorkspace(
                id=outsider_workspace_id,
                name="Outside Workspace",
                owner_user_id=owner_id,
                status="ACTIVE",
                revision=1,
            ),
        ):
            session.add(workspace)
        session.flush()
        session.add_all(
            [
                WorkspaceMember(
                    id=uuid4(),
                    workspace_id=workspace_id,
                    user_id=owner_id,
                    workspace_role="OWNER",
                    organization_position="OWNER",
                    status="ACTIVE",
                    status_changed_by=owner_id,
                    revision=1,
                ),
                WorkspaceMember(
                    id=uuid4(),
                    workspace_id=outsider_workspace_id,
                    user_id=owner_id,
                    workspace_role="OWNER",
                    organization_position="OWNER",
                    status="ACTIVE",
                    status_changed_by=owner_id,
                    revision=1,
                ),
                WorkspaceMember(
                    id=uuid4(),
                    workspace_id=workspace_id,
                    user_id=manager_id,
                    workspace_role="ADMIN",
                    organization_position="MANAGER",
                    reports_to_user_id=owner_id,
                    status="ACTIVE",
                    status_changed_by=owner_id,
                    revision=1,
                ),
                WorkspaceMember(
                    id=uuid4(),
                    workspace_id=workspace_id,
                    user_id=spv_id,
                    workspace_role="ADMIN",
                    organization_position="SPV",
                    reports_to_user_id=manager_id,
                    status="ACTIVE",
                    status_changed_by=owner_id,
                    revision=1,
                ),
            ]
        )

    sender = RecordingEmailSender()
    spv_invitation_id = create_invitation(
        registration_factory,
        settings=registration_settings,
        sender=sender,
        invited_by_user_id=manager_id,
        email=f"{uuid4()}@candidate-spv.test",
        invitation_type="SPV",
        team_workspace_ids=[workspace_id],
    )
    assert spv_invitation_id

    with pytest.raises(InvitationUnauthorized):
        create_invitation(
            registration_factory,
            settings=registration_settings,
            sender=sender,
            invited_by_user_id=manager_id,
            email=f"{uuid4()}@manager-peer.test",
            invitation_type="MANAGER",
            team_workspace_ids=[workspace_id],
        )

    staff_invitation_id = create_invitation(
        registration_factory,
        settings=registration_settings,
        sender=sender,
        invited_by_user_id=spv_id,
        email=f"{uuid4()}@candidate-staff.test",
        invitation_type="STAFF",
        team_workspace_ids=[workspace_id],
    )
    assert staff_invitation_id

    with pytest.raises(InvitationUnauthorized):
        create_invitation(
            registration_factory,
            settings=registration_settings,
            sender=sender,
            invited_by_user_id=spv_id,
            email=f"{uuid4()}@outside.test",
            invitation_type="STAFF",
            team_workspace_ids=[outsider_workspace_id],
        )

    with registration_factory() as session:
        spv_invitation = session.get(UserInvitation, spv_invitation_id)
        staff_invitation = session.get(UserInvitation, staff_invitation_id)
    assert spv_invitation is not None
    assert spv_invitation.global_role == "MEMBER"
    assert staff_invitation is not None
    assert staff_invitation.global_role == "MEMBER"
    assert staff_invitation.workspace_role == "MEMBER"
    with registration_factory() as session:
        assert session.get(User, owner_id).global_role == "MEMBER"
        assert session.get(User, manager_id).global_role == "MEMBER"
        assert session.get(User, spv_id).global_role == "MEMBER"


def test_owner_manager_spv_staff_chain_uses_server_assigned_roles(
    registration_factory: sessionmaker[Session],
    registration_settings: Settings,
):
    owner_id = provision_user(
        registration_factory,
        email=f"{uuid4()}@chain-owner.test",
        password="A-real-owner-password",
        global_role="MEMBER",
    )
    workspace_id = uuid4()
    with registration_factory.begin() as session:
        session.add(
            TeamWorkspace(
                id=workspace_id,
                name="Role chain",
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
                organization_position="OWNER",
                status="ACTIVE",
                status_changed_by=owner_id,
                revision=1,
            )
        )

    sender = RecordingEmailSender()

    def invite_and_accept(
        inviter_id,
        invitee_email: str,
        invitation_type: str,
        password: str,
    ):
        invitation_id = create_invitation(
            registration_factory,
            settings=registration_settings,
            sender=sender,
            invited_by_user_id=inviter_id,
            email=invitee_email,
            invitation_type=invitation_type,
            team_workspace_ids=[workspace_id],
        )
        request_invitation_otp(
            registration_factory,
            settings=registration_settings,
            sender=sender,
            email=invitee_email,
        )
        grant_id = verify_invitation_otp(
            registration_factory,
            settings=registration_settings,
            email=invitee_email,
            otp=sender.otp_codes[-1],
        )
        return accept_invitation(
            registration_factory,
            invitation_id=invitation_id,
            email=invitee_email,
            password=password,
            accepted_by_user_id=None,
            grant_id=grant_id,
        )

    manager_email = f"{uuid4()}@chain-manager.test"
    manager_id = invite_and_accept(
        owner_id,
        manager_email,
        "MANAGER",
        "A-real-manager-password",
    )

    for denied_type in ("MANAGER", "STAFF"):
        with pytest.raises(InvitationUnauthorized):
            create_invitation(
                registration_factory,
                settings=registration_settings,
                sender=sender,
                invited_by_user_id=manager_id,
                email=f"{uuid4()}@denied-manager.test",
                invitation_type=denied_type,
                team_workspace_ids=[workspace_id],
            )

    spv_email = f"{uuid4()}@chain-spv.test"
    spv_id = invite_and_accept(
        manager_id,
        spv_email,
        "SPV",
        "A-real-spv-password",
    )

    for denied_type in ("MANAGER", "SPV"):
        with pytest.raises(InvitationUnauthorized):
            create_invitation(
                registration_factory,
                settings=registration_settings,
                sender=sender,
                invited_by_user_id=spv_id,
                email=f"{uuid4()}@denied-spv.test",
                invitation_type=denied_type,
                team_workspace_ids=[workspace_id],
            )

    staff_email = f"{uuid4()}@chain-staff.test"
    staff_id = invite_and_accept(
        spv_id,
        staff_email,
        "STAFF",
        "A-real-staff-password",
    )
    with pytest.raises(InvitationUnauthorized):
        create_invitation(
            registration_factory,
            settings=registration_settings,
            sender=sender,
            invited_by_user_id=staff_id,
            email=f"{uuid4()}@denied-staff.test",
            invitation_type="STAFF",
            team_workspace_ids=[workspace_id],
        )

    with registration_factory() as session:
        assert {
            session.get(User, user_id).global_role
            for user_id in (owner_id, manager_id, spv_id, staff_id)
        } == {"MEMBER"}
        memberships = {
            member.user_id: member
            for member in session.scalars(
                select(WorkspaceMember).where(
                    WorkspaceMember.workspace_id == workspace_id
                )
            ).all()
        }
        scopes = session.scalars(
            select(WorkspaceAdminScope).where(
                WorkspaceAdminScope.team_workspace_id == workspace_id
            )
        ).all()

    assert memberships[owner_id].workspace_role == "OWNER"
    assert memberships[manager_id].workspace_role == "ADMIN"
    assert memberships[manager_id].organization_position == "MANAGER"
    assert memberships[manager_id].reports_to_user_id == owner_id
    assert memberships[spv_id].workspace_role == "ADMIN"
    assert memberships[spv_id].organization_position == "SPV"
    assert memberships[spv_id].reports_to_user_id == manager_id
    assert memberships[staff_id].workspace_role == "MEMBER"
    assert memberships[staff_id].organization_position == "STAFF"
    assert memberships[staff_id].reports_to_user_id == spv_id
    assert {scope.admin_user_id for scope in scopes} == {manager_id, spv_id}
