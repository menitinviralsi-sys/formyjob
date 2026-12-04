from sqlalchemy.orm import configure_mappers

from app.db.base import Base
from app.db.models import (
    ActivityLog,
    AuthLoginAttempt,
    AuthRefreshSession,
    EntityRevision,
    FollowUp,
    IdempotencyRecord,
    Matter,
    MatterCollaborator,
    PersonalWorkspace,
    PersonalWorkspaceAccessGrant,
    SyncConflict,
    SyncOperation,
    Task,
    TeamWorkspace,
    User,
    WorkspaceAdminScope,
    WorkspaceMember,
    RegistrationOtpChallenge,
    UserInvitation,
    UserInvitationScope,
)


def test_all_models_share_one_metadata_and_configure_relationships():
    configure_mappers()
    models = (
        User,
        PersonalWorkspace,
        TeamWorkspace,
        WorkspaceMember,
        WorkspaceAdminScope,
        Matter,
        MatterCollaborator,
        Task,
        FollowUp,
        ActivityLog,
        PersonalWorkspaceAccessGrant,
        SyncOperation,
        SyncConflict,
        IdempotencyRecord,
        EntityRevision,
        AuthRefreshSession,
        AuthLoginAttempt,
        RegistrationOtpChallenge,
        UserInvitation,
        UserInvitationScope,
    )

    assert len(models) == 20
    assert {model.__table__.metadata for model in models} == {Base.metadata}


def test_no_orm_delete_cascade_is_configured():
    configure_mappers()
    for model in Base.registry.mappers:
        for relation in model.relationships:
            assert "delete" not in relation.cascade
            assert "delete-orphan" not in relation.cascade
